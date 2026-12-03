"""Tests for scripts/docs/ocr_pdf.py — detect PDFs needing OCR and OCR them (ocrmypdf + Tesseract)."""
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "docs"))

import ocr_pdf  # noqa: E402


def test_text_quality_high_for_real_words():
    assert ocr_pdf.text_quality("Пояснюваний штучний інтелект in education") > 0.8


def test_text_quality_low_for_garbled_layer():
    garbled = "   ( )  \ufffd \ufffd  13.11.2025 .,   6;  12.11.2026 .,   4)  . , - ;"
    assert ocr_pdf.text_quality(garbled) < 0.3


def test_text_quality_zero_for_empty():
    assert ocr_pdf.text_quality("") == 0.0


fitz = pytest.importorskip("pymupdf")


def _pdf_with_text(path, text):
    doc = fitz.open()
    doc.new_page().insert_text((72, 72), text)
    doc.save(path)


def _image_only_pdf(path, text):
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("RGB", (1200, 300), "white")
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 72)
    except OSError:
        font = ImageFont.load_default()
    draw.text((40, 100), text, fill="black", font=font)
    png = Path(path).with_suffix(".png")
    img.save(png)
    doc = fitz.open()
    page = doc.new_page(width=600, height=150)
    page.insert_image(page.rect, filename=str(png))
    doc.save(path)


def test_needs_ocr_false_for_good_text_layer(tmp_path):
    pdf = tmp_path / "good.pdf"
    _pdf_with_text(pdf, "Explainable artificial intelligence in education")
    assert ocr_pdf.needs_ocr(pdf) is False


def test_needs_ocr_true_for_image_only(tmp_path):
    pdf = tmp_path / "scan.pdf"
    _image_only_pdf(pdf, "HELLO WORLD")
    assert ocr_pdf.needs_ocr(pdf) is True


@pytest.mark.skipif(shutil.which("tesseract") is None, reason="tesseract not installed")
def test_ocr_produces_searchable_pdf(tmp_path):
    src, dst = tmp_path / "scan.pdf", tmp_path / "scan.ocr.pdf"
    _image_only_pdf(src, "HELLO WORLD 2026")
    ocr_pdf.ocr(src, dst, lang="eng")
    text = "".join(p.get_text() for p in fitz.open(dst))
    assert "HELLO" in text.upper()
