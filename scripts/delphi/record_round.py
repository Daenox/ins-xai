"""Manifest, hashes, immutability check and AI-use lines (docs/specs/delphi-protocol.md 13.2, 13.4, 13.6).

materials/delphi/manifest.json:
  {"schema": 1, "rounds": {<round>: round header}, "spawns": [spawn record, ...]}
Round header and spawn record fields follow 13.2. Paths are stored relative to the project root, with '/'.
For every `<x>_file` field the record carries `<x>_sha256` (raw bytes; no newline normalisation);
`instrument_files` is a {path: sha256} mapping; a round header carries `packet_files` ({path inside the packet:
sha256}) and `packet_sha256` = sha256 of the UTF-8 text made of the lines "<relative POSIX path>\t<sha256>\n" sorted by
path (code-point order).

verify_manifest() re-hashes everything the manifest references (and checks that the packet has no file the manifest
does not know). It returns a list of problems (empty = OK); with no manifest it returns [] (nothing recorded yet).

Batch records (batch_spawn_records): the panelist and the attempt come from each audit spawn (`panelist`,
`attempt`), so a retry key such as "P05.try2" records panelist P05, attempt 2, with prompts/P05.try2.txt and
responses/P05.try2.json; the instrument files and the seed come from <round>/seeds.json (every part), falling back to
<ID>.json / <ID>.part<k>.json on disk and the instrument's `seed` field.

CLI: python scripts/delphi/record_round.py verify [--root DIR]
     python scripts/delphi/record_round.py hash-packet DIR [--write]
         --write also writes DIR/../packet-hashes.json = {"round": <DIR parent name>, "files", "packet_sha256"}
     python scripts/delphi/record_round.py record-batch --round R --track A --requested F --inputs-commit SHA
         --item-bank PATH [--feedback-budget N] --claude-code-version V --isolation-mode A --frozen-at TEXT
         --notes TEXT [--retry] [--ai-log] [--ai-commit SHA] [--ai-log-dir DIR] [--root DIR]
         Reads materials/delphi/<R>/audit/{audit,validation}.json and writes the round header and one spawn record
         per audit spawn into the manifest; agent hashes come from .claude/agents/<agent_type>.md. Without --retry
         the round must not be recorded yet; with --retry the header is kept (a note is appended) and only spawns
         not yet recorded are added. --ai-log appends one AI-use line per new record.
"""
import argparse
import importlib.util
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_prompts  # noqa: E402  (split_frontmatter; it imports dcommon only)
import dcommon  # noqa: E402

MANIFEST_REL = "materials/delphi/manifest.json"
STATUSES = ("valid", "schema_invalid", "missing", "audit_failed", "superseded")


# ------------------------------------------------------------------ hashes

def packet_sha256(files):
    """files: {relative POSIX path: sha256 hex}."""
    text = "".join(f"{p}\t{files[p]}\n" for p in sorted(files))
    return dcommon.sha256_bytes(text.encode("utf-8"))


def hash_packet(packet_dir):
    packet_dir = Path(packet_dir)
    files = {f.relative_to(packet_dir).as_posix(): dcommon.sha256_file(f)
             for f in sorted(packet_dir.rglob("*")) if f.is_file()}
    return files, packet_sha256(files)


def _rel(root, p):
    p = Path(p)
    return (p.relative_to(root) if p.is_absolute() else p).as_posix()


# ------------------------------------------------------------------ manifest objects

def new_manifest():
    return {"schema": 1, "rounds": {}, "spawns": []}


def load_manifest(path):
    path = Path(path)
    if not path.exists():
        return new_manifest()
    return json.loads(path.read_bytes().decode("utf-8"))


def save_manifest(path, manifest):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_bytes(dcommon.dump_json(manifest).encode("utf-8"))
    os.replace(tmp, path)


def make_round_header(root, round_code, track, isolation_mode, inputs_commit, item_bank_file=None,
                      master_seed_ref="A1", feedback_budget=None, claude_code_version=None, frozen_at=None,
                      batch_started_at=None, batch_finished_at=None, notes=""):
    root = Path(root)
    h = {"round": round_code, "track": track, "isolation_mode": isolation_mode, "inputs_commit": inputs_commit,
         "master_seed_ref": master_seed_ref, "feedback_budget": feedback_budget,
         "claude_code_version": claude_code_version, "frozen_at": frozen_at,
         "batch_started_at": batch_started_at, "batch_finished_at": batch_finished_at, "notes": notes}
    if item_bank_file:
        f = root / item_bank_file
        h["item_bank_file"] = _rel(root, item_bank_file)
        h["item_bank_sha256"] = dcommon.sha256_file(f) if f.exists() else None
    pdir = root / "materials" / "delphi" / round_code / "packet"
    if pdir.exists():
        h["packet_files"], h["packet_sha256"] = hash_packet(pdir)
    else:
        h["packet_files"], h["packet_sha256"] = {}, packet_sha256({})
    return h


def add_round_header(manifest, header):
    manifest["rounds"][header["round"]] = header


def make_spawn_record(root, round_code, panelist_id, attempt=1, **fields):
    root = Path(root)
    rec = {"run_id": f"{round_code}-{panelist_id}-{attempt}", "round": round_code, "panelist_id": panelist_id,
           "attempt": attempt, "retries": []}
    rec.update(fields)
    for key in [k for k in list(rec) if k.endswith("_file") and isinstance(rec[k], str)]:
        rec[key] = _rel(root, rec[key])
        f = root / rec[key]
        rec[key[:-5] + "_sha256"] = dcommon.sha256_file(f) if f.exists() else None
    if isinstance(rec.get("instrument_files"), list):
        out = {}
        for p in rec["instrument_files"]:
            rel = _rel(root, p)
            f = root / rel
            out[rel] = dcommon.sha256_file(f) if f.exists() else None
        rec["instrument_files"] = out
    if rec.get("status") is not None and rec["status"] not in STATUSES:
        raise ValueError(f"unknown status {rec['status']!r}")
    return rec


def add_spawn_record(manifest, rec):
    key = (rec["round"], rec["panelist_id"], rec["attempt"])
    for old in manifest["spawns"]:
        if (old["round"], old["panelist_id"], old["attempt"]) == key:
            if old == rec:
                return
            raise ValueError(f"spawn record {key} already exists with different content (records are immutable)")
    manifest["spawns"].append(rec)


def batch_spawn_records(root, round_code, label, data_dir, track, requested, agent_hashes, notes=""):
    """Spawn records (13.2) for one batch, from <data_dir>/audit/audit.json and validation.json.

    round_code: the round whose prompts/ and instruments/ were used (materials/delphi/<round_code>/);
    label: the manifest round key (== round_code, or e.g. "S0-run2" for an archived smoke run);
    data_dir: where the batch's responses/, transcripts/ and audit/ now live (relative to root);
    agent_hashes: {agent_type: {"file_sha256", "body_sha256"}} of the definitions the batch actually ran with."""
    root = Path(root)
    rdir = root / "materials" / "delphi" / round_code
    data = root / data_dir
    audit = json.loads((data / "audit" / "audit.json").read_text(encoding="utf-8"))
    validation = json.loads((data / "audit" / "validation.json").read_text(encoding="utf-8"))
    index = json.loads((rdir / "prompts" / "index.json").read_text(encoding="utf-8"))
    seeds_path = rdir / "seeds.json"
    seeds = json.loads(seeds_path.read_text(encoding="utf-8")) if seeds_path.exists() else {}
    recs = []
    for key, a in sorted(audit["spawns"].items()):
        pid = a.get("panelist") or key
        attempt = a.get("attempt") or 1
        name = attempt_name(pid, attempt)
        req = (requested or {}).get(pid, {})
        inst_files, seed = instrument_files_and_seed(rdir, pid, seeds)
        efforts = a.get("effort_observed") or []
        tdir = data / "transcripts"
        ah = (agent_hashes or {}).get(a.get("agent_type"), {})
        rec = make_spawn_record(
            root, label, pid, attempt=attempt, track=track,
            persona_file=(index.get(name) or index.get(pid) or {}).get("persona_file"),
            tier_requested=req.get("tier"), effort_requested=req.get("effort"),
            effort_applied=efforts[0] if len(efforts) == 1 else None,
            model_id_observed=a.get("model_id_observed"), effort_observed=efforts,
            agent_type=a.get("agent_type"), agent_definition_sha256=ah.get("file_sha256"),
            agent_body_sha256=ah.get("body_sha256"), agent_id=a.get("agent_id"), seed=seed,
            prompt_file=str(rdir / "prompts" / f"{name}.txt"), instrument_files=[str(f) for f in inst_files],
            response_file=str(data / "responses" / f"{name}.json"),
            transcript_file=str(tdir / f"agent-{a.get('agent_id')}.jsonl"),
            meta_file=str(tdir / f"agent-{a.get('agent_id')}.meta.json"),
            spawned_at=a.get("first_ts"), finished_at=a.get("last_ts"),
            status=spawn_status(attempt_validation_status(validation.get(pid) or {}, name), a.get("passed")),
            prompt_match=a.get("prompt_match"), read_audit=a.get("read_audit"), write_audit=a.get("write_audit"),
            coverage=a.get("coverage"), guard_blocked_attempts=a.get("guard_blocked_attempts"),
            server_tool_calls=a.get("server_tool_calls", []), sentinel_flag=None,
            notes="; ".join(a.get("notes") or []) + (("; " if a.get("notes") else "") + notes if notes else ""))
        recs.append(rec)
    return recs


def attempt_name(panelist_id, attempt):
    """File stem of an attempt: P05 (attempt 1), P05.try2, P05.try3 (protocol 10.8)."""
    return panelist_id if attempt == 1 else f"{panelist_id}.try{attempt}"


def instrument_files_and_seed(round_dir, panelist_id, seeds=None):
    """([instrument paths in part order], seed): from <round>/seeds.json when it lists the panelist,
    else <ID>.json or <ID>.part<k>.json on disk, with the seed read from the instrument's `seed` field (if any)."""
    inst_dir = Path(round_dir) / "instruments"
    entry = (seeds or {}).get(panelist_id)
    if entry and entry.get("files"):
        return [inst_dir / n for n in entry["files"]], entry.get("seed")
    single = inst_dir / f"{panelist_id}.json"
    if single.exists():
        files = [single]
    else:
        parts = []
        for f in inst_dir.glob(f"{panelist_id}.part*.json"):
            m = re.fullmatch(re.escape(panelist_id) + r"\.part([0-9]+)\.json", f.name)
            if m:
                parts.append((int(m.group(1)), f))
        files = [f for _, f in sorted(parts)] or [single]
    seed = (entry or {}).get("seed")
    if seed is None:
        try:
            seed = json.loads(files[0].read_text(encoding="utf-8")).get("seed")
        except (OSError, ValueError, AttributeError):
            seed = None
    return files, seed


def attempt_validation_status(entry, name):
    """Status of one attempt from a validate.py entry: the `attempts` row of <name>.json, else the entry status."""
    attempts = entry.get("attempts")
    if attempts is None:
        return entry.get("status", "missing")
    for at in attempts:
        if re.split(r"[\\/]", at.get("file") or "")[-1] == f"{name}.json":
            return at.get("status") or "missing"
    return "missing"


def spawn_status(validation_status, audit_passed, superseded=False):
    if superseded:
        return "superseded"
    if validation_status == "valid" and not audit_passed:
        return "audit_failed"
    return validation_status


# ------------------------------------------------------------------ immutability

def verify_manifest(root, manifest=None):
    root = Path(root)
    if manifest is None:
        path = root / MANIFEST_REL
        if not path.exists():
            return []
        manifest = load_manifest(path)
    problems = []

    def check(rel, expected, what):
        if expected is None:
            return
        f = root / rel
        if not f.exists():
            problems.append(f"{what}: файл відсутній: {rel}")
        elif dcommon.sha256_file(f) != expected:
            problems.append(f"{what}: хеш не збігається (файл змінено): {rel}")

    for rcode, h in manifest.get("rounds", {}).items():
        if h.get("item_bank_file"):
            check(h["item_bank_file"], h.get("item_bank_sha256"), f"{rcode} item bank")
        pdir = f"materials/delphi/{rcode}/packet"
        files = h.get("packet_files", {})
        for rel, digest in files.items():
            check(f"{pdir}/{rel}", digest, f"{rcode} packet")
        if "packet_sha256" in h and packet_sha256(files) != h["packet_sha256"]:
            problems.append(f"{rcode}: packet_sha256 не відповідає packet_files")
        if files and (root / pdir).exists():
            on_disk = {f.relative_to(root / pdir).as_posix() for f in (root / pdir).rglob("*") if f.is_file()}
            for extra in sorted(on_disk - set(files)):
                problems.append(f"{rcode} packet: файл, якого немає в маніфесті: {extra}")
    for rec in manifest.get("spawns", []):
        what = rec.get("run_id", "spawn")
        for k, v in rec.items():
            if k.endswith("_file") and isinstance(v, str) and (k[:-5] + "_sha256") in rec:
                check(v, rec[k[:-5] + "_sha256"], what)
        if isinstance(rec.get("instrument_files"), dict):
            for rel, digest in rec["instrument_files"].items():
                check(rel, digest, what)
    return problems


# ------------------------------------------------------------------ AI-use log

def _ai_log_module():
    spec = importlib.util.spec_from_file_location("delphi_ai_log", dcommon.REPO_ROOT / "scripts" / "logs" / "ai_log.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def append_ai_log_for_spawn(rec, log_dir=None, commit=""):
    """One AI-use line per spawn (13.6): actor delphi-panel, kind delphi-response, review 'data, not edited'."""
    ai = _ai_log_module()
    models = rec.get("model_id_observed")
    model = (models[0] if isinstance(models, list) and models else models) or rec.get("tier_requested") or "unknown"
    effort = rec.get("effort_applied") or rec.get("effort_requested") or "unknown"
    inputs = []
    if rec.get("prompt_file"):
        inputs.append(f"prompt {rec['prompt_file']} sha256:{rec.get('prompt_sha256')}")
    for p, h in (rec.get("instrument_files") or {}).items():
        inputs.append(f"instrument {p} sha256:{h}")
    outputs = f"{rec.get('response_file')} sha256:{rec.get('response_sha256')}"
    return ai.append(log_dir or ai.DEFAULT_DIR, "delphi-panel", model, effort, "delphi-response",
                     "; ".join(inputs), outputs, commit, "data, not edited")


def agent_hashes_for(root, agent_types):
    """{agent_type: {"file_sha256", "body_sha256"}} of <root>/.claude/agents/<agent_type>.md (missing files skipped)."""
    out = {}
    for t in sorted({t for t in agent_types if t}):
        f = Path(root) / ".claude" / "agents" / f"{t}.md"
        if not f.exists():
            continue
        raw = f.read_bytes()
        _, body = build_prompts.split_frontmatter(raw.decode("utf-8"))
        out[t] = {"file_sha256": dcommon.sha256_bytes(raw), "body_sha256": dcommon.sha256_bytes(body.encode("utf-8"))}
    return out


def write_packet_hashes(packet_dir):
    """DIR/../packet-hashes.json = {"round", "files", "packet_sha256"} (UTF-8, LF). Returns (path, data)."""
    packet_dir = Path(packet_dir).resolve()
    files, digest = hash_packet(packet_dir)
    data = {"round": packet_dir.parent.name, "files": files, "packet_sha256": digest}
    out = packet_dir.parent / "packet-hashes.json"
    dcommon.write_text_lf(out, dcommon.dump_json(data))
    return out, data


def record_batch(root, round_code, track, requested, inputs_commit, item_bank, feedback_budget=None,
                 claude_code_version=None, isolation_mode="A", frozen_at=None, notes="", retry=False,
                 ai_log=False, ai_commit="", ai_log_dir=None):
    """Record one batch of round <round_code> in the manifest (13.2); returns (header, [new records], [AI-log paths])."""
    root = Path(root)
    mpath = root / MANIFEST_REL
    manifest = load_manifest(mpath)
    recorded = round_code in manifest["rounds"]
    if recorded and not retry:
        raise ValueError(f"раунд {round_code} уже записано в маніфесті; для повторних спроб використайте --retry")
    if retry and not recorded:
        raise ValueError(f"раунд {round_code} ще не записано: --retry лише додає спроби до записаного раунду")
    data_rel = f"materials/delphi/{round_code}"
    audit = json.loads((root / data_rel / "audit" / "audit.json").read_text(encoding="utf-8"))
    hashes = agent_hashes_for(root, [a.get("agent_type") for a in audit["spawns"].values()])
    recs = batch_spawn_records(root, round_code, round_code, data_rel, track, requested, hashes, notes=notes)
    done = {(s["round"], s["panelist_id"], s["attempt"]) for s in manifest["spawns"]}
    new = [r for r in recs if (r["round"], r["panelist_id"], r["attempt"]) not in done]
    if not new:
        raise ValueError(f"немає нових спроб для запису в раунді {round_code}")
    started = min((r["spawned_at"] for r in new if r.get("spawned_at")), default=None)
    finished = max((r["finished_at"] for r in new if r.get("finished_at")), default=None)
    if retry:
        header = manifest["rounds"][round_code]
        note = f"retry batch {started} – {finished}" + (f": {notes}" if notes else "")
        header["notes"] = f"{header['notes']}; {note}" if header.get("notes") else note
    else:
        header = make_round_header(root, round_code, track, isolation_mode, inputs_commit, item_bank_file=item_bank,
                                   feedback_budget=feedback_budget, claude_code_version=claude_code_version,
                                   frozen_at=frozen_at, batch_started_at=started, batch_finished_at=finished,
                                   notes=notes)
        add_round_header(manifest, header)
    for r in new:
        add_spawn_record(manifest, r)
    save_manifest(mpath, manifest)
    paths = [append_ai_log_for_spawn(r, ai_log_dir, commit=ai_commit) for r in new] if ai_log else []
    return header, new, paths


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("verify")
    v.add_argument("--root", default=str(dcommon.REPO_ROOT))
    hp = sub.add_parser("hash-packet")
    hp.add_argument("dir")
    hp.add_argument("--write", action="store_true", help="also write DIR/../packet-hashes.json")
    rb = sub.add_parser("record-batch")
    rb.add_argument("--root", default=str(dcommon.REPO_ROOT))
    rb.add_argument("--round", required=True)
    rb.add_argument("--track", required=True)
    rb.add_argument("--requested", required=True, help="JSON {panelist: {tier, effort}}")
    rb.add_argument("--inputs-commit", required=True)
    rb.add_argument("--item-bank", required=True, help="path relative to --root")
    rb.add_argument("--feedback-budget", type=int)
    rb.add_argument("--claude-code-version", required=True)
    rb.add_argument("--isolation-mode", required=True)
    rb.add_argument("--frozen-at", required=True)
    rb.add_argument("--notes", default="")
    rb.add_argument("--retry", action="store_true")
    rb.add_argument("--ai-log", action="store_true")
    rb.add_argument("--ai-commit", default="")
    rb.add_argument("--ai-log-dir", help="default: <root>/docs/logs/ai-use")
    a = ap.parse_args(argv)
    if a.cmd == "verify":
        problems = verify_manifest(a.root)
        for p in problems:
            sys.stdout.buffer.write((p + "\n").encode("utf-8"))
        return 1 if problems else 0
    if a.cmd == "record-batch":
        requested = json.loads(Path(a.requested).read_text(encoding="utf-8"))
        try:
            header, new, paths = record_batch(
                a.root, a.round, a.track, requested, a.inputs_commit, a.item_bank, a.feedback_budget,
                a.claude_code_version, a.isolation_mode, a.frozen_at, a.notes, retry=a.retry, ai_log=a.ai_log,
                ai_commit=a.ai_commit, ai_log_dir=a.ai_log_dir or str(Path(a.root) / "docs" / "logs" / "ai-use"))
        except (ValueError, OSError) as e:
            sys.stderr.buffer.write(f"record-batch: {e}\n".encode("utf-8"))
            return 1
        summary = {"round": a.round, "header": "kept (retry)" if a.retry else "written",
                   "batch_started_at": header.get("batch_started_at"),
                   "batch_finished_at": header.get("batch_finished_at"),
                   "records": [r["run_id"] for r in new], "statuses": {r["run_id"]: r["status"] for r in new},
                   "ai_lines": len(paths)}
        sys.stdout.buffer.write(dcommon.dump_json(summary).encode("utf-8"))
        return 0
    if a.write:
        _, data = write_packet_hashes(a.dir)
        files, digest = data["files"], data["packet_sha256"]
    else:
        files, digest = hash_packet(a.dir)
    print(json.dumps({"files": files, "packet_sha256": digest}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
