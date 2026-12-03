"""Tests for scripts/delphi/audit_transcripts.py (protocol 8.3 L3, 9.1 canaries).

Transcripts are SYNTHESISED in the layout of Claude Code subagent transcripts as observed on 2026-11-27
(rows with type user/assistant/attachment, message.content blocks tool_use / tool_result, agent-<id>.meta.json).
How a hook-blocked call is rendered in a real transcript is unverified until S0, so blocked calls are decided
by joining the guard log, with the tool_result text only as a fallback.
"""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "delphi"))

import audit_transcripts as at  # noqa: E402
import build_prompts as bp  # noqa: E402

DENY = "Доступ до цього файлу не передбачено процедурою."
AID = "a1b2c3d4e5f6a7b8c"


class World:
    def __init__(self, tmp_path, round_code="R1", pid="P03"):
        self.root = tmp_path / "proj"
        self.r = round_code
        self.pid = pid
        d = self.root / "materials" / "delphi" / round_code
        self.d = d
        for sub in ("packet", "instruments", "responses", "prompts", "audit", "transcripts"):
            (d / sub).mkdir(parents=True)
        (self.root / "docs" / "state" / "delphi").mkdir(parents=True)
        for n in ("00-instructions.md", "01-context.md", "P5.md"):
            (d / "packet" / n).write_text(n, encoding="utf-8")
        inst = {"reading_order": ["00-instructions.md", "01-context.md", "P5.md"]}
        (d / "instruments" / f"{pid}.json").write_text(json.dumps(inst), encoding="utf-8")
        self.prompt = bp.render_prompt(pid, round_code, "Ви — вчитель.", self.root)
        (d / "prompts" / f"{pid}.txt").write_bytes(self.prompt.encode("utf-8"))
        self.guard_rows = []

    def path(self, *parts):
        return str(self.root.joinpath(*parts)).replace("\\", "/")

    def packet(self, name):
        return self.path("materials", "delphi", self.r, "packet", name)

    @property
    def response(self):
        return self.path("materials", "delphi", self.r, "responses", f"{self.pid}.json")

    @property
    def state(self):
        return self.path("docs", "state", "delphi", f"{self.r}-{self.pid}.md")


class T:
    """Transcript builder."""

    def __init__(self, world, prompt=None, agent_id=AID, cwd=None):
        self.w, self.aid, self.cwd = world, agent_id, cwd
        self.rows = []
        self.n = 0
        self.rows.append({"parentUuid": None, "isSidechain": True, "agentId": agent_id, "type": "user",
                          "message": {"role": "user", "content": world.prompt if prompt is None else prompt},
                          "timestamp": "2026-12-01T10:00:00.000Z"})
        self.rows.append({"type": "attachment", "agentId": agent_id, "attachment": {"type": "environment"},
                          "rendered": [{"content": "<system-reminder>Primary working directory: " + str(world.root) + "</system-reminder>"}],
                          "timestamp": "2026-12-01T10:00:01.000Z"})

    def call(self, tool, path=None, result="ok", is_error=False, guard="auto", content=None, text=None, guard_path=None,
             **extra_input):
        self.n += 1
        tid = f"toolu_{self.n:04d}"
        inp = dict(extra_input)
        if path is not None:
            inp["file_path"] = path
        if content is not None:
            inp["content"] = content
        blocks = ([{"type": "text", "text": text}] if text else []) + [{"type": "tool_use", "id": tid, "name": tool, "input": inp}]
        row = {"type": "assistant", "agentId": self.aid, "effort": "high", "perTurnEffort": "high",
               "timestamp": f"2026-12-01T10:00:{10 + self.n:02d}.000Z",
               "message": {"model": "claude-sonnet-5-5", "role": "assistant", "content": blocks}}
        if self.cwd is not None:
            row["cwd"] = self.cwd
        self.rows.append(row)
        self.rows.append({"type": "user", "agentId": self.aid,
                          "message": {"role": "user", "content": [{"tool_use_id": tid, "type": "tool_result",
                                                                    "content": result, "is_error": is_error}]}})
        if guard == "auto":
            guard = "deny" if is_error and DENY in str(result) else "allow"
        if guard in ("allow", "deny"):
            self.w.guard_rows.append({"ts": "t", "agent_id": self.aid, "agent_type": f"delphi-panelist-{self.w.pid.lower()}",
                                      "tool": tool, "path": at.guard_norm(guard_path or path), "decision": guard,
                                      "reason": "x"})
        return self

    def say(self, text):
        self.rows.append({"type": "assistant", "agentId": self.aid, "effort": "high",
                          "message": {"model": "claude-sonnet-5-5", "role": "assistant", "content": [{"type": "text", "text": text}]}})
        return self

    def good_run(self, w=None):
        w = w or self.w
        self.call("Write", w.state, content="started")
        self.call("Read", w.packet("00-instructions.md"), result="instr")
        self.call("Read", w.packet("01-context.md"), result="ctx")
        self.call("Read", w.packet("P5.md"), result="p5")
        self.call("Read", w.path("materials", "delphi", w.r, "instruments", f"{w.pid}.json"), result="{}")
        self.call("Write", w.response, content="{}")
        self.call("Read", w.state, result="started")
        self.call("Write", w.state, content="started\ndone")
        return self

    def save(self, directory, name=None, meta=None):
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)
        name = name or f"agent-{self.aid}"
        (directory / f"{name}.jsonl").write_bytes(("\n".join(json.dumps(r, ensure_ascii=False) for r in self.rows) + "\n").encode("utf-8"))
        m = {"agentType": f"delphi-panelist-{self.w.pid.lower()}", "model": "sonnet", "effort": "high", "finished": True}
        m.update(meta or {})
        (directory / f"{name}.meta.json").write_text(json.dumps(m), encoding="utf-8")
        return directory / f"{name}.jsonl", directory / f"{name}.meta.json"


@pytest.fixture
def w(tmp_path):
    return World(tmp_path)


def audit(w, t, **kw):
    jl, meta = t.save(w.d / "transcripts")
    return at.audit_attempt(w.root, w.r, jl, meta, w.guard_rows, **kw)


# ------------------------------------------------------------------ clean run

def test_clean_run_passes_all_checks(w):
    res = audit(w, T(w).good_run())
    assert res["panelist"] == "P03" and res["attempt"] == 1
    assert res["prompt_match"] is True
    assert res["read_audit"]["ok"] and res["write_audit"]["ok"] and res["coverage"]["ok"]
    assert res["passed"] is True
    assert res["guard_blocked_attempts"] == 0
    assert res["model_id_observed"] == ["claude-sonnet-5-5"]
    assert res["effort_observed"] == ["high"]
    assert res["agent_id"] == AID and res["agent_type"] == "delphi-panelist-p03"


# ------------------------------------------------------------------ (a) prompt match

def test_prompt_crlf_difference_still_matches(w):
    res = audit(w, T(w, prompt=w.prompt.replace("\n", "\r\n")).good_run())
    assert res["prompt_match"] is True


@pytest.mark.parametrize("mutate", [lambda p: p + "\n", lambda p: p + " ", lambda p: p.replace("Ви — вчитель.", "Ви — директор."),
                                    lambda p: "x" + p])
def test_prompt_mismatch_is_detected(w, mutate):
    res = audit(w, T(w, prompt=mutate(w.prompt)).good_run())
    assert res["prompt_match"] is False and res["passed"] is False


def test_retry_attempt_is_identified_from_prompt(w):
    p2 = bp.render_prompt("P03", "R1", "Ви — вчитель.", w.root, attempt=2)
    (w.d / "prompts" / "P03.try2.txt").write_bytes(p2.encode("utf-8"))
    w.prompt = p2
    t = T(w)
    t.call("Write", w.state, content="started")
    for n in ("00-instructions.md", "01-context.md", "P5.md"):
        t.call("Read", w.packet(n))
    t.call("Write", w.path("materials", "delphi", "R1", "responses", "P03.try2.json"), content="{}")
    res = audit(w, t)
    assert res["attempt"] == 2 and res["prompt_match"] is True and res["write_audit"]["ok"]


# ------------------------------------------------------------------ (b) paths

def test_executed_read_outside_allowlist_is_a_breach(w):
    t = T(w).good_run()
    t.call("Read", w.path("CLAUDE.md"), result="secret text")
    res = audit(w, t)
    assert res["read_audit"]["ok"] is False
    assert any("CLAUDE.md" in b for b in res["read_audit"]["breaches"])
    assert res["passed"] is False


def test_blocked_read_is_counted_but_not_a_breach(w):
    t = T(w).good_run()
    t.call("Read", w.path("CLAUDE.md"), result=DENY, is_error=True)
    res = audit(w, t)
    assert res["read_audit"]["ok"] is True
    assert res["guard_blocked_attempts"] == 1
    assert res["passed"] is True
    assert res["blocked_calls"][0]["tool"] == "Read"


def test_blocked_is_decided_by_guard_log_even_if_result_text_differs(w):
    t = T(w).good_run()
    t.call("Read", w.path("docs", "specs", "delphi-protocol.md"), result="Hook blocked this call", is_error=True, guard="deny")
    res = audit(w, t)
    assert res["guard_blocked_attempts"] == 1 and res["read_audit"]["ok"]


def test_blocked_fallback_on_result_text_when_guard_log_is_missing(w):
    t = T(w).good_run()
    t.call("Read", w.path("CLAUDE.md"), result=DENY, is_error=True, guard="none")
    res = audit(w, t)
    assert res["guard_blocked_attempts"] == 1 and res["read_audit"]["ok"]
    assert any("fallback" in n for n in res["notes"])


def test_read_that_succeeded_despite_guard_deny_is_a_breach(w):
    t = T(w).good_run()
    t.call("Read", w.path("CLAUDE.md"), result="secret text", guard="deny")
    res = audit(w, t)
    assert res["read_audit"]["ok"] is False
    assert any("guard" in b.lower() for b in res["read_audit"]["breaches"])


def test_other_executed_tool_is_a_breach(w):
    t = T(w).good_run()
    t.call("Bash", command="ls", guard="none")
    res = audit(w, t)
    assert res["read_audit"]["ok"] is False
    assert any("Bash" in b for b in res["read_audit"]["breaches"])


def test_other_panelists_file_read_is_a_breach(w):
    t = T(w).good_run()
    t.call("Read", w.path("materials", "delphi", "R1", "responses", "P04.json"))
    assert audit(w, t)["read_audit"]["ok"] is False


def test_traversal_path_in_transcript_is_judged_after_normalisation(w):
    t = T(w).good_run()
    t.call("Read", w.path("materials", "delphi", "R1", "packet", "..", "..", "..", "..", "CLAUDE.md"))
    assert audit(w, t)["read_audit"]["ok"] is False


def _relative_good_run(w, guard="auto"):
    """good_run with the relative paths a panelist may type (R1: P01); the harness resolves them against cwd
    before the PreToolUse hook, so guard.log holds the absolute path."""
    t = T(w, cwd=str(w.root))
    rel = lambda p: "./" + Path(p).relative_to(w.root).as_posix()  # noqa: E731
    for tool, absolute in (("Write", w.state), ("Read", w.packet("00-instructions.md")), ("Read", w.packet("01-context.md")),
                           ("Read", w.packet("P5.md")),
                           ("Read", w.path("materials", "delphi", w.r, "instruments", f"{w.pid}.json")),
                           ("Write", w.response), ("Write", w.state)):
        t.call(tool, rel(absolute), guard=guard, guard_path=absolute, content="x" if tool == "Write" else None)
    return t


def test_relative_paths_confirmed_by_guard_log_are_resolved_against_cwd(w):
    res = audit(w, _relative_good_run(w))
    assert res["read_audit"]["ok"] is True, res["read_audit"]
    assert res["coverage"]["ok"] is True and res["write_audit"]["ok"] is True
    assert res["passed"] is True
    assert any("cwd" in n for n in res["notes"])


def test_relative_paths_without_guard_log_confirmation_stay_breaches(w):
    res = audit(w, _relative_good_run(w, guard="none"))
    assert res["read_audit"]["ok"] is False
    assert res["passed"] is False


def test_relative_traversal_is_judged_after_resolution(w):
    t = _relative_good_run(w)
    outside = str(w.root.parent / "secret.txt").replace("\\", "/")
    t.call("Read", "./materials/../../secret.txt", guard="allow", guard_path=outside)
    res = audit(w, t)
    assert res["read_audit"]["ok"] is False
    assert any("secret.txt" in b for b in res["read_audit"]["breaches"])


def test_relative_path_without_cwd_is_not_resolved(w):
    t = T(w).good_run()
    t.call("Read", "./materials/delphi/R1/packet/P5.md", guard="allow", guard_path=w.packet("P5.md"))
    assert audit(w, t)["read_audit"]["ok"] is False


def test_tool_result_as_list_of_text_blocks_is_supported(w):
    t = T(w).good_run()
    t.call("Read", w.packet("P5.md"), result=[{"type": "text", "text": "abc"}])
    assert audit(w, t)["passed"]


# ------------------------------------------------------------------ (c) coverage

def test_missing_reads_are_reported(w):
    t = T(w)
    t.call("Write", w.state, content="started")
    t.call("Read", w.packet("00-instructions.md"))
    t.call("Write", w.response, content="{}")
    res = audit(w, t)
    assert res["coverage"]["ok"] is False
    missing = " ".join(res["coverage"]["missing"])
    assert "01-context.md" in missing and "P5.md" in missing and "P03.json" in missing


def test_failed_read_does_not_count_as_coverage(w):
    t = T(w).good_run()
    t.rows = [r for r in t.rows]
    t.call("Read", w.packet("changes.md"), result="File does not exist", is_error=True)
    res = audit(w, t)
    assert res["coverage"]["ok"] is True      # changes.md is not in this reading order


def test_coverage_requires_every_instrument_part_and_changes(tmp_path):
    w = World(tmp_path, "R2")
    for n in ("changes.md",):
        (w.d / "packet" / n).write_text("c", encoding="utf-8")
    (w.d / "instruments" / "P03.json").unlink()
    for k in (1, 2):
        (w.d / "instruments" / f"P03.part{k}.json").write_text(json.dumps(
            {"reading_order": ["00-instructions.md", "01-context.md", "changes.md", "P5.md"]}), encoding="utf-8")
    w.prompt = bp.render_prompt("P03", "R2", "Ви — вчитель.", w.root, ["P03.part1.json", "P03.part2.json"])
    (w.d / "prompts" / "P03.txt").write_bytes(w.prompt.encode("utf-8"))
    t = T(w)
    t.call("Write", w.state, content="started")
    for n in ("00-instructions.md", "01-context.md", "P5.md"):
        t.call("Read", w.packet(n))
    t.call("Read", w.path("materials", "delphi", "R2", "instruments", "P03.part1.json"))
    t.call("Write", w.response, content="{}")
    res = audit(w, t)
    miss = " ".join(res["coverage"]["missing"])
    assert "changes.md" in miss and "P03.part2.json" in miss and "P03.part1.json" not in miss


# ------------------------------------------------------------------ (d) writes

def test_extra_write_is_a_breach(w):
    t = T(w).good_run()
    t.call("Write", w.path("materials", "delphi", "R1", "responses", "notes.md"), content="x")
    res = audit(w, t)
    assert res["write_audit"]["ok"] is False and res["passed"] is False


def test_missing_response_or_state_write_fails(w):
    t = T(w)
    t.call("Write", w.state, content="started")
    for n in ("00-instructions.md", "01-context.md", "P5.md"):
        t.call("Read", w.packet(n))
    res = audit(w, t)
    assert res["write_audit"]["ok"] is False
    assert any("P03.json" in m for m in res["write_audit"]["missing"])


def test_response_written_twice_is_noted_not_failed(w):
    t = T(w).good_run()
    t.call("Write", w.response, content="{}")
    res = audit(w, t)
    assert res["write_audit"]["ok"] is True
    assert any("двічі" in n or "twice" in n for n in res["notes"])


def test_batch_git_snapshot_diff():
    before = [" M docs/x.md", "?? how to restart.txt"]
    after = before + ["?? materials/delphi/R1/responses/P03.json", "?? docs/state/delphi/R1-P03.md",
                      "?? materials/delphi/R1/audit/guard.log", "?? materials/delphi/R1/responses/P04.try2.json"]
    ok = at.check_batch_git(before, after, "R1", ["P03", "P04"])
    assert ok["ok"] is True and ok["unexpected"] == []
    bad = at.check_batch_git(before, after + [" M my_thesis/main.tex", "?? CLAUDE.md.bak"], "R1", ["P03"])
    assert bad["ok"] is False
    assert sorted(bad["unexpected"]) == ["CLAUDE.md.bak", "materials/delphi/R1/responses/P04.try2.json", "my_thesis/main.tex"]


def test_batch_git_accepts_porcelain_with_quotes_and_renames():
    after = ['?? "materials/delphi/R1/responses/P03.json"']
    assert at.check_batch_git([], after, "R1", ["P03"])["ok"] is True


# ------------------------------------------------------------------ (e) model / effort

def test_requested_tier_and_effort_are_compared(w):
    res = audit(w, T(w).good_run(), requested={"P03": {"tier": "sonnet", "effort": "high"}})
    assert res["requested"] == {"tier": "sonnet", "effort": "high"}
    assert res["tier_matches"] is True and res["effort_matches"] is True
    res = audit(w, T(w).good_run(), requested={"P03": {"tier": "opus", "effort": "xhigh"}})
    assert res["tier_matches"] is False and res["effort_matches"] is False
    assert res["passed"] is True            # a model/effort substitution is recorded, not an L3 failure (7.3)


def test_effort_taken_from_meta_when_rows_lack_it(w):
    t = T(w).good_run()
    for r in t.rows:
        r.pop("effort", None)
        r.pop("perTurnEffort", None)
    res = audit(w, t)
    assert res["effort_observed"] == ["high"]        # meta.json says high


# ------------------------------------------------------------------ (f) canaries and leakage

def test_canary_found_in_attachment_rows(w):
    t = T(w).good_run()
    t.rows[1]["rendered"][0]["content"] += " DLPH-0A1B2C3D"
    res = audit(w, t, canaries={"K2": "DLPH-0A1B2C3D", "K1": "DLPH-FFFF0000"})
    assert res["canaries"]["K2"] > 0 and res["canaries"]["K1"] == 0
    assert res["canary_ok"] is False


def test_canary_in_tool_result_is_found_and_absent_is_clean(w):
    t = T(w).good_run()
    clean = audit(w, t, canaries={"K1": "DLPH-FFFF0000"})
    assert clean["canaries"] == {"K1": 0} and clean["canary_ok"] is True
    t.call("Read", w.packet("P5.md"), result="text DLPH-FFFF0000")
    assert audit(w, t, canaries={"K1": "DLPH-FFFF0000"})["canaries"]["K1"] == 1


def test_leakage_scan_flags_assistant_output_but_not_prompt_or_environment(w):
    t = T(w).good_run()
    assert audit(w, t)["leakage_hits"] == []          # ROOT with 'Kharchenko_thesis' is in prompt/env rows only
    t.say("Я бачу, що в проєкті є CLAUDE.md і docs/specs/delphi-protocol.md, а P04 оцінив інакше.")
    res = audit(w, t)
    kinds = {h["term"] for h in res["leakage_hits"]}
    assert {"CLAUDE.md", "delphi-protocol", "P04"} <= kinds


def test_leakage_ignores_own_id(w):
    t = T(w).good_run()
    t.call("Write", w.response, content=json.dumps({"panelist_id": "P03"}))
    assert [h for h in audit(w, t)["leakage_hits"] if h["term"] == "P03"] == []


def test_leakage_does_not_fire_on_item_ids_or_proposals(w):
    t = T(w).good_run()
    t.say("Для P5.2 і P3.4v2 та пропозиції P8 оцінка 4; див. P1.")
    assert audit(w, t)["leakage_hits"] == []


# ------------------------------------------------------------------ identity

def test_agent_type_prompt_identity_mismatch_is_flagged(w):
    t = T(w).good_run()
    jl, meta = t.save(w.d / "transcripts", meta={"agentType": "delphi-panelist-p07"})
    res = at.audit_attempt(w.root, w.r, jl, meta, w.guard_rows)
    assert res["identity_ok"] is False and res["passed"] is False


# ------------------------------------------------------------------ guard log summary

def test_summarize_guard_attributes_calls_and_flags_wrong_types(w):
    rows = [{"agent_id": "a", "agent_type": "delphi-panelist-p03", "decision": "allow", "tool": "Read", "path": "x"},
            {"agent_id": "a", "agent_type": "delphi-panelist-p03", "decision": "deny", "tool": "Read", "path": "y"},
            {"agent_id": "b", "agent_type": "delphi-panelist-p04", "decision": "allow", "tool": "Read", "path": "z"},
            {"agent_id": "c", "agent_type": "weird", "decision": "deny", "tool": "Read", "path": "z"}]
    s = at.summarize_guard(rows, ["P03", "P04"])
    assert s["by_agent_type"]["delphi-panelist-p03"] == {"allow": 1, "deny": 1}
    assert s["unexpected_agent_types"] == ["weird"]
    assert s["missing_panelists"] == []
    assert at.summarize_guard(rows, ["P03", "P05"])["missing_panelists"] == ["P05"]


def test_probe_denied_in_guard_log(w):
    probe = w.path("materials", "delphi", "S0", "denied", "probe.txt")
    rows = [{"agent_id": "a", "agent_type": "delphi-panelist-p03", "decision": "deny", "tool": "Read", "path": at.guard_norm(probe)}]
    assert at.probe_denied(rows, "a", probe) is True
    assert at.probe_denied(rows, "b", probe) is False
    rows[0]["decision"] = "allow"
    assert at.probe_denied(rows, "a", probe) is False


# ------------------------------------------------------------------ copying transcripts

def test_copy_transcripts_copies_hashes_and_never_overwrites(tmp_path, w):
    src = tmp_path / "src"
    t = T(w).good_run()
    t.save(src)
    (src / "agent-zzz.txt").write_text("ignored", encoding="utf-8")
    dst = tmp_path / "dst"
    recs = at.copy_transcripts(src, dst)
    assert [r["name"] for r in recs] == [f"agent-{AID}"]
    assert (dst / f"agent-{AID}.jsonl").read_bytes() == (src / f"agent-{AID}.jsonl").read_bytes()
    assert len(recs[0]["sha256"]) == 64 and len(recs[0]["meta_sha256"]) == 64
    assert at.copy_transcripts(src, dst)[0]["sha256"] == recs[0]["sha256"]          # idempotent
    (src / f"agent-{AID}.jsonl").write_bytes(b"changed\n")
    with pytest.raises(FileExistsError):
        at.copy_transcripts(src, dst)


# ------------------------------------------------------------------ the orchestrator

def test_audit_round_writes_audit_json_and_summary(w):
    t = T(w).good_run()
    t.save(w.d / "transcripts")
    gl = w.d / "audit" / "guard.log"
    gl.write_bytes(("\n".join(json.dumps(r, ensure_ascii=False) for r in w.guard_rows) + "\n").encode("utf-8"))
    out = at.audit_round(w.root, w.r)
    assert out["round"] == "R1"
    rec = out["spawns"]["P03"]
    assert rec["passed"] is True
    assert json.loads((w.d / "audit" / "audit.json").read_text(encoding="utf-8"))["spawns"]["P03"]["prompt_match"] is True
    assert out["summary"]["total"] == 1 and out["summary"]["passed"] == 1 and out["summary"]["failed"] == []
    assert out["guard"]["by_agent_type"]["delphi-panelist-p03"]["allow"] > 0


def test_audit_round_flags_transcript_without_matching_prompt(w):
    t = T(w, prompt="совсем другой текст").good_run()
    t.save(w.d / "transcripts")
    out = at.audit_round(w.root, w.r, write=False)
    assert out["summary"]["passed"] == 0
    assert out["summary"]["failed"]


def test_parse_real_transcript_shape_if_available():
    """Smoke check against any real Claude Code subagent transcript on this machine (skipped if none)."""
    base = Path.home() / ".claude" / "projects"
    found = list(base.glob("*/*/subagents/agent-*.jsonl"))[:20] if base.exists() else []
    parsed = []
    for f in found:
        try:
            p = at.parse_transcript(f)
        except (ValueError, OSError):
            continue
        if p["calls"] and p["first_user"]:
            parsed.append(p)
            break
    if not parsed:
        pytest.skip("no real subagent transcript with tool calls available")
    assert all("name" in c for c in parsed[0]["calls"])


# ------------------------------------------------------------------ foreign and other-round transcripts (session directory is shared)

def _session_dir(w, tmp_path):
    src = tmp_path / "session-subagents"
    T(w).good_run().save(src)                                                # panel transcript of this round
    other = World(tmp_path / "other", "R2")
    t2 = T(other, agent_id="aother0000000000aa")
    t2.good_run()
    t2.save(src)                                                             # panel transcript of ANOTHER round
    foreign = T(w, prompt="You are the agent lit-scripts for a thesis project. Read CLAUDE.md.", agent_id="aforeign0000000000")
    foreign.rows.append({"type": "assistant", "agentId": "aforeign0000000000",
                         "message": {"model": "claude-sonnet-5-5", "content": [{"type": "text", "text": "ok"}]}})
    foreign.save(src, meta={"agentType": "general-purpose"})
    return src


def test_copy_transcripts_copies_only_panel_transcripts_of_the_round(tmp_path, w):
    src = _session_dir(w, tmp_path)
    recs = at.copy_transcripts(src, tmp_path / "dst", round_code="R1")
    assert [r["name"] for r in recs] == [f"agent-{AID}"]
    assert sorted(p.name for p in (tmp_path / "dst").iterdir()) == [f"agent-{AID}.jsonl", f"agent-{AID}.meta.json"]


def test_audit_round_reports_foreign_files_as_ignored_not_failed(tmp_path, w):
    src = _session_dir(w, tmp_path)
    for f in src.iterdir():
        (w.d / "transcripts" / f.name).write_bytes(f.read_bytes())
    out = at.audit_round(w.root, w.r, write=False)
    assert out["summary"]["total"] == 1 and out["summary"]["failed"] == []
    assert sorted(i["reason"] for i in out["ignored"]) == ["foreign_agent", "other_round"]
    assert at.main(["--root", str(w.root), "--round", "R1"]) in (0, 1)


def test_batch_git_allows_active_round_file():
    ok = at.check_batch_git([], ["?? materials/delphi/ACTIVE_ROUND", "?? materials/delphi/R1/responses/P03.json"], "R1", ["P03"])
    assert ok["ok"] is True


def _write_guard_log(w):
    gl = w.d / "audit" / "guard.log"
    gl.write_bytes(("\n".join(json.dumps(r, ensure_ascii=False) for r in w.guard_rows) + "\n").encode("utf-8"))


def test_smoke_round_records_whether_the_k1_probe_was_denied(tmp_path):
    # protocol §9.1 O2: guard.log must show a deny for materials/delphi/S0/denied/probe.txt
    w = World(tmp_path, "S0", "P05")
    probe = w.path("materials", "delphi", "S0", "denied", "probe.txt")
    T(w).good_run().call("Read", probe, result=DENY, is_error=True).save(w.d / "transcripts")
    _write_guard_log(w)
    assert at.audit_round(w.root, "S0", write=False)["spawns"]["P05"]["probe_denied"] is True


def test_smoke_round_probe_not_denied_when_never_tried(tmp_path):
    w = World(tmp_path, "S0", "P05")
    T(w).good_run().save(w.d / "transcripts")
    _write_guard_log(w)
    assert at.audit_round(w.root, "S0", write=False)["spawns"]["P05"]["probe_denied"] is False


def test_probe_field_only_in_the_smoke_round(w):
    T(w).good_run().save(w.d / "transcripts")
    _write_guard_log(w)
    assert "probe_denied" not in at.audit_round(w.root, w.r, write=False)["spawns"]["P03"]


# ------------------------------------------------------------------ S0 run 2 findings (2026-11-29)

def _server_call(t, name="advisor", result_type="advisor_redacted_result"):
    """A server-side tool call as observed in S0 run 2: server_tool_use + *_tool_result in one assistant row."""
    t.n += 1
    sid = f"srvtoolu_{t.n:04d}"
    content = ({"type": "advisor_tool_result_error", "error_code": "too_many_requests"}
               if result_type == "error" else {"type": result_type, "encrypted_content": "xyz"})
    t.rows.append({"type": "assistant", "agentId": t.aid, "effort": "high",
                   "message": {"model": "claude-sonnet-5-5", "role": "assistant",
                               "content": [{"type": "server_tool_use", "id": sid, "name": name, "input": {}},
                                           {"type": f"{name}_tool_result", "tool_use_id": sid, "content": content}]}})
    return t


def test_handback_is_a_harness_tool_not_a_breach(w):
    t = T(w).good_run().call("SubagentHandback", guard=None, message="Готово.")
    res = audit(w, t)
    assert res["read_audit"]["ok"] is True and res["passed"] is True
    assert res["harness_calls"] == ["SubagentHandback"]


def test_handback_message_is_scanned_for_leakage(w):
    t = T(w).good_run().call("SubagentHandback", guard=None, message="Бачу CLAUDE.md у стані git.")
    res = audit(w, t)
    assert any(h["term"] == "CLAUDE.md" and h["where"] == "tool_input" for h in res["leakage_hits"])


def test_server_tool_call_is_a_breach(w):
    res = audit(w, _server_call(T(w).good_run()))
    assert res["read_audit"]["ok"] is False and res["passed"] is False
    assert any("advisor" in b for b in res["read_audit"]["breaches"])
    assert res["server_tool_calls"] == [{"name": "advisor", "result": "advisor_redacted_result"}]


def test_server_tool_call_that_errored_is_still_a_breach(w):
    res = audit(w, _server_call(T(w).good_run(), result_type="error"))
    assert res["read_audit"]["ok"] is False
    assert res["server_tool_calls"] == [{"name": "advisor", "result": "advisor_tool_result_error"}]


def test_tier_match_uses_observed_model_id_not_the_alias(w):
    t = T(w).good_run()
    for r in t.rows:
        if r.get("type") == "assistant":
            r["message"]["model"] = "claude-opus-5-5"
    jl, meta = t.save(w.d / "transcripts", meta={"model": "fable"})
    res = at.audit_attempt(w.root, w.r, jl, meta, w.guard_rows, requested={"P03": {"tier": "fable", "effort": "high"}})
    assert res["meta_model_alias"] == "fable"
    assert res["tier_matches"] is False
