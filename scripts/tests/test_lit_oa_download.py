"""Tests for scripts/lit/oa_download.py — open-access PDFs only, snapshot fallback (offline)."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "lit"))
sys.path.insert(0, str(ROOT / "scripts" / "tests"))

import add_source  # noqa: E402
import common  # noqa: E402
import oa_download  # noqa: E402
from lit_helpers import FakeResponse, fake_http_get  # noqa: E402

fitz = pytest.importorskip("fitz")


def pdf_bytes(text="Hello"):
    doc = fitz.open()
    doc.new_page().insert_text((72, 72), text)
    return doc.tobytes()


class Web:
    """Fake network: API requests from fixtures, other URLs from a table {url: FakeResponse}."""

    def __init__(self, table):
        self.table, self.requested = table, []

    def __call__(self, url, params=None, **kw):
        self.requested.append(url)
        if url in self.table:
            return self.table[url]
        return fake_http_get(url, params, **kw)


class FakeSnapshot:
    """Mimics pw_fetch.fetch, including its habit of writing meta.json into the target directory."""

    def __init__(self):
        self.calls = []

    def __call__(self, url, out_dir, **kw):
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "page.html").write_text("<html>landing</html>", encoding="utf-8")
        (out_dir / "text.txt").write_text("landing", encoding="utf-8")
        (out_dir / "meta.json").write_text(json.dumps({"url": url, "files": {}}), encoding="utf-8")
        self.calls.append((url, out_dir))
        return {"url": url}


def pdf_resp(text="Hello", ctype="application/pdf"):
    b = pdf_bytes(text)
    return FakeResponse("", 200, {"content-type": ctype}, content=b)


def html_resp():
    return FakeResponse("<html>paywall</html>", 200, {"content-type": "text/html; charset=utf-8"})


def setup(tmp_path, monkeypatch, table, **add):
    web = Web(table)
    monkeypatch.setattr(common, "http_get", web)
    meta = add_source.add_source("x2000", sources_dir=tmp_path, **add)
    return meta, tmp_path / "x2000", web


def test_arxiv_pdf_is_downloaded_hashed_and_recorded(tmp_path, monkeypatch):
    meta, out, web = setup(tmp_path, monkeypatch,
                           {"https://arxiv.org/pdf/1702.08608": pdf_resp("Towards A Rigorous Science of Interpretable Machine Learning")},
                           arxiv="1702.08608")
    snap = FakeSnapshot()
    meta = oa_download.download(meta, out, snapshot_fn=snap)
    assert (out / "file.pdf").read_bytes()[:4] == b"%PDF"
    f = [x for x in meta["files"] if x["name"] == "file.pdf"][0]
    assert f["sha256"] == common.sha256_file(out / "file.pdf") and f["size"] == (out / "file.pdf").stat().st_size
    assert "arxiv.org/pdf/1702.08608" in meta["how_obtained"] and "title confirmed" in meta["how_obtained"]
    assert snap.calls == []
    assert json.loads((out / "meta.json").read_text(encoding="utf-8")) == meta  # persisted


def test_doi_uses_openalex_best_oa_and_records_the_version(tmp_path, monkeypatch):
    meta, out, _ = setup(tmp_path, monkeypatch,
                         {"https://arxiv.org/pdf/1811.10154": pdf_resp("Please Stop Explaining Black Box Models")},
                         doi="10.1038/s42256-019-0048-x")
    meta = oa_download.download(meta, out, snapshot_fn=FakeSnapshot())
    assert "acceptedVersion" in meta["how_obtained"]
    assert "NOT found" in meta["how_obtained"]  # the preprint title differs: warn, do not hide it


def test_html_paywall_is_rejected_and_next_location_is_tried(tmp_path, monkeypatch):
    sd = "https://www.sciencedirect.com/science/article/pii/S0004370218305988/pdf"
    meta, out, web = setup(tmp_path, monkeypatch,
                           {sd: html_resp(),
                            "https://arxiv.org/pdf/1706.07269": pdf_resp("Explanation in artificial intelligence: Insights from the social sciences")},
                           doi="10.1016/j.artint.2018.07.007")
    meta = oa_download.download(meta, out, snapshot_fn=FakeSnapshot())
    assert web.requested.index(sd) < web.requested.index("https://arxiv.org/pdf/1706.07269")
    assert "submittedVersion" in meta["how_obtained"] and (out / "file.pdf").exists()


@pytest.mark.parametrize("ctype,body", [("text/html", pdf_bytes()), ("application/pdf", b"<html>not a pdf</html>")])
def test_both_content_type_and_magic_bytes_are_required(tmp_path, monkeypatch, ctype, body):
    resp = FakeResponse("", 200, {"content-type": ctype}, content=body)
    meta, out, _ = setup(tmp_path, monkeypatch, {"https://arxiv.org/pdf/1702.08608": resp}, arxiv="1702.08608")
    snap = FakeSnapshot()
    meta = oa_download.download(meta, out, snapshot_fn=snap)
    assert not (out / "file.pdf").exists() and len(snap.calls) == 1


def test_no_oa_copy_falls_back_to_snapshot_without_clobbering_meta(tmp_path, monkeypatch):
    meta, out, _ = setup(tmp_path, monkeypatch, {}, doi="10.1016/j.caeai.2022.100074")
    original_title = meta["title"]
    snap = FakeSnapshot()
    meta = oa_download.download(meta, out, snapshot_fn=snap)
    url, snap_dir = snap.calls[0]
    assert url == "https://doi.org/10.1016/j.caeai.2022.100074"
    assert snap_dir == out / "snapshot"
    saved = json.loads((out / "meta.json").read_text(encoding="utf-8"))
    assert saved["title"] == original_title and saved["doi"] == "10.1016/j.caeai.2022.100074"
    assert isinstance(saved["files"], list)
    names = {f["name"] for f in saved["files"]}
    assert {"snapshot/page.html", "snapshot/text.txt"} <= names and "snapshot/meta.json" not in names
    assert all(len(f["sha256"]) == 64 for f in saved["files"])
    assert "landing-page snapshot" in saved["how_obtained"]
    assert not (out / "file.pdf").exists()


def test_already_downloaded_is_not_fetched_again_unless_forced(tmp_path, monkeypatch):
    meta, out, web = setup(tmp_path, monkeypatch,
                           {"https://arxiv.org/pdf/1702.08608": pdf_resp("Towards A Rigorous Science of Interpretable Machine Learning")},
                           arxiv="1702.08608")
    meta = oa_download.download(meta, out, snapshot_fn=FakeSnapshot())
    n = len(web.requested)
    meta2 = oa_download.download(meta, out, snapshot_fn=FakeSnapshot())
    assert len(web.requested) == n and meta2["files"] == meta["files"]
    oa_download.download(meta2, out, snapshot_fn=FakeSnapshot(), force=True)
    assert len(web.requested) > n


def test_existing_local_file_entry_is_kept(tmp_path, monkeypatch):
    src = tmp_path / "own.pdf"
    src.write_bytes(pdf_bytes("Teaching web design in secondary schools through HTML and CSS: A systematic synthesis"))
    meta, out, web = setup(tmp_path, monkeypatch, {}, doi="10.31812/ed.1061", file=src)
    n = len(web.requested)
    meta = oa_download.download(meta, out, snapshot_fn=FakeSnapshot())
    assert len(web.requested) == n  # file.pdf already there from add_source


def test_cli_reads_and_updates_meta(tmp_path, monkeypatch):
    meta, out, _ = setup(tmp_path, monkeypatch,
                         {"https://arxiv.org/pdf/1702.08608": pdf_resp("Towards A Rigorous Science of Interpretable Machine Learning")},
                         arxiv="1702.08608")
    assert oa_download.main(["--key", "x2000", "--sources-dir", str(tmp_path)]) == 0
    assert (out / "file.pdf").exists()
    assert json.loads((out / "meta.json").read_text(encoding="utf-8"))["files"]


@pytest.mark.network
def test_real_arxiv_download(tmp_path):
    meta = add_source.add_source("doshi-velez2017", arxiv="1702.08608", sources_dir=tmp_path)
    meta = oa_download.download(meta, tmp_path / "doshi-velez2017")
    assert (tmp_path / "doshi-velez2017" / "file.pdf").read_bytes()[:4] == b"%PDF"
    assert "title confirmed" in meta["how_obtained"]


def test_forced_redownload_does_not_duplicate_how_obtained(tmp_path, monkeypatch):
    meta, out, _ = setup(tmp_path, monkeypatch,
                         {"https://arxiv.org/pdf/1702.08608": pdf_resp("Towards A Rigorous Science of Interpretable Machine Learning")},
                         arxiv="1702.08608")
    meta = oa_download.download(meta, out, snapshot_fn=FakeSnapshot())
    meta = oa_download.download(meta, out, snapshot_fn=FakeSnapshot(), force=True)
    assert meta["how_obtained"].count("oa-pdf") == 1 and meta["how_obtained"].startswith("arxiv-api; oa-pdf")
