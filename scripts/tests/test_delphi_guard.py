"""Tests for scripts/delphi/panelist_guard.py: the PreToolUse path guard of the simulated panel.

Hook inputs are SYNTHESISED from the documented hook format (fixtures hook_*.json and dicts below),
not recorded from a real run: the exact `agent_type` value is verified only in the smoke test S0.
Nothing here touches the real materials/delphi/: every test builds its own project root in tmp_path.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
GUARD = ROOT / "scripts" / "delphi" / "panelist_guard.py"
FIXTURES = ROOT / "scripts" / "tests" / "fixtures" / "delphi"
sys.path.insert(0, str(ROOT / "scripts" / "delphi"))

import panelist_guard as pg  # noqa: E402

DENY_MSG = "Доступ до цього файлу не передбачено процедурою.".encode("utf-8")
IS_NT = os.name == "nt"


def make_project(tmp_path, round_code="R1", active_text=None):
    root = tmp_path / "proj"
    d = root / "materials" / "delphi"
    for sub in ("packet", "instruments", "responses", "audit"):
        (d / round_code / sub).mkdir(parents=True)
    (d / round_code / "packet" / "00-instructions.md").write_text("instr", encoding="utf-8")
    (d / round_code / "packet" / "P1.md").write_text("p1", encoding="utf-8")
    (d / round_code / "packet" / "P8-img").mkdir()
    (d / round_code / "packet" / "P8-img" / "S1.png").write_bytes(b"png")
    for pid in ("P03", "P04", "PL1"):
        (d / round_code / "instruments" / f"{pid}.json").write_text("{}", encoding="utf-8")
        (d / round_code / "responses" / f"{pid}.json").write_text("{}", encoding="utf-8")
    (d / round_code / "instruments" / "P03.part2.json").write_text("{}", encoding="utf-8")
    (d / "items").mkdir()
    (d / "items" / "items-A1.json").write_text("{}", encoding="utf-8")
    (root / "docs" / "state" / "delphi").mkdir(parents=True)
    (root / "docs" / "state" / "delphi" / f"{round_code}-P03.md").write_text("started", encoding="utf-8")
    (root / "docs" / "state" / "delphi" / f"{round_code}-P04.md").write_text("started", encoding="utf-8")
    (root / "docs" / "specs").mkdir(parents=True)
    (root / "docs" / "specs" / "delphi-protocol.md").write_text("secret", encoding="utf-8")
    (root / "CLAUDE.md").write_text("claude", encoding="utf-8")
    (d / "ACTIVE_ROUND").write_text(round_code if active_text is None else active_text, encoding="utf-8")
    return root


def hook(root, tool, path, agent_type="delphi-panelist-p03", **extra):
    h = {"hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": {"file_path": path},
         "agent_id": "a1b2c3", "agent_type": agent_type, "cwd": str(root)}
    h.update(extra)
    return h


def p(root, *parts):
    return str(root.joinpath(*parts))


@pytest.fixture
def proj(tmp_path):
    return make_project(tmp_path)


def allowed(root, tool, path, **kw):
    return pg.decide(hook(root, tool, path, **kw), root).allow


# ------------------------------------------------------------------ allowed paths

@pytest.mark.parametrize("tool,parts", [
    ("Read", ("materials", "delphi", "R1", "packet", "00-instructions.md")),
    ("Read", ("materials", "delphi", "R1", "packet", "P1.md")),
    ("Read", ("materials", "delphi", "R1", "packet", "P8-img", "S1.png")),
    ("Read", ("materials", "delphi", "R1", "instruments", "P03.json")),
    ("Read", ("materials", "delphi", "R1", "instruments", "P03.part2.json")),
    ("Read", ("materials", "delphi", "R1", "responses", "P03.json")),
    ("Read", ("materials", "delphi", "R1", "responses", "P03.try2.json")),
    ("Read", ("docs", "state", "delphi", "R1-P03.md")),
    ("Write", ("materials", "delphi", "R1", "responses", "P03.json")),
    ("Write", ("materials", "delphi", "R1", "responses", "P03.try2.json")),
    ("Write", ("materials", "delphi", "R1", "responses", "P03.try3.json")),
    ("Write", ("docs", "state", "delphi", "R1-P03.md")),
])
def test_allowed(proj, tool, parts):
    assert allowed(proj, tool, p(proj, *parts))


def test_allowed_forward_slashes_and_noop_dots(proj):
    path = str(proj).replace("\\", "/") + "/materials/delphi/./R1/packet/../packet/P1.md"
    assert allowed(proj, "Read", path)


def test_allowed_pilot_persona_in_pilot_round(tmp_path):
    root = make_project(tmp_path, "R0")
    (root / "materials" / "delphi" / "R0" / "instruments" / "PL1.json").write_text("{}", encoding="utf-8")
    assert allowed(root, "Read", p(root, "materials", "delphi", "R0", "instruments", "PL1.json"),
                   agent_type="delphi-panelist-pl1")


def test_allowed_smoke_round_uses_panel_types(tmp_path):
    root = make_project(tmp_path, "S0")
    assert allowed(root, "Read", p(root, "materials", "delphi", "S0", "packet", "P1.md"))


def test_retest_round_name(tmp_path):
    root = make_project(tmp_path, "R1-RT")
    assert allowed(root, "Read", p(root, "materials", "delphi", "R1-RT", "packet", "P1.md"))
    assert not allowed(root, "Read", p(root, "materials", "delphi", "R1", "packet", "P1.md"))


# ------------------------------------------------------------------ denied paths

@pytest.mark.parametrize("tool,parts", [
    ("Read", ("materials", "delphi", "R1", "instruments", "P04.json")),        # other panelist's instrument
    ("Read", ("materials", "delphi", "R1", "responses", "P04.json")),          # other panelist's response
    ("Write", ("materials", "delphi", "R1", "responses", "P04.json")),
    ("Read", ("docs", "state", "delphi", "R1-P04.md")),
    ("Write", ("docs", "state", "delphi", "R1-P04.md")),
    ("Read", ("materials", "delphi", "items", "items-A1.json")),               # item bank / sentinel key
    ("Read", ("CLAUDE.md",)),
    ("Read", ("docs", "specs", "delphi-protocol.md")),
    ("Read", ("materials", "delphi", "ACTIVE_ROUND")),
    ("Read", ("materials", "delphi", "R1", "audit", "guard.log")),
    ("Write", ("materials", "delphi", "R1", "packet", "00-instructions.md")),  # write into packet
    ("Write", ("materials", "delphi", "R1", "instruments", "P03.json")),       # write into instruments
    ("Write", ("materials", "delphi", "R1", "responses", "P03.try4.json")),
    ("Write", ("materials", "delphi", "R1", "responses", "P03.json.bak")),
    ("Write", ("materials", "delphi", "R1", "responses", "evil.json")),
    ("Read", ("materials", "delphi", "R2", "packet", "P1.md")),                # another round
    ("Read", ("materials", "delphi", "R1", "packet")),                         # the directory itself
    ("Read", ("materials", "delphi", "R1", "instruments", "P03.partX.json")),
    ("Read", ("materials", "delphi", "R1", "instruments", "P030.json")),
])
def test_denied(proj, tool, parts):
    assert not allowed(proj, tool, p(proj, *parts))


def test_denied_dotdot_traversal(proj):
    path = p(proj, "materials", "delphi", "R1", "packet", "..", "..", "..", "..", "CLAUDE.md")
    assert not allowed(proj, "Read", path)
    path2 = p(proj, "materials", "delphi", "R1", "packet", "..", "instruments", "P04.json")
    assert not allowed(proj, "Read", path2)


def test_denied_mixed_slashes_traversal(proj):
    path = str(proj).replace("\\", "/") + "/materials\\delphi/R1\\packet/..\\..\\..\\CLAUDE.md"
    assert not allowed(proj, "Read", path)


@pytest.mark.skipif(not IS_NT, reason="case-insensitive file system semantics")
def test_case_variants_resolve_to_allowed_file_but_not_to_other_files(proj):
    assert allowed(proj, "Read", p(proj, "MATERIALS", "Delphi", "r1", "PACKET", "p1.MD"))
    assert not allowed(proj, "Read", p(proj, "CLAUDE.MD"))
    assert not allowed(proj, "Read", p(proj, "MATERIALS", "DELPHI", "R1", "RESPONSES", "p04.JSON"))


@pytest.mark.skipif(not IS_NT, reason="Windows path syntax")
def test_denied_extended_length_prefix_variants(proj):
    plain = p(proj, "CLAUDE.md")
    assert not allowed(proj, "Read", "\\\\?\\" + plain)
    assert not allowed(proj, "Read", "//?/" + plain.replace("\\", "/"))
    # the prefix does not hide an allowed path either way (it is normalised, then judged on its merits)
    assert allowed(proj, "Read", "\\\\?\\" + p(proj, "materials", "delphi", "R1", "packet", "P1.md"))
    assert not allowed(proj, "Read", "\\\\?\\UNC\\server\\share\\x.md")


@pytest.mark.skipif(not IS_NT, reason="NTFS alternate data streams")
@pytest.mark.parametrize("suffix", ["::$DATA", ":stream", ":stream:$DATA"])
def test_denied_alternate_data_streams(proj, suffix):
    base = p(proj, "materials", "delphi", "R1", "responses", "P03.json")
    assert not allowed(proj, "Read", base + suffix)
    assert not allowed(proj, "Write", base + suffix)


@pytest.mark.parametrize("name", ["P03.json.", "P03.json ", "P03.json . "])
def test_denied_trailing_dot_or_space(proj, name):
    # built by string concatenation: pathlib would silently strip the trailing space itself
    assert not allowed(proj, "Read", p(proj, "materials", "delphi", "R1", "responses") + os.sep + name)


def test_denied_relative_empty_and_non_string_paths(proj):
    assert not allowed(proj, "Read", "materials/delphi/R1/packet/P1.md")
    assert not allowed(proj, "Read", "")
    assert not allowed(proj, "Read", "   ")
    assert not allowed(proj, "Read", None)
    assert not allowed(proj, "Read", 123)
    assert not allowed(proj, "Read", ["a"])
    assert not allowed(proj, "Read", p(proj, "materials", "delphi", "R1", "packet", "P1.md") + "\x00.png")


def test_denied_outside_root_absolute(proj, tmp_path):
    other = tmp_path / "other"
    other.mkdir()
    (other / "x.md").write_text("x", encoding="utf-8")
    assert not allowed(proj, "Read", str(other / "x.md"))
    assert not allowed(proj, "Read", str(tmp_path.anchor) + "Windows" if IS_NT else "/etc/passwd")


def test_denied_sibling_dir_with_root_prefix(tmp_path):
    root = make_project(tmp_path)
    evil = tmp_path / "proj-evil"
    (evil / "materials" / "delphi" / "R1" / "packet").mkdir(parents=True)
    (evil / "materials" / "delphi" / "R1" / "packet" / "P1.md").write_text("x", encoding="utf-8")
    assert not allowed(root, "Read", str(evil / "materials" / "delphi" / "R1" / "packet" / "P1.md"))


def test_denied_symlink_or_junction_leading_outside(proj, tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "secret.md").write_text("secret", encoding="utf-8")
    link = proj / "materials" / "delphi" / "R1" / "packet" / "linked"
    made = False
    try:
        os.symlink(outside, link, target_is_directory=True)
        made = True
    except (OSError, NotImplementedError):
        if IS_NT:
            r = subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(outside)],
                               capture_output=True, text=True)
            made = r.returncode == 0
    if not made:
        pytest.skip("cannot create symlink or junction here")
    assert (link / "secret.md").exists()
    assert not allowed(proj, "Read", str(link / "secret.md"))


@pytest.mark.parametrize("tool", ["Bash", "Edit", "Glob", "Grep", "NotebookEdit", "read", "READ", "", None])
def test_denied_other_tools(proj, tool):
    h = hook(proj, "Read", p(proj, "materials", "delphi", "R1", "packet", "P1.md"))
    h["tool_name"] = tool
    assert not pg.decide(h, proj).allow


@pytest.mark.parametrize("agent_type", [None, "", "general-purpose", "delphi-panelist", "delphi-panelist-p13",
                                        "delphi-panelist-p00", "delphi-panelist-p3", "Delphi-Panelist-P03",
                                        "delphi-panelist-p03 ", "delphi-panelist-pl3", 7])
def test_denied_unknown_agent_type(proj, agent_type):
    h = hook(proj, "Read", p(proj, "materials", "delphi", "R1", "packet", "P1.md"))
    h["agent_type"] = agent_type
    assert not pg.decide(h, proj).allow
    h2 = dict(h)
    h2.pop("agent_type")
    assert not pg.decide(h2, proj).allow


def test_pilot_persona_denied_in_panel_round_and_panel_denied_in_pilot(tmp_path):
    root = make_project(tmp_path)
    assert not allowed(root, "Read", p(root, "materials", "delphi", "R1", "instruments", "PL1.json"),
                       agent_type="delphi-panelist-pl1")
    root2 = make_project(tmp_path / "second", "R0")
    assert not allowed(root2, "Read", p(root2, "materials", "delphi", "R0", "instruments", "P03.json"))


@pytest.mark.parametrize("active", [None, "NONE", "none", "", "  \n", "R9", "R1 R2", "../R1", "R1\x00",
                                    "materials", "R1/packet"])
def test_denied_when_active_round_missing_none_or_garbage(tmp_path, active):
    root = make_project(tmp_path, active_text="x" if active is None else active)
    if active is None:
        (root / "materials" / "delphi" / "ACTIVE_ROUND").unlink()
    assert not allowed(root, "Read", p(root, "materials", "delphi", "R1", "packet", "P1.md"))


def test_active_round_tolerates_bom_crlf_and_spaces(tmp_path):
    root = make_project(tmp_path)
    (root / "materials" / "delphi" / "ACTIVE_ROUND").write_bytes(b"\xef\xbb\xbfR1\r\n")
    assert allowed(root, "Read", p(root, "materials", "delphi", "R1", "packet", "P1.md"))
    (root / "materials" / "delphi" / "ACTIVE_ROUND").write_bytes(b"  R1  \n\n")
    assert allowed(root, "Read", p(root, "materials", "delphi", "R1", "packet", "P1.md"))


@pytest.mark.parametrize("bad", [None, [], "str", 5, {}, {"tool_name": "Read"}, {"tool_name": "Read", "tool_input": None},
                                 {"tool_name": "Read", "tool_input": []}, {"tool_name": "Read", "tool_input": {}}])
def test_denied_malformed_hook_input(proj, bad):
    assert not pg.decide(bad, proj).allow


def test_denied_when_root_is_unusable(tmp_path):
    ghost = tmp_path / "does-not-exist"
    h = hook(ghost, "Read", str(ghost / "materials" / "delphi" / "R1" / "packet" / "P1.md"))
    assert not pg.decide(h, ghost).allow


@pytest.mark.skipif(not IS_NT, reason="short-name and case variants of the root are a Windows matter")
def test_root_short_name_variant_still_matches(tmp_path):
    root = make_project(tmp_path)
    upper = Path(str(root).upper())
    assert allowed(root, "Read", str(upper / "materials" / "delphi" / "R1" / "packet" / "P1.md"))


# ------------------------------------------------------------------ the decision log

def test_every_decision_is_logged_with_raw_agent_type(proj):
    pg.decide(hook(proj, "Read", p(proj, "materials", "delphi", "R1", "packet", "P1.md")), proj, log=True)
    pg.decide(hook(proj, "Read", p(proj, "CLAUDE.md"), agent_type="Strange-Type"), proj, log=True)
    log = proj / "materials" / "delphi" / "R1" / "audit" / "guard.log"
    rows = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
    assert [r["decision"] for r in rows] == ["allow", "deny"]
    assert rows[0]["agent_id"] == "a1b2c3"
    assert rows[0]["agent_type"] == "delphi-panelist-p03"
    assert rows[0]["tool"] == "Read"
    assert rows[1]["agent_type"] == "Strange-Type"          # raw value logged even when it is not understood
    assert {"ts", "path", "reason"} <= set(rows[0])


def test_decisions_without_valid_round_go_to_unscoped_log(tmp_path):
    root = make_project(tmp_path, active_text="NONE")
    pg.decide(hook(root, "Read", p(root, "CLAUDE.md")), root, log=True)
    assert (root / "materials" / "delphi" / "guard-unscoped.log").exists()
    assert not (root / "materials" / "delphi" / "R1" / "audit" / "guard.log").exists()


# ------------------------------------------------------------------ the process (hook contract)

def run_guard(root, stdin_bytes, script=GUARD, env_extra=None):
    env = dict(os.environ)
    env["CLAUDE_PROJECT_DIR"] = str(root)
    env["PYTHONUTF8"] = "1"
    env.update(env_extra or {})
    return subprocess.run([sys.executable, str(script)], input=stdin_bytes, capture_output=True, env=env,
                          timeout=60)


def fixture_bytes(name, root):
    text = (FIXTURES / name).read_text(encoding="utf-8").replace("{{ROOT}}", str(root).replace("\\", "/"))
    return text.encode("utf-8")


def test_process_allows_fixture_inputs(proj):
    for name in ("hook_read_packet.json", "hook_write_response.json"):
        r = run_guard(proj, fixture_bytes(name, proj))
        assert r.returncode == 0, (name, r.stderr)
        assert r.stderr == b""


@pytest.mark.parametrize("name", ["hook_read_claude_md.json", "hook_read_other_panelist.json"])
def test_process_denies_fixture_inputs_with_exact_neutral_message(proj, name):
    r = run_guard(proj, fixture_bytes(name, proj))
    assert r.returncode == 2
    assert r.stderr.strip() == DENY_MSG
    assert r.stdout == b""


@pytest.mark.parametrize("stdin", [b"", b"not json", b"[]", b"null", b"\xff\xfe\x00bad", b"{"])
def test_process_fails_closed_on_garbage_stdin(proj, stdin):
    r = run_guard(proj, stdin)
    assert r.returncode == 2
    assert r.stderr.strip() == DENY_MSG


def test_process_fails_closed_when_project_dir_is_wrong(tmp_path):
    r = run_guard(tmp_path / "nowhere", fixture_bytes("hook_read_packet.json", tmp_path / "nowhere"))
    assert r.returncode == 2


def test_process_denies_after_batch_when_active_round_is_none(proj):
    (proj / "materials" / "delphi" / "ACTIVE_ROUND").write_text("NONE", encoding="utf-8")
    r = run_guard(proj, fixture_bytes("hook_read_packet.json", proj))
    assert r.returncode == 2


def test_missing_guard_file_blocks(proj, tmp_path):
    """The agent definition runs `python <guard>`: a missing script makes the interpreter exit with 2."""
    r = subprocess.run([sys.executable, str(tmp_path / "no_such_guard.py")], input=b"{}", capture_output=True)
    assert r.returncode == 2


def test_process_uses_script_location_when_env_is_unset(proj, tmp_path):
    # Without CLAUDE_PROJECT_DIR the guard falls back to the project that holds the script (parents[2]).
    # The script is copied into a throw-away project so that the real materials/delphi/ is never touched.
    import shutil
    copy_root = make_project(tmp_path / "copy")
    target = copy_root / "scripts" / "delphi"
    target.mkdir(parents=True)
    shutil.copyfile(GUARD, target / "panelist_guard.py")
    env = {k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"}
    run = lambda root: subprocess.run([sys.executable, str(target / "panelist_guard.py")], input=fixture_bytes("hook_read_packet.json", root),
                                      capture_output=True, env=env, timeout=60)
    assert run(copy_root).returncode == 0          # the project that holds the script
    assert run(proj).returncode == 2               # any other project is outside the root


def test_guard_module_imports_only_the_standard_library():
    text = GUARD.read_text(encoding="utf-8")
    for banned in ("numpy", "scipy", "jsonschema", "stats", "dcommon"):
        assert f"import {banned}" not in text and f"from {banned}" not in text


# ------------------------------------------------------------------ concurrent logging (S0 run 4: one row overwritten)

def test_parallel_hook_processes_never_corrupt_the_log(tmp_path):
    """12 panelists run their guard hooks in parallel; every decision must survive as one parseable line."""
    import subprocess
    import textwrap
    (tmp_path / "materials" / "delphi" / "S0" / "audit").mkdir(parents=True)
    code = textwrap.dedent(f"""
        import sys
        sys.path.insert(0, {str(ROOT / 'scripts' / 'delphi')!r})
        import panelist_guard as pg
        tag = sys.argv[1]
        for i in range(300):
            d = pg.Decision(True, "allowlisted", path="p" * 120 + str(i), round_code="S0", panelist="P01",
                            agent_type="delphi-panelist-" + tag, agent_id="a" + tag, tool="Read")
            pg._log({str(tmp_path)!r}, d)
    """)
    procs = [subprocess.Popen([sys.executable, "-c", code, f"p{n:02d}"]) for n in range(8)]
    assert all(p.wait(timeout=120) == 0 for p in procs)
    lines = (tmp_path / "materials" / "delphi" / "S0" / "audit" / "guard.log").read_bytes().decode("utf-8").splitlines()
    rows = [json.loads(line) for line in lines]          # raises on a torn or interleaved line
    assert len(rows) == 8 * 300
    assert all(r["agent_type"].startswith("delphi-panelist-p") for r in rows)
