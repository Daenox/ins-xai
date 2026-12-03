"""Tests for scripts/thesis/check_thesis.py and the checks package scripts/thesis/checks/.

The fixture scripts/tests/fixtures/thesis/mini/ is a small two-chapter "thesis" (sources, sections.yaml,
build/main.{aux,log,blg,toc}) that passes every check in final mode; each test copies it to tmp_path,
breaks one thing and asserts that exactly the right check reacts, with the right level per mode.
"""
import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "thesis"))

import check_thesis  # noqa: E402
from checks import core, tex  # noqa: E402
from checks import build_checks, sources, structure, text_checks, spelling, meta  # noqa: E402

MINI = ROOT / "scripts" / "tests" / "fixtures" / "thesis" / "mini"
SPELL = ROOT / "scripts" / "tests" / "fixtures" / "thesis" / "spell" / "mini"
TIMES = Path("C:/Windows/Fonts/times.ttf")
DECLARATION = (
    "Я, Харченко Олександр Євгенович, розумію і підтримую політику Криворізького державного педагогічного "
    "університету з академічної доброчесності. Запевняю, що ця кваліфікаційна робота виконана самостійно, "
    "не містить академічного плагіату, фабрикації, фальсифікації. Я не надавав і не одержував недозволену "
    "допомогу під час підготовки цієї роботи. Використання ідей, результатів і текстів інших авторів мають "
    "покликання на відповідне джерело. Із чинними нормативними документами університету з питань академічної "
    "доброчесності, зокрема з Кодексом академічної доброчесності Криворізького державного педагогічного "
    "університету, ознайомлений. Чітко усвідомлюю, що в разі виявлення у кваліфікаційній роботі порушення "
    "академічної доброчесності робота не допускається до захисту або оцінюється незадовільно. (підпис)")
XMP = ('<?xpacket begin="" id="W5M0MpCehiHzreSzNTczkc9d"?><x:xmpmeta xmlns:x="adobe:ns:meta/">'
       '<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><rdf:Description rdf:about="" '
       'xmlns:pdfaid="http://www.aiim.org/pdfa/ns/id/"><pdfaid:part>2</pdfaid:part>'
       '<pdfaid:conformance>B</pdfaid:conformance></rdf:Description></rdf:RDF></x:xmpmeta>'
       '<?xpacket end="w"?>')


def make_pdf(path, page2=DECLARATION, xmp=XMP, extra=""):
    import pymupdf
    doc = pymupdf.open()
    for i in range(11):
        page = doc.new_page()
        text = {0: "Титульний аркуш", 1: "ЗАПЕВНЕННЯ " + page2}.get(i, f"Сторінка {extra}")
        words, lines, cur = text.split(), [], ""
        for w in words:
            if len(cur) + len(w) > 70:
                lines.append(cur)
                cur = ""
            cur = (cur + " " + w).strip()
        lines.append(cur)
        for k, ln in enumerate(lines):
            page.insert_text((50, 60 + 16 * k), ln, fontfile=str(TIMES), fontname="F0", fontsize=11)
    if xmp:
        doc.set_xml_metadata(xmp)
    doc.save(path)
    doc.close()


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "repo"
    shutil.copytree(MINI, root)
    if TIMES.exists():
        make_pdf(root / "my_thesis" / "build" / "main.pdf")
        shutil.copy(root / "my_thesis" / "build" / "main.pdf", root / "my_thesis" / "Харченко_Ім-25_КР_2026.pdf")
    return root


def ctx(root, mode="draft", **kw):
    kw.setdefault("run_producers", False)
    return core.Context(root, mode, **kw)


def edit(root, rel, old, new):
    p = root / rel
    t = p.read_text(encoding="utf-8")
    assert old in t, f"{old!r} not in {rel}"
    p.write_text(t.replace(old, new, 1), encoding="utf-8")


def append(root, rel, text):
    p = root / rel
    p.write_text(p.read_text(encoding="utf-8") + text, encoding="utf-8")


def levels(result):
    return sorted({f.level for f in result.findings})


def messages(result):
    return " | ".join(f.message for f in result.findings)


# ---------------------------------------------------------------------------------------------
# core and tex helpers
# ---------------------------------------------------------------------------------------------
def test_expected_level_depends_on_mode():
    f = [core.Finding("expected", "stub")]
    assert core.finalize("C03", "x", f, "draft").status == "warn"
    assert core.finalize("C03", "x", f, "final").status == "fail"
    assert core.finalize("C17", "x", [core.Finding("fail", "x")], "draft").status == "fail"
    assert core.finalize("C12", "x", [core.Finding("warn", "x")], "final").status == "warn"
    assert core.finalize("C12", "x", [], "final").status == "pass"


def test_strip_comments_keeps_escaped_percent_and_lines():
    src = "95\\% учнів % коментар\nрядок\n%повний\n"
    out = tex.strip_comments(src)
    assert out == "95\\% учнів \nрядок\n\n"


def test_detex_removes_stub_cite_ref_and_keeps_lines():
    src = "Текст~\\cite[с.~3]{a2020} і \\ref{fig:x}.\n\\stub{заглушка 12}\n\\textbf{Мета.} Далі\n"
    out = tex.detex(src)
    assert out.count("\n") == src.count("\n")
    assert "a2020" not in out and "fig:x" not in out and "12" not in out and "заглушка" not in out
    assert "Мета." in out and "Далі" in out


def test_document_files_follow_inputs_in_order():
    files = [p.relative_to(MINI / "my_thesis").as_posix() for p in tex.document_files(MINI / "my_thesis")]
    assert files[:4] == ["main.tex", "generated/macros.tex", "front/declaration.tex", "front/abbreviations.tex"]
    assert files.index("chapters/ch1/s1-1.tex") < files.index("chapters/ch2/s2-1.tex") < files.index(
        "appendices/app-b.tex")
    assert "generated/ai_use_intro.tex" in files
    assert "generated/sim_macros.tex" not in files            # \InputIfFileExists of a missing file


def test_aux_labels():
    labels = tex.aux_labels((MINI / "my_thesis/build/main.aux").read_text(encoding="utf-8"))
    assert labels["app:b"] == ("Б", 11)
    assert labels["sec:ch1"] == ("1", 5)
    assert labels["sec:intro"] == ("", 4)


# ---------------------------------------------------------------------------------------------
# The fixture passes every check, in both modes
# ---------------------------------------------------------------------------------------------
@pytest.mark.skipif(not TIMES.exists(), reason="Times New Roman not available for the fixture PDF")
@pytest.mark.parametrize("mode", ["draft", "final"])
def test_mini_fixture_passes(repo, mode):
    results = check_thesis.run_checks(ctx(repo, mode, spell_dict=SPELL))
    assert [r.id for r in results] == [f"C{i:02d}" for i in range(1, 18)]
    bad = {r.id: messages(r) for r in results if r.status == "fail"}
    assert bad == {}
    assert {r.id: r.status for r in results}["C16"] == "warn"      # overlap: not implemented (should)


# ---------------------------------------------------------------------------------------------
# C01 build
# ---------------------------------------------------------------------------------------------
@pytest.mark.parametrize("line, draft, final", [
    ("./chapters/intro.tex:3: Undefined control sequence.", "fail", "fail"),
    ("LaTeX Warning: Citation `zz2020' on page 4 undefined on input line 3.", "fail", "fail"),
    ("LaTeX Warning: Label(s) may have changed. Rerun to get cross-references right.", "fail", "fail"),
    ("Missing character: There is no ґ (U+0491) in font cmr10!", "fail", "fail"),
    ("Overfull \\hbox (2.3pt too wide) in paragraph at lines 7--9", "warn", "fail"),
])
def test_build_log_problems(repo, line, draft, final):
    append(repo, "my_thesis/build/main.log", line + "\n")
    assert build_checks.check_build(ctx(repo, "draft")).status == draft
    assert build_checks.check_build(ctx(repo, "final")).status == final


def test_build_biber_warning_and_hyphenation(repo):
    append(repo, "my_thesis/build/main.blg", "[12] Biber.pm:131> WARN - Duplicate entry key 'x'\n")
    assert build_checks.check_build(ctx(repo, "draft")).status == "warn"
    assert build_checks.check_build(ctx(repo, "final")).status == "fail"
    edit(repo, "my_thesis/build/main.log", "\\l@ukrainian=\\language88\n", "")
    r = build_checks.check_build(ctx(repo, "draft"))
    assert r.status == "fail" and "hyphenation" in messages(r)


def test_build_without_log_fails(repo):
    (repo / "my_thesis/build/main.log").unlink()
    assert build_checks.check_build(ctx(repo)).status == "fail"


# ---------------------------------------------------------------------------------------------
# C02 citations
# ---------------------------------------------------------------------------------------------
def test_cited_key_missing_from_bib_fails(repo):
    append(repo, "my_thesis/chapters/ch2/s2-1.tex", "Ще одне джерело~\\cite{gamma2022}.\n")
    r = sources.check_citations(ctx(repo))
    assert r.status == "fail" and "gamma2022" in messages(r)


def test_cited_key_unverified_or_without_notes_fails(repo):
    m = repo / "materials/sources/beta2021/meta.json"
    m.write_text(json.dumps({"key": "beta2021", "verified": False}), encoding="utf-8")
    r = sources.check_citations(ctx(repo))
    assert r.status == "fail" and "beta2021" in messages(r) and "verified" in messages(r)
    (repo / "materials/sources/alpha2020/notes.md").unlink()
    assert "notes.md" in messages(sources.check_citations(ctx(repo)))


def test_duplicate_bib_doi_fails_and_unused_entry_is_expected(repo):
    append(repo, "my_thesis/bib/main.bib",
           "\n@article{delta2023,\n  title = {Other},\n  doi = {10.1000/ALPHA},\n  year = {2023},\n}\n")
    r = sources.check_citations(ctx(repo))
    assert r.status == "fail" and "DOI" in messages(r)
    edit(repo, "my_thesis/bib/main.bib", "10.1000/ALPHA", "10.1000/delta")
    r = sources.check_citations(ctx(repo, "draft"))
    assert r.status == "warn" and "delta2023" in messages(r)
    assert sources.check_citations(ctx(repo, "final")).status == "fail"


def test_annotation_locator_fails(repo):
    """D51 item 2: no «анотація» (abstract) locators; a page or nothing."""
    append(repo, "my_thesis/chapters/ch2/s2-1.tex", "Ще раз~\\cite[анотація]{alpha2020} і~\\cite[abstract]{beta2021}.\n")
    for mode in ("draft", "final"):
        r = sources.check_citations(ctx(repo, mode))
        assert r.status == "fail"
        assert "alpha2020" in messages(r) and "beta2021" in messages(r) and "анотація" in messages(r)


def test_section_locator_for_a_stored_pdf_is_expected(repo):
    """D51 item 3: a stored PDF has pages, so a «розд.» locator needs a page (or a recorded reason)."""
    (repo / "materials/sources/alpha2020/file.pdf").write_bytes(b"%PDF-1.4\n")
    append(repo, "my_thesis/chapters/ch2/s2-1.tex", "Деталі~\\cite[розд.~2]{alpha2020}; ще~\\cite[розд.~3]{beta2021}.\n")
    r = sources.check_citations(ctx(repo, "draft"))
    assert r.status == "warn" and "alpha2020" in messages(r) and "розд.~2" in messages(r)
    assert "beta2021" not in messages(r)                                  # no stored PDF: sections allowed
    assert sources.check_citations(ctx(repo, "final")).status == "fail"


def test_section_locator_recorded_in_the_locator_csv_passes(repo):
    """Rows the locator tool keeps (no usable pagination) or the author kept (D57) are recorded reasons."""
    (repo / "materials/sources/alpha2020/file.pdf").write_bytes(b"%PDF-1.4\n")
    append(repo, "my_thesis/chapters/ch2/s2-1.tex",
           "Деталі~\\cite[розд.~2]{alpha2020}; інше~\\cite[розд.~4]{alpha2020}.\n")
    (repo / "docs/state").mkdir(parents=True, exist_ok=True)
    (repo / "docs/state/cite-locators.csv").write_text(
        "id,key,old_postnote,proposed_postnote,status\n"
        "1,alpha2020,розд.~2,с.~5,keep\n"
        "2,alpha2020,анотація; розд.~4,розд.~4,approved\n", encoding="utf-8")
    assert sources.check_citations(ctx(repo, "final")).status == "pass"


def test_min_unique_cites_and_required_keys_are_expected(repo):
    edit(repo, "my_thesis/chapters/ch2/s2-1.tex", "~\\cite{beta2021}", "")
    append(repo, "my_thesis/chapters/ch1/s1-1.tex", "Див.~\\cite{beta2021}.\n")   # keep beta2021 cited
    r = sources.check_citations(ctx(repo, "draft"))
    assert r.status == "warn"
    assert "s2-1" in messages(r) and "beta2021" in messages(r)
    assert sources.check_citations(ctx(repo, "final")).status == "fail"


# ---------------------------------------------------------------------------------------------
# C03 placeholders
# ---------------------------------------------------------------------------------------------
@pytest.mark.parametrize("snippet", ["TODO дописати", "Див. рис. ??.", "Джерело [N].", "Lorem ipsum dolor."])
def test_placeholders(repo, snippet):
    append(repo, "my_thesis/chapters/ch2/s2-1.tex", snippet + "\n")
    assert text_checks.check_placeholders(ctx(repo, "draft")).status == "warn"
    r = text_checks.check_placeholders(ctx(repo, "final"))
    assert r.status == "fail" and r.findings[0].file.endswith("s2-1.tex") and r.findings[0].line == 4


def test_stub_fails_in_draft_mode_too(repo):
    """D51 items 9, 22: no \\stub is left anywhere, so one fails the draft check as well."""
    append(repo, "my_thesis/chapters/ch2/s2-1.tex", "\\stub{Ще не написано.}\n")
    for mode in ("draft", "final"):
        r = text_checks.check_placeholders(ctx(repo, mode))
        assert r.status == "fail" and r.findings[0].file.endswith("s2-1.tex") and r.findings[0].line == 4


def test_placeholder_in_comment_is_ignored(repo):
    append(repo, "my_thesis/chapters/ch2/s2-1.tex", "% TODO later \\stub{x}\n")
    assert text_checks.check_placeholders(ctx(repo, "final")).status == "pass"


# ---------------------------------------------------------------------------------------------
# C04 structure
# ---------------------------------------------------------------------------------------------
def test_declaration_text_must_match_form(repo):
    edit(repo, "my_thesis/front/declaration.tex", "не містить академічного плагіату",
         "не містить плагіату")
    (repo / "my_thesis/build/main.pdf").unlink(missing_ok=True)       # source fallback
    r = structure.check_structure(ctx(repo, "draft"))
    assert r.status == "fail" and "declaration" in messages(r).lower()


@pytest.mark.skipif(not TIMES.exists(), reason="Times New Roman not available for the fixture PDF")
def test_declaration_on_pdf_page_two(repo):
    make_pdf(repo / "my_thesis/build/main.pdf", page2=DECLARATION.replace("самостійно", "колективно"))
    r = structure.check_structure(ctx(repo, "draft"))
    assert r.status == "fail" and "page 2" in messages(r)


def test_declaration_gender_variants_allowed():
    form = structure.declaration_ok
    fem = DECLARATION.replace("надавав", "надавала").replace("одержував", "одержувала").replace(
        "ознайомлений", "ознайомлена")
    assert form("ЗАПЕВНЕННЯ " + DECLARATION) and form("ЗАПЕВНЕННЯ " + fem)
    assert not form("ЗАПЕВНЕННЯ " + DECLARATION.replace("фабрикації, ", ""))


def test_intro_component_missing_is_expected_and_order_fails(repo):
    edit(repo, "my_thesis/chapters/intro.tex", "\\textbf{Особистий внесок здобувача.}", "")
    r = structure.check_structure(ctx(repo, "draft"))
    assert r.status == "warn" and "Особистий внесок здобувача" in messages(r)
    assert structure.check_structure(ctx(repo, "final")).status == "fail"


def test_intro_components_out_of_order_fail(repo):
    p = repo / "my_thesis/chapters/intro.tex"
    t = p.read_text(encoding="utf-8")
    t = t.replace("\\textbf{Актуальність теми.}", "@@A@@").replace("\\textbf{Публікації.}", "\\textbf{Актуальність теми.}")
    p.write_text(t.replace("@@A@@", "\\textbf{Публікації.}"), encoding="utf-8")
    r = structure.check_structure(ctx(repo, "draft"))
    assert r.status == "fail" and "order" in messages(r)


def test_tasks_must_equal_conclusion_items(repo):
    edit(repo, "my_thesis/chapters/conclusions.tex", "  \\item Розроблено прототип.\n",
         "  \\item Розроблено прототип.\n  \\item Зайвий пункт.\n")
    r = structure.check_structure(ctx(repo, "draft"))
    assert r.status == "fail" and "conclusion" in messages(r).lower()


def test_intro_tasks_counted_after_the_new_lead(repo):
    """D51 item 6: aim and tasks are separate paragraphs; the tasks follow «Завдання дослідження»."""
    edit(repo, "my_thesis/specs/sections.yaml", '      - {n: 2, heading: "Мета і завдання дослідження"}\n',
         '      - {n: 2, heading: "Мета дослідження"}\n      - {n: 2, heading: "Завдання дослідження"}\n')
    edit(repo, "my_thesis/chapters/intro.tex",
         "\\textbf{Мета і завдання дослідження.} Мета~– обґрунтувати модель пояснень. Завдання:\n",
         "\\textbf{Мета дослідження}~– обґрунтувати модель пояснень.\n\n\\textbf{Завдання дослідження}:\n")
    assert "tasks" not in messages(structure.check_structure(ctx(repo, "draft")))
    edit(repo, "my_thesis/chapters/intro.tex", "  \\item розробити прототип.\n",
         "  \\item розробити прототип;\n  \\item зайве завдання.\n")
    r = structure.check_structure(ctx(repo, "draft"))
    assert r.status == "fail" and "Вступ lists 3 tasks" in messages(r)


def test_chapter_must_end_with_conclusions(repo):
    edit(repo, "my_thesis/chapters/ch2/ch2.tex", "\\input{chapters/ch2/conclusions}\n", "")
    r = structure.check_structure(ctx(repo, "draft"))
    assert r.status == "fail" and "Висновки до розділу" in messages(r)


def test_heading_sequence_from_toc(repo):
    p = repo / "my_thesis/build/main.toc"
    lines = p.read_text(encoding="utf-8").splitlines(keepends=True)
    concl = [ln for ln in lines if "{Висновки}" in ln][0]
    lines.remove(concl)
    lines.insert(2, concl)                                           # ВИСНОВКИ before ВСТУП
    p.write_text("".join(lines), encoding="utf-8")
    r = structure.check_structure(ctx(repo, "draft"))
    assert r.status == "fail" and "heading sequence" in messages(r)


# ---------------------------------------------------------------------------------------------
# C05 numbers
# ---------------------------------------------------------------------------------------------
@pytest.mark.parametrize("ok", [
    "учнів 7–9 класів", "у 7-му класі", "у 2021–2026 рр.", "Закон № 4742-IX", "наказ №~1556-р",
    "Регламент (ЄС) 2016/679", "очікуваний результат 9 ІФО 1.2.3-1", "пояснення E0–E5 і твердження C11",
    "[див. с.~23–37]", "27.11.2026", "\\stub{компоненти 1–13}", "\\cite[с.~5]{a2020}", "\\ref{sec:1-1}",
    "\\TestCount~тестів", "% 42 у коментарі",
])
def test_number_allowlist(ok):
    assert text_checks.literal_numbers(ok + "\n", "x.tex") == []


@pytest.mark.parametrize("bad", ["пройдено 412 тестів", "3 розділи", "частка 0,95", "95\\% учнів"])
def test_literal_numbers_flagged(bad):
    found = text_checks.literal_numbers(bad + "\n", "x.tex")
    assert found and found[0].level == "expected" and found[0].line == 1


def test_numbers_check_scope(repo):
    append(repo, "my_thesis/chapters/ch1/s1-1.tex", "Оцінено 12 завдань.\n")   # not a summary section
    assert meta.check_numbers(ctx(repo, "final")).status == "pass"
    append(repo, "my_thesis/chapters/conclusions.tex", "Оцінено 12 завдань.\n")
    assert meta.check_numbers(ctx(repo, "draft")).status == "warn"
    assert meta.check_numbers(ctx(repo, "final")).status == "fail"


def test_macro_drift_fails(repo, monkeypatch):
    import gen_macros
    monkeypatch.setattr(gen_macros, "collect", lambda root, test_count=None: [("TestCount", "5", "s")])
    monkeypatch.setattr(gen_macros, "HEADER", "% ЗГЕНЕРОВАНО (fixture).\n")
    (repo / "my_thesis/generated/macros.tex").write_text(
        gen_macros.render(gen_macros.collect(repo)), encoding="utf-8")
    assert meta.check_numbers(ctx(repo, "draft", run_producers=True)).status in ("pass", "warn")
    monkeypatch.setattr(gen_macros, "collect", lambda root, test_count=None: [("TestCount", "6", "s")])
    r = meta.check_numbers(ctx(repo, "draft", run_producers=True))
    assert r.status == "fail" and "TestCount" in messages(r)


# ---------------------------------------------------------------------------------------------
# C06 typography
# ---------------------------------------------------------------------------------------------
@pytest.mark.parametrize("bad, what", [
    ('Слово "лапки" тут.', "straight quote"),
    ("Процeс навчання.", "homoglyph"),                 # Latin e
    ("Модель (~див. нижче).", "(~"),
    ("Мета --- пояснити.", "---"),
    ("Мета — пояснити.", "em dash"),
    ("Мета -- пояснити.", "--"),
    ("Модель учня \\cite{a2020}.", "\\cite"),
    ("Значення 0.95 тут.", "decimal point"),
    ("Частка 95 \\% тут.", "\\%"),
    ("Об'єкт дослідження.", "apostrophe"),
    ("Два  пробіли.", "double space"),
    ("Модель байєсівського відстеження.", "байєсівськ"),
])
def test_typography_rules(bad, what):
    found = text_checks.typography_findings(bad + "\n", "x.tex")
    assert any(what in f.message for f in found), [f.message for f in found]


def test_typography_clean_text():
    good = ("Мета~– пояснити «рішення» системи~\\cite{a2020}; об’єкт~– навчання, частка 95\\%, значення 0,95 "
            "(див. підрозділ~2.3, версія Python 3.12). Ряд $0.5$ у формулі й \\texttt{a.b} у коді.\n"
            "  Відступ на початку рядка.\n"
            "\\setstretch{1.15}\\begin{minipage}[t]{0.52\\textwidth}\\vspace{0.5em}\\rule{4.5cm}{0.4pt}\n")
    assert text_checks.typography_findings(good, "x.tex") == []


def test_typography_skips_verbatim_system_output():
    """\\sysout{…} quotes the app's own text verbatim (its UI strings use «—»); prose outside is still checked."""
    text = "Пояснення: \\sysout{розв’язано — 2, не розв’язано — 0.} Мета — пояснити.\n"
    found = [f.message for f in text_checks.typography_findings(text, "x.tex")]
    assert sum("em dash" in m for m in found) == 1, found


def test_typography_flags_sentence_glued_to_src_comment():
    """A missing line break after «% src: key#row» hides the next sentence inside the comment (s3-1 draft)."""
    text = ("Перше речення~\\cite{a2020}. % src: a2020#17Друге речення не потрапить у PDF.\n"
            "Третє~\\cite{b2021}. % src: a2020#3; b2021#2–4\n")
    found = [f for f in text_checks.typography_findings(text, "x.tex") if "% src" in f.message]
    assert [f.line for f in found] == [1], [f.message for f in found]


def test_typography_check_levels(repo):
    append(repo, "my_thesis/chapters/ch2/s2-1.tex", "Мета — пояснити.\n")
    assert text_checks.check_typography(ctx(repo, "draft")).status == "warn"
    assert text_checks.check_typography(ctx(repo, "final")).status == "fail"


# ---------------------------------------------------------------------------------------------
# C07 figures and tables
# ---------------------------------------------------------------------------------------------
def test_unreferenced_float_and_missing_caption(repo):
    edit(repo, "my_thesis/chapters/ch1/s1-1.tex", "на рис.~\\ref{fig:scheme}", "на схемі")
    r = structure.check_floats(ctx(repo, "draft"))
    assert r.status == "warn" and "fig:scheme" in messages(r)
    edit(repo, "my_thesis/chapters/ch1/s1-1.tex", "\\caption{Параметри моделі}", "")
    assert "caption" in messages(structure.check_floats(ctx(repo, "final")))


def test_borrowed_figure_must_cite(repo):
    edit(repo, "my_thesis/chapters/ch1/s1-1.tex", "\\caption{Схема оновлення оцінки}",
         "\\caption{Схема оновлення оцінки (адаптовано з роботи Корбетта)}")
    r = structure.check_floats(ctx(repo, "final"))
    assert r.status == "fail" and "source" in messages(r)
    edit(repo, "my_thesis/chapters/ch1/s1-1.tex", "роботи Корбетта)", "~\\cite{alpha2020})")
    assert structure.check_floats(ctx(repo, "final")).status == "pass"


# Style rules of D51/D56/D57 (item 11, 12, 18): until the generators (T6b) and the hand-written tables (T7)
# are converted they are `expected`: a warning in draft mode, a failure in final mode.
def _float_levels(repo, mode):
    r = structure.check_floats(ctx(repo, mode))
    return r.status, messages(r)


def test_figure_without_centering_is_expected(repo):
    edit(repo, "my_thesis/chapters/ch1/s1-1.tex", "  \\centering\n  \\fbox{Схема}", "  \\fbox{Схема}")
    status, msg = _float_levels(repo, "draft")
    assert status == "warn" and "\\centering" in msg
    assert _float_levels(repo, "final")[0] == "fail"


def test_table_float_is_expected(repo):
    append(repo, "my_thesis/chapters/ch1/s1-1.tex",
           "\nДив. табл.~\\ref{tab:float}.\n\n\\begin{table}[htb]\n  \\centering\n  \\caption{Плаваюча}\\label{tab:float}\n"
           "  \\begin{tabular}{|l|}\\hline \\thd{Поле}\\\\ \\hline а\\\\ \\hline\\end{tabular}\n\\end{table}\n")
    status, msg = _float_levels(repo, "draft")
    assert status == "warn" and "longtable" in msg
    assert _float_levels(repo, "final")[0] == "fail"


@pytest.mark.parametrize("placement, ok", [("[htb]", True), ("", True), ("[H]", False), ("[!htb]", False),
                                           ("[htbp]", False), ("[t]", False)])
def test_figure_placement_must_be_htb_or_none(repo, placement, ok):
    edit(repo, "my_thesis/chapters/ch1/s1-1.tex", "\\begin{figure}[htb]", "\\begin{figure}" + placement)
    status, msg = _float_levels(repo, "final")
    if ok:
        assert status == "pass", msg
    else:
        assert status == "fail" and "placement" in msg
        assert _float_levels(repo, "draft")[0] == "warn"


@pytest.mark.parametrize("old, new", [
    ("\\thd{Параметр} & \\thd{Значення} \\\\ \\hline\n  \\endfirsthead",
     "Параметр & \\thd{Значення} \\\\ \\hline\n  \\endfirsthead"),
    ("\\thd{Параметр} & \\thd{Значення} \\\\ \\hline\n  \\endhead",
     "\\thd{Параметр} & \\textbf{Значення} \\\\ \\hline\n  \\endhead"),
])
def test_head_cell_without_thd_is_expected(repo, old, new):
    edit(repo, "my_thesis/chapters/ch1/s1-1.tex", old, new)
    status, msg = _float_levels(repo, "draft")
    assert status == "warn" and "\\thd" in msg
    assert _float_levels(repo, "final")[0] == "fail"


def test_head_cells_with_thd_in_multicolumn_pass(repo):
    edit(repo, "my_thesis/chapters/ch1/s1-1.tex", "\\thd{Параметр} & \\thd{Значення} \\\\ \\hline\n  \\endfirsthead",
         "\\multicolumn{1}{|c|}{\\thd{Параметр}} & {} \\\\ \\hline\n  \\endfirsthead")
    assert _float_levels(repo, "final")[0] == "pass"


def test_head_row_of_a_tabular_in_a_table_float_needs_thd(repo):
    append(repo, "my_thesis/chapters/ch1/s1-1.tex",
           "\nДив. табл.~\\ref{tab:float}.\n\n\\begin{table}[htb]\n  \\centering\n  \\caption{Плаваюча}\\label{tab:float}\n"
           "  \\begin{tabular}{|l|l|}\\hline Поле & \\thd{Тип}\\\\ \\hline а & б\\\\ \\hline\\end{tabular}\n"
           "\\end{table}\n")
    msg = _float_levels(repo, "draft")[1]
    assert "\\thd" in msg and "Поле" in msg


def test_layout_tabular_outside_tables_is_not_a_table(repo):
    append(repo, "my_thesis/chapters/ch1/s1-1.tex",
           "\n\\begin{tabular}{ll} Підпис & дата \\end{tabular}\n")
    assert _float_levels(repo, "final")[0] == "pass"


# ---------------------------------------------------------------------------------------------
# C08 appendices
# ---------------------------------------------------------------------------------------------
def test_appendix_letters_follow_d14():
    assert structure.APPENDIX_LETTERS[:9] == list("АБВГДЕЖЗИ")
    assert not set("ҐЄІЇЙОЧЬ") & set(structure.APPENDIX_LETTERS)
    assert len(structure.APPENDIX_LETTERS) == 25


@pytest.mark.parametrize("letter", ["В", "Є"])
def test_wrong_appendix_letter_fails(repo, letter):
    edit(repo, "my_thesis/build/main.aux", "\\newlabel{app:b}{{Б}", "\\newlabel{app:b}{{" + letter + "}")
    for mode in ("draft", "final"):
        r = structure.check_appendices(ctx(repo, mode))
        assert r.status == "fail" and "app:b" in messages(r)


def test_appendix_references(repo):
    edit(repo, "my_thesis/chapters/ch1/s1-1.tex", " (див. також додаток~\\ref{app:b})", "")
    edit(repo, "my_thesis/generated/ai_use_intro.tex", " (додаток~\\ref{app:b})", "")
    r = structure.check_appendices(ctx(repo, "draft"))
    assert r.status == "warn" and "app:b" in messages(r)
    append(repo, "my_thesis/chapters/ch2/s2-1.tex", "Див. додаток~\\ref{app:zz}.\n")
    assert structure.check_appendices(ctx(repo, "draft")).status == "fail"


def test_appendix_order_of_first_reference(repo):
    edit(repo, "my_thesis/chapters/intro.tex", "(додаток~\\ref{app:a})", "(додаток~\\ref{app:b})")
    edit(repo, "my_thesis/chapters/ch1/s1-1.tex", "додаток~\\ref{app:b}", "додаток~\\ref{app:a}")
    r = structure.check_appendices(ctx(repo, "final"))
    assert r.status == "fail" and "order" in messages(r)


# ---------------------------------------------------------------------------------------------
# C09 abbreviations
# ---------------------------------------------------------------------------------------------
def test_abbreviation_used_twice_must_be_listed(repo):
    append(repo, "my_thesis/chapters/ch2/s2-1.tex", "Програма НУШ і стандарт НУШ.\n")
    r = structure.check_abbreviations(ctx(repo, "draft"))
    assert r.status == "warn" and "НУШ" in messages(r)
    assert structure.check_abbreviations(ctx(repo, "final")).status == "fail"


def test_listed_abbreviation_must_be_used(repo):
    append(repo, "my_thesis/front/abbreviations.tex", "\n\\noindent ЗЗСО~– заклад загальної середньої освіти.\n")
    r = structure.check_abbreviations(ctx(repo, "final"))
    assert r.status == "fail" and "ЗЗСО" in messages(r)


def test_identifiers_and_roman_numerals_are_not_abbreviations(repo):
    append(repo, "my_thesis/chapters/ch2/s2-1.tex", "Пояснення E1 і E2, XXI ст., закон 4742-IX, ДІ ДІ.\n")
    r = structure.check_abbreviations(ctx(repo, "final"))
    assert "XXI" not in messages(r) and "IX" not in messages(r) and "ДІ" in messages(r)


def test_identifier_with_number_and_model_versions_are_not_abbreviations(repo):
    # glossary § 1.1 item 6: RQ-01…RQ-13 are designations; «GPT-4», «GPT-3.5» are model names
    append(repo, "my_thesis/chapters/ch2/s2-1.tex", "Вимоги RQ-01, RQ-02 і RQ-13; моделі GPT-4 і GPT-3.5.\n")
    r = structure.check_abbreviations(ctx(repo, "final"))
    assert "RQ" not in messages(r) and "GPT" not in messages(r)


def test_compound_and_unhyphenated_identifiers_are_not_abbreviations(repo):
    # glossary § 1.1 item 6, also for record IDs «CHG-R3-P6-05», «CH-R1-01», scenario IDs «SC01», «SC05–SC07»
    # and an elided ID «TT-…» (any number); a real abbreviation next to them is still counted
    append(repo, "my_thesis/chapters/ch2/s2-1.tex",
           "Зміни CHG-R3-P6-05 і CHG-R2-P1-01; рядки CH-R1-01…CH-R1-07; сценарії SC01, SC05–SC07; "
           "твердження TT-… і TT-…; IQR та IQR.\n")
    r = structure.check_abbreviations(ctx(repo, "final"))
    assert not any(x in messages(r) for x in ("«CHG»", "«CH»", "«SC»", "«TT»")), messages(r)
    assert "«IQR»" in messages(r)


def test_standard_code_ifo_is_not_an_abbreviation(repo):
    # glossary § 1.1 item 7: «9 ІФО x.y.z-n» is a code of the Standard, not expanded
    append(repo, "my_thesis/chapters/ch2/s2-1.tex", "Результати 9 ІФО 1.3.1-6 і 9 ІФО 2.1.2-1. ІФО, ІФО.\n"
           "Код результату «9~ІФО~…» і ще раз «9 ІФО …».\n")      # «…» stands for any code of the Standard
    r = structure.check_abbreviations(ctx(repo, "final"))
    assert any("«ІФО» is used 2 times" in f.message for f in r.findings), messages(r)


def test_capitals_inside_a_product_name_are_not_abbreviations(repo):
    # «SQLite»: the backtracked «SQ» (before «L») is part of a word, not an abbreviation
    append(repo, "my_thesis/chapters/ch2/s2-1.tex", "База SQLite і знову SQLite; мова JavaScript двічі: JavaScript.\n")
    r = structure.check_abbreviations(ctx(repo, "final"))
    assert not any(x in messages(r) for x in ("«SQ»", "«SQL»", "«JS»")), messages(r)


def test_code_identifiers_with_underscore_are_not_abbreviations(repo):
    # constants named in prose or tables: «ALMOST\_K», «STUCK\_N» are identifiers, not abbreviations
    append(repo, "my_thesis/chapters/ch2/s2-1.tex",
           "Сталі ALMOST\\_K = 1 і STUCK\\_N = 5; ще раз \\sysout{ALMOST\\_K} та STUCK\\_N.\n")
    r = structure.check_abbreviations(ctx(repo, "final"))
    assert not any(x in messages(r) for x in ("«ALMOST»", "«STUCK»")), messages(r)


def test_multiword_list_entry_is_matched_as_a_phrase(repo):
    # «CC BY» (a licence) is one listed entry: its second word «BY» is not a separate abbreviation,
    # and the entry counts as used; «CC BY-NC-ND» contains it
    append(repo, "my_thesis/front/abbreviations.tex",
           "\n\\noindent CC BY~– ліцензія Creative Commons «Зазначення авторства» (англ. Creative Commons Attribution)\\par\n")
    append(repo, "my_thesis/chapters/ch2/s2-1.tex", "Ліцензії CC BY 4.0 і CC BY-NC-ND 4.0; знову CC~BY.\n")
    r = structure.check_abbreviations(ctx(repo, "final"))
    assert "«BY»" not in messages(r) and "«CC BY» is listed but used" not in messages(r), messages(r)


def test_multiword_list_entry_covers_its_first_token(repo):
    append(repo, "my_thesis/front/abbreviations.tex",
           "\n\\noindent AI Act~– Регламент (ЄС) 2024/1689 про штучний інтелект\\par\n")
    append(repo, "my_thesis/chapters/ch2/s2-1.tex", "Норми AI Act і ще раз AI Act.\n")
    r = structure.check_abbreviations(ctx(repo, "final"))
    assert "«AI»" not in messages(r) and "AI Act" not in messages(r)


def test_identifier_family_in_list_counts_its_members(repo):
    append(repo, "my_thesis/front/abbreviations.tex", "\n\\noindent RQ-01–RQ-13~– вимоги до системи\\par\n")
    append(repo, "my_thesis/chapters/ch2/s2-1.tex", "Вимоги RQ-01 і RQ-02.\n")
    r = structure.check_abbreviations(ctx(repo, "final"))
    assert "RQ" not in messages(r)
    edit(repo, "my_thesis/chapters/ch2/s2-1.tex", "Вимоги RQ-01 і RQ-02.", "Вимога RQ-01.")
    r = structure.check_abbreviations(ctx(repo, "final"))
    assert "RQ-01–RQ-13" in messages(r)


# ---------------------------------------------------------------------------------------------
# C10 spelling
# ---------------------------------------------------------------------------------------------
def test_spelling_unknown_word(repo):
    append(repo, "my_thesis/chapters/ch2/s2-1.tex", "Абвгдщ.\n")
    r = spelling.check_spelling(ctx(repo, "draft", spell_dict=SPELL))
    assert r.status == "warn" and "абвгдщ" in messages(r).lower()
    assert spelling.check_spelling(ctx(repo, "final", spell_dict=SPELL)).status == "fail"
    (repo / "my_thesis/spell-whitelist.txt").write_text("# тест\nабвгдщ  # fixture word\n", encoding="utf-8")
    assert spelling.check_spelling(ctx(repo, "final", spell_dict=SPELL)).status == "pass"


def test_spelling_skips_without_dictionary(repo):
    r = spelling.check_spelling(ctx(repo, "final", spell_dict=repo / "missing"))
    assert r.status == "skip" and "dictionary" in r.reason


def test_spelling_ignores_latin_short_and_stub_words():
    words = spelling.words_of("Модель (XAI) і \\stub{Ббббб} та я.\n")
    assert [w for w, _ln in words] == ["Модель", "та"]


# ---------------------------------------------------------------------------------------------
# C11 PDF
# ---------------------------------------------------------------------------------------------
@pytest.mark.skipif(not TIMES.exists(), reason="Times New Roman not available for the fixture PDF")
def test_pdf_checks(repo):
    assert build_checks.check_pdf(ctx(repo, "final")).status == "pass"
    make_pdf(repo / "my_thesis/build/main.pdf", xmp=None)
    r = build_checks.check_pdf(ctx(repo, "draft"))
    assert r.status == "fail" and "pdfaid" in messages(r)
    make_pdf(repo / "my_thesis/build/main.pdf")
    (repo / "my_thesis/Харченко_Ім-25_КР_2026.pdf").unlink()
    assert "Харченко_Ім-25_КР_2026.pdf" in messages(build_checks.check_pdf(ctx(repo, "draft")))
    (repo / "my_thesis/build/main.pdf").unlink()
    assert build_checks.check_pdf(ctx(repo, "draft")).status == "fail"


def test_replacement_character_in_text_layer_fails(repo, monkeypatch):
    if not TIMES.exists():
        pytest.skip("no font")
    real = build_checks.page_texts
    monkeypatch.setattr(build_checks, "page_texts", lambda pdf: real(pdf)[:5] + ["abc�"] + real(pdf)[6:])
    r = build_checks.check_pdf(ctx(repo, "draft"))
    assert r.status == "fail" and "U+FFFD" in messages(r)


def test_verapdf_result_is_used(repo, monkeypatch):
    if not TIMES.exists():
        pytest.skip("no font")
    monkeypatch.setattr(build_checks, "run_verapdf", lambda pdf, exe: (False, "FAIL x 2b"))
    r = build_checks.check_pdf(ctx(repo, "draft", verapdf="fake.bat"))
    assert r.status == "fail" and "veraPDF" in messages(r)


# ---------------------------------------------------------------------------------------------
# C12 page budget
# ---------------------------------------------------------------------------------------------
def test_page_budget_levels(repo):
    # the main-text total (REG-16 «як правило») only warns; section budgets are expected (fail in final)
    edit(repo, "my_thesis/build/main.aux", "{kdpumainpages@totc}{5}", "{kdpumainpages@totc}{9}")
    for mode in ("draft", "final"):
        r = structure.check_pages(ctx(repo, mode))
        assert r.status == "warn" and "main text" in messages(r)
    edit(repo, "my_thesis/build/main.aux", "\\newlabel{sec:ch1-concl}{{1.1}{6}", "\\newlabel{sec:ch1-concl}{{1.1}{9}")
    assert structure.check_pages(ctx(repo, "draft")).status == "warn"
    r = structure.check_pages(ctx(repo, "final"))
    assert r.status == "fail" and "s1-1" in [f.message.split(":")[0] for f in r.findings if f.level == "fail"]


def test_front_matter_unit_over_its_page_limit(repo):
    # review F1 (2026-12-02): a one-page front unit (the анотація) that spills onto a second page must be reported;
    # its span runs to the next unit with a label in main.aux, with no ±1 tolerance
    assert structure.check_pages(ctx(repo, "final")).status == "pass"
    edit(repo, "my_thesis/build/main.aux", "\\newlabel{sec:declaration}{{}{2}", "\\newlabel{sec:declaration}{{}{1}")
    r = structure.check_pages(ctx(repo, "draft"))
    assert r.status == "warn" and "declaration: 2 pages, budget 1–1" in messages(r)
    r = structure.check_pages(ctx(repo, "final"))
    assert r.status == "fail" and "declaration" in [f.message.split(":")[0] for f in r.findings if f.level == "fail"]


# ---------------------------------------------------------------------------------------------
# C13 self-reuse
# ---------------------------------------------------------------------------------------------
def test_reuse_flag_requires_citing_a_and_b(repo):
    edit(repo, "my_thesis/chapters/ch1/s1-1.tex", "~\\cite{kharchenko2026,kharchenko2026b}", "~\\cite{kharchenko2026}")
    r = sources.check_selfreuse(ctx(repo, "draft"))
    assert r.status == "warn" and "kharchenko2026b" in messages(r) and "s1-1" in messages(r)
    assert sources.check_selfreuse(ctx(repo, "final")).status == "fail"


def test_reuse_paragraphs_in_intro(repo):
    edit(repo, "my_thesis/chapters/intro.tex", "\\textbf{Використання власних раніше опублікованих результатів.}", "")
    r = sources.check_selfreuse(ctx(repo, "final"))
    assert r.status == "fail" and "Використання власних раніше опублікованих результатів" in messages(r)


# ---------------------------------------------------------------------------------------------
# C14 AI disclosure
# ---------------------------------------------------------------------------------------------
def test_ai_log_must_be_non_empty_and_valid(repo):
    log = repo / "docs/logs/ai-use/main.jsonl"
    append(repo, "docs/logs/ai-use/main.jsonl", "{not json\n")
    r = meta.check_ai(ctx(repo, "draft"))
    assert r.status == "fail" and "main.jsonl:2" in " ".join(f.where() for f in r.findings)
    log.write_text("", encoding="utf-8")
    assert meta.check_ai(ctx(repo, "draft")).status == "fail"


def test_ai_generated_files_present_and_input(repo):
    (repo / "my_thesis/generated/ai_use_appendix.tex").unlink()
    r = meta.check_ai(ctx(repo, "draft"))
    assert r.status == "warn" and "ai_use_appendix" in messages(r)
    assert meta.check_ai(ctx(repo, "final")).status == "fail"


def test_ai_unapproved_entries_warn_in_draft_fail_in_final(repo):
    """Every log entry needs the author's approval (docs/logs/ai-use-approvals.jsonl, author_review.py)."""
    (repo / "docs/logs/ai-use-approvals.jsonl").unlink()
    r = meta.check_ai(ctx(repo, "draft"))
    assert r.status == "warn"
    assert "1 of 1 entries not yet approved by the author" in messages(r)
    assert "author_review.py status" in messages(r)
    assert meta.check_ai(ctx(repo, "final")).status == "fail"


def test_ai_approved_entries_pass_and_an_edit_voids_the_approval(repo):
    assert meta.check_ai(ctx(repo, "final")).status == "pass"      # the fixture's only entry is approved
    edit(repo, "docs/logs/ai-use/main.jsonl", '"inputs": "i"', '"inputs": "i (змінено)"')
    r = meta.check_ai(ctx(repo, "final"))
    assert r.status == "fail" and "not yet approved by the author" in messages(r)
    assert meta.check_ai(ctx(repo, "draft")).status == "warn"


def test_ai_generated_file_must_be_input(repo):
    edit(repo, "my_thesis/chapters/intro.tex", "\\input{generated/ai_use_intro}", "Текст написано вручну.")
    r = meta.check_ai(ctx(repo, "final"))
    assert r.status == "fail" and "ai_use_intro" in messages(r)


# ---------------------------------------------------------------------------------------------
# C15 traceability and C16 overlap
# ---------------------------------------------------------------------------------------------
def test_traceability_skips_without_specs(repo):
    assert meta.check_traceability(ctx(repo)).status == "skip"


def test_traceability_reports_claims_problems_and_missing_labels(repo, monkeypatch):
    (repo / "docs/specs").mkdir(parents=True)
    (repo / "docs/specs/traceability.csv").write_text("x\n", encoding="utf-8")
    monkeypatch.setattr(meta, "claims_problems", lambda root: ["C3: ledger wording differs from CSV"])
    r = meta.check_traceability(ctx(repo, "draft"))
    assert r.status == "fail" and "C3" in messages(r)
    monkeypatch.setattr(meta, "claims_problems", lambda root: [])
    edit(repo, "my_thesis/build/main.aux", "\\newlabel{tab:params}", "\\newlabel{tab:other}")
    r = meta.check_traceability(ctx(repo, "draft"))
    assert r.status == "warn" and "tab:params" in messages(r)
    assert meta.check_traceability(ctx(repo, "final")).status == "fail"


def test_overlap_not_implemented_warns(repo):
    r = meta.check_overlap(ctx(repo, "final"))
    assert r.status == "warn" and "not implemented" in messages(r)


# ---------------------------------------------------------------------------------------------
# C17 forbidden phrases
# ---------------------------------------------------------------------------------------------
def test_forbidden_error_fails_in_draft(repo):
    append(repo, "my_thesis/chapters/ch2/s2-1.tex", "Модель уперше пояснює рішення.\n")
    r = text_checks.check_forbidden(ctx(repo, "draft"))
    assert r.status == "fail" and "FP-01" in messages(r)
    assert r.findings[0].file.endswith("s2-1.tex") and r.findings[0].line == 4


def test_forbidden_exempt_if_cited_downgrades(repo):
    append(repo, "my_thesis/chapters/ch2/s2-1.tex", "Доведено ефективність зворотного зв’язку~\\cite{alpha2020}.\n")
    r = text_checks.check_forbidden(ctx(repo, "final"))
    assert r.status == "warn" and "FP-02" in messages(r)


def test_forbidden_require_near_and_scope(repo):
    append(repo, "my_thesis/chapters/conclusions.tex", "\nОцінки експертів узгоджені.\n")
    assert "FP-09" in messages(text_checks.check_forbidden(ctx(repo, "draft")))
    edit(repo, "my_thesis/chapters/conclusions.tex", "Оцінки експертів", "Оцінки симульованих експертів (LLM)")
    assert text_checks.check_forbidden(ctx(repo, "draft")).status == "pass"
    append(repo, "my_thesis/chapters/ch2/s2-1.tex", "Оцінки експертів узгоджені.\n")   # FP-09 out of scope
    assert text_checks.check_forbidden(ctx(repo, "draft")).status == "pass"


def test_forbidden_exempt_section_and_warn_level(repo):
    append(repo, "my_thesis/chapters/ch2/s2-1.tex", "Незалежні експерти не залучалися.\n")
    r = text_checks.check_forbidden(ctx(repo, "final"))
    assert r.status == "warn" and "FP-10" in messages(r)
    append(repo, "my_thesis/chapters/ch1/s1-1.tex", "Це доведено тестами.\n")
    r = text_checks.check_forbidden(ctx(repo, "draft"))
    assert "FP-19" in messages(r) and "FP-10" in messages(r) and r.status == "warn"


def test_forbidden_expected_level_warns_in_draft_and_fails_in_final(repo):
    """FP-27 (D51: no reference to the private repository): level «expected» like the other checks."""
    edit(repo, "my_thesis/specs/sections.yaml", "    - {id: FP-19,",
         "    - {id: FP-27, type: regex, pattern: 'коміт\\w*', level: expected, why: \"no private repository\"}\n"
         "    - {id: FP-19,")
    append(repo, "my_thesis/chapters/ch2/s2-1.tex", "Протокол зафіксовано в коміті.\n")
    r = text_checks.check_forbidden(ctx(repo, "draft"))
    assert r.status == "warn" and "FP-27" in messages(r)
    assert text_checks.check_forbidden(ctx(repo, "final")).status == "fail"


def test_section_specific_forbidden_percent(repo):
    append(repo, "my_thesis/chapters/intro.tex", "Частка становить 95\\% учнів.\n")
    r = text_checks.check_forbidden(ctx(repo, "draft"))
    assert r.status == "fail" and "intro#1" in messages(r)


def test_ledger_forbidden_wording(repo):
    (repo / "docs/specs").mkdir(parents=True, exist_ok=True)
    (repo / "docs/specs/claims-ledger.md").write_text(
        "### C1 — x\n\n- **Claim (UA):** x\n- **Forbidden wordings (UA):**\n  - модель учня валідовано\n"
        "- **Thesis labels:** sec:1-1, app:b\n", encoding="utf-8")
    append(repo, "my_thesis/chapters/ch2/s2-1.tex", "Модель учня валідовано.\n")      # not in C1's labels
    assert text_checks.check_forbidden(ctx(repo, "draft")).status == "pass"
    append(repo, "my_thesis/chapters/ch1/s1-1.tex", "Модель учня валідовано.\n")
    r = text_checks.check_forbidden(ctx(repo, "draft"))
    assert r.status == "fail" and "C1" in messages(r)


# ---------------------------------------------------------------------------------------------
# CLI and report
# ---------------------------------------------------------------------------------------------
needs_font = pytest.mark.skipif(not TIMES.exists(), reason="Times New Roman not available for the fixture PDF")


def _cli(repo, tmp_path, *extra):
    report, js = tmp_path / "report.md", tmp_path / "report.json"
    code = check_thesis.main(["--root", str(repo), "--no-build", "--no-producers", "--no-verapdf",
                              "--spell-dict", str(SPELL),
                              "--report", str(report), "--json", str(js), *extra])
    return code, report, js


@needs_font
def test_cli_exit_codes_and_reports(repo, tmp_path):
    code, report, js = _cli(repo, tmp_path, "--mode", "draft")
    assert code == 0
    data = json.loads(js.read_text(encoding="utf-8"))
    assert data["mode"] == "draft" and data["exit_code"] == 0 and len(data["checks"]) == 17
    text = report.read_text(encoding="utf-8")
    assert "C17" in text and "Forbidden phrases" in text
    append(repo, "my_thesis/chapters/ch2/s2-1.tex", "TODO ще ні\n")
    assert _cli(repo, tmp_path, "--mode", "draft")[0] == 0
    code, _r, js = _cli(repo, tmp_path, "--mode", "final")
    assert code == 1
    data = json.loads(js.read_text(encoding="utf-8"))
    c03 = [c for c in data["checks"] if c["id"] == "C03"][0]
    assert c03["status"] == "fail" and c03["findings"][0]["line"] == 4


def test_cli_section_runs_only_text_checks(repo, tmp_path):
    append(repo, "my_thesis/chapters/intro.tex", "Модель уперше пояснює.\n")
    code, _r, js = _cli(repo, tmp_path, "--mode", "draft", "--section", "s2-1")
    assert code == 0
    data = json.loads(js.read_text(encoding="utf-8"))
    status = {c["id"]: c["status"] for c in data["checks"]}
    assert status["C01"] == "skip" and status["C08"] == "skip" and status["C17"] == "pass"


@pytest.mark.parametrize("good", [
    "Див.~\cite[розд.~2.1]{miller2019} і розд. 3.3.",          # section locators (style guide § 6.1)
    "Табл.~2.1 і рис.~1.2 показують це.",
    "Див.~\\cite[розд.~1.2, 2.3]{miller2019} і с.~4198, 4.1 тут.",   # a list of locators
    "Моделі Claude~1.0 і Flask 3.1 тут.",                       # product versions
])
def test_decimal_point_allowed_in_locators_and_versions(good):
    found = text_checks.typography_findings(good + "\n", "x.tex")
    assert not any("decimal point" in f.message for f in found), [f.message for f in found]


def test_latin_abbreviations_made_of_roman_letters_are_counted(repo):
    # «LLM», «CDM», «MLC» consist of Roman-numeral letters but are not valid numerals
    append(repo, "my_thesis/chapters/ch2/s2-1.tex", "Модель LLM і ще раз LLM; століття XIV і XIX.\n")
    r = structure.check_abbreviations(ctx(repo, "final"))
    assert "LLM" in messages(r)
    assert "XIV" not in messages(r) and "XIX" not in messages(r)


def test_same_title_by_different_authors_is_not_a_duplicate(repo):
    # six model programmes share the official title «Модельна навчальна програма …» (lit-norm, 2026-11-29)
    entry = "\n@misc{{{k},\n  author = {{{a}}},\n  title = {{Модельна програма}},\n  year = {{2023}},\n}}\n"
    append(repo, "my_thesis/bib/main.bib", entry.format(k="ryv2023", a="Ривкінд, Й. Я.") + entry.format(k="mor2023", a="Морзе, Н. В."))
    assert "duplicate bib title" not in messages(sources.check_citations(ctx(repo, "draft")))
    append(repo, "my_thesis/bib/main.bib", entry.format(k="ryv2023a", a="Ривкінд, Й. Я."))
    assert "duplicate bib title" in messages(sources.check_citations(ctx(repo, "draft")))


# ---------------------------------------------------------------------------------------------
# Task 7 of docs/plans/2026-12-01-delphi-reporting-and-final-sections.md: C05 drift of every Delphi producer,
# C15 thesis-statement markers and the disclosure of deviations and interpretations, C04 keyword count
# ---------------------------------------------------------------------------------------------
PRODUCER = ROOT / "scripts" / "tests" / "fixtures" / "thesis" / "producers" / "fake_producer.py"
KEY_REL = "materials/delphi/bank/sentinels.private.json"


def _fake_producers(repo, names=("report_tex", "report_tables", "report_app")):
    d = repo / "scripts" / "delphi"
    d.mkdir(parents=True, exist_ok=True)
    for n in names:
        shutil.copy(PRODUCER, d / f"{n}.py")
    return d


def _calls(log):
    if not log.exists():
        return []
    return [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines() if x.strip()]


def test_drift_check_runs_all_delphi_producers(repo, monkeypatch, tmp_path):
    import gen_macros
    monkeypatch.setattr(gen_macros, "collect", lambda root, test_count=None: [("TestCount", "5", "s")])
    monkeypatch.setattr(gen_macros, "HEADER", "% ЗГЕНЕРОВАНО (fixture).\n")
    (repo / "my_thesis/generated/macros.tex").write_text(gen_macros.render(gen_macros.collect(repo)),
                                                         encoding="utf-8")
    log = tmp_path / "producers.log"
    monkeypatch.setenv("FAKE_PRODUCER_LOG", str(log))
    d = _fake_producers(repo)
    (d / "report_tex.out").write_text("\\newcommand{\\delphiX}{1}\n", encoding="utf-8")
    (repo / "my_thesis/generated/delphi_macros.tex").write_text("\\newcommand{\\delphiX}{1}\n", encoding="utf-8")
    # all three producers run; without the sentinel key no --key is passed
    r = meta.check_numbers(ctx(repo, "final", run_producers=True))
    assert r.status == "pass", messages(r)
    calls = _calls(log)
    assert {c[0] for c in calls} == {"report_tex.py", "report_tables.py", "report_app.py"}
    tables = next(c for c in calls if c[0] == "report_tables.py")
    app = next(c for c in calls if c[0] == "report_app.py")
    assert "--check" in tables and "--check" in app
    assert "--key" not in tables and "--key" not in app
    # review m12: a key file in the repository is NOT used unless the caller asks for it
    # (test_drift_check_passes_key_only_when_allowed)
    key = repo / KEY_REL
    key.parent.mkdir(parents=True, exist_ok=True)
    key.write_text("{}", encoding="utf-8")                          # a fixture key, never the real one
    log.unlink()
    assert meta.check_numbers(ctx(repo, "final", run_producers=True)).status == "pass"
    assert all("--key" not in c for c in _calls(log))
    # a non-zero exit of a producer is the failure «generated/delphi out of date», in both modes
    (d / "report_tables.exit").write_text("1", encoding="utf-8")
    r = meta.check_numbers(ctx(repo, "draft", run_producers=True))
    assert r.status == "fail" and "generated/delphi out of date" in messages(r) and "report_tables" in messages(r)
    (d / "report_tables.exit").unlink()
    (d / "report_app.exit").write_text("1", encoding="utf-8")
    r = meta.check_numbers(ctx(repo, "draft", run_producers=True))
    assert r.status == "fail" and "report_app" in messages(r)
    # a producer that does not exist yet is reported clearly, without crashing the check
    (d / "report_app.exit").unlink()
    (d / "report_app.py").unlink()
    r = meta.check_numbers(ctx(repo, "draft", run_producers=True))
    assert r.status == "warn" and "report_app.py" in messages(r) and "not found" in messages(r)
    assert meta.check_numbers(ctx(repo, "final", run_producers=True)).status == "fail"


TT_HEADER = "tt_id,targets,statement_uk,evidence,chg_ids_r2,chg_ids_r3,already_in_text\n"


def test_tt_marker_missing_is_expected_and_present_passes(repo):
    (repo / "docs/specs").mkdir(parents=True)
    (repo / "docs/specs/delphi-thesis-statements.csv").write_text(
        TT_HEADER + 'TT-2,sec:2-1,"Твердження, з комою",Project/app.py:1,CHG-R2-01,,no\n'   # all targets: M2
                    "F-P2-1,sec:2-1,Розкриття K5,spec §3,,,no\n", encoding="utf-8")
    r = meta.check_traceability(ctx(repo, "draft"))
    assert r.status == "warn" and "TT-2" in messages(r) and "F-P2-1" in messages(r)
    assert meta.check_traceability(ctx(repo, "final")).status == "fail"
    append(repo, "my_thesis/chapters/ch2/s2-1.tex", "% TT: TT-2\n")
    r = meta.check_traceability(ctx(repo, "final"))
    assert "TT-2" not in messages(r) and "F-P2-1" in messages(r)
    append(repo, "my_thesis/chapters/ch2/s2-1.tex", "Текст. % TT: F-P2-1\n")
    assert meta.check_traceability(ctx(repo, "final")).status == "pass"
    # a marker in a file that is not a target does not count; «TT-2» does not satisfy «TT-20»
    (repo / "docs/specs/delphi-thesis-statements.csv").write_text(
        TT_HEADER + "TT-20,sec:intro,Твердження,spec,,,no\n", encoding="utf-8")
    append(repo, "my_thesis/chapters/ch1/s1-1.tex", "% TT: TT-20\n")
    r = meta.check_traceability(ctx(repo, "final"))
    assert r.status == "fail" and "TT-20" in messages(r)
    # an unknown target label is a broken table: a failure in both modes
    (repo / "docs/specs/delphi-thesis-statements.csv").write_text(
        TT_HEADER + "TT-3,sec:9-9,Твердження,spec,,,no\n", encoding="utf-8")
    r = meta.check_traceability(ctx(repo, "draft"))
    assert r.status == "fail" and "sec:9-9" in messages(r)


def _delphi_records(repo, app_text):
    d = repo / "materials/delphi"
    d.mkdir(parents=True, exist_ok=True)
    (d / "deviations.md").write_text("# Deviations\n\n## DEV-01 Перше\n\n## DEV-02 Друге (див. DEV-01)\n",
                                     encoding="utf-8")
    (d / "run-log.md").write_text("# Run log\n\n- A-01: визначення.\n- A-02: ще.\n- A-03: і ще; A-OBS-1 не ID.\n"
                                  "Поправка A1 (не інтерпретація).\n", encoding="utf-8")
    append(repo, "my_thesis/specs/sections.yaml",
           '  - {label: "app:delphi", file: "my_thesis/appendices/app-delphi.tex", first_ref: "sec:2-1"}\n')
    (repo / "my_thesis/appendices/app-delphi.tex").write_text(app_text, encoding="utf-8")


def test_deviation_not_disclosed_is_expected(repo):
    _delphi_records(repo, "Відхилення DEV-01 і DEV-02; інтерпретації A-01\\,…\\,A-03.\n")
    assert meta.check_traceability(ctx(repo, "final")).status == "pass"
    (repo / "my_thesis/appendices/app-delphi.tex").write_text(
        "Відхилення DEV-01. % DEV-02 лише в коментарі\nІнтерпретації A-01--A-02.\n", encoding="utf-8")
    r = meta.check_traceability(ctx(repo, "draft"))
    assert r.status == "warn" and "DEV-02" in messages(r) and "A-03" in messages(r)
    assert "DEV-01" not in messages(r) and "A-01" not in messages(r) and "A-02" not in messages(r)
    assert meta.check_traceability(ctx(repo, "final")).status == "fail"
    (repo / "my_thesis/appendices/app-delphi.tex").write_text(
        "DEV-01, DEV-02, A-01, A-02 і A-03.\n", encoding="utf-8")
    assert meta.check_traceability(ctx(repo, "final")).status == "pass"
    (repo / "my_thesis/appendices/app-delphi.tex").unlink()
    r = meta.check_traceability(ctx(repo, "final"))
    assert r.status == "fail" and "app:delphi" in messages(r)


def test_keywords_count_out_of_range_is_expected(repo):
    edit(repo, "my_thesis/specs/sections.yaml", "sections:\n",
         'sections:\n  - {id: abstract-uk, file: "my_thesis/front/abstract-uk.tex", part: front, '
         'counts_in_main: false, labels: ["sec:abstract-uk"]}\n'
         '  - {id: abstract-en, file: "my_thesis/front/abstract-en.tex", part: front, '
         'counts_in_main: false, labels: ["sec:abstract-en"]}\n')
    uk, en = repo / "my_thesis/front/abstract-uk.tex", repo / "my_thesis/front/abstract-en.tex"
    uk.write_text("Текст.\n\n\\noindent\\textbf{Ключові слова:} один, два; три,\nчотири, п’ять, шість.\n",
                  encoding="utf-8")
    en.write_text("\\begin{otherlanguage}{english}\nText.\n\n\\noindent\\textbf{Keywords:} a, b, c, d, e.\n"
                  "\\end{otherlanguage}\n", encoding="utf-8")
    assert structure.check_structure(ctx(repo, "final")).status == "pass"
    en.write_text("Text.\n\n\\textbf{Keywords:} a, b, c, d, e, f, g, h, i.\n", encoding="utf-8")
    r = structure.check_structure(ctx(repo, "draft"))
    assert r.status == "warn" and "abstract-en" in messages(r) and "9 keywords" in messages(r)
    assert structure.check_structure(ctx(repo, "final")).status == "fail"
    en.write_text("Text.\n\n\\textbf{Keywords:} a, b, c, d, e.\n", encoding="utf-8")
    uk.write_text("Текст.\n\n\\textbf{Ключові слова:} \\stub{5–8 ключових слів через кому.}\n", encoding="utf-8")
    r = structure.check_structure(ctx(repo, "final"))
    assert r.status == "fail" and "abstract-uk" in messages(r) and "0 keywords" in messages(r)
    uk.write_text("Текст без ключових слів.\n", encoding="utf-8")
    r = structure.check_structure(ctx(repo, "final"))
    assert r.status == "fail" and "Ключові слова" in messages(r)


# ---------------------------------------------------------------------------------------------
# Review docs/state/review-delphi-report.md (2026-12-02): M2, m1, m2, m3, m12
# ---------------------------------------------------------------------------------------------
def test_tt_marker_required_in_every_target(repo):
    (repo / "docs/specs").mkdir(parents=True)
    (repo / "docs/specs/delphi-thesis-statements.csv").write_text(
        TT_HEADER + "F-P2-1,sec:2-1;sec:1-1,Розкриття K5,spec,,,no\nTT-6,sec:2-1;app:a,Твердження,spec,,,no\n",
        encoding="utf-8")
    append(repo, "my_thesis/chapters/ch2/s2-1.tex", "% TT: F-P2-1, TT-6\n")
    r = meta.check_traceability(ctx(repo, "draft"))
    bad = [f.message for f in r.findings if f.level == "warn"]
    assert len(bad) == 2, bad
    assert any("F-P2-1" in m and "sec:1-1" in m and "sec:2-1" not in m for m in bad)
    assert any("TT-6" in m and "app:a" in m for m in bad)                       # appendix labels resolve
    append(repo, "my_thesis/chapters/ch1/s1-1.tex", "% TT: F-P2-1\n")
    append(repo, "my_thesis/appendices/app-a.tex", "% TT: TT-6\n")
    assert meta.check_traceability(ctx(repo, "final")).status == "pass"


def test_disclosure_range_needs_second_id():
    assert meta._disclosed("Тлумачення A-05 — 12 учасників", meta.INTERP_RX, "A") == {5}
    assert meta._disclosed("A-05 -- 12 і A-07–9", meta.INTERP_RX, "A") == {5, 7}
    assert meta._disclosed("A-01…A-27", meta.INTERP_RX, "A") == set(range(1, 28))
    assert meta._disclosed("A-01\\,\\ldots\\,A-03; A-05--A-06; A-08 – A-09", meta.INTERP_RX, "A") == \
        {1, 2, 3, 5, 6, 8, 9}
    assert meta._disclosed("DEV-01…DEV-03", meta.DEV_RX, "DEV") == {1, 2, 3}


def _abstract_unit(repo, text):
    edit(repo, "my_thesis/specs/sections.yaml", "sections:\n",
         'sections:\n  - {id: abstract-uk, file: "my_thesis/front/abstract-uk.tex", part: front, '
         'counts_in_main: false, labels: ["sec:abstract-uk"]}\n')
    (repo / "my_thesis/front/abstract-uk.tex").write_text(text, encoding="utf-8")


def test_keywords_bold_lead_with_colon_outside(repo):
    _abstract_unit(repo, "Текст.\n\n\\noindent\\textbf{Ключові слова}: один, два, три, чотири, п’ять.\n")
    assert structure.check_structure(ctx(repo, "final")).status == "pass"
    assert structure.keywords("\\textbf{Keywords}: a, b, c, d, e.", "Keywords") == ["a", "b", "c", "d", "e"]


def test_keywords_comma_inside_parentheses_is_one():
    kw = structure.keywords("\\textbf{Keywords:} explainable AI (XAI, interpretability); b, c [x, y], d, e.",
                            "Keywords")
    assert kw == ["explainable AI (XAI, interpretability)", "b", "c [x, y]", "d", "e"]


def test_keywords_stop_at_line_break():
    kw = structure.keywords("\\textbf{Ключові слова:} а, б, в, г, ґ.\\\\\nУДК 37, ще, щось\n", "Ключові слова")
    assert kw == ["а", "б", "в", "г", "ґ"]


def test_cyrillic_homoglyph_id_gets_a_hint(repo):
    _delphi_records(repo, "Відхилення DEV-01 і DEV-02; інтерпретації A-01, A-02 і \u0410-03.\n")   # Cyrillic А
    r = meta.check_traceability(ctx(repo, "draft"))
    assert r.status == "warn" and "A-03" in messages(r) and "Cyrillic" in messages(r)
    (repo / "docs/specs").mkdir(parents=True, exist_ok=True)
    (repo / "docs/specs/delphi-thesis-statements.csv").write_text(
        TT_HEADER + "TT-5,sec:2-1,Твердження,spec,,,no\n", encoding="utf-8")
    append(repo, "my_thesis/chapters/ch2/s2-1.tex", "% \u0422\u0422: \u0422\u0422-5\n")              # Cyrillic ТТ
    r = meta.check_traceability(ctx(repo, "draft"))
    tt = [f.message for f in r.findings if "TT-5" in f.message]
    assert tt and "Cyrillic" in tt[0]


def test_drift_check_passes_key_only_when_allowed(repo, monkeypatch, tmp_path):
    import gen_macros
    monkeypatch.setattr(gen_macros, "collect", lambda root, test_count=None: [("TestCount", "5", "s")])
    monkeypatch.setattr(gen_macros, "HEADER", "% ЗГЕНЕРОВАНО (fixture).\n")
    (repo / "my_thesis/generated/macros.tex").write_text(gen_macros.render(gen_macros.collect(repo)),
                                                         encoding="utf-8")
    log = tmp_path / "producers.log"
    monkeypatch.setenv("FAKE_PRODUCER_LOG", str(log))
    _fake_producers(repo, names=("report_tables", "report_app"))
    key = tmp_path / "fixture-key.json"                              # a fixture key, never the real one
    key.write_text("{}", encoding="utf-8")
    (repo / KEY_REL).parent.mkdir(parents=True, exist_ok=True)
    (repo / KEY_REL).write_text("{}", encoding="utf-8")
    # default: no --key, even though a key file sits at the conventional path
    assert meta.check_numbers(ctx(repo, "draft", run_producers=True)).status == "pass"
    assert all("--key" not in c for c in _calls(log))
    # explicit opt-in on the context: the path goes to report_app.py only
    log.unlink()
    c = ctx(repo, "draft", run_producers=True)
    c.sentinel_key = str(key)
    assert meta.check_numbers(c).status == "pass"
    calls = _calls(log)
    app = next(x for x in calls if x[0] == "report_app.py")
    assert app[app.index("--key") + 1] == str(key)
    assert "--key" not in next(x for x in calls if x[0] == "report_tables.py")
    # an opted-in key that does not exist is a failure, and report_app is not run with it
    c = ctx(repo, "draft", run_producers=True)
    c.sentinel_key = str(tmp_path / "absent.json")
    r = meta.check_numbers(c)
    assert r.status == "fail" and "sentinel key" in messages(r)
    # the CLI option of check_thesis.py reaches the drift check
    log.unlink()
    check_thesis.main(["--root", str(repo), "--no-build", "--no-verapdf", "--spell-dict", str(SPELL),
                       "--mode", "draft", "--report", str(tmp_path / "r.md"), "--sentinel-key", str(key)])
    app = next(x for x in _calls(log) if x[0] == "report_app.py")
    assert app[app.index("--key") + 1] == str(key)
    log.unlink()
    check_thesis.main(["--root", str(repo), "--no-build", "--no-verapdf", "--spell-dict", str(SPELL),
                       "--mode", "draft", "--report", str(tmp_path / "r.md")])
    assert all("--key" not in x for x in _calls(log))
