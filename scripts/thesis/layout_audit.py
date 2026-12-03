"""Layout audit of the built thesis PDF: gaps, missing paragraph indents, broken table continuations, float pages.

Usage:
  python scripts/thesis/layout_audit.py --pdf my_thesis/build/main.pdf --md docs/state/layout-audit.md [--strict]
  python scripts/thesis/layout_audit.py --pdf my_thesis/build/main.pdf --measure     # print the measured geometry

Task T3 of docs/plans/2026-12-02-author-revisions.md (author items 18, 21, 24). The PDF is read with PyMuPDF
(text lines with font sizes and positions, plus drawings and images for the extent of figures); nothing is rendered.
Checks (the PDF page number equals the printed page number):

  G   a page whose bottom gap is larger than 6 body lines (about 143 pt), unless the next page starts a
      structural part (chapter, ВИСНОВКИ, СПИСОК…, ДОДАТОК/Додаток X, …), the page is front matter (before
      ВСТУП) or the last page; more than a third of the text height is an error, otherwise a warning.
  I   a body paragraph whose first line starts at the left text margin instead of the 1.25 cm indent.
      After a short body line that ends a sentence: error. After a heading, caption, table or code line, when
      the line starts with a capital letter: warning (a new paragraph, but the lead-in may be unusual).
      Not counted: captions, list items, code, «де…» lines, «Примітка/Примітки», headings, table cells,
      centred text, front matter.
  T1  «Продовж. табл. X» above «Таблиця X.» on the same page: the continuation head printed before the table
      starts (the needspace/longtable trap of item 21).
  T2  a continuation head «Продовж. табл. X» followed by the repeated head row only, no body row (the rows
      repeated under it are a prefix of the rows under the table's own caption).
  F   a float-only page: a figure or table caption but no body paragraph, no continuation head, and more than
      two body lines of free space at the bottom (a stranded float; item 18 wants floats in the text).

Geometry defaults (Params) were measured on my_thesis/build/main.pdf: 14.3 pt body (14 pt nominal), left text
margin x = 85.0, indent x = 120.5 (1.25 cm), right margin x = 567.0, line pitch 23.9 pt, text area y 59.7–788.6,
table cells 12.0 pt (or smaller), page number above y = 45. `--measure` recomputes them for another PDF.
Exit code: 0; with --strict 1 if there is any error-level finding; 2 if the PDF is missing.
"""
import argparse
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from statistics import median

import pymupdf

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ERROR, WARNING = "error", "warning"


@dataclass
class Params:
    body_size: float = 14.3        # body text, pt
    size_tol: float = 0.4          # |size - body_size| within this is body text
    table_max_size: float = 12.6   # non-code rows up to this size are table cells (cells are 12.0, code in cells 10.9)
    left_margin: float = 85.0      # x0 of an unindented line
    indent_x: float = 120.5        # x0 of the first line of a paragraph (1.25 cm indent)
    right_margin: float = 567.0
    x_tol: float = 2.0
    line_pitch: float = 23.9
    text_top: float = 59.7
    text_bottom: float = 788.6
    header_y: float = 45.0         # rows ending above this are page numbers
    gap_lines: float = 6           # G: bottom gap over this many body lines is reported
    float_gap_lines: float = 2     # F: a float-only page with more free space than this
    short_gap: float = 14.3        # I: the previous line is "short" if it ends this far before the right margin
    front_title: str = "ВСТУП"    # the first page whose first row starts with this ends the front matter


STRUCT_RX = re.compile(
    r"^(ВСТУП|ВИСНОВКИ|ЗАГАЛЬНІ ВИСНОВКИ|СПИСОК\b|ПЕРЕЛІК\b|ЗМІСТ|АНОТАЦІЯ|ABSTRACT|ЗАПЕВНЕННЯ|"
    r"РОЗДІЛ\s+\d|ДОДАТОК|ДОДАТКИ|Додаток\s+[А-ЯІЇЄҐ]\b|Висновки до розділу|ПЕРЕДМОВА)")
CONT_RX = re.compile(r"^Продовж\.\s*табл\.\s*(\S+?)\.?$")
CAP_TAB_RX = re.compile(r"^Таблиця\s+(\S+?)\.$")
CAP_FIG_RX = re.compile(r"^(Рис\.|Рисунок)\s*\S+")
LIST_RX = re.compile(r"^(\d+[.)]|[а-яіїєґa-z][.)]|[–—•·▪●■*\-])(\s|$)")
HEADNUM_RX = re.compile(r"^\d+(\.\d+)+\.?(\s|$)|^[А-ЯІЇЄҐA-Z]\.\d+(\.\d+)*\.?(\s|$)")
SPECIAL_RX = re.compile(r"^(де\b|Примітк|Таблиця\b|Рис\.|Рисунок\b|Продовж\.|Лістинг\b)", re.I)
SENTENCE_END_RX = re.compile(r"[.!?…][»\"”’)\]]*$")
MONO_RX = re.compile(r"consol|courier|mono|typewriter|cmtt|lmmono|cousine", re.I)


@dataclass
class Row:
    page: int
    x0: float
    y0: float
    x1: float
    y1: float
    text: str
    size: float
    bold: bool
    mono: bool
    kind: str = "other"
    label: str = ""


@dataclass
class Finding:
    check: str
    level: str
    page: int
    message: str


@dataclass
class Page:
    n: int
    rows: list = field(default_factory=list)
    content_bottom: float = 0.0


# ---------------------------------------------------------------- extraction

def _line_features(line):
    chars, sizes, bold, mono = 0, Counter(), 0, 0
    for s in line["spans"]:
        n = len(s["text"].strip())
        if not n:
            continue
        chars += n
        sizes[round(s["size"], 1)] += n
        if s["flags"] & 16 or "bold" in s["font"].lower():
            bold += n
        if MONO_RX.search(s["font"]):
            mono += n
    if not chars:
        return None
    return sizes.most_common(1)[0][0], bold * 2 > chars, mono * 2 > chars


def _rows_of_page(page, n, params, row_tol=2.5):
    lines = []
    for b in page.get_text("dict")["blocks"]:
        for ln in b.get("lines", []):
            text = "".join(s["text"] for s in ln["spans"]).strip()
            feat = _line_features(ln)
            if not text or not feat or ln["bbox"][3] <= params.header_y:
                continue
            x0, y0, x1, y1 = ln["bbox"]
            lines.append((y0, x0, x1, y1, text, *feat))
    lines.sort(key=lambda t: (round(t[0], 1), t[1]))
    groups = []
    for ln in lines:
        if groups and abs(ln[0] - groups[-1][0][0]) <= row_tol:
            groups[-1].append(ln)
        else:
            groups.append([ln])
    rows = []
    for g in groups:
        g.sort(key=lambda t: t[1])
        chars = sum(len(t[4]) for t in g)
        size = Counter()
        for t in g:
            size[t[5]] += len(t[4])
        rows.append(Row(
            page=n, x0=min(t[1] for t in g), y0=min(t[0] for t in g), x1=max(t[2] for t in g),
            y1=max(t[3] for t in g), text=" ".join(t[4] for t in g), size=size.most_common(1)[0][0],
            bold=sum(len(t[4]) for t in g if t[6]) * 2 > chars,
            mono=sum(len(t[4]) for t in g if t[7]) * 2 > chars))
    rows.sort(key=lambda r: r.y0)
    return rows


def _extent_bottom(page, rows):
    """Bottom of the lowest content on the page: text rows, images and (not page-sized) drawings."""
    bottoms = [r.y1 for r in rows]
    h = page.rect.height
    try:
        bottoms += [i["bbox"][3] for i in page.get_image_info()]
    except Exception:
        pass
    try:
        for d in page.get_drawings():
            r = d["rect"]
            if r.height < 0.8 * h and r.y1 > 0:
                bottoms.append(r.y1)
    except Exception:
        pass
    return max(bottoms) if bottoms else 0.0


def classify(rows, params):
    """Set row.kind: cont_head, cap_table, cap_fig, cap_cont, heading, code, table, body, other."""
    p = params
    prev_cap = None
    for r in rows:
        t = r.text
        m_cont, m_tab = CONT_RX.match(t), CAP_TAB_RX.match(t)
        body_size = abs(r.size - p.body_size) <= p.size_tol
        if m_cont:
            r.kind, r.label = "cont_head", m_cont.group(1)
        elif m_tab:
            r.kind, r.label = "cap_table", m_tab.group(1)
        elif body_size and CAP_FIG_RX.match(t):
            r.kind = "cap_fig"
        elif (prev_cap is not None and 0 < r.y0 - prev_cap.y0 < 0.85 * p.line_pitch
              and (body_size or r.bold or r.size > p.table_max_size)):
            r.kind = "cap_cont"
        elif r.size <= p.table_max_size:
            r.kind = "table"
        elif r.mono:
            r.kind = "code"
        elif body_size and r.bold and r.x1 < p.right_margin - p.short_gap:
            r.kind = "heading"         # a standalone heading is short; a full bold line is a bold lead-in
        elif body_size:
            r.kind = "body"
        else:
            r.kind = "other"
        prev_cap = r if r.kind in ("cap_table", "cap_fig", "cap_cont") else None
    return rows


def load(pdf_path, params=None):
    p = params or Params()
    doc = pymupdf.open(pdf_path)
    pages = []
    for i, pg in enumerate(doc, 1):
        rows = classify(_rows_of_page(pg, i, p), p)
        pages.append(Page(i, rows, _extent_bottom(pg, rows)))
    doc.close()
    return pages


def first_body_page(pages, params):
    """Index (0-based) of the first non-front-matter page: the page whose first row starts with front_title."""
    for i, pg in enumerate(pages):
        if pg.rows and pg.rows[0].text.startswith(params.front_title):
            return i
    return 0


# ---------------------------------------------------------------- measure

def measure(pdf_path):
    """Body geometry of a PDF, measured on the pages after the front matter (see Params for the meaning)."""
    p = Params()
    pages = load(pdf_path, p)
    start = first_body_page(pages, p)
    rows = [r for pg in pages[start:] for r in pg.rows]
    sizes = Counter()
    for r in rows:
        sizes[r.size] += len(r.text)
    body = sizes.most_common(1)[0][0]
    body_rows = [r for r in rows if r.kind == "body" and abs(r.size - body) <= 0.2 and not r.mono]
    left = Counter(round(r.x0 * 2) / 2 for r in body_rows).most_common(1)[0][0]
    # the indent: first lines of paragraphs, i.e. rows that follow a short row ending a sentence
    indents = Counter()
    prev = None
    for pg in pages[start:]:
        for r in pg.rows:
            if (prev is not None and prev.kind == "body" and prev.x1 < Params.right_margin - 14.3
                    and SENTENCE_END_RX.search(prev.text) and r.kind == "body" and left + 20 < r.x0 < left + 60):
                indents[round(r.x0 * 2) / 2] += 1
            prev = r
    right = Counter(round(r.x1) for r in body_rows).most_common(1)[0][0]
    diffs = []
    for pg in pages[start:]:
        bs = [r for r in pg.rows if r in body_rows]
        diffs += [b.y0 - a.y0 for a, b in zip(bs, bs[1:]) if 20 <= b.y0 - a.y0 <= 30]
    return {
        "body_size": body, "left_margin": left, "indent_x": indents.most_common(1)[0][0] if indents else None,
        "right_margin": float(right), "line_pitch": round(median(diffs), 2) if diffs else None,
        "text_top": round(min(r.y0 for r in body_rows), 1), "text_bottom": round(max(r.y1 for r in body_rows), 1)}


# ---------------------------------------------------------------- checks

def check_gaps(pages, p):
    out = []
    start = first_body_page(pages, p)
    third = (p.text_bottom - p.text_top) / 3
    for i, pg in enumerate(pages):
        if i < start or i == len(pages) - 1 or not pg.rows:
            continue
        nxt = pages[i + 1].rows
        if nxt and STRUCT_RX.match(nxt[0].text):
            continue
        gap = p.text_bottom - pg.content_bottom
        if gap > p.gap_lines * p.line_pitch:
            lines = gap / p.line_pitch
            level = ERROR if gap > third else WARNING
            out.append(Finding("G", level, pg.n,
                               f"вільне місце внизу сторінки {gap:.0f} pt (≈ {lines:.1f} рядка основного тексту; "
                               f"наступна сторінка не починає структурну частину)"))
    return out


def _flush_candidate(r, p):
    """A body row that starts at the left margin and is a plausible paragraph start (not a list, caption, …)."""
    if r.kind != "body" or abs(r.x0 - p.left_margin) > p.x_tol:
        return False
    t = r.text
    return not (LIST_RX.match(t) or HEADNUM_RX.match(t) or SPECIAL_RX.match(t))


def check_indents(pages, p):
    out = []
    start = first_body_page(pages, p)
    prev = None
    for i, pg in enumerate(pages):
        for r in pg.rows:
            if i >= start and prev is not None and _flush_candidate(r, p):
                if prev.kind == "body":
                    short = prev.x1 < p.right_margin - p.short_gap
                    if short and SENTENCE_END_RX.search(prev.text) and abs(prev.x0 - p.left_margin) <= p.indent_x:
                        out.append(Finding("I", ERROR, pg.n,
                                           f"абзац без відступу: рядок «{r.text[:50]}…» починається на лівому полі "
                                           f"після короткого рядка, що закінчує речення"))
                elif prev.kind in ("heading", "code", "table", "cap_cont", "cap_table", "cap_fig"):
                    if r.text[:1].isupper():
                        out.append(Finding("I", WARNING, pg.n,
                                           f"абзац без відступу після {_KIND_UA[prev.kind]}: «{r.text[:50]}…»"))
            prev = r
    return out


_KIND_UA = {"heading": "заголовка", "code": "коду", "table": "таблиці", "cap_cont": "підпису",
            "cap_table": "підпису таблиці", "cap_fig": "підпису рисунка"}


def _table_region(rows, idx):
    """Texts of the table rows that follow rows[idx] (after the caption's own title lines)."""
    j = idx + 1
    while j < len(rows) and rows[j].kind == "cap_cont":
        j += 1
    out = []
    while j < len(rows) and rows[j].kind == "table":
        out.append(rows[j].text)
        j += 1
    return out


def check_continuations(pages, p):
    out = []
    originals = {}
    for pg in pages:
        for k, r in enumerate(pg.rows):
            if r.kind == "cap_table" and r.label not in originals:
                originals[r.label] = _table_region(pg.rows, k)
    for pg in pages:
        captions = {}
        for r in pg.rows:
            if r.kind == "cap_table":
                captions.setdefault(r.label, r)
        for k, r in enumerate(pg.rows):
            if r.kind != "cont_head":
                continue
            cap = captions.get(r.label)
            if cap is not None and cap.y0 > r.y0:
                out.append(Finding("T1", ERROR, pg.n,
                                   f"«Продовж. табл. {r.label}» надруковано на y = {r.y0:.0f} над «Таблиця {r.label}.» "
                                   f"(y = {cap.y0:.0f}) на тій самій сторінці"))
            region = _table_region(pg.rows, k)
            orig = originals.get(r.label)
            if orig is None:
                continue
            same = 0
            while same < len(region) and same < len(orig) and region[same] == orig[same]:
                same += 1
            if same == len(region):
                out.append(Finding("T2", ERROR, pg.n,
                                   f"«Продовж. табл. {r.label}» без жодного рядка тіла таблиці: "
                                   f"після нього лише повторений рядок заголовка ({len(region)} рядк.)"))
    return out


def check_float_pages(pages, p):
    out = []
    start = first_body_page(pages, p)
    for i, pg in enumerate(pages):
        if i < start or not pg.rows:
            continue
        kinds = {r.kind for r in pg.rows}
        if "body" in kinds or "cont_head" in kinds or not kinds & {"cap_table", "cap_fig"}:
            continue
        gap = p.text_bottom - pg.content_bottom
        if gap > p.float_gap_lines * p.line_pitch:
            what = "таблиця" if "cap_table" in kinds else "рисунок"
            out.append(Finding("F", WARNING, pg.n,
                               f"сторінка лише з плаваючим об’єктом ({what} і підпис, без основного тексту), "
                               f"вільне місце внизу {gap:.0f} pt"))
    return out


def audit(pdf_path, params=None):
    p = params or Params()
    pages = load(pdf_path, p)
    findings = (check_gaps(pages, p) + check_indents(pages, p) + check_continuations(pages, p)
                + check_float_pages(pages, p))
    order = {"G": 0, "I": 1, "T1": 2, "T2": 3, "F": 4}
    findings.sort(key=lambda f: (order[f.check], f.page))
    return findings


# ---------------------------------------------------------------- report

CHECK_TITLES = {
    "G": "G. Вільне місце внизу сторінки",
    "I": "I. Абзаци без відступу",
    "T1": "T1. «Продовж. табл.» над початком таблиці",
    "T2": "T2. «Продовж. табл.» без рядка таблиці",
    "F": "F. Сторінки лише з плаваючими об’єктами",
}


def render_report(findings, pdf_path, n_pages, params):
    lines = ["# Аудит верстки", "",
             f"Файл: `{Path(pdf_path).as_posix()}`, сторінок: {n_pages}. Скрипт: `scripts/thesis/layout_audit.py`. "
             "Номер сторінки PDF збігається з надрукованим.", ""]
    if not findings:
        return "\n".join(lines + ["Знахідок немає.", ""])
    lines += ["| Перевірка | Помилок | Попереджень |", "|---|---|---|"]
    for c in CHECK_TITLES:
        fs = [f for f in findings if f.check == c]
        lines.append(f"| {c} | {sum(f.level == ERROR for f in fs)} | {sum(f.level == WARNING for f in fs)} |")
    lines.append("")
    for c, title in CHECK_TITLES.items():
        fs = [f for f in findings if f.check == c]
        if not fs:
            continue
        lines += [f"## {title}", "", "| Сторінка | Рівень | Опис |", "|---|---|---|"]
        lines += [f"| {f.page} | {f.level} | {f.message} |" for f in fs]
        lines.append("")
    lines += ["Геометрія (виміряна на my_thesis/build/main.pdf): "
              f"основний шрифт {params.body_size} pt, ліве поле x = {params.left_margin}, абзацний відступ x = "
              f"{params.indent_x}, праве поле x = {params.right_margin}, інтервал {params.line_pitch} pt, "
              f"текст від y = {params.text_top} до y = {params.text_bottom}.", ""]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--pdf", required=True)
    ap.add_argument("--md", help="write the Markdown report here")
    ap.add_argument("--strict", action="store_true", help="exit 1 if there is any error-level finding")
    ap.add_argument("--measure", action="store_true", help="print the measured geometry and exit")
    args = ap.parse_args(argv)
    if not Path(args.pdf).is_file():
        print(f"layout_audit: no such file: {args.pdf}", file=sys.stderr)
        return 2
    if args.measure:
        for k, v in measure(args.pdf).items():
            print(f"{k} = {v}")
        return 0
    p = Params()
    findings = audit(args.pdf, p)
    with pymupdf.open(args.pdf) as d:
        n_pages = len(d)
    report = render_report(findings, args.pdf, n_pages, p)
    if args.md:
        Path(args.md).parent.mkdir(parents=True, exist_ok=True)
        Path(args.md).write_text(report, encoding="utf-8")
    errors = sum(f.level == ERROR for f in findings)
    counts = Counter((f.check, f.level) for f in findings)
    print(f"layout_audit: {errors} errors, {len(findings) - errors} warnings "
          + ", ".join(f"{c}/{lv[0]}={n}" for (c, lv), n in sorted(counts.items())))
    return 1 if args.strict and errors else 0


if __name__ == "__main__":
    sys.exit(main())
