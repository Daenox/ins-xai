"""Tests for scripts/logs/author_review.py: the author's approval of every AI-use log entry.

Only tmp_path fixtures are used; the real log and the real approvals file are never read or written.
"""
import hashlib
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "logs"))

import author_review as ar  # noqa: E402


def rec(actor, kind="code", outputs="Project/app.py", review="pending", model="claude-opus-5-5", effort="high",
        ts="2026-11-30T10:00:00+00:00", inputs="task"):
    return {"ts": ts, "actor": actor, "model": model, "effort": effort, "kind": kind, "inputs": inputs,
            "outputs": outputs, "commit": "", "human_review": review}


def write_log(log_dir, stem, records, blank_after_first=False):
    log_dir.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps(r, ensure_ascii=False) for r in records]
    if blank_after_first and lines:
        lines.insert(1, "")
    (log_dir / f"{stem}.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")


@pytest.fixture
def log(tmp_path):
    d = tmp_path / "ai-use"
    write_log(d, "main", [
        rec("main", "plan", "docs/plans/p.md", review="approved by user (plan mode)"),
        rec("main", "code", "scripts/a.py; scripts/tests/test_a.py", review="main session: tests green"),
        rec("main", "code", "scripts/b.py"),
        rec("main", "text", "my_thesis/chapters/intro.tex", review="pending"),
    ])
    write_log(d, "writer-s1-1", [rec("writer-s1-1", "text", "my_thesis/chapters/ch1/s1-1.tex")],
              blank_after_first=False)
    write_log(d, "delphi-panel", [
        rec("delphi-panel", "delphi-response", "materials/delphi/r1/p01.json", review="data, not edited"),
        rec("delphi-panel", "delphi-procedure", "materials/delphi/r1/prompts/", review="pending"),
    ], blank_after_first=True)
    return d


@pytest.fixture
def approvals(tmp_path):
    return tmp_path / "ai-use-approvals.jsonl"


# --- identity --------------------------------------------------------------------------------

def test_entry_hash_is_sha256_of_canonical_json():
    r = {"b": 1, "a": "ї"}
    want = hashlib.sha256(json.dumps(r, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
                          .encode("utf-8")).hexdigest()
    assert ar.entry_hash(r) == want
    assert ar.entry_hash({"a": "ї", "b": 1}) == want                 # key order does not matter


def test_hash_ignores_line_endings_and_whitespace_but_not_content(tmp_path):
    d1, d2 = tmp_path / "x", tmp_path / "y"
    d1.mkdir()
    d2.mkdir()
    r = rec("main")
    (d1 / "main.jsonl").write_bytes((json.dumps(r) + "\r\n").encode("utf-8"))
    (d2 / "main.jsonl").write_text(json.dumps(r, indent=None, separators=(" ,", " : ")) + "\n", encoding="utf-8")
    assert ar.load_entries(d1)[0]["sha256"] == ar.load_entries(d2)[0]["sha256"]
    r2 = dict(r, outputs="Project/app.py ")
    (d2 / "main.jsonl").write_text(json.dumps(r2) + "\n", encoding="utf-8")
    assert ar.load_entries(d1)[0]["sha256"] != ar.load_entries(d2)[0]["sha256"]


def test_load_entries_ids_packages_and_order(log):
    got = ar.load_entries(log)
    ids = [e["entry"] for e in got]
    # files sorted by name; line numbers are physical (the blank line in delphi-panel is counted)
    assert ids == ["delphi-panel:1", "delphi-panel:3", "main:1", "main:2", "main:3", "main:4", "writer-s1-1:1"]
    pk = {e["entry"]: e["package"] for e in got}
    assert pk["main:1"] == "main/plan" and pk["main:2"] == "main/code" and pk["main:4"] == "main/text"
    assert pk["delphi-panel:1"] == "delphi-panel/delphi-response"
    assert pk["delphi-panel:3"] == "delphi-panel/delphi-procedure"
    assert pk["writer-s1-1:1"] == "writer-s1-1"                       # other files: one package per file
    assert got[2]["record"]["outputs"] == "docs/plans/p.md"
    assert got[2]["sha256"] == ar.entry_hash(got[2]["record"])


def test_load_entries_rejects_bad_lines(tmp_path):
    d = tmp_path / "ai-use"
    d.mkdir()
    (d / "main.jsonl").write_text("{not json\n", encoding="utf-8")
    with pytest.raises(ValueError, match="main.jsonl:1"):
        ar.load_entries(d)
    (d / "main.jsonl").write_text("[1, 2]\n", encoding="utf-8")
    with pytest.raises(ValueError, match="main.jsonl:1"):
        ar.load_entries(d)


def test_approvals_file_outside_the_log_glob():
    assert ar.APPROVALS.name == "ai-use-approvals.jsonl"
    assert ar.APPROVALS.parent == ar.LOG_DIR.parent                 # docs/logs/, not docs/logs/ai-use/
    assert ar.LOG_DIR.parts[-3:] == ("docs", "logs", "ai-use")


# --- approvals and state ---------------------------------------------------------------------

def test_load_approvals_missing_file_is_empty(approvals):
    assert ar.load_approvals(approvals) == set()


def test_state_without_approvals_nothing_is_approved(log, approvals):
    st = ar.approval_state(log, approvals)
    assert st["total"] == 7 and st["approved"] == 0
    assert st["unapproved"] == ["delphi-panel:1", "delphi-panel:3", "main:1", "main:2", "main:3", "main:4",
                                "writer-s1-1:1"]
    assert list(st["packages"]) == sorted(st["packages"])            # stable order
    assert st["packages"]["main/code"] == {"total": 2, "approved": 0, "unapproved": 2}


def test_self_asserted_human_review_is_not_an_approval(log, approvals):
    """«approved by user …» in human_review is written by whoever logged the line: only an approvals line counts."""
    assert not hasattr(ar, "LEGACY_PREFIX") and not hasattr(ar, "is_legacy_approved")
    st = ar.approval_state(log, approvals)
    assert "main:1" in st["unapproved"]                              # human_review «approved by user (plan mode)»
    assert st["packages"]["main/plan"] == {"total": 1, "approved": 0, "unapproved": 1}
    ar.main(["--log-dir", str(log), "--approvals", str(approvals), "approve", "--entry", "main:1",
             "--basis", "user: «план схвалюю», 2026-12-01"])
    assert "main:1" not in ar.approval_state(log, approvals)["unapproved"]


def test_approve_package_appends_lines_and_skips_approved(log, approvals, capsys):
    rc = ar.main(["--log-dir", str(log), "--approvals", str(approvals), "approve", "--package", "main/code",
                  "--package", "main/plan", "--basis", "user answer «так, схвалюю» 2026-12-01"])
    assert rc == 0
    assert "3" in capsys.readouterr().out
    lines = [json.loads(x) for x in approvals.read_text(encoding="utf-8").splitlines()]
    assert [x["entry"] for x in lines] == ["main:1", "main:2", "main:3"]
    assert [x["package"] for x in lines] == ["main/plan", "main/code", "main/code"]
    for x in lines:
        assert set(x) == {"ts", "entry", "sha256", "package", "approved_by", "basis", "recorded_by"}
        assert x["approved_by"] == "author" and x["recorded_by"] == "main"
        assert x["basis"] == "user answer «так, схвалюю» 2026-12-01"
    st = ar.approval_state(log, approvals)
    assert st["approved"] == 3 and st["packages"]["main/code"]["unapproved"] == 0
    # a second run approves nothing new and appends nothing
    ar.main(["--log-dir", str(log), "--approvals", str(approvals), "approve", "--package", "main/code",
             "--basis", "again"])
    assert len(approvals.read_text(encoding="utf-8").splitlines()) == 3


def test_approve_single_entries_and_recorded_by(log, approvals):
    rc = ar.main(["--log-dir", str(log), "--approvals", str(approvals), "approve", "--entry", "writer-s1-1:1",
                  "--entry", "delphi-panel:3", "--basis", "user: «ок» 2026-12-01", "--recorded-by", "someone"])
    assert rc == 0
    lines = [json.loads(x) for x in approvals.read_text(encoding="utf-8").splitlines()]
    assert sorted(x["entry"] for x in lines) == ["delphi-panel:3", "writer-s1-1:1"]
    assert all(x["recorded_by"] == "someone" for x in lines)
    assert ar.approval_state(log, approvals)["approved"] == 2


@pytest.mark.parametrize("args", [
    ["--package", "nope", "--basis", "b"],
    ["--package", "main", "--basis", "b"],                          # main is split by kind
    ["--entry", "main:99", "--basis", "b"],
    ["--package", "main/code", "--basis", "   "],
    ["--basis", "b"],                                               # nothing selected
])
def test_approve_refuses_unknown_ids_and_empty_basis(log, approvals, args):
    with pytest.raises(SystemExit) as e:
        ar.main(["--log-dir", str(log), "--approvals", str(approvals), "approve"] + args)
    assert e.value.code == 2
    assert not approvals.exists()


def test_edit_voids_approval(log, approvals):
    ar.main(["--log-dir", str(log), "--approvals", str(approvals), "approve", "--entry", "writer-s1-1:1",
             "--basis", "user: «так» 2026-12-01"])
    assert "writer-s1-1:1" not in ar.approval_state(log, approvals)["unapproved"]
    write_log(log, "writer-s1-1", [rec("writer-s1-1", "text", "my_thesis/chapters/ch1/s1-1.tex; змінено")])
    assert "writer-s1-1:1" in ar.approval_state(log, approvals)["unapproved"]


def test_load_approvals_rejects_bad_lines(approvals):
    approvals.write_text('{"entry": "main:1"}\n', encoding="utf-8")     # no sha256
    with pytest.raises(ValueError):
        ar.load_approvals(approvals)


# --- CLI: status and digest ------------------------------------------------------------------

def test_status_text_and_json(log, approvals, capsys):
    assert ar.main(["--log-dir", str(log), "--approvals", str(approvals), "status"]) == 0
    out = capsys.readouterr().out
    assert "7" in out and "main/code" in out and "writer-s1-1" in out
    assert ar.main(["--log-dir", str(log), "--approvals", str(approvals), "status", "--json"]) == 0
    st = json.loads(capsys.readouterr().out)
    assert st["total"] == 7 and st["approved"] == 0 and len(st["unapproved"]) == 7


def test_digest_lists_unapproved_packages_only(log, approvals, tmp_path):
    ar.approve(log, approvals, packages=["main/plan"], basis="user: «так», 2026-12-01")
    out = tmp_path / "digest.md"
    assert ar.main(["--log-dir", str(log), "--approvals", str(approvals), "digest", "--out", str(out)]) == 0
    md = out.read_text(encoding="utf-8")
    assert "main/code" in md and "writer-s1-1" in md and "delphi-panel/delphi-response" in md
    assert "main/plan" not in md                                    # fully approved: nothing to review
    assert "scripts/a.py; scripts/tests/test_a.py" in md and "scripts/b.py" in md
    assert "main session: tests green" in md                         # human_review notes
    assert "claude-opus-5-5" in md and "high" in md
    assert "`main:2`" in md and "`main:3`" in md
    # deterministic
    out2 = tmp_path / "digest2.md"
    ar.main(["--log-dir", str(log), "--approvals", str(approvals), "digest", "--out", str(out2)])
    assert out2.read_text(encoding="utf-8") == md


def test_digest_lists_inputs_deduplicated_before_outputs(tmp_path, approvals):
    d = tmp_path / "ai-use"
    long_inputs = "plan Task 9 " + "y " * 400 + "docs/plans/2026-11-26-master-plan.md"
    write_log(d, "wp0", [rec("wp0", "code", "Project/a.py", inputs="plan Task 0.1"),
                         rec("wp0", "code", "Project/b.py", inputs="plan Task 0.1"),
                         rec("wp0", "code", "Project/c.py", inputs=long_inputs)])
    out = tmp_path / "digest.md"
    ar.main(["--log-dir", str(d), "--approvals", str(approvals), "digest", "--out", str(out)])
    md = out.read_text(encoding="utf-8")
    head = "Вхідні дані (inputs, без повторів):"
    assert md.count(head) == 1
    assert md.index(head) < md.index("Результати (outputs, без повторів):")
    assert md.count("- plan Task 0.1\n") == 1                       # deduplicated
    assert long_inputs not in md and "docs/plans/2026-11-26-master-plan.md" in md   # shortened, path kept


def test_digest_dedups_outputs_and_shortens_long_ones_keeping_paths(tmp_path, approvals):
    d = tmp_path / "ai-use"
    long_text = "x " * 400 + "see materials/sources/kohn2019/notes.md and Project/app.py"
    write_log(d, "lit-its", [rec("lit-its", "literature", "materials/sources/a/meta.json"),
                             rec("lit-its", "literature", "materials/sources/a/meta.json"),
                             rec("lit-its", "literature", long_text)])
    out = tmp_path / "digest.md"
    ar.main(["--log-dir", str(d), "--approvals", str(approvals), "digest", "--out", str(out)])
    md = out.read_text(encoding="utf-8")
    assert md.count("materials/sources/a/meta.json") == 1
    assert long_text not in md
    assert "materials/sources/kohn2019/notes.md" in md and "Project/app.py" in md


def test_shorten_keeps_short_and_list_outputs():
    assert ar.shorten("abc") == "abc"
    assert ar.outputs_text(["a/b.py", "c/d.py"]) == "a/b.py; c/d.py"
    s = ar.shorten("y" * 1000 + " docs/x.md")
    assert len(s) < 600 and "docs/x.md" in s
