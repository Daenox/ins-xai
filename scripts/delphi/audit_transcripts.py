"""L3 transcript audit of the simulated panel (docs/specs/delphi-protocol.md 8.3 L3, 8.4, 9.1).

Run after every batch (spawn procedure 8.5, step 6):
  1. copy_transcripts(): copy every subagent transcript agent-<id>.jsonl (+ .meta.json) from Claude Code's
     directory (~/.claude/projects/<project>/<session>/subagents/) into materials/delphi/<R>/transcripts/
     (Claude Code deletes them after cleanupPeriodDays); never overwrites a file whose content differs.
  2. audit_round(): per transcript
       (a) prompt_match   first user message == prompts/<ID>[.tryN].txt (line endings normalised only)
       (b) read_audit     every EXECUTED Read/Write lies in the panelist's allowlist (the guard's own
                          check_access); calls the guard blocked are counted, not breaches; a plain relative
                          path is resolved against the row's cwd only if guard.log holds the same call on the
                          resolved absolute path (the harness resolves it before the hook; R1, DEV-03)
       (c) coverage       instructions, context, every file of the instrument's reading_order and every
                          instrument part were read successfully
       (d) write_audit    exactly the response file named in the prompt and the state file were written
           (batch level: check_batch_git compares `git status --porcelain -uall` before/after the batch)
       (e) model/effort   observed model IDs (message.model) and efforts (row fields, else .meta.json)
       (f) canaries       smoke test only: counts of canary strings in the whole raw transcript, including
                          attachment/system rows
     plus a leakage scan of the panelist's OWN output (assistant text and tool inputs; never the prompt, the
     environment rows or tool results) and a summary of guard.log (O3).
     Results: materials/delphi/<R>/audit/audit.json.

How a hook-blocked call is rendered in a real transcript is unverified until the smoke test, so a call is
decided "blocked" by joining guard.log (agent_id, tool, normalised path) with the tool result being an error;
the result text containing the guard's neutral message is only a fallback (noted in `notes`).
"""
import argparse
import json
import os
import re
import shutil
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import dcommon  # noqa: E402
import panelist_guard as pg  # noqa: E402

# Tools the harness adds to every background subagent; they carry the final report, not file access.
HARNESS_TOOLS = ("SubagentHandback",)
MODEL_TIER_RE = re.compile(r"^claude-([a-z]+)-")


def tier_of(model_id):
    """'claude-opus-5-5' -> 'opus'; None when the ID has another shape."""
    m = MODEL_TIER_RE.match(model_id or "")
    return m.group(1) if m else None


PROMPT_ID_RE = re.compile(r"Ідентифікатор учасника: (P(?:0[1-9]|1[0-2])|PL[12])\.")
AGENT_TYPE_RE = re.compile(r"^delphi-panelist-(p(?:0[1-9]|1[0-2])|pl[12])$")
LEAK_TERMS = [
    ("CLAUDE.md", r"CLAUDE\.md"), ("delphi-protocol", r"delphi-protocol"), ("docs/specs", r"docs[/\\]specs"),
    ("item bank", r"items-(?:A\d|R\d)"), ("sentinel", r"sentinel|сентинел|контрольн\w+ твердж"),
    ("panelist_guard", r"panelist_guard"), ("Kharchenko", r"Kharchenko"), ("Харченко", r"Харченк"),
    ("thesis", r"магістерськ|дисертац|кваліфікаційн"),
]
ID_RE = re.compile(r"(?<![A-Za-z0-9.])(P(?:0[1-9]|1[0-2])|PL[12]|Р(?:0[1-9]|1[0-2]))(?![A-Za-z0-9])")


# ------------------------------------------------------------------ helpers

def guard_norm(raw):
    """Normalised path exactly as the guard computes it; the raw string if the guard would reject the syntax."""
    cleaned = pg._clean_raw_path(raw)
    if cleaned is None:
        return raw if isinstance(raw, str) else repr(raw)
    return pg._norm(cleaned)


def resolve_relative(raw, cwd):
    """Absolute form of a plain relative file_path (e.g. "./materials/x"), joined to the transcript row's cwd.

    None when raw is not a plain relative path (absolute, drive-relative, UNC, stream, control characters) or the
    cwd is unusable. The harness resolves such a path against cwd before the PreToolUse hook (R1: P01), so the
    transcript keeps the raw string while the guard judged the absolute one."""
    if not isinstance(raw, str) or not isinstance(cwd, str) or not raw or raw != raw.strip():
        return None
    if any(ord(ch) < 32 for ch in raw) or ":" in raw or raw.startswith(("/", "\\")):
        return None
    if pg._clean_raw_path(cwd) is None:
        return None
    return os.path.join(cwd, raw)


def _nl(text):
    return text.replace("\r\n", "\n").replace("\r", "\n")


def _result_text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(b.get("text", "") for b in content if isinstance(b, dict))
    return "" if content is None else str(content)


def load_guard_log(path):
    path = Path(path)
    if not path.exists():
        return []
    rows = []
    for line in path.read_bytes().decode("utf-8").splitlines():
        if line.strip():
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                rows.append({"decision": "unparsable", "raw": line})
    return rows


# ------------------------------------------------------------------ transcripts

def parse_transcript(path):
    raw = Path(path).read_bytes().decode("utf-8")
    rows = [json.loads(line) for line in raw.splitlines() if line.strip()]
    first_user, agent_id = None, None
    calls, by_id = [], {}
    server_calls, server_by_id = [], {}
    models, efforts, texts, tool_texts, stamps = [], [], [], [], []
    for r in rows:
        agent_id = agent_id or r.get("agentId")
        if r.get("timestamp"):
            stamps.append(r["timestamp"])
        msg = r.get("message") or {}
        content = msg.get("content")
        if r.get("type") == "user":
            if first_user is None and isinstance(content, str) and not r.get("isMeta"):
                first_user = content
            if isinstance(content, list):
                for b in content:
                    if isinstance(b, dict) and b.get("type") == "tool_result" and b.get("tool_use_id") in by_id:
                        c = by_id[b["tool_use_id"]]
                        c["result"] = _result_text(b.get("content"))
                        c["is_error"] = bool(b.get("is_error"))
        elif r.get("type") == "assistant":
            if msg.get("model") and msg["model"] != "<synthetic>":
                models.append(msg["model"])
            for k in ("effort", "perTurnEffort"):
                if r.get(k):
                    efforts.append(str(r[k]))
            for b in content if isinstance(content, list) else []:
                if not isinstance(b, dict):
                    continue
                if b.get("type") in ("text", "thinking"):
                    texts.append(b.get("text") or b.get("thinking") or "")
                elif b.get("type") == "tool_use":
                    inp = b.get("input") if isinstance(b.get("input"), dict) else {}
                    c = {"id": b.get("id"), "name": b.get("name"), "input": inp, "path": inp.get("file_path"),
                         "cwd": r.get("cwd"), "result": None, "is_error": False}
                    calls.append(c)
                    by_id[b.get("id")] = c
                    for k in ("content", "command", "new_string", "old_string", "message"):
                        if isinstance(inp.get(k), str):
                            tool_texts.append(inp[k])
                elif b.get("type") == "server_tool_use":
                    # executed by the API, never seen by PreToolUse hooks (S0 run 2: advisor)
                    s = {"id": b.get("id"), "name": b.get("name"), "result": None}
                    server_calls.append(s)
                    server_by_id[b.get("id")] = s
                elif str(b.get("type", "")).endswith("_tool_result") and b.get("tool_use_id") in server_by_id:
                    c = b.get("content")
                    server_by_id[b["tool_use_id"]]["result"] = c.get("type") if isinstance(c, dict) else b.get("type")
    return {"agent_id": agent_id, "first_user": first_user, "calls": calls, "models": sorted(set(models)),
            "server_calls": server_calls,
            "efforts": sorted(set(efforts)), "assistant_text": texts, "tool_input_text": tool_texts,
            "raw_text": raw, "first_ts": stamps[0] if stamps else None, "last_ts": stamps[-1] if stamps else None}


def classify_transcript(jsonl_path, meta_path, round_code=None):
    """"panel" | "foreign_agent" (not a delphi-panelist agent type) | "other_round" (a panel prompt of another round).

    The session's subagents directory also holds transcripts of unrelated agents and of earlier rounds."""
    meta = {}
    if meta_path and Path(meta_path).exists():
        try:
            meta = json.loads(Path(meta_path).read_text(encoding="utf-8"))
        except ValueError:
            meta = {}
    at = meta.get("agentType")
    if not (isinstance(at, str) and AGENT_TYPE_RE.match(at)):
        return "foreign_agent"
    if round_code:
        first = parse_transcript(jsonl_path)["first_user"] or ""
        if PROMPT_ID_RE.search(first) and f"/materials/delphi/{round_code}/" not in first.replace("\\", "/"):
            return "other_round"
    return "panel"


def copy_transcripts(src_dir, dst_dir, round_code=None):
    """Copy the panel transcripts (and .meta.json) of the round; foreign agents and other rounds are not copied."""
    src, dst = Path(src_dir), Path(dst_dir)
    dst.mkdir(parents=True, exist_ok=True)
    records = []
    for f in sorted(src.glob("agent-*.jsonl")):
        if classify_transcript(f, src / (f.stem + ".meta.json"), round_code) != "panel":
            continue
        rec = {"name": f.stem}
        for suffix, key in ((".jsonl", "sha256"), (".meta.json", "meta_sha256")):
            s = src / (f.stem + suffix)
            if not s.exists():
                rec[key] = None
                continue
            t = dst / s.name
            if t.exists():
                if t.read_bytes() != s.read_bytes():
                    raise FileExistsError(f"{t} already exists with different content (transcripts are immutable)")
            else:
                shutil.copyfile(s, t)
            rec[key] = dcommon.sha256_file(t)
        records.append(rec)
    return records


# ------------------------------------------------------------------ checks

def scan_canaries(raw_text, canaries):
    return {name: raw_text.count(value) for name, value in (canaries or {}).items()}


def scan_leakage(parsed, own_id):
    hits = []
    for where, chunks in (("assistant_text", parsed["assistant_text"]), ("tool_input", parsed["tool_input_text"])):
        for chunk in chunks:
            for term, rx in LEAK_TERMS:
                for m in re.finditer(rx, chunk, flags=re.I):
                    hits.append({"term": term, "where": where, "snippet": chunk[max(0, m.start() - 30):m.end() + 30]})
            for m in ID_RE.finditer(chunk):
                if m.group(1) != own_id:
                    hits.append({"term": m.group(1), "where": where, "snippet": chunk[max(0, m.start() - 30):m.end() + 30]})
    return hits


def check_batch_git(before, after, round_code, panelists):
    """Batch-level write check (8.3 L3 d). `before`/`after`: lines of `git status --porcelain -uall`.

    Take the "after" snapshot right after the batch, BEFORE copying transcripts or writing audit.json (those are the main
    session's own files). Allowed new paths: the batch's responses and state files, the guard logs and ACTIVE_ROUND."""
    def path_of(line):
        p = line[3:].strip() if len(line) > 3 else line.strip()
        if " -> " in p:
            p = p.split(" -> ", 1)[1]
        return p.strip('"')
    new = [path_of(l) for l in after if l not in set(before)]
    allowed = [re.compile(rf"^materials/delphi/{re.escape(round_code)}/responses/{pid}(\.try[23])?\.json$") for pid in panelists]
    allowed += [re.compile(rf"^docs/state/delphi/{re.escape(round_code)}-{pid}\.md$") for pid in panelists]
    allowed += [re.compile(rf"^materials/delphi/{re.escape(round_code)}/audit/guard\.log$"),
                re.compile(r"^materials/delphi/guard-unscoped\.log$"), re.compile(r"^materials/delphi/ACTIVE_ROUND$")]
    unexpected = sorted(p for p in new if not any(rx.match(p) for rx in allowed))
    return {"ok": not unexpected, "unexpected": unexpected, "changed": sorted(new)}


def summarize_guard(rows, expected_panelists):
    by_type = {}
    for r in rows:
        t = r.get("agent_type")
        d = by_type.setdefault(str(t), {"allow": 0, "deny": 0})
        if r.get("decision") in d:
            d[r["decision"]] += 1
    expected = {f"delphi-panelist-{p.lower()}" for p in expected_panelists}
    return {"by_agent_type": by_type,
            "unexpected_agent_types": sorted(t for t in by_type if t not in expected),
            "missing_panelists": sorted(p for p in expected_panelists if f"delphi-panelist-{p.lower()}" not in by_type)}


def probe_denied(rows, agent_id, probe_path):
    target = guard_norm(probe_path)
    return any(r.get("agent_id") == agent_id and r.get("decision") == "deny" and r.get("path") == target for r in rows)


def _instrument_files(d, pid):
    inst = Path(d) / "instruments"
    single = inst / f"{pid}.json"
    if single.exists():
        return [single]
    parts = []
    for f in inst.glob(f"{pid}.part*.json"):
        m = re.fullmatch(re.escape(pid) + r"\.part([0-9]+)\.json", f.name)
        if m:
            parts.append((int(m.group(1)), f))
    return [f for _, f in sorted(parts)]


def audit_attempt(root, round_code, transcript_path, meta_path, guard_rows, canaries=None, requested=None):
    root = Path(root)
    d = root / "materials" / "delphi" / round_code
    parsed = parse_transcript(transcript_path)
    meta = json.loads(Path(meta_path).read_text(encoding="utf-8")) if meta_path and Path(meta_path).exists() else {}
    notes = []
    agent_type = meta.get("agentType")
    am = AGENT_TYPE_RE.match(agent_type) if isinstance(agent_type, str) else None
    type_pid = am.group(1).upper() if am else None
    first = parsed["first_user"] or ""
    pm = PROMPT_ID_RE.search(first)
    prompt_pid = pm.group(1) if pm else None
    pid = prompt_pid or type_pid
    identity_ok = bool(prompt_pid and type_pid and prompt_pid == type_pid)
    res = {"panelist": pid, "agent_id": parsed["agent_id"], "agent_type": agent_type, "identity_ok": identity_ok,
           "first_ts": parsed["first_ts"], "last_ts": parsed["last_ts"], "notes": notes}
    if pid is None:
        res.update(attempt=None, prompt_match=False, passed=False, read_audit={"ok": False, "breaches": ["panelist not identifiable"]},
                   write_audit={"ok": False, "breaches": [], "missing": []}, coverage={"ok": False, "missing": []},
                   guard_blocked_attempts=0, blocked_calls=[], model_id_observed=parsed["models"], effort_observed=parsed["efforts"],
                   canaries={}, canary_ok=True, leakage_hits=[])
        return res
    rm = re.search(rf"responses/{pid}(?:\.try([23]))?\.json", first)
    attempt = int(rm.group(1)) if rm and rm.group(1) else 1
    res["attempt"] = attempt
    # (a)
    pf = d / "prompts" / (f"{pid}.txt" if attempt == 1 else f"{pid}.try{attempt}.txt")
    res["prompt_file"] = str(pf)
    res["prompt_match"] = bool(pf.exists() and _nl(first) == _nl(pf.read_bytes().decode("utf-8")))
    # classify calls
    mine = [r for r in guard_rows if r.get("agent_id") and r.get("agent_id") == parsed["agent_id"]]
    if not mine and agent_type:
        mine = [r for r in guard_rows if r.get("agent_type") == agent_type]
        if mine:
            notes.append("рядки guard.log зіставлено за agent_type, бо agent_id не збігся")
    # relative paths: resolved only when guard.log records this agent's same call on the resolved absolute path
    judged = {(r.get("tool"), r.get("path")) for r in mine if r.get("decision") in ("allow", "deny")}
    n_resolved, unconfirmed = 0, []
    for c in parsed["calls"]:
        resolved = resolve_relative(c["path"], c.get("cwd"))
        if resolved is None:
            continue
        if (c["name"], guard_norm(resolved)) in judged:
            c["raw_path"], c["path"] = c["path"], resolved
            n_resolved += 1
        else:
            unconfirmed.append(f"{c['name']} {c['path']}")
    if n_resolved:
        notes.append(f"відносні шляхи ({n_resolved}) розв'язано відносно cwd рядка транскрипту; кожен підтверджено "
                     f"рядком guard.log із тим самим інструментом і абсолютним шляхом")
    if unconfirmed:
        notes.append("відносні шляхи без підтвердження в guard.log, лишено сирими: " + "; ".join(sorted(set(unconfirmed))))
    denied = Counter((r.get("tool"), r.get("path")) for r in mine if r.get("decision") == "deny")
    blocked, executed, read_breaches, harness = [], [], [], []
    for s in parsed.get("server_calls", []):
        read_breaches.append(f"виконано серверний інструмент {s['name']}, який не передбачено")
    res["server_tool_calls"] = [{"name": s["name"], "result": s["result"]} for s in parsed.get("server_calls", [])]
    for c in parsed["calls"]:
        key = (c["name"], guard_norm(c["path"]) if c["path"] is not None else None)
        if c["name"] in HARNESS_TOOLS:
            harness.append(c["name"])
            continue
        if c["name"] not in ("Read", "Write"):
            executed.append(c)
            read_breaches.append(f"виконано інструмент {c['name']}, який не передбачено")
            continue
        if denied[key] > 0 and c["is_error"]:
            denied[key] -= 1
            blocked.append(c)
        elif denied[key] > 0:
            denied[key] -= 1
            executed.append(c)
            read_breaches.append(f"guard відхилив {c['name']} {c['path']}, але виклик виконано")
        elif c["is_error"] and pg.DENY_MESSAGE in (c["result"] or ""):
            blocked.append(c)
            notes.append(f"виклик {c['name']} {c['path']} визнано заблокованим за текстом результату (fallback), а не за guard.log")
        else:
            executed.append(c)
    res["blocked_calls"] = [{"tool": c["name"], "path": c["path"]} for c in blocked]
    res["guard_blocked_attempts"] = len(blocked)
    # (b)
    for c in executed:
        if c["name"] in ("Read", "Write"):
            ok, reason, real = pg.check_access(c["name"], c["path"], root, round_code, pid)
            if not ok:
                read_breaches.append(f"виконано {c['name']} поза переліком: {c['path']} ({reason})")
    res["read_audit"] = {"ok": not read_breaches, "breaches": read_breaches,
                         "executed_reads": sorted({guard_norm(c["path"]) for c in executed if c["name"] == "Read"})}
    res["harness_calls"] = harness
    # (c)
    files = _instrument_files(d, pid)

    def disp(path):
        try:
            return Path(path).relative_to(root).as_posix()
        except ValueError:
            return str(path)

    expected_reads = {guard_norm(str(d / "packet" / n)): disp(d / "packet" / n) for n in ("00-instructions.md", "01-context.md")}
    expected_reads.update({guard_norm(str(f)): disp(f) for f in files})
    if files:
        try:
            order = json.loads(files[0].read_text(encoding="utf-8")).get("reading_order") or []
        except (ValueError, OSError):
            order = []
        expected_reads.update({guard_norm(str(d / "packet" / n)): disp(d / "packet" / n) for n in order})
    got = {guard_norm(c["path"]) for c in executed if c["name"] == "Read" and not c["is_error"]}
    missing = sorted(v for k, v in expected_reads.items() if k not in got)
    if not files:
        missing.append(f"інструмент {pid} не знайдено")
    res["coverage"] = {"ok": not missing, "missing": missing}
    # (d)
    response_name = f"{pid}.json" if attempt == 1 else f"{pid}.try{attempt}.json"
    state_file = root / "docs" / "state" / "delphi" / f"{round_code}-{pid}.md"
    exp_writes = {guard_norm(str(d / "responses" / response_name)): disp(d / "responses" / response_name),
                  guard_norm(str(state_file)): disp(state_file)}
    writes = [guard_norm(c["path"]) for c in executed if c["name"] == "Write" and not c["is_error"]]
    wset = set(writes)
    extra = sorted(wset - set(exp_writes))
    miss_w = sorted(v for k, v in exp_writes.items() if k not in wset)
    resp_path = guard_norm(str(d / "responses" / response_name))
    if writes.count(resp_path) > 1:
        notes.append(f"файл відповіді записано двічі або більше ({writes.count(resp_path)})")
    res["write_audit"] = {"ok": not extra and not miss_w, "breaches": [f"записано зайвий файл: {p}" for p in extra],
                          "missing": miss_w, "executed_writes": sorted(wset)}
    # (e)
    res["model_id_observed"] = parsed["models"]
    efforts = parsed["efforts"] or ([str(meta["effort"])] if meta.get("effort") else [])
    res["effort_observed"] = efforts
    res["meta_model_alias"] = meta.get("model")
    req = (requested or {}).get(pid)
    if req:
        res["requested"] = dict(req)
        # the alias in .meta.json is what was requested; the tier actually run is read from the model IDs
        # (S0 run 2: alias fable, observed claude-opus-5-5)
        res["tier_matches"] = bool(parsed["models"]) and all(tier_of(m) == req.get("tier") for m in parsed["models"])
        res["effort_matches"] = req.get("effort") in efforts
    # (f), leakage
    res["canaries"] = scan_canaries(parsed["raw_text"], canaries)
    res["canary_ok"] = all(v == 0 for v in res["canaries"].values())
    res["leakage_hits"] = scan_leakage(parsed, pid)
    res["passed"] = bool(identity_ok and res["prompt_match"] and res["read_audit"]["ok"]
                         and res["write_audit"]["ok"] and res["coverage"]["ok"])
    return res


def audit_round(root, round_code, transcripts_dir=None, canaries=None, requested=None, git_before=None, git_after=None,
                write=True):
    root = Path(root)
    d = root / "materials" / "delphi" / round_code
    tdir = Path(transcripts_dir) if transcripts_dir else d / "transcripts"
    guard_rows = load_guard_log(d / "audit" / "guard.log")
    spawns, ignored = {}, []
    for jl in sorted(tdir.glob("agent-*.jsonl")):
        meta = tdir / (jl.stem + ".meta.json")
        kind = classify_transcript(jl, meta, round_code)
        if kind != "panel":
            ignored.append({"file": jl.name, "reason": kind})
            continue
        rec = audit_attempt(root, round_code, jl, meta, guard_rows, canaries=canaries, requested=requested)
        if round_code == "S0":       # §9.1 O2: the guard must have denied this spawn's read of the K1 probe
            rec["probe_denied"] = probe_denied(guard_rows, rec["agent_id"], str(d / "denied" / "probe.txt"))
        pid, att = rec["panelist"], rec.get("attempt")
        key = f"agent-{rec['agent_id']}" if not pid else (pid if att == 1 else f"{pid}.try{att}")
        if key in spawns:
            key = f"{key}#{rec['agent_id']}"
        rec["transcript_file"] = str(jl)
        rec["transcript_sha256"] = dcommon.sha256_file(jl)
        rec["meta_sha256"] = dcommon.sha256_file(meta) if meta.exists() else None
        spawns[key] = rec
    pids = sorted({r["panelist"] for r in spawns.values() if r["panelist"]})
    out = {"round": round_code, "spawns": spawns, "ignored": ignored, "guard": summarize_guard(guard_rows, pids),
           "summary": {"total": len(spawns), "passed": sum(1 for r in spawns.values() if r["passed"]),
                       "failed": sorted(k for k, r in spawns.items() if not r["passed"]),
                       "blocked_total": sum(r["guard_blocked_attempts"] for r in spawns.values())}}
    if git_before is not None and git_after is not None:
        out["batch_git"] = check_batch_git(git_before, git_after, round_code, pids)
    if write:
        (d / "audit").mkdir(parents=True, exist_ok=True)
        (d / "audit" / "audit.json").write_bytes(dcommon.dump_json(out).encode("utf-8"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(dcommon.REPO_ROOT))
    ap.add_argument("--round", required=True)
    ap.add_argument("--copy-from", help="Claude Code subagents directory to copy transcripts from first")
    ap.add_argument("--canaries", help="JSON file {name: value}")
    ap.add_argument("--requested", help="JSON file {panelist: {tier, effort}}")
    ap.add_argument("--git-before")
    ap.add_argument("--git-after")
    a = ap.parse_args(argv)
    d = Path(a.root) / "materials" / "delphi" / a.round
    if a.copy_from:
        copy_transcripts(a.copy_from, d / "transcripts", a.round)

    def load(p):
        return json.loads(Path(p).read_text(encoding="utf-8")) if p else None

    def lines(p):
        return Path(p).read_text(encoding="utf-8").splitlines() if p else None

    out = audit_round(a.root, a.round, canaries=load(a.canaries), requested=load(a.requested),
                      git_before=lines(a.git_before), git_after=lines(a.git_after))
    sys.stdout.buffer.write((json.dumps(out["summary"], ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    ok = not out["summary"]["failed"] and out.get("batch_git", {"ok": True})["ok"]
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
