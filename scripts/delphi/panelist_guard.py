"""Path guard of the simulated Delphi panel (docs/specs/delphi-protocol.md §8.2, §8.3 L2).

Used as a PreToolUse hook (command) in the frontmatter of every panelist agent definition:
    python "${CLAUDE_PROJECT_DIR}/scripts/delphi/panelist_guard.py"
Claude Code passes the hook input as JSON on stdin. Exit code 0 = allow; exit code 2 = deny
(stderr is shown to the agent). Deny-all-except: only the panelist's own packet, instrument, response and
state paths of the ACTIVE round are reachable, and only through the tools Read and Write.

Standard library ONLY and no sibling imports: the guard runs on every Read and Write, so an import error
must never be able to turn into a systematic allow or deny. Any exception means deny (fail closed).

The panelist is identified by the hook input field `agent_type` (`delphi-panelist-p03`, `delphi-panelist-pl1`).
Its exact form is verified only in the smoke test S0, so the raw value is logged on every decision.

Allowlist, for panelist <ID> in the round <R> read from materials/delphi/ACTIVE_ROUND:
  Read : materials/delphi/<R>/packet/**
         materials/delphi/<R>/instruments/<ID>.json and <ID>.part<k>.json
         materials/delphi/<R>/responses/<ID>.json and <ID>.try2.json / <ID>.try3.json
         docs/state/delphi/<R>-<ID>.md
  Write: materials/delphi/<R>/responses/<ID>.json, <ID>.try2.json, <ID>.try3.json
         docs/state/delphi/<R>-<ID>.md
Decisions are logged to materials/delphi/<R>/audit/guard.log (JSON lines), or to
materials/delphi/guard-unscoped.log when no valid round is active.
"""
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

DENY_MESSAGE = "Доступ до цього файлу не передбачено процедурою."
ROUNDS = ("S0", "R0", "R1", "R1-RT", "R2", "R3", "R0-B", "R1-B", "R2-B", "R3-B")
PILOT_ROUNDS = ("R0", "R0-B")
_AGENT_RE = re.compile(r"^delphi-panelist-(p(?:0[1-9]|1[0-2])|pl[12])$")
_NT = os.name == "nt"


class Decision:
    __slots__ = ("allow", "reason", "path", "round", "panelist", "agent_type", "agent_id", "tool")

    def __init__(self, allow, reason, path=None, round_code=None, panelist=None, agent_type=None,
                 agent_id=None, tool=None):
        self.allow = allow
        self.reason = reason
        self.path = path
        self.round = round_code
        self.panelist = panelist
        self.agent_type = agent_type
        self.agent_id = agent_id
        self.tool = tool

    def __repr__(self):
        return f"Decision({'allow' if self.allow else 'deny'}, {self.reason!r}, {self.path!r})"


# ------------------------------------------------------------------ helpers

def _norm(p):
    """Absolute real path (resolves .., symlinks, junctions), case-normalised for the platform."""
    return os.path.normcase(os.path.realpath(p))


def _clean_raw_path(raw):
    """Return a cleaned absolute path string, or None when the raw value is not acceptable."""
    if not isinstance(raw, str):
        return None
    s = raw
    if not s.strip() or s != s.strip() or any(ord(c) < 32 for c in s):
        return None
    if _NT:
        for prefix in ("\\\\?\\UNC\\", "//?/UNC/"):
            if s.upper().startswith(prefix.upper()):
                return None
        for prefix in ("\\\\?\\", "//?/", "\\\\.\\", "//./"):
            if s.startswith(prefix):
                s = s[len(prefix):]
                break
        if s.startswith("\\\\") or s.startswith("//"):
            return None  # UNC path
        drive, rest = os.path.splitdrive(s)
        if not drive:
            return None  # drive-relative or relative
        if ":" in rest:
            return None  # NTFS alternate data stream
    else:
        if ":" in s:
            return None
        if not s.startswith("/"):
            return None
    for comp in re.split(r"[\\/]", s):
        if comp in (".", "..", ""):
            continue
        if comp != comp.rstrip(" .") :
            return None  # Windows silently strips trailing dots and spaces
    return s


def _active_round(root):
    f = Path(root) / "materials" / "delphi" / "ACTIVE_ROUND"
    try:
        text = f.read_bytes().decode("utf-8-sig")
    except (OSError, UnicodeDecodeError):
        return None
    text = text.strip()
    return text if text in ROUNDS else None


def _rules(round_code, pid):
    """Allowlist as (regex over the root-relative path with '/' separators, tools)."""
    r = re.escape(round_code)
    i = re.escape(pid)
    base = f"materials/delphi/{r}"
    flags = re.IGNORECASE if _NT else 0
    return [
        (re.compile(rf"^{base}/packet/.+$", flags), ("Read",)),
        (re.compile(rf"^{base}/instruments/{i}(\.part[0-9]+)?\.json$", flags), ("Read",)),
        (re.compile(rf"^{base}/responses/{i}(\.try[23])?\.json$", flags), ("Read", "Write")),
        (re.compile(rf"^docs/state/delphi/{r}-{i}\.md$", flags), ("Read", "Write")),
    ]


def _deny(reason, hook=None, **kw):
    return Decision(False, reason, agent_type=kw.get("agent_type"), agent_id=kw.get("agent_id"),
                    tool=kw.get("tool"), path=kw.get("path"), round_code=kw.get("round_code"),
                    panelist=kw.get("panelist"))


def decide(hook, root, log=False):
    """Decide one hook input. Never raises: any exception becomes a deny."""
    d = None
    try:
        d = _decide(hook, root)
    except Exception as e:  # noqa: BLE001 - fail closed
        d = Decision(False, f"exception: {type(e).__name__}")
    if log:
        try:
            _log(root, d)
        except Exception:  # noqa: BLE001
            if d.allow:
                d = Decision(False, "log failure", d.path, d.round, d.panelist, d.agent_type, d.agent_id, d.tool)
    return d


def _decide(hook, root):
    if not isinstance(hook, dict):
        return _deny("input is not an object")
    raw_type = hook.get("agent_type")
    agent_id = hook.get("agent_id")
    tool = hook.get("tool_name")
    common = {"agent_type": raw_type, "agent_id": agent_id, "tool": tool, "round_code": _active_round(root)}
    if tool not in ("Read", "Write"):
        return _deny("tool not allowed", **common)
    m = _AGENT_RE.match(raw_type) if isinstance(raw_type, str) else None
    if not m:
        return _deny("unknown agent type", **common)
    pid = m.group(1).upper()
    round_code = common["round_code"]
    common["panelist"] = pid
    if round_code is None:
        return _deny("no active round", **common)
    pilot_round = round_code in PILOT_ROUNDS
    if pid.startswith("PL") != pilot_round:
        return _deny("persona does not belong to this round", **common)
    ti = hook.get("tool_input")
    raw_path = ti.get("file_path") if isinstance(ti, dict) else None
    common["path"] = raw_path if isinstance(raw_path, str) else repr(raw_path)
    ok, reason, real = check_access(tool, raw_path, root, round_code, pid)
    if real is not None:
        common["path"] = real
    if not ok:
        return _deny(reason, **common)
    return Decision(True, reason, real, round_code, pid, raw_type, agent_id, tool)


def check_access(tool, raw_path, root, round_code, pid):
    """The allowlist of 8.2 for one tool call: returns (allow, reason, normalised_path_or_None).

    Also used by audit_transcripts.py, so the guard and the audit share one source of truth."""
    cleaned = _clean_raw_path(raw_path)
    if cleaned is None:
        return False, "path not acceptable", None
    real = _norm(cleaned)
    root_real = _norm(str(root))
    if not os.path.isdir(root_real):
        return False, "project root unusable", real
    root_prefix = root_real.rstrip("\\/")
    if real == root_real or not real.startswith(root_prefix + os.sep):
        return False, "outside the project root", real
    rel = real[len(root_prefix) + 1:].replace(os.sep, "/")
    for rx, tools in _rules(round_code, pid):
        if rx.match(rel):
            if tool in tools:
                return True, "allowlisted", real
            return False, "tool not allowed for this path", real
    return False, "path not in allowlist", real


def _log(root, d):
    base = Path(root) / "materials" / "delphi"
    if d.round in ROUNDS:
        target = base / d.round / "audit" / "guard.log"
    else:
        target = base / "guard-unscoped.log"
    target.parent.mkdir(parents=True, exist_ok=True)
    row = {"ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds"), "agent_id": d.agent_id,
           "agent_type": d.agent_type, "tool": d.tool, "path": d.path,
           "decision": "allow" if d.allow else "deny", "reason": d.reason}
    _append_locked(target, (json.dumps(row, ensure_ascii=False) + "\n").encode("utf-8"))


def _append_locked(target, data):
    """Append one line under an exclusive lock. Parallel hook processes (one per panelist) otherwise race on
    Windows, where append mode is a seek-then-write, and a row can be overwritten (S0 run 4)."""
    with open(target, "ab") as f:
        if _NT:
            import msvcrt
            f.seek(0)
            while True:
                try:
                    msvcrt.locking(f.fileno(), msvcrt.LK_LOCK, 1)   # byte 0 as a mutex; LK_LOCK retries 10 x 1 s
                    break
                except OSError:
                    continue
            try:
                f.seek(0, os.SEEK_END)
                f.write(data)
                f.flush()
            finally:
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(f.fileno(), fcntl.LOCK_EX)
            try:
                f.write(data)
                f.flush()
            finally:
                fcntl.flock(f.fileno(), fcntl.LOCK_UN)


def _run():
    """Return the exit code; never calls sys.exit (so a SystemExit cannot be mistaken for a failure)."""
    raw = sys.stdin.buffer.read()
    hook = json.loads(raw.decode("utf-8"))
    env_root = os.environ.get("CLAUDE_PROJECT_DIR")
    root = env_root if env_root else str(Path(__file__).resolve().parents[2])
    return 0 if decide(hook, root, log=True).allow else 2


def main():
    code = 2
    try:
        code = _run()
    except BaseException:  # noqa: BLE001 - fail closed on anything, including KeyboardInterrupt
        code = 2
    if code != 0:
        try:
            sys.stderr.buffer.write(DENY_MESSAGE.encode("utf-8") + b"\n")
            sys.stderr.buffer.flush()
        except Exception:  # noqa: BLE001
            pass
    sys.exit(code)


if __name__ == "__main__":
    main()
