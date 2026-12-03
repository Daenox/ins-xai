"""Tests for scripts/thesis/gen_macros.py (D24): data -> my_thesis/generated/macros.tex.

Every test builds a tiny fake repository in tmp_path; the Project test count is injected,
so no pytest subprocess runs here.
"""
import json
import re
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "thesis"))

import gen_macros  # noqa: E402

CONTENT_PY = '''
import json
import re
import shutil
class ContentError(ValueError):
    pass
def load_content(path=None, detector_ids=None):
    with open(path, encoding="utf-8") as f:
        return json.load(f)
'''


def _meta(root, key, cluster, year, verified=True):
    d = root / "materials" / "sources" / key
    d.mkdir(parents=True)
    (d / "meta.json").write_text(json.dumps({"key": key, "cluster": cluster, "year": year,
                                             "verified": verified}), encoding="utf-8")


def make_repo(root, n_tasks=3):
    (root / "Project" / "content").mkdir(parents=True)
    (root / "Project" / "content.py").write_text(CONTENT_PY, encoding="utf-8")
    tasks = [{"id": f"t{i}", "tests": [{"stdin": "", "expected": "1"}] * 2} for i in range(n_tasks)]
    data = {"topics": [{"id": "a"}, {"id": "b"}], "concepts": [{"id": "c1"}, {"id": "c2"}, {"id": "c3"}],
            "tasks": tasks, "misconceptions": [{"id": "M-X-01"}]}
    (root / "Project" / "content" / "curriculum.json").write_text(json.dumps(data), encoding="utf-8")
    _meta(root, "a2020", "xai-core", 2020)
    _meta(root, "b2023", "xai-core", 2023)
    _meta(root, "c2025", "its-sm", 2025)
    _meta(root, "d2024", "its-sm", 2024, verified=False)
    log = root / "docs" / "logs" / "ai-use"
    log.mkdir(parents=True)
    (log / "main.jsonl").write_text('{"a": 1}\n{"a": 2}\n\n', encoding="utf-8")
    (log / "wp1.jsonl").write_text('{"a": 3}\n', encoding="utf-8")
    gap = root / "materials" / "data" / "gap"
    gap.mkdir(parents=True)
    (gap / "screening.csv").write_text(
        "id,query_id,tool,rank,title,year,venue,doi_or_url,stage,decision,code,note\n"
        "S1-01,S1,X,1,T1,2024,V,u1,TA,exclude,E1,\n"
        "S1-02,S1,X,2,T2,2024,V,u2,TA,duplicate,,\n"
        "S2-01,S2,Y,1,T3,2025,V,u3,FT,exclude,E2,\n"
        "S2-02,S2,Y,2,T4,2025,V,u4,FT,include,,\n", encoding="utf-8")
    (root / "my_thesis" / "generated").mkdir(parents=True)
    return root


def values(root, tests=618):
    return {name: v for name, v, _src in gen_macros.collect(root, test_count=tests)}


def test_counts_from_data(tmp_path):
    v = values(make_repo(tmp_path))
    assert v["TestCount"] == "618"
    assert v["ContentTopics"] == "2"
    assert v["ContentConcepts"] == "3"
    assert v["ContentTasks"] == "3"
    assert v["ContentTestCases"] == "6"
    assert v["ContentMisconceptions"] == "1"
    assert v["LitVerified"] == "3"
    assert v["LitVerifiedXaiCore"] == "2"
    assert v["LitVerifiedItsSm"] == "1"
    assert v["LitRecentSharePct"] == "66,7"       # 2 of 3 verified are 2021-2026, decimal comma
    assert v["AiLogEntries"] == "3"                # blank lines are not entries
    assert v["AiLogActors"] == "2"
    assert v["GapScreened"] == "4"
    assert v["GapDuplicates"] == "1"
    assert v["GapSources"] == "3"                  # deduplicated records screened (gap log definition)
    assert v["GapFullText"] == "2"
    assert v["GapIncluded"] == "1"
    assert v["GapQueries"] == "2"


def test_changed_input_changes_macro(tmp_path):
    root = make_repo(tmp_path)
    before = gen_macros.render(gen_macros.collect(root, test_count=10))
    assert "\\newcommand{\\ContentTasks}{3}" in before
    make_repo_tasks = json.loads((root / "Project/content/curriculum.json").read_text(encoding="utf-8"))
    make_repo_tasks["tasks"].append({"id": "t9", "tests": []})
    (root / "Project/content/curriculum.json").write_text(json.dumps(make_repo_tasks), encoding="utf-8")
    after = gen_macros.render(gen_macros.collect(root, test_count=11))
    assert "\\newcommand{\\ContentTasks}{4}" in after
    assert "\\newcommand{\\TestCount}{11}" in after


def test_values_are_plain_numbers_with_source_comments(tmp_path):
    text = gen_macros.render(gen_macros.collect(make_repo(tmp_path), test_count=5))
    lines = [ln for ln in text.splitlines() if ln.startswith("\\newcommand")]
    assert lines
    for ln in lines:
        assert "% джерело:" in ln, ln
        name, value = ln.split("}{", 1)
        assert name[len("\\newcommand{\\"):].isalpha()
        number = value.split("}", 1)[0]
        assert number.replace(",", "").isdigit(), ln
    assert "ЗГЕНЕРОВАНО" in text and "gen_macros.py" in text and "НЕ РЕДАГУВАТИ" in text
    assert "peer" in text.lower()                  # the omitted share is explained in a comment


def test_output_is_deterministic_and_sorted(tmp_path):
    root = make_repo(tmp_path)
    a = gen_macros.render(gen_macros.collect(root, test_count=5))
    b = gen_macros.render(gen_macros.collect(root, test_count=5))
    assert a == b
    per_cluster = [ln for ln in a.splitlines() if ln.startswith("\\newcommand{\\LitVerified")][1:]
    assert len(per_cluster) == 2 and per_cluster == sorted(per_cluster)


def test_gap_omitted_without_screening(tmp_path):
    root = make_repo(tmp_path)
    (root / "materials/data/gap/screening.csv").unlink()
    text = gen_macros.render(gen_macros.collect(root, test_count=5))
    assert "\\GapSources" not in text
    assert "screening.csv" in text                 # comment says why the Gap macros are absent


def test_check_detects_drift(tmp_path, capsys):
    root = make_repo(tmp_path)
    out = root / "my_thesis/generated/macros.tex"
    assert gen_macros.main(["--root", str(root), "--test-count", "7"]) == 0
    assert out.exists()
    assert gen_macros.main(["--root", str(root), "--test-count", "7", "--check"]) == 0
    _meta(root, "e2026", "xaied", 2026)
    assert gen_macros.main(["--root", str(root), "--test-count", "7", "--check"]) == 1
    assert "LitVerified" in capsys.readouterr().out
    # --check never rewrites the file
    assert "\\newcommand{\\LitVerified}{3}" in out.read_text(encoding="utf-8")


def test_camel_case_names():
    assert gen_macros.camel("xai-core") == "XaiCore"
    assert gen_macros.camel("its-sm") == "ItsSm"
    assert gen_macros.camel("ua-sci2") == "UaSci"
    assert gen_macros.ua_number(66.666) == "66,7"
    assert gen_macros.ua_number(40.0) == "40,0"


def _test_macros(root, collected="518"):
    (root / "my_thesis" / "generated" / "test_macros.tex").write_text(
        "% ЗГЕНЕРОВАНО — НЕ РЕДАГУВАТИ ВРУЧНУ.\n"
        f"\\newcommand{{\\TestsProjectCollected}}{{{collected}}}% Project/: зібрано тестів\n"
        "\\newcommand{\\TestsProjectPassed}{516}% Project/: пройдено\n", encoding="utf-8")


def test_test_count_comes_from_the_test_summary_run(tmp_path, monkeypatch):
    """\\TestCount = \\TestsProjectCollected of generated/test_macros.tex (one run for every place, G-1)."""
    root = make_repo(tmp_path)
    _test_macros(root, "518")
    import subprocess
    monkeypatch.setattr(subprocess, "run",
                        lambda *a, **k: pytest.fail("gen_macros must not run pytest itself"))
    v = {name: (val, src) for name, val, src in gen_macros.collect(root)}
    assert v["TestCount"][0] == "518"
    assert "test_macros.tex" in v["TestCount"][1] and "gen_test_summary.py" in v["TestCount"][1]


def test_test_count_with_thin_space_grouping(tmp_path):
    root = make_repo(tmp_path)
    _test_macros(root, "12\\,295")
    assert values(root, tests=None)["TestCount"] == "12295"


def test_test_count_missing_summary_is_an_error(tmp_path):
    root = make_repo(tmp_path)
    with pytest.raises(ValueError, match="gen_test_summary.py"):
        gen_macros.collect(root)


def test_parse_pytest_collect():
    assert gen_macros.parse_collect("a\nb\n\n419 tests collected in 0.40s\n") == 419
    assert gen_macros.parse_collect("1 test collected in 0.1s") == 1
    assert gen_macros.parse_collect("12/15 tests collected (3 deselected) in 0.2s") == 12
    with pytest.raises(ValueError):
        gen_macros.parse_collect("ERROR collecting tests/x.py\n1 error in 0.3s")


# ---------------------------------------------------------------------------------------------
# \kdpuplural (D24 item 3) in my_thesis/kdpu-master.sty, compiled with LuaLaTeX.
# ---------------------------------------------------------------------------------------------
PLURAL_FIXTURE = ROOT / "scripts" / "tests" / "fixtures" / "thesis" / "kdpuplural" / "plural.tex"
EXPECTED_FORMS = {"R0": "many", "R1": "one", "R2": "few", "R4": "few", "R5": "many", "R11": "many",
                  "R12": "many", "R14": "many", "R21": "one", "R22": "few", "R25": "many", "R101": "one",
                  "R111": "many", "R112": "many", "X": "one", "E": "few", "T": "few"}


def plural_block(sty_text):
    m = re.search(r"^% >>> kdpuplural\n(.*?)^% <<< kdpuplural$", sty_text, re.M | re.S)
    assert m, "kdpu-master.sty has no '% >>> kdpuplural' ... '% <<< kdpuplural' block"
    return m.group(1)


def _lualatex():
    sys.path.insert(0, str(ROOT / "scripts" / "setup" / "tex_smoke"))
    import run_smoke  # noqa: E402
    try:
        return run_smoke.tex_exe("lualatex")
    except FileNotFoundError:
        return None


def test_kdpuplural_block_present():
    block = plural_block((ROOT / "my_thesis" / "kdpu-master.sty").read_text(encoding="utf-8"))
    assert "\kdpuplural" in block and "ExplSyntaxOn" in block


@pytest.mark.skipif(_lualatex() is None, reason="LuaLaTeX not installed")
def test_kdpuplural_lualatex(tmp_path):
    import subprocess
    import pymupdf
    (tmp_path / "kdpuplural-block.tex").write_text(
        plural_block((ROOT / "my_thesis" / "kdpu-master.sty").read_text(encoding="utf-8")), encoding="utf-8")
    shutil.copy(PLURAL_FIXTURE, tmp_path / "plural.tex")
    for _ in range(2):                              # second pass: \totvalue reads the total from the aux
        proc = subprocess.run([_lualatex(), "-interaction=nonstopmode", "-halt-on-error", "plural.tex"],
                              cwd=tmp_path, capture_output=True, text=True, encoding="utf-8", errors="replace")
        assert proc.returncode == 0, proc.stdout[-2000:]
    with pymupdf.open(tmp_path / "plural.pdf") as doc:
        text = "".join(p.get_text() for p in doc)
    got = dict(re.findall(r"(\w+)=(\w+);", text))
    assert got == EXPECTED_FORMS


def test_retired_sources_are_not_counted(tmp_path):
    root = make_repo(tmp_path)
    _meta(root, "old2019", "retired", 2019)
    v = values(root)
    assert v["LitVerified"] == "3"
    assert "LitVerifiedRetired" not in v
    assert v["LitRecentSharePct"] == "66,7"


def _llm_summary(root, **over):
    d = root / "materials" / "data" / "llm-samples"
    d.mkdir(parents=True, exist_ok=True)
    s = {"run_date": "2026-12-02", "total": 24, "models_used": ["model-b", "model-a"],
         "by_outcome": {"shown": 15, "labelled": 2, "replaced": 5, "api_error": 1, "other": 1},
         "replaced_reasons": {"guard": 3, "rejected_refs": 2}, "dry_run": False}
    s.update(over)
    (d / "summary.json").write_text(json.dumps(s), encoding="utf-8")


def test_llm_run_macros_from_summary(tmp_path):
    root = make_repo(tmp_path)
    _llm_summary(root)
    v = values(root)
    assert v["LlmRunTotal"] == "24"
    assert v["LlmRunShown"] == "15"
    assert v["LlmRunLabelled"] == "2"
    assert v["LlmRunReplaced"] == "5"
    assert v["LlmRunReplacedGuard"] == "3"
    assert v["LlmRunReplacedRefs"] == "2"
    assert v["LlmRunReplacedBadResponse"] == "0"
    assert v["LlmRunErrors"] == "1"
    assert v["LlmRunOther"] == "1"
    assert v["LlmRunModels"] == r"\texttt{model-a}, \texttt{model-b}"
    assert v["LlmRunDate"] == "02.12.2026"
    text = gen_macros.render(gen_macros.collect(root, test_count=5))
    assert "summary.json" in text and "LlmRunShown" in text
    assert "% --- Llm" in text
    for line in text.splitlines():                   # the meaning of every LlmRun macro is in its comment
        if line.startswith(r"\newcommand{\LlmRun"):
            assert "% джерело: materials/data/llm-samples/summary.json" in line, line


def _llm_history(root):
    d = root / "materials" / "data" / "llm-samples"
    d.mkdir(parents=True, exist_ok=True)
    (d / "summary-run1-before-guard-fixes.json").write_text(json.dumps(
        {"run_date": "2026-12-02", "total": 24, "by_outcome": {"shown": 19, "api_error": 5}}), encoding="utf-8")
    (d / "2026-12-02-replay.json").write_text(json.dumps({"meta": {}, "runs": {
        "2026-12-02-run1-before-guard-fixes.jsonl": {"totals": {
            "replies": 24, "original": {"api_error": 5, "shown": 19}, "replay": {"not_replayed": 5, "replaced": 1,
                                                                                "shown": 18},
            "changed": 1, "now_blocked": 1, "not_replayed": 5}},
        "2026-12-02-run.jsonl": {"totals": {
            "replies": 24, "original": {"labelled": 1, "replaced": 1, "shown": 22},
            "replay": {"labelled": 1, "replaced": 2, "shown": 21}, "changed": 2, "now_blocked": 1,
            "not_replayed": 0}}}}), encoding="utf-8")


def test_llm_first_run_and_replay_macros(tmp_path):
    root = make_repo(tmp_path)
    _llm_summary(root)
    _llm_history(root)
    v = values(root)
    assert v["LlmFirstRunTotal"] == "24"
    assert v["LlmFirstRunShown"] == "19"
    assert v["LlmFirstRunErrors"] == "5"
    assert v["LlmReplayFirstReplayed"] == "19"
    assert v["LlmReplayFirstNotReplayed"] == "5"
    assert v["LlmReplayFirstNowBlocked"] == "1"
    assert v["LlmReplaySecondReplayed"] == "24"
    assert v["LlmReplaySecondNowBlocked"] == "1"
    assert v["LlmReplaySecondShown"] == "21"
    assert v["LlmReplayNowBlocked"] == "2"
    assert v["LlmReplayOtherChanged"] == "1"          # changed minus now_blocked, both runs
    text = gen_macros.render(gen_macros.collect(root, test_count=5))
    for line in text.splitlines():
        if line.startswith(r"\newcommand{\LlmReplay"):
            assert "% джерело: materials/data/llm-samples/2026-12-02-replay.json" in line, line
        if line.startswith(r"\newcommand{\LlmFirstRun"):
            assert "% джерело: materials/data/llm-samples/summary-run1-before-guard-fixes.json" in line, line


def test_llm_history_macros_omitted_without_files(tmp_path):
    root = make_repo(tmp_path)
    _llm_summary(root)
    v = values(root)
    assert not any(k.startswith(("LlmFirstRun", "LlmReplay")) for k in v)


def test_llm_run_macros_omitted_without_summary_or_for_dry_run(tmp_path):
    root = make_repo(tmp_path)
    text = gen_macros.render(gen_macros.collect(root, test_count=5))
    assert r"\LlmRunTotal" not in text and "llm-samples/summary.json" in text      # comment says why
    _llm_summary(root, dry_run=True)
    assert "LlmRunTotal" not in values(root)
