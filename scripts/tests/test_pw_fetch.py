"""Tests for scripts/fetch/pw_fetch.py — headless Playwright fetcher into materials/."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "fetch"))

import pw_fetch  # noqa: E402


def test_write_meta_records_hashes_and_access_date(tmp_path):
    (tmp_path / "page.html").write_text("<html>а</html>", encoding="utf-8")
    meta = pw_fetch.write_meta(tmp_path, url="https://example.org/x", final_url="https://example.org/x",
                               title="T", how="playwright-headless")
    saved = json.loads((tmp_path / "meta.json").read_text(encoding="utf-8"))
    assert saved == meta
    assert saved["url"] == "https://example.org/x"
    assert len(saved["accessed"]) == 10  # YYYY-MM-DD
    assert set(saved["files"]) == {"page.html"}
    assert len(saved["files"]["page.html"]["sha256"]) == 64


@pytest.mark.network
def test_fetches_blocked_legal_page_with_text(tmp_path):
    meta = pw_fetch.fetch("https://zakon.rada.gov.ua/laws/show/4742-20/print", tmp_path)
    text = (tmp_path / "text.txt").read_text(encoding="utf-8")
    assert "академічн" in text.lower()
    assert {"page.html", "text.txt", "screenshot.png"} <= set(meta["files"])


@pytest.mark.network
def test_saves_direct_pdf(tmp_path):
    meta = pw_fetch.fetch("https://arxiv.org/pdf/1807.00154", tmp_path)
    assert (tmp_path / "file.pdf").read_bytes()[:4] == b"%PDF"
    assert "file.pdf" in meta["files"]
