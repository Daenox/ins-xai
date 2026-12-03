"""Layout rules of my_thesis/kdpu-master.sty (D51, D56, D57; task T5), checked on a LuaLaTeX build.

The fixture scripts/tests/fixtures/thesis/kdpu_style/style.tex is compiled once with the real sty; the tests
read the PDF text layer with PyMuPDF. Skipped when LuaLaTeX or Times New Roman is not installed.
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "scripts" / "tests" / "fixtures" / "thesis" / "kdpu_style"
STY = ROOT / "my_thesis" / "kdpu-master.sty"
TIMES = Path("C:/Windows/Fonts/times.ttf")
LEFT_MARGIN = 30 * 72 / 25.4      # 30 mm in pt
INDENT = 1.25 * 72 / 2.54         # 1,25 cm in pt


def _lualatex():
    sys.path.insert(0, str(ROOT / "scripts" / "setup" / "tex_smoke"))
    import run_smoke  # noqa: E402
    try:
        return run_smoke.tex_exe("lualatex")
    except FileNotFoundError:
        return None


pytestmark = pytest.mark.skipif(_lualatex() is None or not TIMES.exists(),
                                reason="LuaLaTeX or Times New Roman not installed")


def s5_loop():
    """Longtables starting at every height near the bottom of a page (T1, S5): with explicit
    \\needspace{6\\baselineskip} (as the generated appendices write it) and without it (the hook alone)."""
    out, case = [], 0
    for explicit, offsets in ((True, ("0pt", "12pt")), (False, ("0pt",))):
        for offset in offsets:
            for m in range(12, 30):
                case += 1
                out.append("\\clearpage")
                if offset != "0pt":
                    out.append(f"\\vspace*{{{offset}}}")
                out += [f"Заповнення {i + 1}.\n" for i in range(m)]
                out.append(f"Таблиця нижче (випадок {case}).\n")
                if explicit:
                    out.append("\\needspace{6\\baselineskip}")
                out.append("\\begin{longtable}{|>{\\raggedright\\arraybackslash}p{6.0cm}|p{6.0cm}|p{2.6cm}|}")
                out.append(f"  \\caption{{Таблиця випадку {case}}}\\label{{tab:c{case}}}\\\\")
                out.append("  \\hline \\thd{Модель} & \\thd{Рівень зусиль} & \\thd{Записів} \\\\ \\hline")
                out.append("  \\endfirsthead")
                out.append("  \\tablecontinued{3}")
                out.append("  \\hline \\thd{Модель} & \\thd{Рівень зусиль} & \\thd{Записів} \\\\ \\hline")
                out.append("  \\endhead")
                out += [f"  Рядок {case}-{r} & значення & {r} \\\\ \\hline" for r in range(1, 26)]
                out.append("\\end{longtable}\n\nАбзац після таблиці.\n")
    return "\n".join(out) + "\n", case


@pytest.fixture(scope="module")
def pdf(tmp_path_factory):
    import pymupdf
    d = tmp_path_factory.mktemp("kdpu_style")
    shutil.copytree(FIXTURE, d, dirs_exist_ok=True)
    shutil.copy(STY, d / "kdpu-master.sty")
    loop, cases = s5_loop()
    (d / "s5loop.tex").write_text(loop, encoding="utf-8")
    for _ in range(2):                              # second pass resolves \eqref
        proc = subprocess.run([_lualatex(), "-interaction=nonstopmode", "-halt-on-error", "style.tex"],
                              cwd=d, capture_output=True, text=True, encoding="utf-8", errors="replace")
        assert proc.returncode == 0, proc.stdout[-3000:]
    doc = pymupdf.open(d / "style.pdf")
    yield doc, cases
    doc.close()


def _lines(page):
    out = []
    for b in page.get_text("dict")["blocks"]:
        for ln in b.get("lines", []):
            out.append((ln["spans"][0]["origin"][1], ln["bbox"][0], "".join(s["text"] for s in ln["spans"]),
                        ln["spans"]))
    return sorted(out, key=lambda x: x[0])


def test_continuation_head_never_above_its_caption(pdf):
    doc, cases = pdf
    starts, problems = 0, []
    for pno, page in enumerate(doc):
        lines = _lines(page)
        caps = {m.group(1): y for y, _x, t, _s in lines for m in [re.match(r"Таблиця (\d+\.\d+)\.$", t.strip())] if m}
        conts = {m.group(1): y for y, _x, t, _s in lines for m in [re.search(r"Продовж\. табл\. (\d+\.\d+)\.", t)] if m}
        starts += len(caps)
        for x in conts:
            if x in caps:
                problems.append(f"p{pno + 1}: «Продовж. табл. {x}» on the page of «Таблиця {x}.»")
        for x, y in list(caps.items()) + list(conts.items()):
            if not any(yy > y and re.match(r"Рядок \d+-\d+", t) for yy, _x, t, _s in lines):
                problems.append(f"p{pno + 1}: head of table {x} with no body row")
    assert starts == cases
    assert problems == []


def test_paragraph_after_codefile_is_indented(pdf):
    doc, _ = pdf
    hits = [(x, t) for y, x, t, _s in _lines(doc[0]) if t.startswith("ПІСЛЯЛІСТИНГ")]
    assert hits, "marker paragraph not found on page 1"
    assert hits[0][0] == pytest.approx(LEFT_MARGIN + INDENT, abs=0.6)
    second = [x for y, x, t, _s in _lines(doc[0]) if t.startswith("Другий абзац після лістингу")]
    assert second and second[0] == pytest.approx(LEFT_MARGIN + INDENT, abs=0.6)


def test_equation_tag_has_no_trailing_dot(pdf):
    doc, _ = pdf
    text = doc[0].get_text()
    assert "(1.1)" in text and "(1.1.)" not in text
    assert "Посилання (1.1)." in " ".join(text.split())


def test_math_letters_and_digits_are_times_new_roman(pdf):
    doc, _ = pdf
    spans = []
    for y, x, t, sp in _lines(doc[0]):
        if "MATHA" in t:
            spans = sp
    assert spans, "math marker line not found"
    inside, seen = False, []
    for s in spans:
        txt = s["text"]
        if "MATHA" in txt:
            inside = True
            txt = txt.split("MATHA", 1)[1]
        if "MATHB" in txt:
            txt = txt.split("MATHB", 1)[0]
            seen.append((s["font"], txt))
            break
        if inside:
            seen.append((s["font"], txt))
    letters = [(f, c) for f, t in seen for c in t if c.isalnum()]
    assert "".join(c for _f, c in letters) == "abcxyzABCXYZ0123minargmax"
    assert all("TimesNewRoman" in f for f, _c in letters), letters


def test_stub_stops_a_draft_build(tmp_path):
    """D51 items 9, 22: no \\stub may be left, so it stops the draft build too (not only the final one)."""
    shutil.copy(STY, tmp_path / "kdpu-master.sty")
    (tmp_path / "stub.tex").write_text(
        "\\DocumentMetadata{pdfstandard=a-2b, lang=uk-UA}\n"
        "\\documentclass[14pt,a4paper,oneside]{extreport}\n"
        "\\usepackage[draftmode]{kdpu-master}\n"
        "\\begin{document}\nТекст. \\stub{ще не написано}\n\\end{document}\n", encoding="utf-8")
    proc = subprocess.run([_lualatex(), "-interaction=nonstopmode", "-halt-on-error", "stub.tex"],
                          cwd=tmp_path, capture_output=True, text=True, encoding="utf-8", errors="replace")
    log = (tmp_path / "stub.log").read_text(encoding="utf-8", errors="replace")
    assert proc.returncode != 0 and "ще не написано" in log
