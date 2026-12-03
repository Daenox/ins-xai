"""Extract the text layer of a PDF with PyMuPDF, one '=== page N ===' marker per page.

Usage:  python scripts/docs/pdf_text.py <file.pdf> <out.md>
(PyMuPDF decodes the KDPU regulation PDFs correctly, unlike mingw pdftotext.)
"""
import sys


def extract(pdf_path):
    import pymupdf
    parts = []
    with pymupdf.open(pdf_path) as doc:
        for i, page in enumerate(doc, start=1):
            parts.append(f"=== page {i} ===\n{page.get_text().rstrip()}\n")
    return "\n".join(parts)


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    text = extract(argv[1])
    with open(argv[2], "w", encoding="utf-8") as f:
        f.write(text)
    print(f"{text.count('=== page ')} pages -> {argv[2]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
