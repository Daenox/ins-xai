"""Download the open-access PDF of a source (never a shadow library); otherwise snapshot the landing page.

Usage:
  python scripts/lit/oa_download.py --key rudin2019 [--sources-dir D] [--force]

Candidates: the arXiv PDF for arXiv sources; for DOI sources OpenAlex best_oa_location.pdf_url, then the other
OpenAlex locations that have a pdf_url. A response is accepted only if it has a PDF/octet-stream content type AND
starts with the %PDF magic bytes. The result is stored as file.pdf (sha256 and size in meta.files); how_obtained
records the URL, the version (publishedVersion / acceptedVersion / submittedVersion) and whether the title was found
on the first pages. Without an OA copy the landing page (doi.org link or url) is saved with scripts/fetch/pw_fetch.py
into <source>/snapshot/ (its own meta.json cannot overwrite ours) and listed in meta.files as snapshot/<name>.
"""
import argparse
import json
import sys
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import add_source  # noqa: E402
import common  # noqa: E402


def candidates(meta):
    """[(pdf_url, version)] in order of preference."""
    if meta.get("arxiv"):
        return [(f"https://arxiv.org/pdf/{meta['arxiv']}", "arXiv")]
    out = []
    if meta.get("doi"):
        resp = common.http_get(f"https://api.openalex.org/works/doi:{quote(meta['doi'])}")
        if resp is not None and resp.status_code == 200:
            work = resp.json()
            locs = [work.get("best_oa_location")] + list(work.get("locations") or [])
            for loc in locs:
                if loc and loc.get("pdf_url") and loc["pdf_url"] not in [u for u, _ in out]:
                    out.append((loc["pdf_url"], loc.get("version") or "unknown version"))
    return out


def is_pdf(resp):
    ctype = (resp.headers.get("content-type") or "").lower()
    return (resp.status_code == 200 and ("pdf" in ctype or "octet-stream" in ctype)
            and resp.content[:4] == b"%PDF")


def _default_snapshot(url, out_dir):
    sys.path.insert(0, str(common.ROOT / "scripts" / "fetch"))
    import pw_fetch
    return pw_fetch.fetch(url, out_dir)


def _set_file(meta, entry):
    meta["files"] = [f for f in meta.get("files", []) if f["name"] != entry["name"]] + [entry]


def _strip_previous(how):
    """Drop segments added by an earlier download so a forced re-download does not duplicate them."""
    return "; ".join(seg for seg in how.split("; ")
                     if not seg.startswith(("oa-pdf ", "no OA PDF found")))


def download(meta, out_dir, snapshot_fn=None, force=False, save=True):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    if not force and any(f["name"] == "file.pdf" for f in meta.get("files", [])) and (out_dir / "file.pdf").exists():
        return meta
    meta["how_obtained"] = _strip_previous(meta["how_obtained"])
    pdf = None
    for url, version in candidates(meta):
        resp = common.http_get(url)
        if resp is not None and is_pdf(resp):
            pdf = (url, version, resp.content)
            break
    if pdf:
        url, version, body = pdf
        dest = out_dir / "file.pdf"
        dest.write_bytes(body)
        found = add_source.check_pdf_title(dest, meta["title"])
        check = ("title confirmed on first pages" if found else
                 "title NOT found on first pages (other version or wrong file? check manually)")
        _set_file(meta, {"name": "file.pdf", "sha256": common.sha256_file(dest), "size": dest.stat().st_size})
        meta["how_obtained"] = f"{meta['how_obtained']}; oa-pdf {url} ({version}, {check})"
    else:
        landing = meta.get("url") or (f"https://doi.org/{meta['doi']}" if meta.get("doi") else "")
        if not landing:
            raise LookupError(f"{meta['key']}: no OA PDF and no landing page URL")
        snap_dir = out_dir / "snapshot"
        (snapshot_fn or _default_snapshot)(landing, snap_dir)
        for p in sorted(snap_dir.iterdir()):
            if p.is_file() and p.name != "meta.json":
                _set_file(meta, {"name": f"snapshot/{p.name}", "sha256": common.sha256_file(p),
                                 "size": p.stat().st_size})
        meta["how_obtained"] = f"{meta['how_obtained']}; no OA PDF found, landing-page snapshot of {landing} (playwright-headless)"
    if save:
        (out_dir / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return meta


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--key", action="append", required=True)
    ap.add_argument("--sources-dir", default=str(common.SOURCES_DIR))
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    for key in a.key:
        d = Path(a.sources_dir) / key
        meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
        meta = download(meta, d, force=a.force)
        print(f"{key}: {meta['how_obtained'].split('; ')[-1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
