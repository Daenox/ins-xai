"""Detect PDFs that need OCR and OCR them with ocrmypdf + Tesseract (Ukrainian + English).

Usage:
  python scripts/docs/ocr_pdf.py <in.pdf> [<out.pdf>] [--lang ukr+eng] [--force]
  python scripts/docs/ocr_pdf.py --check <in.pdf>       (prints quality score and verdict)
A PDF needs OCR when its text layer is missing or garbled (share of letters among visible chars low),
e.g. the KDPU regulation PDFs whose Cyrillic has no Unicode mapping. Output default: <in>.ocr.pdf.
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

QUALITY_THRESHOLD = 0.6
DEFAULT_TESSDATA = r"C:\Users\Daenox\miniconda3\share\tessdata"  # conda-forge tesseract data (ukr, eng)


def text_quality(text):
    """Share of letters among non-space characters (0..1). Replacement chars count as non-letters."""
    chars = [c for c in text if not c.isspace()]
    if not chars:
        return 0.0
    letters = sum(1 for c in chars if c.isalpha())
    return letters / len(chars)


def needs_ocr(pdf_path, max_pages=5):
    import pymupdf as fitz
    with fitz.open(pdf_path) as doc:
        text = "".join(doc[i].get_text() for i in range(min(max_pages, doc.page_count)))
    return text_quality(text) < QUALITY_THRESHOLD


def ocr(pdf_in, pdf_out, lang="ukr+eng", force=True):
    """Run ocrmypdf; force=True replaces an existing (possibly garbled) text layer."""
    mode = "--force-ocr" if force else "--skip-text"
    cmd = [sys.executable, "-m", "ocrmypdf", mode, "-l", lang, "--output-type", "pdf",
           str(pdf_in), str(pdf_out)]
    env = dict(os.environ)
    if not env.get("TESSDATA_PREFIX") and Path(DEFAULT_TESSDATA).exists():
        env["TESSDATA_PREFIX"] = DEFAULT_TESSDATA
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    if proc.returncode != 0:
        raise RuntimeError(f"ocrmypdf failed ({proc.returncode}): {proc.stderr[-1500:]}")
    return Path(pdf_out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--lang", default="ukr+eng")
    ap.add_argument("--force", action="store_true", help="OCR even if the text layer looks fine")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    if a.check:
        import fitz
        with fitz.open(a.pdf) as doc:
            q = text_quality("".join(p.get_text() for p in doc))
        print(f"quality={q:.2f} needs_ocr={q < QUALITY_THRESHOLD}")
        return 0
    if not a.force and not needs_ocr(a.pdf):
        print("text layer looks usable; nothing to do (use --force to OCR anyway)")
        return 0
    out = a.out or str(Path(a.pdf).with_suffix(".ocr.pdf"))
    ocr(a.pdf, out, a.lang, force=True)
    print(f"OCR -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
