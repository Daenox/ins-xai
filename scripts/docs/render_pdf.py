"""Render PDF pages to PNG images (PyMuPDF) — for reading PDFs without a usable text layer.

Usage:  python scripts/docs/render_pdf.py <file.pdf> <outdir> [--dpi 200] [--first N] [--last M]
Writes <outdir>/page-NNN.png (1-based, zero-padded) and prints the page count.
"""
import argparse
import sys
from pathlib import Path


def render(pdf_path, out_dir, dpi=200, first=1, last=None):
    import pymupdf as fitz

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(pdf_path)
    last = min(last or doc.page_count, doc.page_count)
    written = []
    for number in range(first, last + 1):
        pix = doc[number - 1].get_pixmap(dpi=dpi)
        path = out_dir / f"page-{number:03d}.png"
        pix.save(path)
        written.append(path)
    doc.close()
    return written


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pdf")
    ap.add_argument("outdir")
    ap.add_argument("--dpi", type=int, default=200)
    ap.add_argument("--first", type=int, default=1)
    ap.add_argument("--last", type=int)
    a = ap.parse_args(argv)
    pages = render(a.pdf, a.outdir, a.dpi, a.first, a.last)
    print(f"{len(pages)} pages -> {a.outdir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
