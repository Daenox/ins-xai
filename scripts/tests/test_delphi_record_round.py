"""Tests for scripts/delphi/record_round.py: manifest, hashes, immutability re-check, AI-use lines (protocol 13.2, 13.4, 13.6)."""
import hashlib
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "delphi"))

import record_round as rr  # noqa: E402


def sha(b):
    return hashlib.sha256(b).hexdigest()


def make_root(tmp_path):
    root = tmp_path / "proj"
    d = root / "materials" / "delphi"
    (d / "R1" / "packet" / "P8-img").mkdir(parents=True)
    (d / "R1" / "packet" / "00-instructions.md").write_bytes("Інструкція\n".encode("utf-8"))
    (d / "R1" / "packet" / "P1.md").write_bytes(b"p1\n")
    (d / "R1" / "packet" / "P8-img" / "S1.png").write_bytes(b"\x89PNG-fake")
    (d / "R1" / "instruments").mkdir()
    (d / "R1" / "instruments" / "P03.json").write_bytes(b"{}\n")
    (d / "R1" / "prompts").mkdir()
    (d / "R1" / "prompts" / "P03.txt").write_bytes(b"prompt")
    (d / "R1" / "responses").mkdir()
    (d / "R1" / "responses" / "P03.json").write_bytes(b'{"a": 1}')
    (d / "R1" / "transcripts").mkdir()
    (d / "R1" / "transcripts" / "agent-x.jsonl").write_bytes(b"row\n")
    (d / "R1" / "transcripts" / "agent-x.meta.json").write_bytes(b"{}")
    (d / "personas").mkdir()
    (d / "personas" / "P03.md").write_bytes(b"persona")
    (d / "items").mkdir()
    (d / "items" / "items-A1.json").write_bytes(b'{"bank": 1}')
    return root


# ------------------------------------------------------------------ packet hash (golden)

def test_packet_sha256_definition_golden():
    files = {"P1.md": "a" * 64, "00-instructions.md": "b" * 64, "P8-img/S1.png": "c" * 64}
    expected = sha(("00-instructions.md\t" + "b" * 64 + "\nP1.md\t" + "a" * 64 + "\nP8-img/S1.png\t" + "c" * 64 + "\n").encode("utf-8"))
    assert rr.packet_sha256(files) == expected


def test_packet_sort_is_by_code_point_not_locale():
    files = {"b.md": "1" * 64, "B.md": "2" * 64, "a.md": "3" * 64, "é.md": "4" * 64}
    text = "".join(f"{k}\t{files[k]}\n" for k in ["B.md", "a.md", "b.md", "é.md"])
    assert rr.packet_sha256(files) == sha(text.encode("utf-8"))


def test_hash_packet_hashes_raw_bytes_recursively(tmp_path):
    root = make_root(tmp_path)
    files, digest = rr.hash_packet(root / "materials" / "delphi" / "R1" / "packet")
    assert files == {"00-instructions.md": sha("Інструкція\n".encode("utf-8")), "P1.md": sha(b"p1\n"),
                     "P8-img/S1.png": sha(b"\x89PNG-fake")}
    assert digest == rr.packet_sha256(files)


def test_hash_packet_does_not_normalise_line_endings(tmp_path):
    d = tmp_path / "pk"
    d.mkdir()
    (d / "a.md").write_bytes(b"x\r\ny")
    assert rr.hash_packet(d)[0]["a.md"] == sha(b"x\r\ny")


# ------------------------------------------------------------------ manifest records

def test_round_header_and_spawn_record_compute_hashes(tmp_path):
    root = make_root(tmp_path)
    m = rr.new_manifest()
    h = rr.make_round_header(root, "R1", track="A", isolation_mode="A", inputs_commit="abc1234",
                             item_bank_file="materials/delphi/items/items-A1.json", feedback_budget=90000,
                             claude_code_version="2.1.332", frozen_at="2026-12-01T09:00:00Z")
    assert h["packet_sha256"] and h["item_bank_sha256"] == sha(b'{"bank": 1}') and h["master_seed_ref"] == "A1"
    rr.add_round_header(m, h)
    rec = rr.make_spawn_record(root, "R1", "P03", 1, tier_requested="haiku", effort_requested="medium",
                               persona_file="materials/delphi/personas/P03.md",
                               prompt_file="materials/delphi/R1/prompts/P03.txt",
                               instrument_files=["materials/delphi/R1/instruments/P03.json"],
                               response_file="materials/delphi/R1/responses/P03.json",
                               transcript_file="materials/delphi/R1/transcripts/agent-x.jsonl",
                               meta_file="materials/delphi/R1/transcripts/agent-x.meta.json",
                               seed=845685050, status="valid", agent_type="delphi-panelist-p03")
    assert rec["prompt_sha256"] == sha(b"prompt") and rec["response_sha256"] == sha(b'{"a": 1}')
    assert rec["persona_sha256"] == sha(b"persona") and rec["transcript_sha256"] == sha(b"row\n")
    assert rec["instrument_files"] == {"materials/delphi/R1/instruments/P03.json": sha(b"{}\n")}
    assert rec["run_id"] == "R1-P03-1" and rec["retries"] == []
    rr.add_spawn_record(m, rec)
    assert rr.verify_manifest(root, m) == []


def test_spawn_status_values():
    assert rr.spawn_status("valid", True) == "valid"
    assert rr.spawn_status("valid", False) == "audit_failed"
    assert rr.spawn_status("schema_invalid", True) == "schema_invalid"
    assert rr.spawn_status("missing", True) == "missing"
    assert rr.spawn_status("valid", True, superseded=True) == "superseded"


def test_duplicate_spawn_record_rejected(tmp_path):
    root = make_root(tmp_path)
    m = rr.new_manifest()
    rec = rr.make_spawn_record(root, "R1", "P03", 1, status="valid")
    rr.add_spawn_record(m, rec)
    with pytest.raises(ValueError):
        rr.add_spawn_record(m, dict(rec, status="missing"))
    rr.add_spawn_record(m, dict(rec))      # identical record: idempotent


def test_manifest_round_trip_and_atomic_save(tmp_path):
    root = make_root(tmp_path)
    m = rr.new_manifest()
    rr.add_spawn_record(m, rr.make_spawn_record(root, "R1", "P03", 1, status="valid"))
    path = root / "materials" / "delphi" / "manifest.json"
    rr.save_manifest(path, m)
    assert rr.load_manifest(path) == m
    assert rr.load_manifest(root / "nope.json") == rr.new_manifest()
    assert not list(path.parent.glob("*.tmp"))


# ------------------------------------------------------------------ immutability

def full_manifest(root):
    m = rr.new_manifest()
    rr.add_round_header(m, rr.make_round_header(root, "R1", track="A", isolation_mode="A", inputs_commit="abc",
                                                item_bank_file="materials/delphi/items/items-A1.json"))
    rr.add_spawn_record(m, rr.make_spawn_record(
        root, "R1", "P03", 1, persona_file="materials/delphi/personas/P03.md",
        prompt_file="materials/delphi/R1/prompts/P03.txt",
        instrument_files=["materials/delphi/R1/instruments/P03.json"],
        response_file="materials/delphi/R1/responses/P03.json",
        transcript_file="materials/delphi/R1/transcripts/agent-x.jsonl",
        meta_file="materials/delphi/R1/transcripts/agent-x.meta.json", status="valid"))
    return m


@pytest.mark.parametrize("rel,new_bytes", [
    ("materials/delphi/R1/responses/P03.json", b'{"a": 2}'),
    ("materials/delphi/R1/prompts/P03.txt", b"prompt\n"),
    ("materials/delphi/R1/instruments/P03.json", b"{ }\n"),
    ("materials/delphi/R1/packet/P1.md", b"p1 changed\n"),
    ("materials/delphi/items/items-A1.json", b"{}"),
    ("materials/delphi/personas/P03.md", b"other persona"),
    ("materials/delphi/R1/transcripts/agent-x.jsonl", b"tampered\n"),
    ("materials/delphi/R1/transcripts/agent-x.meta.json", b"{ }"),
])
def test_verify_detects_modified_raw_files(tmp_path, rel, new_bytes):
    root = make_root(tmp_path)
    m = full_manifest(root)
    assert rr.verify_manifest(root, m) == []
    (root / rel).write_bytes(new_bytes)
    problems = rr.verify_manifest(root, m)
    assert problems and any(Path(rel).name in p for p in problems)


@pytest.mark.parametrize("rel", ["materials/delphi/R1/responses/P03.json", "materials/delphi/R1/packet/P8-img/S1.png",
                                 "materials/delphi/items/items-A1.json"])
def test_verify_detects_missing_files(tmp_path, rel):
    root = make_root(tmp_path)
    m = full_manifest(root)
    (root / rel).unlink()
    problems = rr.verify_manifest(root, m)
    assert any("відсутній" in p or "missing" in p.lower() for p in problems)


def test_verify_detects_added_packet_file(tmp_path):
    root = make_root(tmp_path)
    m = full_manifest(root)
    (root / "materials/delphi/R1/packet/P2.md").write_bytes(b"new")
    assert any("P2.md" in p for p in rr.verify_manifest(root, m))


def test_verify_detects_forged_packet_sha256(tmp_path):
    root = make_root(tmp_path)
    m = full_manifest(root)
    m["rounds"]["R1"]["packet_sha256"] = "0" * 64
    assert any("packet_sha256" in p for p in rr.verify_manifest(root, m))


def test_verify_without_manifest_is_fine(tmp_path):
    assert rr.verify_manifest(tmp_path / "empty-project") == []


def test_cli_verify_exit_codes(tmp_path):
    root = make_root(tmp_path)
    assert rr.main(["verify", "--root", str(root)]) == 0          # no manifest yet
    rr.save_manifest(root / "materials" / "delphi" / "manifest.json", full_manifest(root))
    assert rr.main(["verify", "--root", str(root)]) == 0
    (root / "materials/delphi/R1/responses/P03.json").write_bytes(b"x")
    assert rr.main(["verify", "--root", str(root)]) == 1


# ------------------------------------------------------------------ AI-use line

def test_ai_use_line_per_spawn(tmp_path):
    root = make_root(tmp_path)
    rec = rr.make_spawn_record(root, "R1", "P03", 1, prompt_file="materials/delphi/R1/prompts/P03.txt",
                               response_file="materials/delphi/R1/responses/P03.json", status="valid",
                               model_id_observed=["claude-haiku-5-5"], effort_applied="medium")
    path = rr.append_ai_log_for_spawn(rec, tmp_path / "ailog", commit="abc1234")
    line = json.loads(path.read_text(encoding="utf-8").splitlines()[0])
    assert line["actor"] == "delphi-panel" and line["kind"] == "delphi-response"
    assert line["model"] == "claude-haiku-5-5" and line["effort"] == "medium"
    assert line["human_review"] == "data, not edited" and line["commit"] == "abc1234"
    assert sha(b"prompt")[:12] in line["inputs"] and "responses/P03.json" in line["outputs"]


# ------------------------------------------------------------------ batch recording from audit + validation (S0 run 2)

def make_batch(tmp_path, data_rel="materials/delphi/S0/run2"):
    root = tmp_path / "proj"
    r = root / "materials" / "delphi" / "S0"
    data = root / data_rel
    for sub in ("prompts", "instruments"):
        (r / sub).mkdir(parents=True, exist_ok=True)
    for sub in ("responses", "transcripts", "audit"):
        (data / sub).mkdir(parents=True, exist_ok=True)
    (root / "materials" / "delphi" / "personas").mkdir(parents=True)
    (root / "materials" / "delphi" / "personas" / "S0.md").write_bytes(b"card")
    (r / "prompts" / "P01.txt").write_bytes(b"prompt")
    (r / "prompts" / "index.json").write_text(json.dumps({"P01": {"file": str(r / "prompts" / "P01.txt"),
                                                                  "persona_file": str(root / "materials/delphi/personas/S0.md")}}))
    (r / "instruments" / "P01.json").write_bytes(json.dumps({"seed": "S0-SMOKE"}).encode())
    (data / "responses" / "P01.json").write_bytes(b'{"x": 1}')
    (data / "transcripts" / "agent-abc.jsonl").write_bytes(b"row\n")
    (data / "transcripts" / "agent-abc.meta.json").write_bytes(b"{}")
    audit = {"spawns": {"P01": {"panelist": "P01", "agent_id": "abc", "agent_type": "delphi-panelist-p01", "attempt": 1,
                                "first_ts": "t0", "last_ts": "t1", "prompt_match": True, "passed": False,
                                "read_audit": {"ok": False, "breaches": ["b"]}, "write_audit": {"ok": True},
                                "coverage": {"ok": True}, "guard_blocked_attempts": 1,
                                "model_id_observed": ["claude-haiku-5-5"], "effort_observed": ["medium"],
                                "server_tool_calls": [{"name": "advisor", "result": "x"}], "notes": []}}}
    (data / "audit" / "audit.json").write_text(json.dumps(audit))
    (data / "audit" / "validation.json").write_text(json.dumps({"P01": {"status": "valid"}}))
    return root


def test_batch_records_built_from_audit_and_validation(tmp_path):
    root = make_batch(tmp_path)
    recs = rr.batch_spawn_records(root, "S0", "S0-run2", "materials/delphi/S0/run2", track="S0",
                                  requested={"P01": {"tier": "haiku", "effort": "medium"}},
                                  agent_hashes={"delphi-panelist-p01": {"file_sha256": "f" * 64, "body_sha256": "b" * 64}})
    (rec,) = recs
    assert rec["run_id"] == "S0-run2-P01-1" and rec["round"] == "S0-run2" and rec["track"] == "S0"
    assert rec["status"] == "audit_failed"            # valid JSON, failed L3 audit
    assert rec["tier_requested"] == "haiku" and rec["effort_requested"] == "medium"
    assert rec["model_id_observed"] == ["claude-haiku-5-5"] and rec["effort_applied"] == "medium"
    assert rec["response_file"] == "materials/delphi/S0/run2/responses/P01.json"
    assert rec["response_sha256"] == sha(b'{"x": 1}')
    assert rec["transcript_sha256"] == sha(b"row\n") and rec["prompt_sha256"] == sha(b"prompt")
    assert rec["persona_sha256"] == sha(b"card") and rec["seed"] == "S0-SMOKE"
    assert rec["agent_definition_sha256"] == "f" * 64 and rec["agent_body_sha256"] == "b" * 64
    assert rec["server_tool_calls"] == [{"name": "advisor", "result": "x"}]
    assert rec["spawned_at"] == "t0" and rec["finished_at"] == "t1"
    assert rr.verify_manifest(root, {"rounds": {}, "spawns": recs}) == []


# ------------------------------------------------------------------ R2: seeds.json, instrument parts, retries, CLI (plan 2026-11-30 Task 1)

AGENT_TEXT = "---\nname: delphi-panelist-{id}\nmodel: haiku\n---\nТіло визначення.\n"


def make_r2_round(tmp_path, spawns=(("P01", 1),), seeds=None, parts=("P01.part1.json", "P01.part2.json"),
                  validation=None, passed=True):
    """A synthetic round R2 with audit.json / validation.json for the given (panelist, attempt) spawns.
    Deterministic: calling it again on the same tmp_path with more spawns rewrites earlier files identically."""
    root = tmp_path / "proj"
    d = root / "materials" / "delphi"
    r = d / "R2"
    for sub in ("prompts", "instruments", "responses", "transcripts", "audit", "packet"):
        (r / sub).mkdir(parents=True, exist_ok=True)
    (d / "personas").mkdir(parents=True, exist_ok=True)
    (r / "packet" / "00-instructions.md").write_bytes("Інструкція\n".encode("utf-8"))
    (r / "packet" / "P1.md").write_bytes(b"p1\n")
    (r / "items-R2.json").write_bytes(b'{"bank": 2}\n')
    (root / ".claude" / "agents").mkdir(parents=True, exist_ok=True)
    index, audit_spawns = {}, {}
    pids = sorted({p for p, _ in spawns})
    for pid in pids:
        (d / "personas" / f"{pid}.md").write_bytes(f"card {pid}".encode())
        (root / ".claude" / "agents" / f"delphi-panelist-{pid.lower()}.md").write_bytes(
            AGENT_TEXT.format(id=pid.lower()).encode("utf-8"))
    for name in parts:
        (r / "instruments" / name).write_bytes(json.dumps({"instrument_id": name}).encode())
    for i, (pid, att) in enumerate(spawns):
        name = pid if att == 1 else f"{pid}.try{att}"
        (r / "prompts" / f"{name}.txt").write_bytes(f"prompt {name}".encode())
        index[name] = {"file": str(r / "prompts" / f"{name}.txt"), "persona_file": str(d / "personas" / f"{pid}.md")}
        (r / "responses" / f"{name}.json").write_bytes(json.dumps({"r": name}).encode())
        aid = f"a{i}{pid.lower()}{att}"
        (r / "transcripts" / f"agent-{aid}.jsonl").write_bytes(b"row\n")
        (r / "transcripts" / f"agent-{aid}.meta.json").write_bytes(b"{}")
        audit_spawns[name] = {"panelist": pid, "agent_id": aid, "agent_type": f"delphi-panelist-{pid.lower()}",
                              "attempt": att, "first_ts": f"2026-12-0{att}T10:0{i}:00Z",
                              "last_ts": f"2026-12-0{att}T10:3{i}:00Z", "prompt_match": True, "passed": passed,
                              "read_audit": {"ok": True}, "write_audit": {"ok": True}, "coverage": {"ok": True},
                              "guard_blocked_attempts": 0, "model_id_observed": ["claude-haiku-5-5"],
                              "effort_observed": ["medium"], "server_tool_calls": [], "notes": []}
    (r / "prompts" / "index.json").write_text(json.dumps(index), encoding="utf-8")
    (r / "audit" / "audit.json").write_text(json.dumps({"round": "R2", "spawns": audit_spawns}), encoding="utf-8")
    if validation is None:
        validation = {pid: {"status": "valid", "attempt": 1, "attempts": [
            {"file": str(r / "responses" / f"{pid}.json"), "status": "valid"}]} for pid in pids}
    (r / "audit" / "validation.json").write_text(json.dumps(validation), encoding="utf-8")
    if seeds is not None:
        (r / "seeds.json").write_text(json.dumps(seeds), encoding="utf-8")
    return root


def test_batch_records_take_seed_and_every_instrument_part_from_seeds_json(tmp_path):
    root = make_r2_round(tmp_path, seeds={"P01": {"seed": 123, "files": ["P01.part1.json", "P01.part2.json"]}})
    (rec,) = rr.batch_spawn_records(root, "R2", "R2", "materials/delphi/R2", track="A",
                                    requested={"P01": {"tier": "haiku", "effort": "medium"}}, agent_hashes={})
    assert rec["seed"] == 123
    assert list(rec["instrument_files"]) == ["materials/delphi/R2/instruments/P01.part1.json",
                                             "materials/delphi/R2/instruments/P01.part2.json"]
    assert all(rec["instrument_files"].values())
    assert rec["instrument_files"]["materials/delphi/R2/instruments/P01.part2.json"] == sha(
        json.dumps({"instrument_id": "P01.part2.json"}).encode())


def test_batch_records_discover_parts_without_seeds_json(tmp_path):
    root = make_r2_round(tmp_path, parts=("P01.part2.json", "P01.part10.json", "P01.part1.json"))
    (rec,) = rr.batch_spawn_records(root, "R2", "R2", "materials/delphi/R2", track="A", requested={}, agent_hashes={})
    assert [Path(p).name for p in rec["instrument_files"]] == ["P01.part1.json", "P01.part2.json", "P01.part10.json"]
    assert all(rec["instrument_files"].values())


def test_batch_records_for_a_retry_use_try_files_and_attempt_number(tmp_path):
    root = make_r2_round(tmp_path, spawns=(("P05", 1), ("P05", 2)), parts=("P05.json",),
                         seeds={"P05": {"seed": 7, "files": ["P05.json"]}},
                         validation={"P05": {"status": "valid", "attempt": 2, "attempts": [
                             {"file": "materials\\delphi\\R2\\responses\\P05.json", "status": "schema_invalid"},
                             {"file": "materials\\delphi\\R2\\responses\\P05.try2.json", "status": "valid"}]}})
    recs = {r["run_id"]: r for r in rr.batch_spawn_records(root, "R2", "R2", "materials/delphi/R2", track="A",
                                                           requested={"P05": {"tier": "haiku", "effort": "high"}},
                                                           agent_hashes={})}
    assert set(recs) == {"R2-P05-1", "R2-P05-2"}
    rec = recs["R2-P05-2"]
    assert rec["panelist_id"] == "P05" and rec["attempt"] == 2 and rec["seed"] == 7
    assert rec["prompt_file"].endswith("P05.try2.txt") and rec["response_file"].endswith("P05.try2.json")
    assert rec["prompt_sha256"] == sha(b"prompt P05.try2") and rec["response_sha256"] == sha(b'{"r": "P05.try2"}')
    assert rec["tier_requested"] == "haiku" and rec["persona_sha256"] == sha(b"card P05")
    assert rec["status"] == "valid" and recs["R2-P05-1"]["status"] == "schema_invalid"


def test_cli_hash_packet_write_creates_round_file_with_lf(tmp_path, capsys):
    root = make_r2_round(tmp_path)
    pdir = root / "materials" / "delphi" / "R2" / "packet"
    assert rr.main(["hash-packet", str(pdir), "--write"]) == 0
    out = root / "materials" / "delphi" / "R2" / "packet-hashes.json"
    raw = out.read_bytes()
    assert b"\r\n" not in raw and raw.endswith(b"\n") and not raw.startswith(b"\xef\xbb\xbf")
    data = json.loads(raw.decode("utf-8"))
    files, digest = rr.hash_packet(pdir)
    assert data == {"round": "R2", "files": files, "packet_sha256": digest}
    assert list(data) == ["round", "files", "packet_sha256"]
    assert digest in capsys.readouterr().out


def record_batch_args(root, *extra, notes="R2 batch"):
    return ["record-batch", "--root", str(root), "--round", "R2", "--track", "A",
            "--requested", str(root / "requested.json"), "--inputs-commit", "abc1234",
            "--item-bank", "materials/delphi/R2/items-R2.json", "--feedback-budget", "90000",
            "--claude-code-version", "2.1.332", "--isolation-mode", "A",
            "--frozen-at", "2026-12-01T09:00:00Z (commit abc1234)", "--notes", notes,
            "--ai-log-dir", str(root / "ailog"), *extra]


def test_cli_record_batch_writes_header_records_and_ai_lines(tmp_path):
    root = make_r2_round(tmp_path, spawns=(("P01", 1), ("P02", 1)),
                         parts=("P01.part1.json", "P01.part2.json", "P02.json"),
                         seeds={"P01": {"seed": 11, "files": ["P01.part1.json", "P01.part2.json"]},
                                "P02": {"seed": 22, "files": ["P02.json"]}})
    (root / "requested.json").write_text(json.dumps({"P01": {"tier": "haiku", "effort": "medium"},
                                                     "P02": {"tier": "sonnet", "effort": "high"}}), encoding="utf-8")
    assert rr.main(record_batch_args(root, "--ai-log", "--ai-commit", "abc1234")) == 0
    m = rr.load_manifest(root / rr.MANIFEST_REL)
    h = m["rounds"]["R2"]
    assert h["track"] == "A" and h["inputs_commit"] == "abc1234" and h["feedback_budget"] == 90000
    assert h["item_bank_file"] == "materials/delphi/R2/items-R2.json" and h["item_bank_sha256"] == sha(b'{"bank": 2}\n')
    assert h["batch_started_at"] == "2026-12-01T10:00:00Z" and h["batch_finished_at"] == "2026-12-01T10:31:00Z"
    assert h["claude_code_version"] == "2.1.332" and h["notes"] == "R2 batch" and h["packet_sha256"]
    assert h["isolation_mode"] == "A" and h["frozen_at"].startswith("2026-12-01T09:00:00Z")
    recs = {r["panelist_id"]: r for r in m["spawns"]}
    assert set(recs) == {"P01", "P02"}
    assert recs["P01"]["seed"] == 11 and len(recs["P01"]["instrument_files"]) == 2
    assert recs["P02"]["tier_requested"] == "sonnet" and recs["P02"]["status"] == "valid"
    body = "Тіло визначення.\n".encode("utf-8")
    assert recs["P01"]["agent_body_sha256"] == sha(body)
    assert recs["P01"]["agent_definition_sha256"] == sha(AGENT_TEXT.format(id="p01").encode("utf-8"))
    lines = [json.loads(x) for x in (root / "ailog" / "delphi-panel.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(lines) == 2 and all(x["commit"] == "abc1234" and x["kind"] == "delphi-response" for x in lines)
    assert rr.verify_manifest(root) == []
    # a second plain run over a recorded round is refused (records are immutable)
    assert rr.main(record_batch_args(root)) != 0


def test_cli_record_batch_retry_keeps_header_and_appends_records(tmp_path):
    seeds = {"P05": {"seed": 5, "files": ["P05.json"]}}
    root = make_r2_round(tmp_path, spawns=(("P05", 1),), parts=("P05.json",), seeds=seeds,
                         validation={"P05": {"status": "schema_invalid", "attempt": None, "attempts": [
                             {"file": "materials/delphi/R2/responses/P05.json", "status": "schema_invalid"}]}})
    (root / "requested.json").write_text(json.dumps({"P05": {"tier": "haiku", "effort": "high"}}), encoding="utf-8")
    assert rr.main(record_batch_args(root)) == 0
    m1 = rr.load_manifest(root / rr.MANIFEST_REL)
    header1 = dict(m1["rounds"]["R2"])
    # the retry batch: audit and validation regenerated over both attempts (attempt 1 unchanged)
    make_r2_round(tmp_path, spawns=(("P05", 1), ("P05", 2)), parts=("P05.json",), seeds=seeds,
                  validation={"P05": {"status": "valid", "attempt": 2, "attempts": [
                      {"file": "materials/delphi/R2/responses/P05.json", "status": "schema_invalid"},
                      {"file": "materials/delphi/R2/responses/P05.try2.json", "status": "valid"}]}})
    assert rr.main(record_batch_args(root, "--retry", "--ai-log", notes="retry P05")) == 0
    m2 = rr.load_manifest(root / rr.MANIFEST_REL)
    h2 = m2["rounds"]["R2"]
    for k in ("inputs_commit", "batch_started_at", "batch_finished_at", "packet_sha256", "item_bank_sha256",
              "frozen_at"):
        assert h2[k] == header1[k]
    assert h2["notes"].startswith(header1["notes"]) and "retry P05" in h2["notes"]
    assert [s["run_id"] for s in m2["spawns"]] == ["R2-P05-1", "R2-P05-2"]
    assert m2["spawns"][0] == m1["spawns"][0]
    assert m2["spawns"][1]["status"] == "valid" and m2["spawns"][1]["response_file"].endswith("P05.try2.json")
    lines = (root / "ailog" / "delphi-panel.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1 and "P05.try2.json" in lines[0]
    assert rr.verify_manifest(root) == []
