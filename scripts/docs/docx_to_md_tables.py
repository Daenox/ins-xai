"""Extract text of a .docx keeping table structure (rows as 'a | b | c'), body order preserved.
Usage: python scripts/docs/docx_to_md_tables.py <file.docx> <out.md>
Standard library only. Deleted tracked text is skipped.
"""
import sys
import zipfile
from xml.etree import ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def ptext(p):
    return "".join(t.text or "" for t in p.iter(W + "t")).strip()


def main(src, dst):
    with zipfile.ZipFile(src) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    body = root.find(W + "body")
    out = []
    for el in body:
        if el.tag == W + "p":
            t = ptext(el)
            if t:
                out.append(t)
        elif el.tag == W + "tbl":
            out.append("[TABLE]")
            for tr in el.iter(W + "tr"):
                cells = []
                for tc in tr.findall(W + "tc"):
                    cells.append(" / ".join(x for x in (ptext(p) for p in tc.iter(W + "p")) if x))
                out.append(" | ".join(cells))
            out.append("[/TABLE]")
    with open(dst, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print(len(out), "lines")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
