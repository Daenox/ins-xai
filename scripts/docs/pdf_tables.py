"""Dump tables of a PDF page range as 'a | b | c' rows (PyMuPDF find_tables).
Usage: python scripts/docs/pdf_tables.py <pdf> <out.txt> [first_page] [last_page]   (1-based)
"""
import sys
import pymupdf as fitz

pdf, out = sys.argv[1], sys.argv[2]
first = int(sys.argv[3]) if len(sys.argv) > 3 else 1
doc = fitz.open(pdf)
last = int(sys.argv[4]) if len(sys.argv) > 4 else doc.page_count
lines = []
for pn in range(first - 1, min(last, doc.page_count)):
    for ti, t in enumerate(doc[pn].find_tables().tables):
        lines.append(f"=== page {pn+1} table {ti+1} ===")
        for r in t.extract():
            lines.append(" | ".join((c or "").replace("\n", " ") for c in r))
open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
print(len(lines), "lines")
