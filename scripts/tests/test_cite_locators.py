"""Tests for scripts/lit/cite_locators.py (Task T4 of docs/plans/2026-12-02-author-revisions.md).

Author items 2 and 3 (D51): no «анотація» postnotes (plain \\cite{key}); «розд.» postnotes become exact pages
where the stored, cited version of the source carries the bibliographic pagination. Every fixture here is
synthetic: a tiny thesis tree and PDFs drawn with PyMuPDF in a temp folder.
"""
import csv
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "lit"))

import cite_locators as cl  # noqa: E402

pymupdf = pytest.importorskip("pymupdf")

QUOTE_A = "students who practised with the plain chat later did worse on the exam without any assistance"
QUOTE_B = "contrastive explanations are easier to give than full causal attributions of the event"
FILLER = ("Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore "
          "et dolore magna aliqua. ")


# ---------------------------------------------------------------- fixtures

def make_pdf(path, pages, footer_numbers=None):
    """pages: list of body strings; footer_numbers: printed page numbers (None = no numbers)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open()
    for i, body in enumerate(pages):
        page = doc.new_page(width=595, height=842)
        page.insert_textbox(pymupdf.Rect(60, 80, 535, 760), body, fontsize=10)
        if footer_numbers:
            page.insert_text((290, 815), str(footer_numbers[i]), fontsize=9)
    doc.save(str(path))
    doc.close()


def notes_md(key, version_line, rows):
    head = (f"# {key}\n\nAuthor (2020). Title.\n\nДжерело: crossref-api.\n"
            f"Прочитано: повний текст; версія: {version_line}.\nКластер: test.\n\n"
            "| ID | Твердження (як у роботі, українською) | Сторінка | Цитата (дослівно, мовою джерела, ≤ 30 слів) |\n"
            "|---|---|---|---|\n")
    body = "".join(f"| {rid} | Твердження {rid}. | {page} | \"{quote}\" |\n" for rid, page, quote in rows)
    return head + body + "\n## Інше\n- нотатка\n"


def make_source(root, key, *, pages="", version="VoR (журнал)", rows=(), pdf=None, footer=None):
    d = root / "materials" / "sources" / key
    d.mkdir(parents=True, exist_ok=True)
    (d / "meta.json").write_text(json.dumps({"key": key, "pages": pages, "verified": True}), encoding="utf-8")
    (d / "notes.md").write_bytes(notes_md(key, version, rows).encode("utf-8"))      # LF, as in the repo
    if pdf is not None:
        make_pdf(d / "file.pdf", pdf, footer)
    return d


def write_tex(root, rel, text):
    p = root / "my_thesis" / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(text.encode("utf-8"))
    return p


@pytest.fixture
def tree(tmp_path):
    root = tmp_path
    # VoR with printed page numbers 101–103 matching meta pages: quote A on PDF page 2 -> printed 102
    make_source(root, "vorprinted", pages="101-103", rows=[("1", "розд. 2", QUOTE_A), ("2", "анотація", QUOTE_B)],
                pdf=[FILLER * 2 + QUOTE_B + ". " + FILLER * 2, FILLER * 2 + QUOTE_A + ". " + FILLER, FILLER * 5],
                footer=[101, 102, 103])
    # VoR without printed numbers, 3 PDF pages = 50–52: quote B on PDF page 3 -> 52 by offset
    make_source(root, "voroffset", pages="50-52", rows=[("1", "розд. 3.1", QUOTE_B)],
                pdf=[FILLER * 5, FILLER * 5, FILLER + QUOTE_B + ". " + FILLER])
    # AAM (camera-ready) with the same page count: offset is possible, but only the author may accept it
    make_source(root, "aamoffset", pages="10-12", version="AAM (arXiv v2, camera-ready)",
                rows=[("1", "розд. 4", QUOTE_B)], pdf=[FILLER * 5, QUOTE_B + ". " + FILLER, FILLER * 5])
    # no stored PDF: section titles stay
    make_source(root, "nopdf", rows=[("1", "розд. «Introduction»", QUOTE_A)])
    write_tex(root, "chapters/s1.tex",
              "% \\cite[розд.~9]{vorprinted} is a comment and is ignored\n"
              "Учні гірше склали іспит~\\cite[розд.~2]{vorprinted}, як показано~\\cite[анотація]{vorprinted}. "
              "% src: vorprinted#1; vorprinted#2\n"
              "Контраст простіший~\\cite[розд.~3.1]{voroffset}. % src: voroffset#1\n"
              "Камера~\\cite[анотація; розд.~4]{aamoffset}. % src: aamoffset#1\n"
              "Без PDF~\\cite[розд.~«Introduction»]{nopdf} і сторінка~\\cite[с.~5]{vorprinted}. % src: nopdf#1\n"
              "Закон~\\cite[ст.~8 ч.~4]{law}, таблиця~\\cite[табл.~1]{voroffset}, Box~\\cite[Box~3, п.~2]{nopdf}.\n"
              "Подвійний~\\cite[див.][розд.~2]{vorprinted}. % src: vorprinted#1\n"
              "Комбінований~\\cite[анотація; розд.~2]{vorprinted}. % src: vorprinted#1; vorprinted#2\n")
    write_tex(root, "generated/auto.tex", "Згенеровано~\\cite[анотація]{vorprinted}.\n")
    return root


def rows_by(props, key, old):
    out = [p for p in props if p["key"] == key and p["old_postnote"] == old]
    assert out, (key, old, [(p["key"], p["old_postnote"]) for p in props])
    return out[0]


# ---------------------------------------------------------------- classification

@pytest.mark.parametrize("post,expected", [
    ("анотація", "annotation"),
    ("abstract", "annotation"),
    ("розд.~2.3", "section"),
    ("розд.~«Introduction», «Experimental Design»", "section"),
    ("с.~4199", "page"),
    ("с.~10–11", "page"),
    ("дод.~14", "legal"),
    ("ст.~8 ч.~4", "legal"),
    ("п.~7.3", "legal"),
    ("рец.~38", "legal"),
    ("Стандарт, п.~18", "legal"),
    ("Box~3, п.~1", "box_table"),
    ("табл.~1", "box_table"),
    ("рис.~2", "box_table"),
    ("головна сторінка", "other"),
])
def test_classify_part(post, expected):
    assert cl.classify_part(post) == expected


def test_classify_compound():
    assert cl.classify("анотація; розд.~2.3") == ["annotation", "section"]
    assert cl.classify("розд.~«Intelligibility»; анотація") == ["section", "annotation"]
    assert cl.classify("розд.~3.3; табл.~2") == ["section", "box_table"]


# ---------------------------------------------------------------- scan

def test_scan_finds_cites_with_src_and_skips_comments_and_generated(tree):
    cites = cl.scan(tree)
    files = {c["file"] for c in cites}
    assert files == {"my_thesis/chapters/s1.tex"}            # generated/ skipped
    posts = [(c["line"], c["key"], c["post"]) for c in cites]
    assert (1, "vorprinted", "розд.~9") not in posts          # comment ignored
    assert (2, "vorprinted", "розд.~2") in posts and (2, "vorprinted", "анотація") in posts
    c = [c for c in cites if c["key"] == "voroffset" and c["post"] == "розд.~3.1"][0]
    assert c["src"] == "voroffset#1" and c["classes"] == ["section"] and c["line"] == 3
    law = [c for c in cites if c["key"] == "law"][0]
    assert law["classes"] == ["legal"] and law["src"] == ""
    pre = [c for c in cites if c["pre"]][0]
    assert pre["pre"] == "див." and pre["post"] == "розд.~2" and pre["cite"] == "\\cite[див.][розд.~2]{vorprinted}"


# ---------------------------------------------------------------- normalisation and matching

def test_normalise_handles_hyphenation_ligatures_quotes():
    a = cl.letters("The ﬁrst explain-\nability “test” – it’s here")
    b = cl.letters('The first explainability "test" - it\'s here')
    assert a == b


def test_find_quote_fuzzy(tmp_path):
    pdf = tmp_path / "x.pdf"
    make_pdf(pdf, [FILLER * 3, FILLER + "contrastive expla-\nnations are easier to give than full causal attribu-\n"
                   "tions of the event" + FILLER])
    idx = cl.PdfIndex(pdf)
    hit = idx.find(QUOTE_B)
    assert hit["pdf_pages"] == [2] and hit["score"] >= 0.95
    typo = idx.find(QUOTE_B.replace("easier", "eazier").replace("causal", "casual"))
    assert typo["pdf_pages"] == [2] and 0.85 <= typo["score"] < 1.0
    assert idx.find("an entirely unrelated sentence about penguins living in the warm desert sands")["score"] < 0.85


def test_find_quote_across_page_break_with_running_head(tmp_path):
    pdf = tmp_path / "y.pdf"
    doc = pymupdf.open()
    for i, body in enumerate([FILLER * 4 + "students noted that the assistant can lie",
                              "to you and still sound confident about it. " + FILLER * 3]):
        page = doc.new_page(width=595, height=842)
        page.insert_text((60, 40), "CHI 24, May 11-16, 2024, Honolulu, HI, USA", fontsize=8)
        page.insert_textbox(pymupdf.Rect(60, 80, 535, 760), body, fontsize=10)
    doc.save(str(pdf))
    hit = cl.PdfIndex(pdf).find("students noted that the assistant can lie to you and still sound confident")
    assert hit["pdf_pages"] == [1, 2] and hit["score"] >= 0.85


# ---------------------------------------------------------------- locate

def test_locate_printed_page(tree):
    props = cl.locate(tree, cl.scan(tree))
    p = rows_by(props, "vorprinted", "розд.~2")
    assert (p["pdf_page"], p["printed_page"], p["method"]) == ("2", "102", "printed")
    assert p["proposed_postnote"] == "с.~102" and p["confidence"] == "high" and p["status"] == "approved"
    assert p["notes_rows"] == "1" and "plain chat" in p["snippet"]
    pre = [x for x in props if x["key"] == "vorprinted" and x["old_cite"].startswith("\\cite[див.]")][0]
    assert pre["new_cite"] == "\\cite[див.][с.~102]{vorprinted}"


def test_locate_offset_mapping(tree):
    props = cl.locate(tree, cl.scan(tree))
    p = rows_by(props, "voroffset", "розд.~3.1")
    assert (p["pdf_page"], p["printed_page"], p["method"]) == ("3", "52", "offset")
    assert p["proposed_postnote"] == "с.~52" and p["confidence"] == "low" and p["status"] == "check"


def test_locate_annotation_with_section_adds_the_abstract_page(tree):
    props = cl.locate(tree, cl.scan(tree))
    p = rows_by(props, "vorprinted", "анотація; розд.~2")
    assert p["proposed_postnote"] == "с.~101–102" and p["notes_rows"] == "1;2" and p["status"] == "approved"


def test_locate_annotation_dropped(tree):
    props = cl.locate(tree, cl.scan(tree))
    p = rows_by(props, "vorprinted", "анотація")
    assert p["proposed_postnote"] == "" and p["new_cite"] == "\\cite{vorprinted}" and p["status"] == "approved"


def test_locate_aam_needs_author_and_has_fallback(tree):
    props = cl.locate(tree, cl.scan(tree))
    p = rows_by(props, "aamoffset", "анотація; розд.~4")
    assert p["proposed_postnote"] == "с.~11" and p["status"] == "review"
    assert p["fallback_postnote"] == "розд.~4"


def test_locate_key_without_pdf_unchanged(tree):
    props = cl.locate(tree, cl.scan(tree))
    p = rows_by(props, "nopdf", "розд.~«Introduction»")
    assert p["proposed_postnote"] == "розд.~«Introduction»" and p["status"] == "keep"
    assert "no stored PDF" in p["reason"]
    box = rows_by(props, "nopdf", "Box~3, п.~2")
    assert box["status"] == "keep" and box["proposed_postnote"] == "Box~3, п.~2"


def test_locate_ignores_page_and_legal_and_skips_keys(tree):
    props = cl.locate(tree, cl.scan(tree), skip={"voroffset"})
    assert not [p for p in props if p["old_postnote"] in ("с.~5", "ст.~8 ч.~4")]
    assert {p["status"] for p in props if p["key"] == "voroffset"} == {"skip"}


def test_pagination_mismatch_statement_blocks_offset(tmp_path):
    d = make_source(tmp_path, "mism", pages="10-12", version="AAM (рукопис)", rows=[("1", "розд. 2", QUOTE_B)],
                    pdf=[FILLER * 5, QUOTE_B + ". " + FILLER, FILLER * 5])
    notes = d / "notes.md"
    notes.write_text(notes.read_text(encoding="utf-8").replace(
        "Кластер: test.", "Пагінацію VoR (с. 10–12) файл НЕ відтворює.\nКластер: test."), encoding="utf-8")
    write_tex(tmp_path, "chapters/a.tex", "Текст~\\cite[розд.~2]{mism}. % src: mism#1\n")
    p = cl.locate(tmp_path, cl.scan(tmp_path))[0]
    assert p["status"] == "keep" and p["printed_page"] == "PDF 2" and p["proposed_postnote"] == "розд.~2"


def test_pdf_marked_not_cited_is_not_used(tmp_path):
    d = make_source(tmp_path, "htmlvor", pages="31-33", version="VoR (HTML-версія)", rows=[("1", "розд. 2", QUOTE_B)],
                    pdf=[FILLER, QUOTE_B, FILLER])
    notes = d / "notes.md"
    notes.write_text(notes.read_text(encoding="utf-8").replace(
        "Джерело: crossref-api.", "Джерело: crossref-api; VoR (HTML). `file.pdf` — arXiv 1606.03490v3 "
        "(версія воркшопу ICML WHI 2016), не цитується."), encoding="utf-8")
    write_tex(tmp_path, "chapters/a.tex", "Текст~\\cite[розд.~2]{htmlvor}. % src: htmlvor#1\n")
    p = cl.locate(tmp_path, cl.scan(tmp_path))[0]
    assert p["status"] == "keep" and p["pdf"] == "" and "not the cited version" in p["reason"]


def test_page_format():
    assert cl.format_pages([5]) == "с.~5"
    assert cl.format_pages([10, 11]) == "с.~10–11"
    assert cl.format_pages([3, 4, 5, 9]) == "с.~3–5, 9"


# ---------------------------------------------------------------- apply

def run_locate_to_csv(tree, approve_all_check=False):
    props = cl.locate(tree, cl.scan(tree))
    if approve_all_check:
        for p in props:
            if p["status"] == "check":
                p["status"] = "approved"
    out = tree / "props.csv"
    cl.write_csv(props, out)
    return out


def test_apply_only_approved_rows(tree):
    csv_path = run_locate_to_csv(tree)
    tex = tree / "my_thesis" / "chapters" / "s1.tex"
    before = tex.read_text(encoding="utf-8")
    rep = cl.apply(tree, csv_path)
    after = tex.read_text(encoding="utf-8")
    assert "\\cite[с.~102]{vorprinted}" in after and "\\cite{vorprinted}" in after
    assert "\\cite[розд.~3.1]{voroffset}" in after                 # status check: untouched
    assert "\\cite[анотація; розд.~4]{aamoffset}" in after         # status review: untouched
    assert "\\cite[розд.~«Introduction»]{nopdf}" in after
    assert "% src: vorprinted#1; vorprinted#2" in after             # markers kept
    assert after.count("% src:") == before.count("% src:")
    assert "% \\cite[розд.~9]{vorprinted} is a comment" in after   # comment untouched
    assert rep["changed"] >= 3
    notes = (tree / "materials" / "sources" / "vorprinted" / "notes.md").read_text(encoding="utf-8")
    assert "| 1 | Твердження 1. | с. 102 (розд. 2) |" in notes
    assert "| 2 | Твердження 2. | с. 101 (анотація) |" in notes   # each row gets its own page
    other = (tree / "materials" / "sources" / "voroffset" / "notes.md").read_text(encoding="utf-8")
    assert "| розд. 3.1 |" in other


def test_apply_is_idempotent(tree):
    csv_path = run_locate_to_csv(tree, approve_all_check=True)
    cl.apply(tree, csv_path)
    tex = tree / "my_thesis" / "chapters" / "s1.tex"
    notes = tree / "materials" / "sources" / "voroffset" / "notes.md"
    snap = (tex.read_text(encoding="utf-8"), notes.read_text(encoding="utf-8"))
    assert "\\cite[с.~52]{voroffset}" in snap[0] and "| с. 52 (розд. 3.1) |" in snap[1]
    rep = cl.apply(tree, csv_path)
    assert rep["changed"] == 0 and rep["already"] >= 4
    assert (tex.read_text(encoding="utf-8"), notes.read_text(encoding="utf-8")) == snap


def test_apply_keeps_line_endings(tree):
    csv_path = run_locate_to_csv(tree)
    tex = tree / "my_thesis" / "chapters" / "s1.tex"
    tex.write_bytes(tex.read_bytes().replace(b"\n", b"\r\n"))         # CRLF .tex, LF notes.md
    notes = tree / "materials" / "sources" / "vorprinted" / "notes.md"
    cl.apply(tree, csv_path)
    raw = tex.read_bytes()
    assert raw.count(b"\r\n") == raw.count(b"\n") and "\\cite[с.~102]{vorprinted}".encode() in raw
    assert b"\r" not in notes.read_bytes() and "с. 102 (розд. 2)".encode() in notes.read_bytes()


def test_apply_follows_moved_line(tree):
    csv_path = run_locate_to_csv(tree)
    tex = tree / "my_thesis" / "chapters" / "s1.tex"
    tex.write_text("Новий перший рядок.\n\n" + tex.read_text(encoding="utf-8"), encoding="utf-8")
    rep = cl.apply(tree, csv_path)
    assert "\\cite[с.~102]{vorprinted}" in tex.read_text(encoding="utf-8") and not rep["missing"]


def test_manual_decisions_survive_a_rerun(tree):
    props = cl.locate(tree, cl.scan(tree))
    for p in props:
        if p["key"] == "voroffset" and p["status"] == "check":
            p["status"], p["reason"] = "approved", "[manual] page count = range; quote on PDF p. 3"
    prev = tree / "prev.csv"
    cl.write_csv(props, prev)
    again = cl.carry_decisions(cl.locate(tree, cl.scan(tree)), cl.read_csv(prev))
    p = rows_by(again, "voroffset", "розд.~3.1")
    assert p["status"] == "approved" and p["reason"].startswith("[manual]")
    # a changed proposal drops the old manual decision
    changed = cl.locate(tree, cl.scan(tree))
    rows_by(changed, "voroffset", "розд.~3.1")["proposed_postnote"] = "с.~51"
    assert rows_by(cl.carry_decisions(changed, cl.read_csv(prev)), "voroffset", "розд.~3.1")["status"] == "check"


def test_cli_roundtrip(tree, capsys):
    out = tree / "p.csv"
    assert cl.main(["locate", "--root", str(tree), "--out", str(out)]) == 0
    with open(out, encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    assert {"file", "line", "key", "old_postnote", "proposed_postnote", "pdf_page", "printed_page", "confidence",
            "snippet", "status"} <= set(rows[0])
    assert cl.main(["scan", "--root", str(tree)]) == 0
    assert "annotation" in capsys.readouterr().out
    assert cl.main(["apply", "--root", str(tree), "--csv", str(out), "--dry-run"]) == 0
    assert "\\cite[розд.~2]{vorprinted}" in (tree / "my_thesis" / "chapters" / "s1.tex").read_text(encoding="utf-8")
