"""Tests for scripts/thesis/gen_appendices.py: catalogue / traceability.csv / AI-use log -> appendix TeX.

Only small fixtures built here and in tmp_path are used; the real repository files are never read.
"""
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "thesis"))
sys.path.insert(0, str(ROOT / "scripts" / "logs"))

import author_review  # noqa: E402
import gen_appendices as ga  # noqa: E402

BS = chr(92)


# --- fake detectors (their source and docstrings are parsed by the generator) ----------------

def det_range(sub, parsed):
    """M-RANGE-01: цикл for … in range(...) виконався на один раз менше (ettles2018#5–7).

    Другий абзац, який до таблиці не потрапляє.
    """
    if sub is None:
        return None
    return {"test_index": 0, "kind": "missing_last", "line": 2}


def det_syn(sub, parsed):
    """M-SYN-01 (загальний): будь-яка SyntaxError для ВКЛАДЕНОГО блоку (пор. kohn2019#14–15)."""
    return {"line": 1, "hint_key": "generic"}


def det_acc(sub, parsed):
    """M-ACC-01: накопичувач скидається в циклі."""
    if sub:
        return {"name": "s", "test_index": 1}
    return {"test_index": 0, "loop_line": 3}


DETECTORS = {"M-RANGE-01": det_range, "M-SYN-01": det_syn, "M-ACC-01": det_acc}

DATA = {
    "topics": [{"id": "basics", "title": "Змінні"}, {"id": "loops", "title": "Повторення"}],
    "concepts": [
        {"id": "for-range", "topic": "loops", "curriculum_refs": ["9 ІФО 2.1.2-3", "9 ІФО 2.1.2-1"]},
        {"id": "while-loop", "topic": "loops", "curriculum_refs": ["9 ІФО 2.1.2-1"]},
        {"id": "vars", "topic": "basics", "curriculum_refs": ["9 ІФО 2.1.1-2"]},
    ],
    "misconceptions": [
        {"id": "M-RANGE-01", "title": "Межі range", "error_class": "logic", "priority": 40,
         "concepts": ["while-loop", "for-range"], "sources": ["ettles2018", "fake2020"],
         "design_assumption": "Семантика range — інтерпретація автора.",
         "student_hint": "Перевір межі range.", "teacher_note": "Цикл — на раз більше; x_1 & 50% {a} #1 $"},
        {"id": "M-SYN-01", "title": "Синтаксична помилка", "error_class": "syntax", "priority": 20,
         "concepts": [], "sources": ["kohn2019"], "student_hint": "Перевір дужки.",
         "teacher_note": "Загальна підказка, бо хибна конкретна шкодить (kohn2019)."},
        {"id": "M-ACC-01", "title": "Накопичувач", "error_class": "logic", "priority": 36,
         "concepts": ["for-range"], "sources": [],
         "design_assumption": "Прямого джерела немає; найближче (qian2017).",
         "student_hint": "Початкове значення задають до циклу.", "teacher_note": "Обнулення в циклі."},
    ],
}
VERIFIED = {"ettles2018", "kohn2019", "qian2017"}
SRC_ROWS = {
    ("M-RANGE-01", "ettles2018"): "ettles2018#5; ettles2018#6",
    ("M-SYN-01", "kohn2019"): "kohn2019#7; kohn2019#15",
    ("M-ACC-01", "qian2017"): "qian2017#10",
}


def errors_tex():
    rows = ga.error_rows(DATA, DETECTORS)
    return ga.render_errors(rows, VERIFIED, SRC_ROWS)


def body_lines(tex):
    return [ln for ln in tex.splitlines() if not ln.lstrip().startswith("%")]


# --- common ----------------------------------------------------------------------------------

def test_tex_escape_specials():
    assert ga.tex_escape("a_b %c & #d $e {f}") == BS.join(["a", "_b ", "%c ", "& ", "#d ", "$e ", "{f", "}"])
    assert ga.tex_escape("x" + BS + "y") == "x" + BS + "textbackslash{}y"
    assert ga.tex_escape("a ~ b ^ c") == "a " + BS + "textasciitilde{} b " + BS + "textasciicircum{} c"


def test_prose_dash_becomes_spaced_en_dash():
    assert ga.prose("Цикл — на раз") == "Цикл~– на раз"
    assert "—" not in ga.prose("a—b")


def test_texttt_allows_breaks_and_escapes():
    out = ga.texttt("templates/teacher_student.html")
    assert out.startswith(BS + "texttt{")
    assert BS + "_" in out and BS + "allowbreak" in out


def test_every_output_has_header_and_command():
    for tex in (errors_tex(),
                ga.render_traceability(ga.parse_traceability(CSV_TEXT), {"sec:2-2"}),
                ga.render_ai_use(ga.aggregate_ai(records())),
                ga.render_ai_intro(ga.aggregate_ai(records()))):
        lines = tex.splitlines()
        assert lines[0] == "% ЗГЕНЕРОВАНО — НЕ РЕДАГУВАТИ ВРУЧНУ."
        assert "python scripts/thesis/gen_appendices.py" in lines[1]
        assert not re.search(r"\d{4}-\d{2}-\d{2}T\d{2}", tex)        # no timestamps


def test_output_file_names():
    # ai_use_intro.tex: the `generated:` file of component 13 of the Вступ in sections.yaml
    assert ga.OUTPUTS == {"errors": "app_errors.tex", "traceability": "app_traceability.tex",
                          "ai_use": "ai_use_appendix.tex", "ai_intro": "ai_use_intro.tex"}


def test_write_outputs_and_check(tmp_path):
    outs = {"app_errors.tex": "a\n", "ai_use_appendix.tex": "b\n"}
    assert ga.write_outputs(outs, tmp_path, check=True) == ["ai_use_appendix.tex", "app_errors.tex"]
    assert not (tmp_path / "app_errors.tex").exists()
    assert ga.write_outputs(outs, tmp_path) == ["ai_use_appendix.tex", "app_errors.tex"]
    assert (tmp_path / "app_errors.tex").read_text(encoding="utf-8") == "a\n"
    assert ga.write_outputs(outs, tmp_path, check=True) == []


# --- errors catalogue ------------------------------------------------------------------------

def test_detector_summary_strips_prefix_refs_and_caps():
    assert ga.detector_summary(det_range) == "цикл for … in range(...) виконався на один раз менше."
    s = ga.detector_summary(det_syn)
    assert s.startswith("загальне правило: будь-яка SyntaxError")
    assert "вкладеного" in s and "ВКЛАДЕНОГО" not in s
    assert "kohn2019" not in s and "пор." not in s


def test_evidence_keys_from_all_returns_in_order():
    assert ga.evidence_keys(det_acc) == ["name", "test_index", "loop_line"]
    assert ga.evidence_keys(det_range) == ["test_index", "kind", "line"]


def test_error_rows_order_and_fields():
    rows = ga.error_rows(DATA, DETECTORS)
    assert [r["id"] for r in rows] == ["M-SYN-01", "M-ACC-01", "M-RANGE-01"]
    rng = rows[2]
    assert rng["refs"] == ["9 ІФО 2.1.2-1", "9 ІФО 2.1.2-3"]
    assert rng["topics"] == ["Повторення"]
    assert rng["function"] == "det_range"
    assert rows[0]["refs"] == [] and rows[0]["topics"] == []


def test_error_rows_rejects_rule_without_detector():
    with pytest.raises(ValueError):
        ga.error_rows(DATA, {"M-SYN-01": det_syn})


def test_render_errors_cites_verified_with_src_rows():
    tex = errors_tex()
    lines = body_lines(tex)
    cite_line = next(ln for ln in lines if BS + "cite{ettles2018}" in ln)
    assert "% src: ettles2018#5; ettles2018#6" in cite_line
    assert BS + "cite{fake2020}" not in tex
    assert BS + "texttt{fake2020}" in tex                       # unverified key: named, not cited
    assert BS + "begin{longtable}" in tex and BS + "label{tab:errors-catalogue}" in tex


def test_render_errors_cites_keys_named_in_free_text():
    tex = errors_tex()
    line = next(ln for ln in tex.splitlines() if "хибна конкретна шкодить" in ln)
    assert "шкодить~" + BS + "cite{kohn2019}." in line and "(kohn2019)" not in line
    assert "% src: kohn2019#7; kohn2019#15" in line
    acc = next(ln for ln in tex.splitlines() if "Прямого джерела немає" in ln)
    assert BS + "cite{qian2017}" in acc and "% src: qian2017#10" in acc


def test_render_errors_assumption_and_no_sources():
    tex = errors_tex()
    block = tex[tex.index("M-ACC-01"):tex.index("M-RANGE-01")]
    assert "немає прямого джерела" in block
    assert "Проєктне припущення" in block


def test_render_errors_missing_src_row_is_an_error():
    rows = ga.error_rows(DATA, DETECTORS)
    with pytest.raises(ValueError):
        ga.render_errors(rows, VERIFIED, {k: v for k, v in SRC_ROWS.items() if k[0] != "M-RANGE-01"})


def test_render_errors_escapes_and_typography():
    tex = errors_tex()
    assert "x" + BS + "_1 " + BS + "& 50" + BS + "%" in tex
    assert BS + "#1 " + BS + "$" in tex
    assert all("—" not in ln for ln in body_lines(tex))
    assert "усі поняття курсу" in tex                            # M-SYN-01 has no concepts
    assert "9 ІФО 2.1.2-1, 9 ІФО 2.1.2-3" in tex


def test_render_errors_evidence_glossed():
    tex = errors_tex()
    assert BS + "texttt{test" + BS + "_" in tex and "номер тесту" in tex


def test_render_errors_deterministic():
    assert errors_tex() == errors_tex()


def test_verified_keys(tmp_path):
    for key, verified, notes in (("a2020", True, True), ("b2021", False, True), ("c2022", True, False)):
        d = tmp_path / key
        d.mkdir()
        (d / "meta.json").write_text(json.dumps({"verified": verified}), encoding="utf-8")
        if notes:
            (d / "notes.md").write_text("| ID |\n", encoding="utf-8")
    assert ga.verified_keys(tmp_path) == {"a2020"}


# --- traceability ----------------------------------------------------------------------------

CSV_TEXT = (
    "claim_id,claim_ua,requirement_ids,features,modules,tests,delphi_proposal,thesis_labels,priority,status\n"
    'C1,"Перше","RQ-01; RQ-02","f","Project/db.py; Project/templates/teacher_student.html",'
    '"Project/tests/a.py::t1; Project/tests/a.py::t2; scripts/tests/test_b.py","P1; P3",'
    '"sec:2-2; tab:x; eq:y; app:z; fig:undefined",Must,implemented\n'
    'C2,"Друге","RQ-03","f","Project/app.py","Project/tests/a.py::t3","P2","sec:2-2",Should,planned\n'
)


def trace_tex(labels=frozenset({"sec:2-2", "tab:x", "eq:y", "app:z"})):
    return ga.render_traceability(ga.parse_traceability(CSV_TEXT), set(labels))


def test_traceability_labels_by_kind():
    tex = trace_tex()
    assert BS + "ref{sec:2-2}" in tex
    assert "табл.~" + BS + "ref{tab:x}" in tex
    assert BS + "eqref{eq:y}" in tex
    assert "дод.~" + BS + "ref{app:z}" in tex
    assert BS + "ref{fig:undefined}" not in tex
    assert BS + "texttt{fig:undefined}*" in tex
    assert "ще не визначено" in tex


def test_traceability_no_legend_when_all_defined():
    tex = trace_tex({"sec:2-2", "tab:x", "eq:y", "app:z", "fig:undefined"})
    assert "ще не визначено" not in tex


def test_traceability_counts_status_priority_modules():
    tex = trace_tex()
    row1 = next(ln for ln in tex.splitlines() if ln.lstrip().startswith("C1 &"))
    assert "& 3 &" in row1
    assert "обов’язкова" in row1 and "реалізовано" in row1
    assert "RQ-01, RQ-02" in row1 and "P1, P3" in row1
    assert "Project/" not in row1 and "db.py" in row1
    row2 = next(ln for ln in tex.splitlines() if ln.lstrip().startswith("C2 &"))
    assert "бажана" in row2 and "заплановано" in row2
    assert BS + "label{tab:traceability}" in tex


def test_traceability_unknown_status_rejected():
    bad = CSV_TEXT.replace("Should,planned", "Should,done")
    with pytest.raises(ValueError):
        ga.render_traceability(ga.parse_traceability(bad), set())


def test_defined_labels_ignores_comments(tmp_path):
    (tmp_path / "ch").mkdir()
    (tmp_path / "ch" / "a.tex").write_text("text " + BS + "label{sec:a}\n% " + BS + "label{sec:b}\n",
                                           encoding="utf-8")
    (tmp_path / "b.tex").write_text("50" + BS + "% " + BS + "label{tab:c}\n", encoding="utf-8")
    assert ga.defined_labels(tmp_path) == {"sec:a", "tab:c"}


# --- AI-use declaration ----------------------------------------------------------------------

def rec(actor, model, effort, kind, outputs, review="pending", inputs="SECRET-INPUT-TEXT"):
    return {"ts": "2026-11-26T18:00:05+00:00", "actor": actor, "model": model, "effort": effort, "kind": kind,
            "inputs": inputs, "outputs": outputs, "commit": "", "human_review": review}


def records():
    return [
        dict(rec("main", "claude-opus-5-5", "max", "plan", "docs/plans/p.md"), _file="main"),
        dict(rec("main", "claude-opus-5-5", "xhigh", "code", "Project/app.py; my_thesis/chapters/ch2/s2-1.tex",
                 review="main session: tests green"), _file="main"),
        dict(rec("writer-s2-1", "claude-opus-5-5", "high", "text", "my_thesis/chapters/ch2/s2-1.tex"),
             _file="writer-s2-1"),
        dict(rec("delphi-panel", "claude-haiku-5-5", "low", "delphi-response", "answers, mail me: a.b@example.com",
                 review="data, not edited"), _file="delphi-panel"),
        dict(rec("wp10-screens", "claude-sonnet-5-5", "medium", "weird_kind", "my_thesis/figures/screens/x.png"),
             _file="wp10-screens"),
    ]


def test_load_log(tmp_path):
    (tmp_path / "b.jsonl").write_text(json.dumps(rec("b", "m", "e", "code", "x")) + "\n\n", encoding="utf-8")
    (tmp_path / "a.jsonl").write_text(json.dumps(rec("a", "m", "e", "text", "y")) + "\n", encoding="utf-8")
    (tmp_path / "empty.jsonl").write_text("\n", encoding="utf-8")
    got = ga.load_log(tmp_path)
    assert [r["_file"] for r in got] == ["a", "b"]
    (tmp_path / "c.jsonl").write_text("{not json\n", encoding="utf-8")
    with pytest.raises(ValueError):
        ga.load_log(tmp_path)


def test_aggregate_ai_counts():
    agg = ga.aggregate_ai(records())
    assert agg["entries"] == 5 and agg["files"] == 4
    assert agg["models"][("claude-opus-5-5", "max")] == 1
    assert agg["models"][("claude-opus-5-5", "xhigh")] == 1
    assert agg["kinds"]["delphi-response"] == 1
    assert agg["actor_groups"]["головна сесія"] == {"actors": 1, "entries": 2}
    assert agg["areas"]["текст розділів роботи"] == 2              # counted once per record
    assert agg["areas"]["без зазначеного шляху"] == 1
    assert agg["review"] == {"pending": 3, "data": 1, "session": 1}


def test_actor_group_prefixes():
    assert ga.actor_group("wp10-screens") == ga.actor_group("wp1-security")
    assert ga.actor_group("writer-s2-1") == ga.actor_group("appendix-data")
    assert ga.actor_group("zzz-unknown") == "інші допоміжні завдання"


def test_render_ai_use_form_and_privacy():
    tex = ga.render_ai_use(ga.aggregate_ai(records()))
    for item in ("Назва використаної системи ШІ", "Мета використання", "Етап роботи",
                 "Характер використання", "Підтверджую, що", "несу відповідальність за зміст і результати роботи"):
        assert item in tex
    assert BS + "thesisauthor" in tex and BS + "thesistitle" in tex
    assert BS + "texttt{claude-opus-5-5}" in tex
    assert "example.com" not in tex and "SECRET-INPUT-TEXT" not in tex
    assert BS + "texttt{weird" + BS + "_" in tex                  # unknown kind is shown, escaped
    for lab in ("tab:ai-use-models", "tab:ai-use-kinds", "tab:ai-use-actors", "tab:ai-use-areas"):
        assert BS + "label{" + lab + "}" in tex
        assert BS + "ref{" + lab + "}" in tex
    assert all("—" not in ln for ln in body_lines(tex))


def test_render_ai_use_areas_print_only_public_paths():
    """D45: the thesis sources (my_thesis/) are not in the public repository, so the area table names those areas
    without a path; areas that are in the public repository keep their path."""
    tex = ga.render_ai_use(ga.aggregate_ai(records()))
    assert "my" + BS + "_" not in tex and "my_thesis" not in tex
    assert "  текст розділів роботи & 2 " in tex                    # the area row itself stays
    assert "  рисунки & 1 " in tex
    assert BS + "texttt{Project/}" in tex                           # public areas keep their path


def test_render_ai_use_signed_with_author_signature():
    """The form ends «Дата / Підпис»: the signature block is the class macro shared with p. 2 (D32)."""
    tex = ga.render_ai_use(ga.aggregate_ai(records()))
    tail = tex[tex.index("Дата:"):]
    assert BS + "kdpusignature" in tail
    date_line = tail.splitlines()[0]
    # the date comes from the macro in my_thesis/front/thesisdata.tex (supplied by the author), never hard-coded
    assert date_line == "Дата: " + BS + "thesisaideclarationdate"
    assert BS + "stub" not in date_line
    assert BS + "rule{4.5cm}" not in tex and "(підпис)" not in tex   # the line and caption come from the macro


def test_render_ai_use_deterministic():
    a = ga.render_ai_use(ga.aggregate_ai(records()))
    b = ga.render_ai_use(ga.aggregate_ai(list(reversed(records()))))
    assert a == b


# --- AI-use paragraph of the Вступ (component 13; law Art. 8 ч. 4; AIP-05..07) ----------------

def intro_tex(recs=None, approved=frozenset()):
    return ga.render_ai_intro(ga.aggregate_ai(records() if recs is None else recs, approved=approved))


def hash_of(r):
    """sha256 of the record as it stands in the log file (the generator's `_` keys are not part of it)."""
    return author_review.entry_hash({k: v for k, v in r.items() if not k.startswith("_")})


def all_hashes(recs):
    return {hash_of(r) for r in recs}


def all_kinds_records():
    """One record per known kind (every stage of the work), plus one whose human_review self-asserts approval."""
    out = [dict(rec("main", "claude-opus-5-5", "xhigh", k, "docs/x.md"), _file="main") for k in ga.KINDS]
    out.append(dict(rec("writer-s1-1", "claude-sonnet-5-5", "high", "text", "my_thesis/chapters/ch1/s1-1.tex",
                        review="approved by user 2026-11-30"), _file="writer-s1-1"))
    return out


def prose_words(tex):
    """Words as the reader sees them: comments, \\cite and \\ref removed; an identifier counts as one word."""
    body = re.sub(r"(?<!\\)%.*", "", "\n".join(body_lines(tex)))
    body = re.sub(r"~?\\(?:cite|ref)(?:\[[^\]]*\])?\{[^}]*\}", "", body)
    body = re.sub(r"\\texttt\{[^}]*\}", " id ", body)
    body = re.sub(r"\\[A-Za-z]+", " ", body)
    return re.findall(r"[^\W\d_][\w’-]*|\d+", body)


def sentences(tex):
    body = re.sub(r"(?<!\\)%.*", "", "\n".join(body_lines(tex)))
    return [s for s in re.split(r"(?<=[.!?])\s+", " ".join(body.split())) if s]


def test_ai_intro_lead_tools_and_pointer():
    tex = intro_tex()
    # the run-in lead stays in intro.tex (the component-order check reads that file), so the generated
    # text has no lead and no blank line: it continues the lead's paragraph
    assert BS + "textbf" not in tex and "\n\n" not in tex
    assert "Claude Code" in tex and "Anthropic" in tex
    for tier in ("Opus", "Sonnet", "Haiku"):
        assert tier in tex
    assert BS + "ref{app:ai-use}" in tex
    assert BS + "cite[ст.~8 ч.~4]{law4742}" in tex


def test_ai_intro_model_tiers_order_and_foreign_models():
    assert ga.model_tiers({"claude-haiku-5-5", "claude-opus-5-5", "claude-sonnet-5-5"}) == (
        ["Opus", "Sonnet", "Haiku"], [])
    assert ga.model_tiers({"claude-haiku-5-5", "claude-opus-4-1", "gpt-x", "None"}) == (["Opus", "Haiku"], ["gpt-x"])
    recs = records() + [dict(rec("x", "gpt-x", "high", "code", "Project/a.py"), _file="x")]
    assert BS + "texttt{gpt-x}" in intro_tex(recs)


def test_ai_intro_stages_from_kinds_without_unknown_kinds():
    tex = intro_tex()
    for stage in ("планування", "розроблення програмного забезпечення", "написання тексту"):
        assert stage in tex
    assert "weird" not in tex                                     # unknown kinds: only the appendix lists them
    assert "рецензування" not in tex                              # no `review` record in the fixture


LOG_SENTENCE = ("Кожен результат, який ШІ згенерував або істотно змінив, записано в журнал використання ШІ із "
                "зазначенням моделі та стану перевірки (записів~– {n});")


def test_ai_intro_unapproved_entries_emit_the_pending_macro():
    """D54 (8): until the author has approved every entry the approval clause is omitted and \\kdpuaipending{n}
    follows the sentence (nothing in draft, an error in final); no \\stub and no counts of the review state."""
    flat = " ".join(intro_tex().split())
    assert LOG_SENTENCE.format(n=5)[:-1] + "." + BS + "kdpuaipending{5}" in flat
    recs = records()
    tex = intro_tex(recs, approved={hash_of(recs[0])})
    assert BS + "kdpuaipending{4}" in tex
    tex_all = intro_tex(all_kinds_records())                       # «approved by user» in the field does not count
    assert BS + "kdpuaipending{" + str(len(ga.KINDS) + 1) + "}" in tex_all
    for t in (intro_tex(), tex, tex_all):
        assert BS + "stub" not in t
        assert "схвалив" not in t and "не перевірив" not in t
        assert "Автор перевіряє ці результати" in t                # the next sentence is kept


def test_ai_intro_all_entries_approved_d54_wording():
    recs = records()
    tex = intro_tex(recs, approved=all_hashes(recs))
    assert LOG_SENTENCE.format(n=5) + " усі записи автор перевірив і схвалив." in " ".join(tex.split())
    body = "\n".join(body_lines(tex))
    assert BS + "stub" not in body and "kdpuaipending" not in body
    assert "Автор перевіряє ці результати" in tex


def test_ai_intro_has_no_section_reference():
    """Item 4 (D51): the Вступ names no subsections; the appendix reference stays."""
    for recs in (records(), all_kinds_records()):
        tex = intro_tex(recs)
        assert BS + "ref{sec:" not in tex and "підрозділ" not in tex
        assert BS + "ref{app:ai-use}" in tex


def test_aggregate_ai_author_approvals_by_hash_only():
    recs = records()
    agg = ga.aggregate_ai(recs, approved={hash_of(recs[0]), hash_of(recs[3])})
    assert agg["review"] == {"pending": 2, "author": 2, "session": 1}
    assert agg["approved"] == 2 and agg["unapproved"] == 3
    assert agg["review_field"] == {"pending": 3, "data": 1, "session": 1}   # the field alone, for context
    assert ga.review_class("pending", approved=True) == "author"


def test_self_asserted_human_review_is_not_an_approval():
    """«approved by user …» is written by whoever logged the line: only the approvals file counts."""
    recs = all_kinds_records()
    agg = ga.aggregate_ai(recs)
    assert agg["approved"] == 0 and "author" not in agg["review"] and "author" not in agg["review_field"]
    assert ga.review_class("approved by user 2026-11-30") != "author"
    assert ga.aggregate_ai(recs, approved={hash_of(recs[-1])})["approved"] == 1


def test_aggregate_ai_edit_voids_approval():
    recs = records()
    approved = {hash_of(recs[0])}
    recs[0] = dict(recs[0], outputs="docs/plans/p.md (змінено)")
    assert ga.aggregate_ai(recs, approved=approved)["approved"] == 0


def test_load_ai_reads_the_approvals_file(tmp_path):
    log = tmp_path / "ai-use"
    log.mkdir()
    plain = [{k: v for k, v in r.items() if k != "_file"} for r in records() if r["_file"] == "main"]
    (log / "main.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in plain),
                                    encoding="utf-8")
    approvals = tmp_path / "ai-use-approvals.jsonl"
    assert ga.load_ai(log, approvals)["approved"] == 0              # no approvals file yet
    author_review.approve(log, approvals, packages=["main/plan"], basis="user: «так», 2026-12-01")
    agg = ga.load_ai(log, approvals)
    assert agg["entries"] == 2 and agg["approved"] == 1
    author_review.approve(log, approvals, packages=["main/code"], basis="user: «так», 2026-12-01")
    assert ga.load_ai(log, approvals)["unapproved"] == 0
    assert [r["_sha256"] for r in ga.load_log(log)] == [e["sha256"] for e in author_review.load_entries(log)]


APPROVAL_SENTENCE = ("Усі {n} записів журналу автор перевірив і схвалив (схвалення кожного запису разом із "
                     "контрольною сумою SHA-256~– у файлі {path}).")


def test_render_ai_use_all_approved_d54_wording():
    recs = records()
    tex = ga.render_ai_use(ga.aggregate_ai(recs, approved=all_hashes(recs)))
    flat = " ".join(tex.split())
    assert APPROVAL_SENTENCE.format(n=5, path=ga.texttt(ga.APPROVALS_FILE)) in flat
    body = "\n".join(body_lines(tex))
    assert BS + "stub" not in body and "kdpuaipending" not in body
    assert "human" not in body                                      # no human_review breakdown
    for label in set(ga.REVIEW_UA.values()) | set(ga.REVIEW_FIELD_UA.values()):
        assert label not in body


def test_render_ai_use_unapproved_emits_only_the_pending_macro():
    recs = records()
    tex = ga.render_ai_use(ga.aggregate_ai(recs, approved={hash_of(recs[0]), hash_of(recs[1])}))
    body = "\n".join(body_lines(tex))
    assert BS + "kdpuaipending{3}" in body
    assert BS + "stub" not in body
    assert "автор перевірив і схвалив" not in body and "Стан перевірки" not in body
    assert "human" not in body
    for label in set(ga.REVIEW_UA.values()) | set(ga.REVIEW_FIELD_UA.values()):
        assert label not in body
    assert "Підтверджую, що:" in body                               # the form goes on


def test_kinds_from_the_log_are_all_mapped():
    """R1-023: every kind used in the log has an artefact, a stage and a character of use (no «–» cells)."""
    for kind in ("delphi-inputs", "delphi-revisions", "notes", "text-edit"):
        artefact, stage, char = ga.KINDS[kind]
        assert artefact and stage and char and "–" not in (artefact, stage, char)
        assert not re.search(r"[A-Za-z]", artefact + stage + char)  # Ukrainian descriptions only
    assert ga.KINDS["delphi-inputs"][1] == ga.KINDS["delphi-procedure"][1]
    assert ga.KINDS["delphi-revisions"][1] == ga.KINDS["delphi-procedure"][1]
    assert ga.KINDS["notes"][1] == ga.KINDS["literature"][1]
    assert ga.KINDS["text-edit"][1] == ga.KINDS["text"][1]
    tex = ga.render_ai_use(ga.aggregate_ai([dict(rec("main", "claude-opus-5-5", "xhigh", "text-edit", "docs/x.md"),
                                                 _file="main")]))
    assert BS + "texttt{text-edit}" not in tex and "редагування" in tex


def test_ai_intro_simulated_panel_sentence():
    hits = [s for s in sentences(intro_tex()) if "дельфійськ" in s]
    assert len(hits) == 1
    assert "симульован" in hits[0] and "мовн" in hits[0] and "метод" in hits[0]
    no_delphi = [r for r in records() if not r["kind"].startswith("delphi")]
    assert "дельфійськ" not in intro_tex(no_delphi)               # stated only if the log has Delphi records


def test_ai_intro_privacy_typography_and_sources():
    tex = intro_tex()
    assert "SECRET-INPUT-TEXT" not in tex and "example.com" not in tex
    body = body_lines(tex)
    assert all("—" not in ln and '"' not in ln for ln in body)
    assert not re.search(r"\d+\s*(%|відс)", re.sub(r"(?<!\\)%.*", "", "\n".join(body)))
    for ln in body:
        if BS + "cite" in ln:
            assert "% src: " in ln                                # every cited sentence names its notes rows


def test_ai_intro_word_budget():
    for recs in (records(), all_kinds_records()):
        for approved in (frozenset(), all_hashes(recs)):
            n = len(prose_words(intro_tex(recs, approved=approved)))
            assert 100 <= n <= 140, n


def test_render_ai_intro_deterministic():
    assert intro_tex() == intro_tex(list(reversed(records())))


# --- the real LLM-tutor run (R1-003): Gemini outputs logged as kind llm-samples, effort n/a ----------

def llm_records():
    return records() + [dict(rec("llm-real-run", "gemini-2.5-flash", "n/a", "llm-samples",
                                 "materials/data/llm-samples/2026-12-02-run.jsonl"), _file="llm-real-run")]


def test_llm_samples_kind_is_known():
    assert ga.KINDS["llm-samples"] == ("відповіді LLM-тьютора на запити синтетичного учня", "технічна валідація",
                                       "генерування даних")


def test_effort_na_renders_as_dash_in_models_table():
    tex = ga.render_ai_use(ga.aggregate_ai(llm_records()))
    table = tex[tex.index("label{tab:ai-use-models}"):tex.index("label{tab:ai-use-kinds}")]
    gemini = next(ln for ln in table.splitlines() if "gemini" in ln)
    assert gemini.startswith("  " + BS + "texttt{gemini-2.5-flash} & – & 1 ")
    assert "n/a" not in tex


def test_declaration_names_gemini_as_the_systems_tutor_when_logged():
    tex = ga.render_ai_use(ga.aggregate_ai(records()))
    assert "Журнал не містить записів про результати, створені LLM-тьютором системи" in tex
    assert "Gemini" not in tex
    tex = ga.render_ai_use(ga.aggregate_ai(llm_records()))
    assert "Журнал не містить записів про результати, створені LLM-тьютором системи" not in tex
    item = next(ln for ln in tex.splitlines() if "Назва використаної системи ШІ" in ln)
    assert "Claude (постачальник Anthropic)" in item
    assert "Gemini (постачальник Google)" in item and BS + "texttt{gemini-2.5-flash}" in item
    assert BS + "texttt{gemini-2.5-flash}" not in item.split("Gemini (постачальник Google)")[0]   # not a Claude id
    assert "llm-samples" in tex or "LLM-тьютора системи" in tex


def test_intro_names_gemini_as_the_systems_tutor():
    tex = intro_tex(llm_records())
    assert "Gemini" in tex and "Google" in tex and BS + "texttt{gemini-2.5-flash}" in tex
    assert "технічна валідація" in tex


# --- form of generated tables (D51, D56, D57; plan T6b) -------------------------------------------

from gen_style_helpers import style_problems, thd_row  # noqa: E402


OLD_FORM = r"""\begin{table}[htbp]
  \caption{X}\label{tab:x}
  {\setlength{\tabcolsep}{3pt}
  \begin{tabular}{|p{1cm}|p{1cm}|}
  \hline
  A & B \\ \hline
  \end{tabular}}
\end{table}
\begin{figure}[!htb]
  \includegraphics{x}
  \caption{Y}
\end{figure}
"""
NEW_FORM = r"""\begin{longtable}{|p{1cm}|*{2}{c|}}
  \caption{X}\label{tab:x}\\
  \hline
  \thd{A} & \multicolumn{2}{c|}{\thd{B}} \\ \hline
  \endfirsthead
  \tablecontinued{3}
  \hline
  \thd{A} & \multicolumn{2}{c|}{\thd{B}} \\ \hline
  \endhead
  a & b & c \\ \hline
\end{longtable}
{\kdputablefont Примітка.\par}
\begin{figure}[htb]
  \centering
  \includegraphics{x}
  \caption{Y}
\end{figure}
"""


def test_style_helper_finds_the_old_form():
    found = " | ".join(style_problems(OLD_FORM))
    for bit in ("table float", "tabcolsep", "[htb]", "centering"):
        assert bit in found, bit
    assert style_problems(NEW_FORM) == []
    assert "without " + BS + "thd" in " ".join(style_problems(NEW_FORM.replace(BS + "thd{A} &", "A &", 1)))
    assert "tablecontinued" in " ".join(style_problems(NEW_FORM.replace("tablecontinued{3}", "tablecontinued{2}")))


def test_generated_tables_have_the_d51_form():
    """Every table is a longtable with \\thd heads repeated after «Продовж. табл.»; no local \\tabcolsep."""
    recs = records()
    for tex in (errors_tex(), trace_tex(), ga.render_ai_use(ga.aggregate_ai(recs)),
                ga.render_ai_use(ga.aggregate_ai(recs, approved=all_hashes(recs)))):
        assert style_problems(tex) == []
    assert thd_row("Поле", "Значення") in errors_tex()
    assert thd_row("Модель", "Рівень зусиль", "Записів") in ga.render_ai_use(ga.aggregate_ai(recs))
    assert "tabcolsep" not in trace_tex()
