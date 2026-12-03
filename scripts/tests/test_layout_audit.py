"""Tests for scripts/thesis/layout_audit.py (Task T3 of docs/plans/2026-12-02-author-revisions.md).

The PDFs are tiny synthetic documents built with PyMuPDF in tmp_path, laid out with the measured geometry of the
real thesis PDF (14.3 pt body, left margin 85.0, indent 120.5, right margin 567.0, pitch 23.9). One test per check
plus the negatives that must stay silent (list item, caption, code, «де» line, last page of a chapter, ...).
They need a Cyrillic TrueType font (Times New Roman on Windows, else the DejaVu fonts bundled with matplotlib).
"""
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "thesis"))

pymupdf = pytest.importorskip("pymupdf")
import layout_audit as la  # noqa: E402


def _find(cands):
    for c in cands:
        if c and os.path.exists(c):
            return c
    return None


def _mpl_ttf():
    try:
        import matplotlib
        return os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")
    except Exception:
        return None


_M = _mpl_ttf()
SERIF = _find([r"C:\Windows\Fonts\times.ttf", _M and os.path.join(_M, "DejaVuSerif.ttf")])
BOLD = _find([r"C:\Windows\Fonts\timesbd.ttf", _M and os.path.join(_M, "DejaVuSerif-Bold.ttf")])
MONO = _find([r"C:\Windows\Fonts\consola.ttf", _M and os.path.join(_M, "DejaVuSansMono.ttf")])
pytestmark = pytest.mark.skipif(not (SERIF and BOLD and MONO), reason="no Cyrillic TrueType fonts available")

PW, PH = 595.28, 841.89
LEFT, INDENT, RIGHT, PITCH, TOP, BODY = 85.0, 120.5, 567.0, 23.9, 59.7, 14.3
TABLE_SIZE = 12.0
_FONTS = {"serif": SERIF, "bold": BOLD, "mono": MONO}
_WORDS = ["система", "учень", "завдання", "модель", "пояснення", "знання", "оцінка", "алгоритм", "помилка",
          "відповідь", "тьютор", "задача", "результат", "вибір", "крок", "і", "та", "для", "у", "на"]


_FONT_OBJ = {}


def _width(text, font="serif", size=BODY):
    if font not in _FONT_OBJ:
        _FONT_OBJ[font] = pymupdf.Font(fontfile=_FONTS[font])
    return _FONT_OBJ[font].text_length(text, fontsize=size)


_WIDTHS = {}
_FILLER = {}


def _wordw(word, font="serif"):
    if (word, font) not in _WIDTHS:
        _WIDTHS[(word, font)] = _width(word, font)
    return _WIDTHS[(word, font)]


def filler(seed, x0=LEFT, lo=558.0, font="serif"):
    """A line of words whose right edge lands in [lo, RIGHT): a stand-in for a justified line."""
    key = (seed, x0, lo, font)
    if key in _FILLER:
        return _FILLER[key]
    space = _wordw(" ", font)
    words, i, w = [], seed, 0.0
    while True:
        word = _WORDS[i % len(_WORDS)]
        cand = w + (space if words else 0.0) + _wordw(word, font)
        if x0 + cand > RIGHT - 0.5:
            if x0 + w >= lo or i > seed + 400:
                break
            i += 1
            continue
        words.append(word)
        w, i = cand, i + 1
    _FILLER[key] = " ".join(words)
    return _FILLER[key]


def T(text, x=LEFT, size=BODY, font="serif", step=1.0, abs_y=None):
    return {"text": text, "x": x, "size": size, "font": font, "step": step, "abs_y": abs_y}


def skip(n):
    return {"skip": n}


def para(n, indent=True, end="кінець абзацу.", seed=0):
    """A paragraph of n lines: the first line indented (or not), full lines, a short last line."""
    out = []
    for k in range(n - 1):
        x0 = INDENT if (k == 0 and indent) else LEFT
        out.append(T(filler(seed + k * 3, x0), x=x0))
    x0 = INDENT if (n == 1 and indent) else LEFT
    out.append(T(end, x=x0))
    return out


def lines(n, seed=0):
    return [T(filler(seed + 5 * k)) for k in range(n)]


def caption(label, kind="Таблиця", title="Назва таблиці"):
    return [T(f"{kind} {label}.", x=500.0, step=17 / PITCH), T(title, x=200.0, font="bold", step=17 / PITCH)]


def cont_head(label):
    return T(f"Продовж. табл. {label}.", x=440.0, step=17 / PITCH)


def cell_row(*cells, step=14.3 / PITCH):
    """A table row: cells as separate 12 pt texts on one baseline."""
    xs = [95.0 + 110 * i for i in range(len(cells))]
    return [dict(T(c, x=x, size=TABLE_SIZE, step=0.0)) for c, x in zip(cells[:-1], xs)] + \
           [T(cells[-1], x=xs[-1], size=TABLE_SIZE, step=step)]


def make_pdf(path, pages):
    doc = pymupdf.open()
    for n, items in enumerate(pages, 1):
        pg = doc.new_page(width=PW, height=PH)
        for fn, ff in _FONTS.items():
            pg.insert_font(fontname="F" + fn, fontfile=ff)
        pg.insert_text((545.0, 38.0), str(n), fontsize=BODY, fontname="Fserif")   # page number
        y = TOP
        for it in items:
            if it.get("rect"):
                y0, y1 = it["rect"]
                pg.draw_rect(pymupdf.Rect(100, y0, 500, y1), color=(0, 0, 0), width=0.5)
                continue
            if "skip" in it:
                y += it["skip"] * PITCH
                continue
            yy = it["abs_y"] if it["abs_y"] is not None else y
            font = it["font"]
            pg.insert_text((it["x"], yy + 0.8 * it["size"]), it["text"], fontsize=it["size"],
                           fontname="F" + font)
            y += it["step"] * PITCH
    doc.save(str(path))
    doc.close()
    return path


def audit(tmp_path, pages, **kw):
    pdf = make_pdf(tmp_path / "t.pdf", pages)
    return la.audit(str(pdf), la.Params(**kw))


def of(findings, check):
    return [f for f in findings if f.check == check]


VSTUP = [T("ВСТУП", x=300.0, font="bold", step=2.0)]


def front(n_lines=28):
    """Page 1 of every synthetic thesis: the ВСТУП page, so that later pages are not front matter."""
    return VSTUP + para(n_lines - 2)


def full_page(seed=0):
    return para(29, indent=True, seed=seed)


# ---------------------------------------------------------------- measurement and parameters

def test_defaults_are_the_measured_geometry():
    p = la.Params()
    assert (p.body_size, p.left_margin, p.indent_x, p.right_margin) == (14.3, 85.0, 120.5, 567.0)
    assert abs(p.line_pitch - 23.9) < 0.05 and abs(p.text_bottom - 788.6) < 0.5 and abs(p.text_top - 59.7) < 0.5
    assert p.gap_lines == 6


def test_measure_reports_body_geometry(tmp_path):
    pdf = make_pdf(tmp_path / "m.pdf", [front(), para(10) + para(5, seed=2), full_page()])
    m = la.measure(str(pdf))
    assert m["body_size"] == 14.3 and abs(m["left_margin"] - 85.0) < 1.0 and abs(m["indent_x"] - 120.5) < 1.0
    assert abs(m["line_pitch"] - 23.9) < 0.3


# ---------------------------------------------------------------- G: bottom gap

def test_g_gap_over_a_third_of_the_page_is_an_error(tmp_path):
    f = audit(tmp_path, [front(), para(5), full_page()])
    g = of(f, "G")
    assert [(x.page, x.level) for x in g] == [(2, "error")]


def test_g_gap_over_six_lines_is_a_warning(tmp_path):
    f = audit(tmp_path, [front(), para(22), full_page()])
    g = of(f, "G")
    assert [(x.page, x.level) for x in g] == [(2, "warning")]


def test_g_gap_of_four_lines_is_fine(tmp_path):
    assert of(audit(tmp_path, [front(), para(26), full_page()]), "G") == []


def test_g_no_gap_before_a_structural_part(tmp_path):
    chapter = [T("РОЗДІЛ 2", x=300.0, font="bold", step=2.0)] + para(20, seed=7)
    assert of(audit(tmp_path, [front(), para(5), chapter]), "G") == []
    appendix = [T("Додаток Ж", x=300.0, font="bold", step=2.0)] + para(20, seed=7)
    assert of(audit(tmp_path, [front(), para(5), appendix]), "G") == []
    concl = [T("ВИСНОВКИ", x=300.0, font="bold", step=2.0)] + para(20, seed=7)
    assert of(audit(tmp_path, [front(), para(5), concl]), "G") == []


def test_g_front_matter_and_the_last_page_are_exempt(tmp_path):
    title = [T("МІНІСТЕРСТВО ОСВІТИ", x=200.0, font="bold")] + para(4)          # page 1: before ВСТУП
    pages = [title, front(), full_page(), para(5)]                               # page 4: last page of the document
    assert of(audit(tmp_path, pages), "G") == []


def test_g_a_drawing_at_the_bottom_counts_as_content(tmp_path):
    page = para(4) + [{"rect": (200.0, 770.0)}]
    assert of(audit(tmp_path, [front(), page, full_page()]), "G") == []


# ---------------------------------------------------------------- I: paragraph indentation

def flush_after(prev, nxt_lines=3):
    return prev + para(nxt_lines, indent=False, seed=11)


def test_i_flush_paragraph_is_found(tmp_path):
    page = para(4) + para(3, indent=False, seed=11) + para(20, seed=30)
    f = audit(tmp_path, [front(), page, full_page()])
    assert [x.page for x in of(f, "I")] == [2]


def test_i_indented_paragraph_is_silent(tmp_path):
    page = para(4) + para(3, indent=True, seed=11) + para(20, seed=30)
    assert of(audit(tmp_path, [front(), page, full_page()]), "I") == []


def test_i_flush_first_line_across_a_page_break(tmp_path):
    p2 = para(29)
    p3 = para(3, indent=False, seed=4) + para(26, seed=40)
    f = audit(tmp_path, [front(), p2, p3])
    assert [x.page for x in of(f, "I")] == [3]


@pytest.mark.parametrize("first", [
    "1. Проаналізувати джерела та визначити критерії відбору.",
    "2) проаналізувати джерела;",
    "– перший елемент переліку",
    "а) перший підпункт переліку",
    "Таблиця 3.1. Назва в одному рядку з номером",
    "Рис. 2.5. Архітектура системи",
    "Продовж. табл. В.3.",
    "де x – змінна, що позначає значення;",
    "Примітки. Дані наведено для ілюстрації.",
    "Примітка. Дані наведено для ілюстрації.",
    "2.1.3. Назва підрозділу без відступу",
    "Лістинг Д.1. Системна інструкція LLM-тьютора (ai_tutor.py)",
])
def test_i_exclusions(tmp_path, first):
    page = para(4) + [T(first)] + para(18, seed=3)
    assert of(audit(tmp_path, [front(), page, full_page()]), "I") == []


def test_i_code_heading_and_table_cells_are_silent(tmp_path):
    code = para(3) + [T("def check(x): return x > 0.", font="mono", size=13.1)] + para(18)
    assert of(audit(tmp_path, [front(), code, full_page()]), "I") == []
    head = para(3) + [T("Висновки до розділу", font="bold", step=2.0)] + para(17)
    assert of(audit(tmp_path, [front(), head, full_page()]), "I") == []
    cells = para(3) + [T("плани робіт.", size=TABLE_SIZE)] + para(18)
    assert of(audit(tmp_path, [front(), cells, full_page()]), "I") == []


def test_i_centred_text_and_full_previous_line_are_silent(tmp_path):
    centred = para(3) + [T("центрований напис.", x=250.0)] + para(18)
    assert of(audit(tmp_path, [front(), centred, full_page()]), "I") == []
    # the previous line is a full justified line: the next line is a continuation of the same paragraph
    cont = [T(filler(1, INDENT), x=INDENT)] + para(20, seed=9)
    assert of(audit(tmp_path, [front(), cont, full_page()]), "I") == []


def test_i_bold_lead_in_line_is_not_a_heading(tmp_path):
    # a paragraph opens with a bold lead-in that fills the whole line; the next line (a capitalised proper
    # name) continues the paragraph and must not be read as "a paragraph after a heading"
    lead = [T(filler(2, INDENT, font="bold"), x=INDENT, font="bold"), T("України та інших країн.")]
    page = para(4) + lead + para(17, seed=8)
    assert of(audit(tmp_path, [front(), page, full_page()]), "I") == []


def test_i_previous_line_must_end_a_sentence(tmp_path):
    page = para(4, end="і що з цього випливає") + para(20, seed=6)
    assert of(audit(tmp_path, [front(), page, full_page()]), "I") == []


def test_i_front_matter_is_exempt(tmp_path):
    p1 = para(4) + para(3, indent=False, seed=11)
    assert of(audit(tmp_path, [p1, front(), full_page()]), "I") == []


# ---------------------------------------------------------------- T1 / T2: continuation heads

def orig_table(label="В.3"):
    return (caption(label) + cell_row("Група", "Виконавців", "Записів")
            + cell_row("головна сесія", "1", "92") + cell_row("автори розділів", "25", "29")
            + cell_row("пошук джерел", "13", "16"))


def test_t1_continuation_head_above_its_own_caption(tmp_path):
    p2 = lines(10) + [skip(1)]
    p3 = ([cont_head("В.3")] + cell_row("Група", "Виконавців", "Записів") + [skip(2)] + orig_table("В.3"))
    f = audit(tmp_path, [front(), p2, p3, full_page()])
    t1 = of(f, "T1")
    assert [(x.page, x.level) for x in t1] == [(3, "error")]
    assert "В.3" in t1[0].message


def test_t1_normal_continuation_is_silent(tmp_path):
    p2 = lines(12) + orig_table("В.3")
    p3 = ([cont_head("В.3")] + cell_row("Група", "Виконавців", "Записів") + cell_row("рецензування", "4", "4")
          + cell_row("інші завдання", "14", "17") + lines(10))
    f = audit(tmp_path, [front(), p2, p3, full_page()])
    assert of(f, "T1") == [] and of(f, "T2") == []


def test_t2_head_without_a_body_row(tmp_path):
    p2 = lines(8) + orig_table("В.3")
    p3 = ([cont_head("В.3")] + cell_row("Група", "Виконавців", "Записів") + [skip(1)] + para(3) + lines(15))
    f = audit(tmp_path, [front(), p2, p3, full_page()])
    t2 = of(f, "T2")
    assert [(x.page, x.level) for x in t2] == [(3, "error")]
    assert of(f, "T1") == []


def test_t2_also_fires_for_the_head_at_the_foot_of_the_page(tmp_path):
    p2 = lines(8) + orig_table("Г.2")
    p3 = lines(26) + [skip(0.5), cont_head("Г.2")] + cell_row("Група", "Виконавців", "Записів")
    f = audit(tmp_path, [front(), p2, p3, full_page()])
    assert [x.page for x in of(f, "T2")] == [3]


def test_t2_with_a_title_line_in_another_font_size(tmp_path):
    # the table title wraps onto a second line set in a different size and font: still part of the caption
    title2 = T("curriculum.json і misconceptions.py)", x=204.0, size=12.9, font="mono", step=17 / PITCH)
    orig = (caption("Г.2")[:1] + [T("Каталог типових помилок учнів (за", x=129.0, font="bold", step=17 / PITCH), title2]
            + cell_row("Поле", "Значення") + cell_row("M-ASSIGN-01", "Присвоєння") + cell_row("Клас", "10"))
    p3 = [cont_head("Г.2")] + cell_row("Поле", "Значення") + [skip(1)] + para(5) + para(14, seed=3)
    f = audit(tmp_path, [front(), lines(8) + orig, p3, full_page()])
    assert [x.page for x in of(f, "T2")] == [3]


def test_t2_other_table_labels_do_not_mix(tmp_path):
    p2 = lines(8) + orig_table("В.3") + [skip(1)] + caption("В.4") + cell_row("Частина", "Записів") \
        + cell_row("код", "14")
    p3 = [cont_head("В.4")] + cell_row("Частина", "Записів") + cell_row("тексти", "36") + lines(15)
    f = audit(tmp_path, [front(), p2, p3, full_page()])
    assert of(f, "T1") == [] and of(f, "T2") == []


# ---------------------------------------------------------------- F: float-only pages

def test_f_figure_only_page(tmp_path):
    fig = [{"rect": (60.0, 380.0)}, skip(16)] + caption("2.5", kind="Рис.", title="Схема системи")
    f = audit(tmp_path, [front(), full_page(), fig, full_page(3)])
    assert [x.page for x in of(f, "F")] == [3]


def test_f_table_only_page(tmp_path):
    tab = caption("3.4", title="Результати") + cell_row("Група", "Записів") + cell_row("тексти", "36")
    f = audit(tmp_path, [front(), full_page(), tab, full_page(3)])
    assert [x.page for x in of(f, "F")] == [3]


def test_f_page_with_text_or_a_continuation_head_is_silent(tmp_path):
    with_text = caption("3.4") + cell_row("Група", "Записів") + [skip(1)] + para(5) + lines(12)
    long_tab = [cont_head("В.3")] + cell_row("Група", "Виконавців", "Записів") + cell_row("а", "1", "2") * 3
    tab = orig_table("В.3")
    f = audit(tmp_path, [front(), full_page(), tab + lines(15), long_tab, with_text, full_page(3)])
    assert of(f, "F") == []


# ---------------------------------------------------------------- report and CLI

def test_cli_writes_a_report_and_strict_sets_the_exit_code(tmp_path, capsys):
    pdf = make_pdf(tmp_path / "t.pdf", [front(), para(5), full_page()])
    md = tmp_path / "report.md"
    assert la.main(["--pdf", str(pdf), "--md", str(md)]) == 0
    text = md.read_text(encoding="utf-8")
    assert "G" in text and "error" in text and "| 2 |" in text
    assert la.main(["--pdf", str(pdf), "--md", str(md), "--strict"]) == 1
    clean = make_pdf(tmp_path / "ok.pdf", [front(), full_page(), full_page(2)])
    assert la.main(["--pdf", str(clean), "--md", str(tmp_path / "ok.md"), "--strict"]) == 0
    assert "Знахідок немає" in (tmp_path / "ok.md").read_text(encoding="utf-8")


def test_cli_missing_pdf_is_exit_2(tmp_path):
    assert la.main(["--pdf", str(tmp_path / "nope.pdf"), "--md", str(tmp_path / "r.md")]) == 2


def test_warnings_alone_do_not_fail_strict(tmp_path):
    pdf = make_pdf(tmp_path / "w.pdf", [front(), para(22), full_page()])
    assert la.main(["--pdf", str(pdf), "--md", str(tmp_path / "w.md"), "--strict"]) == 0
