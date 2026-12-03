"""Tests for scripts/docs/render_pdf.py — render every PDF page to PNG."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "docs"))

fitz = pytest.importorskip("pymupdf")
import render_pdf  # noqa: E402


def make_pdf(path, pages):
    doc = fitz.open()
    for i in range(pages):
        page = doc.new_page()
        page.insert_text((72, 72), f"page {i + 1}")
    doc.save(path)


def test_one_png_per_page_with_zero_padded_names(tmp_path):
    pdf = tmp_path / "a.pdf"
    make_pdf(pdf, 3)
    out = render_pdf.render(pdf, tmp_path / "img", dpi=50)
    assert [p.name for p in out] == ["page-001.png", "page-002.png", "page-003.png"]
    assert all(p.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n" for p in out)


def test_page_range(tmp_path):
    pdf = tmp_path / "b.pdf"
    make_pdf(pdf, 5)
    out = render_pdf.render(pdf, tmp_path / "img", dpi=50, first=2, last=3)
    assert [p.name for p in out] == ["page-002.png", "page-003.png"]
