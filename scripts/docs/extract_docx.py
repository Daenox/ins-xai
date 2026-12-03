"""Extract the accepted-changes text of a .docx (insertions kept, deletions dropped).

Usage:  python scripts/docs/extract_docx.py <file.docx> <out.txt>
One non-empty paragraph per line. Uses only the standard library (zipfile + ElementTree).
"""
import sys
import zipfile
from xml.etree import ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def paragraphs(docx_path):
    with zipfile.ZipFile(docx_path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    result = []
    for p in root.iter(W + "p"):
        # w:t holds visible text (incl. inside w:ins); deleted text lives in w:delText and is skipped.
        text = "".join(t.text or "" for t in p.iter(W + "t"))
        if text.strip():
            result.append(text)
    return result


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    lines = paragraphs(argv[1])
    with open(argv[2], "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"{len(lines)} paragraphs -> {argv[2]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
