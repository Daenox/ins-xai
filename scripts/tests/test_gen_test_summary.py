"""Tests for scripts/thesis/gen_test_summary.py: JUnit XML + traceability.csv -> test summary TeX.

Only small fixture strings are used; the real test suites are never run here.
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "thesis"))

import gen_test_summary as gts  # noqa: E402

BS = chr(92)

PROJECT_XML = """<?xml version="1.0" encoding="utf-8"?>
<testsuites><testsuite name="pytest" errors="0" failures="0" skipped="1" tests="6">
<testcase classname="tests.test_student_model" name="test_trace_matches_worked_example" time="0.01"/>
<testcase classname="tests.test_student_model" name="test_param[a]" time="0.01"/>
<testcase classname="tests.test_student_model" name="test_param[b]" time="0.01"/>
<testcase classname="tests.test_explain.TestE1" name="test_in_class" time="0.01"/>
<testcase classname="tests.e2e.test_smoke" name="test_flow" time="0.01"/>
<testcase classname="tests.live.test_live_llm" name="test_live" time="0.01"><skipped message="INS_LIVE_LLM"/></testcase>
</testsuite></testsuites>
"""

SCRIPTS_XML = """<?xml version="1.0" encoding="utf-8"?>
<testsuites><testsuite name="pytest" errors="1" failures="1" skipped="0" tests="4">
<testcase classname="scripts.tests.test_sim" name="test_replay" time="0.01"/>
<testcase classname="scripts.tests.test_sim" name="test_broken" time="0.01"><failure message="x">x</failure></testcase>
<testcase classname="scripts.tests.test_imm" name="test_one" time="0.01"/>
<testcase classname="scripts.tests.test_imm" name="test_two" time="0.01"><error message="e">e</error></testcase>
</testsuite></testsuites>
"""

CSV_TEXT = (
    "claim_id,claim_ua,tests,status\n"
    'C1,"Перше твердження","Project/tests/test_student_model.py::test_trace_matches_worked_example; '
    'Project/tests/test_student_model.py::test_param; scripts/tests/test_sim.py::test_replay",planned\n'
    'C2,"Друге","Project/tests/test_explain.py::TestE1::test_in_class; '
    'Project/tests/e2e/test_smoke.py::test_flow",planned\n'
    'C3,"Третє","scripts/tests/test_imm.py",planned\n'
)


def results():
    return {"Project": gts.parse_junit(PROJECT_XML), "scripts": gts.parse_junit(SCRIPTS_XML)}


# --- parsing ---------------------------------------------------------------

def test_parse_junit_statuses():
    r = gts.parse_junit(PROJECT_XML)
    assert r["cases"][("tests.test_student_model", "test_trace_matches_worked_example")] == "passed"
    assert r["cases"][("tests.e2e.test_smoke", "test_flow")] == "passed"
    assert r["cases"][("tests.live.test_live_llm", "test_live")] == "skipped"
    s = gts.parse_junit(SCRIPTS_XML)
    assert s["cases"][("scripts.tests.test_sim", "test_broken")] == "failed"
    assert s["cases"][("scripts.tests.test_imm", "test_two")] == "error"


def test_parse_junit_totals():
    assert gts.parse_junit(PROJECT_XML)["totals"] == {"collected": 6, "passed": 5, "skipped": 1, "failed": 0}
    # errors count as failures in the totals
    assert gts.parse_junit(SCRIPTS_XML)["totals"] == {"collected": 4, "passed": 2, "skipped": 0, "failed": 2}


def test_parse_traceability_splits_ids():
    rows = gts.parse_traceability(CSV_TEXT)
    assert [cid for cid, _ in rows] == ["C1", "C2", "C3"]
    assert rows[0][1] == [
        "Project/tests/test_student_model.py::test_trace_matches_worked_example",
        "Project/tests/test_student_model.py::test_param",
        "scripts/tests/test_sim.py::test_replay",
    ]
    assert rows[2][1] == ["scripts/tests/test_imm.py"]


# --- mapping ---------------------------------------------------------------

def test_node_key_project_and_scripts():
    assert gts.node_key("Project/tests/test_x.py::test_a") == ("Project", "tests.test_x", "test_a")
    assert gts.node_key("Project/tests/test_x.py::TestK::test_a") == ("Project", "tests.test_x.TestK", "test_a")
    assert gts.node_key("scripts/tests/test_y.py::test_b") == ("scripts", "scripts.tests.test_y", "test_b")
    assert gts.node_key("scripts/tests/test_y.py") == ("scripts", "scripts.tests.test_y", None)


def test_node_key_unknown_suite_raises():
    with pytest.raises(gts.MissingTestError):
        gts.node_key("other/tests/test_z.py::test_c")


def test_resolve_parametrized_and_class():
    res = results()
    assert gts.resolve("Project/tests/test_student_model.py::test_param", res) == ["passed", "passed"]
    assert gts.resolve("Project/tests/test_explain.py::TestE1::test_in_class", res) == ["passed"]


def test_resolve_file_level_id_matches_all_cases():
    assert sorted(gts.resolve("scripts/tests/test_imm.py", results())) == ["error", "passed"]


def test_missing_id_raises():
    with pytest.raises(gts.MissingTestError, match="test_nope"):
        gts.resolve("Project/tests/test_student_model.py::test_nope", results())


def test_prefix_name_is_not_a_match():
    # 'test_param' must not match 'test_parameters'; only exact names or '[param]' variants
    xml = PROJECT_XML.replace('name="test_param[a]"', 'name="test_parameters"')
    res = {"Project": gts.parse_junit(xml), "scripts": gts.parse_junit(SCRIPTS_XML)}
    assert gts.resolve("Project/tests/test_student_model.py::test_param", res) == ["passed"]


def test_claim_rows_counts():
    rows = gts.claim_rows(gts.parse_traceability(CSV_TEXT), results())
    by = {r["claim"]: r for r in rows}
    assert (by["C1"]["listed"], by["C1"]["passed"], by["C1"]["skipped"]) == (3, 3, 0)
    assert (by["C2"]["listed"], by["C2"]["passed"], by["C2"]["skipped"]) == (2, 2, 0)   # e2e пройдено (R1-021)
    # a file-level id with a failing case is listed but not passed
    assert (by["C3"]["listed"], by["C3"]["passed"]) == (1, 0)


def test_claim_rows_missing_id_fails_loudly():
    csv_text = CSV_TEXT + 'C4,"Четверте","Project/tests/test_student_model.py::test_ghost",planned\n'
    with pytest.raises(gts.MissingTestError, match="test_ghost"):
        gts.claim_rows(gts.parse_traceability(csv_text), results())


# --- formatting --------------------------------------------------------------

def test_ua_int_grouping():
    assert gts.ua_int(7) == "7"
    assert gts.ua_int(1000) == "1000"          # four digits: not grouped
    assert gts.ua_int(12295) == "12" + BS + ",295"
    assert gts.ua_int(1234567) == "1" + BS + ",234" + BS + ",567"


def test_tex_escape_underscore_and_specials():
    assert gts.tex_escape("a_b") == "a" + BS + "_b"
    assert gts.tex_escape("50% & #1") == "50" + BS + "% " + BS + "& " + BS + "#1"


def test_render_macros_names_and_values():
    res = {"Project": {"cases": {}, "totals": {"collected": 12295, "passed": 12290, "skipped": 5, "failed": 0}},
           "scripts": {"cases": {}, "totals": {"collected": 40, "passed": 40, "skipped": 0, "failed": 0}}}
    rows = [{"claim": "C1", "listed": 3, "passed": 3, "skipped": 0}]
    tex = gts.render_macros(res, rows, command="python x")
    assert tex.startswith("% ЗГЕНЕРОВАНО — НЕ РЕДАГУВАТИ ВРУЧНУ.")
    assert "% Команда: python x" in tex
    assert BS + "newcommand{" + BS + "TestsProjectPassed}{12" + BS + ",290}" in tex
    assert BS + "newcommand{" + BS + "TestsProjectSkipped}{5}" in tex
    assert BS + "newcommand{" + BS + "TestsScriptsCollected}{40}" in tex
    assert BS + "newcommand{" + BS + "TestsKeyTotal}{3}" in tex
    assert BS + "newcommand{" + BS + "TestsKeyPassed}{3}" in tex
    assert BS + BS not in tex


def test_render_table_label_and_rows():
    rows = [{"claim": "C1", "listed": 3, "passed": 3, "skipped": 0},
            {"claim": "C2", "listed": 2, "passed": 1, "skipped": 1}]
    tex = gts.render_table(rows, command="python x")
    assert tex.startswith("% ЗГЕНЕРОВАНО — НЕ РЕДАГУВАТИ ВРУЧНУ.")
    assert BS + "label{tab:test-summary}" in tex
    assert "C1 & " in tex and "C2 & " in tex
    # four columns (code, claim, listed, passed): skips are not a column, the prose explains them
    assert "C1 & " + gts.CLAIM_NAMES["C1"] + " & 3 & 3 " + BS + BS + " " + BS + "hline" in tex
    assert "C2 & " + gts.CLAIM_NAMES["C2"] + " & 2 & 1 " + BS + BS + " " + BS + "hline" in tex
    assert "Пропущено" not in tex
    assert BS + "caption{" in tex


def test_render_table_has_the_d51_form():
    """D51/D56/D57 (plan T6b): an in-text longtable with \\thd heads repeated after «Продовж. табл.»."""
    from gen_style_helpers import style_problems, thd_row
    rows = [{"claim": "C1", "listed": 3, "passed": 3, "skipped": 0}]
    for results in (None, {}):                 # {}: rows without ids -> the «Усього» row from the row sums
        tex = gts.render_table(rows, command="python x", results=results)
        assert style_problems(tex) == []
        assert BS + "begin{longtable}" in tex and BS + "begin{table}" not in tex
        assert thd_row("Код", "Твердження", "Ключових тестів", "Пройдено") in tex


def test_claim_names_are_short():
    # each name must fit one line of the table's claim column
    assert all(len(n) <= 46 for n in gts.CLAIM_NAMES.values())
    assert sorted(gts.CLAIM_NAMES, key=lambda c: int(c[1:])) == [f"C{i}" for i in range(1, 12)]


def test_failures_block_writing(tmp_path):
    res = results()   # the scripts fixture has a failure and an error
    with pytest.raises(gts.SuiteFailedError, match="test_broken"):
        gts.ensure_green(res)


def test_main_with_given_xml_writes_files(tmp_path):
    green_scripts = SCRIPTS_XML.replace('<failure message="x">x</failure>', "").replace('<error message="e">e</error>', "")
    px, sx, csvf = tmp_path / "p.xml", tmp_path / "s.xml", tmp_path / "t.csv"
    px.write_text(PROJECT_XML, encoding="utf-8")
    sx.write_text(green_scripts, encoding="utf-8")
    csvf.write_text(CSV_TEXT, encoding="utf-8")
    out = tmp_path / "gen"
    rc = gts.main(["--project-xml", str(px), "--scripts-xml", str(sx), "--traceability", str(csvf),
                   "--out-dir", str(out)])
    assert rc == 0
    table = (out / "test_summary.tex").read_text(encoding="utf-8")
    macros = (out / "test_macros.tex").read_text(encoding="utf-8")
    assert BS + "label{tab:test-summary}" in table
    assert BS + "newcommand{" + BS + "TestsScriptsPassed}{4}" in macros


def test_main_refuses_on_failures(tmp_path):
    px, sx, csvf = tmp_path / "p.xml", tmp_path / "s.xml", tmp_path / "t.csv"
    px.write_text(PROJECT_XML, encoding="utf-8")
    sx.write_text(SCRIPTS_XML, encoding="utf-8")
    csvf.write_text(CSV_TEXT, encoding="utf-8")
    out = tmp_path / "gen"
    rc = gts.main(["--project-xml", str(px), "--scripts-xml", str(sx), "--traceability", str(csvf),
                   "--out-dir", str(out)])
    assert rc != 0
    assert not (out / "test_summary.tex").exists()
    assert not (out / "test_macros.tex").exists()


# --- R1-021: browser e2e tests run in the summary (INS_E2E=1) and are reported; live LLM skips are separate -----------

E2E_SKIPPED_XML = PROJECT_XML.replace(
    '<testcase classname="tests.e2e.test_smoke" name="test_flow" time="0.01"/>',
    '<testcase classname="tests.e2e.test_smoke" name="test_flow" time="0.01">'
    '<skipped message="Chromium недоступний"/></testcase>')


def test_project_breakdown_counts_browser_and_live():
    b = gts.project_breakdown(gts.parse_junit(PROJECT_XML))
    assert b == {"browser_collected": 1, "browser_passed": 1, "skipped_live": 1, "skipped_other": 0}


def test_skipped_browser_tests_fail_loudly():
    res = {"Project": gts.parse_junit(E2E_SKIPPED_XML), "scripts": gts.parse_junit(SCRIPTS_XML)}
    with pytest.raises(gts.SuiteFailedError, match="e2e"):
        gts.ensure_browser_tests_ran(res)
    no_e2e = PROJECT_XML.replace('<testcase classname="tests.e2e.test_smoke" name="test_flow" time="0.01"/>', "")
    with pytest.raises(gts.SuiteFailedError, match="e2e"):
        gts.ensure_browser_tests_ran({"Project": gts.parse_junit(no_e2e)})
    gts.ensure_browser_tests_ran({"Project": gts.parse_junit(PROJECT_XML)})       # passed -> no error


def test_main_refuses_when_browser_tests_were_skipped(tmp_path):
    green_scripts = SCRIPTS_XML.replace('<failure message="x">x</failure>', "").replace('<error message="e">e</error>', "")
    px, sx, csvf = tmp_path / "p.xml", tmp_path / "s.xml", tmp_path / "t.csv"
    px.write_text(E2E_SKIPPED_XML, encoding="utf-8")
    sx.write_text(green_scripts, encoding="utf-8")
    csvf.write_text(CSV_TEXT, encoding="utf-8")
    out = tmp_path / "gen"
    rc = gts.main(["--project-xml", str(px), "--scripts-xml", str(sx), "--traceability", str(csvf),
                   "--out-dir", str(out)])
    assert rc != 0
    assert not (out / "test_macros.tex").exists()


def test_render_macros_reports_browser_and_live_skips():
    res = {"Project": gts.parse_junit(PROJECT_XML), "scripts": gts.parse_junit(SCRIPTS_XML)}
    rows = [{"claim": "C1", "listed": 3, "passed": 3, "skipped": 0}]
    tex = gts.render_macros(res, rows, command="python x")
    for name, value in (("TestsProjectBrowserCollected", "1"), ("TestsProjectBrowserPassed", "1"),
                        ("TestsProjectSkippedLive", "1"), ("TestsProjectSkipped", "1")):
        assert BS + "newcommand{" + BS + name + "}{" + value + "}" in tex, name
    names = [ln.split("{", 2)[1].lstrip(BS).rstrip("}") for ln in tex.splitlines() if ln.startswith(BS + "newcommand")]
    assert all(n.isalpha() for n in names) and len(names) == len(set(names))
    assert "INS_E2E=1" in tex


def test_run_suite_enables_browser_tests_for_project(tmp_path, monkeypatch):
    seen = {}

    class Done:
        returncode, stdout, stderr = 0, "1 passed", ""

    def fake_run(cmd, cwd, env, **kw):
        seen[Path(cwd).name] = env
        Path([c for c in cmd if c.startswith("--junitxml=")][0].split("=", 1)[1]).write_text(
            PROJECT_XML, encoding="utf-8")
        return Done()

    monkeypatch.setattr(gts.subprocess, "run", fake_run)
    monkeypatch.delenv("INS_E2E", raising=False)
    monkeypatch.delenv("PLAYWRIGHT_BROWSERS_PATH", raising=False)
    gts.run_suite("Project", tmp_path, tmp_path / "p.xml")
    assert seen["Project"]["INS_E2E"] == "1"
    assert seen["Project"]["PLAYWRIGHT_BROWSERS_PATH"] == gts.DEFAULT_BROWSERS
    assert "INS_LIVE_LLM" not in seen["Project"]                       # реальні виклики LLM не запускаються
    monkeypatch.setenv("PLAYWRIGHT_BROWSERS_PATH", "X:/pw")
    gts.run_suite("Project", tmp_path, tmp_path / "p.xml")
    assert seen["Project"]["PLAYWRIGHT_BROWSERS_PATH"] == "X:/pw"      # явне значення не перезаписується
