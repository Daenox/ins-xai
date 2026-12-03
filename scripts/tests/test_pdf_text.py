"""Tests for scripts/docs/pdf_text.py — page-marked text extraction with PyMuPDF."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "docs"))

pymupdf = pytest.importorskip("pymupdf")
import pdf_text  # noqa: E402


def test_extract_marks_each_page(tmp_path):
    doc = pymupdf.open()
    for word in ("alpha", "beta"):
        doc.new_page().insert_text((72, 72), word)
    pdf = tmp_path / "x.pdf"
    doc.save(pdf)
    text = pdf_text.extract(pdf)
    assert "=== page 1 ===" in text and "=== page 2 ===" in text
    assert text.index("alpha") < text.index("=== page 2 ===") < text.index("beta")
