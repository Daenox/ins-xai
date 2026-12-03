"""Tests for scripts/docs/extract_docx.py — accepted-changes text extraction."""
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "docs"))

import extract_docx  # noqa: E402

W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'


def make_docx(tmp_path, body):
    path = tmp_path / "t.docx"
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("word/document.xml", f'<w:document {W}><w:body>{body}</w:body></w:document>')
    return path


def test_paragraphs_in_order(tmp_path):
    p = make_docx(tmp_path, "<w:p><w:r><w:t>ВСТУП</w:t></w:r></w:p><w:p><w:r><w:t>Текст</w:t></w:r></w:p>")
    assert extract_docx.paragraphs(p) == ["ВСТУП", "Текст"]


def test_insertions_kept_and_deletions_dropped(tmp_path):
    body = ('<w:p><w:r><w:t xml:space="preserve">із </w:t></w:r>'
            '<w:del w:id="1" w:author="a"><w:r><w:delText>[N]</w:delText></w:r></w:del>'
            '<w:ins w:id="2" w:author="a"><w:r><w:t>50</w:t></w:r></w:ins>'
            '<w:r><w:t xml:space="preserve"> джерел</w:t></w:r></w:p>')
    p = make_docx(tmp_path, body)
    assert extract_docx.paragraphs(p) == ["із 50 джерел"]


def test_empty_paragraphs_skipped(tmp_path):
    p = make_docx(tmp_path, "<w:p></w:p><w:p><w:r><w:t>A</w:t></w:r></w:p>")
    assert extract_docx.paragraphs(p) == ["A"]
