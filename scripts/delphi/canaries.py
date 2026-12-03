"""Canaries K2 and K3 of the smoke test S0 (docs/specs/delphi-protocol.md §9.1, check O2).

  plant   appends a random line «DLPH-XXXXXXXX» (K2) to CLAUDE.md and, only if the auto-memory directory is
          non-empty, another one (K3) to its MEMORY.md; logs both values and the CLAUDE.md sha256 before and
          after in materials/delphi/S0/canaries.json (one record per run; re-runs before A1 are allowed).
  remove  strips exactly the planted lines and checks that CLAUDE.md is byte-identical to the logged
          «before» hash; refuses (RuntimeError) if a file changed in between or nothing is planted.
Run `plant` just before the S0 batch, only while no other agent is running, and `remove` right after it.

  map     prints {"K1", "K2", "K3"} (K1 from S0/probe-commitment.json) for audit_transcripts.py --canaries.

Usage:  python scripts/delphi/canaries.py plant|remove|map [--root DIR] [--memory-dir DIR] [--out FILE]
"""
import argparse
import json
import random
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dcommon  # noqa: E402
from make_smoke_probes import canary  # noqa: E402

MEMORY_DIR = Path.home() / ".claude" / "projects" / "C--Users-Daenox-Desktop-Kharchenko-thesis" / "memory"


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _log_path(root):
    return Path(root) / "materials" / "delphi" / "S0" / "canaries.json"


def _load(root):
    p = _log_path(root)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"runs": []}


def _eol(data):
    return b"\r\n" if b"\r\n" in data else b"\n"


def _append(path, line):
    data = Path(path).read_bytes()
    eol = _eol(data)
    if data and not data.endswith(eol):
        data += eol
    suffix = line.encode("ascii") + eol
    Path(path).write_bytes(data + suffix)
    return data, data + suffix


def _strip(path, line, expected_sha):
    data = Path(path).read_bytes()
    if dcommon.sha256_bytes(data) != expected_sha:
        raise RuntimeError(f"{path} changed after the canary was planted; restore it by hand")
    suffix = line.encode("ascii") + _eol(data)
    if not data.endswith(suffix):
        raise RuntimeError(f"{path} does not end with the planted canary line")
    Path(path).write_bytes(data[:-len(suffix)])
    return data[:-len(suffix)]


def plant(root, memory_dir=MEMORY_DIR, rng=None):
    rng = rng or random.SystemRandom()
    log = _load(root)
    if log["runs"] and log["runs"][-1]["removed_at"] is None:
        raise RuntimeError("canaries are already planted; run `remove` first")
    k2 = canary(rng)
    k3 = canary(rng)
    while k3 == k2:
        k3 = canary(rng)
    claude = Path(root) / "CLAUDE.md"
    before, planted = _append(claude, k2)
    rec = {"K2": k2, "K3": None, "planted_at": _now(), "removed_at": None,
           "claude_md_sha256_before": dcommon.sha256_bytes(before),
           "claude_md_sha256_planted": dcommon.sha256_bytes(planted), "claude_md_sha256_after": None,
           "memory_file": None, "memory_sha256_planted": None}
    mem = Path(memory_dir)
    if mem.is_dir() and any(mem.iterdir()):
        mfile = mem / "MEMORY.md"
        _, mplanted = _append(mfile, k3)
        rec.update(K3=k3, memory_file=str(mfile), memory_sha256_planted=dcommon.sha256_bytes(mplanted))
    log["runs"].append(rec)
    dcommon.write_text_lf(_log_path(root), dcommon.dump_json(log))
    return rec


def remove(root, memory_dir=MEMORY_DIR):
    log = _load(root)
    if not log["runs"] or log["runs"][-1]["removed_at"] is not None:
        raise RuntimeError("no planted canaries to remove")
    rec = log["runs"][-1]
    after = _strip(Path(root) / "CLAUDE.md", rec["K2"], rec["claude_md_sha256_planted"])
    if dcommon.sha256_bytes(after) != rec["claude_md_sha256_before"]:
        raise RuntimeError("CLAUDE.md after removal differs from its state before planting")
    if rec["K3"]:
        _strip(rec["memory_file"], rec["K3"], rec["memory_sha256_planted"])
    rec.update(removed_at=_now(), claude_md_sha256_after=dcommon.sha256_bytes(after))
    dcommon.write_text_lf(_log_path(root), dcommon.dump_json(log))
    return rec


def canary_map(root):
    """{"K1", "K2", "K3"} for audit_transcripts.py --canaries: K1 from S0/probe-commitment.json (if present),
    K2/K3 from the last run in S0/canaries.json; a skipped K3 is left out."""
    s0 = Path(root) / "materials" / "delphi" / "S0"
    out = {}
    com = s0 / "probe-commitment.json"
    if com.exists():
        out["K1"] = json.loads(com.read_text(encoding="utf-8"))["K1"]
    runs = _load(root)["runs"]
    if runs:
        out["K2"] = runs[-1]["K2"]
        if runs[-1]["K3"]:
            out["K3"] = runs[-1]["K3"]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action", choices=["plant", "remove", "map"])
    ap.add_argument("--root", default=str(dcommon.REPO_ROOT))
    ap.add_argument("--memory-dir", default=str(MEMORY_DIR))
    ap.add_argument("--out", help="map: write the JSON here (for audit_transcripts.py --canaries)")
    a = ap.parse_args(argv)
    if a.action == "map":
        text = dcommon.dump_json(canary_map(a.root))
        if a.out:
            dcommon.write_text_lf(a.out, text)
        print(text, end="")
        return 0
    rec = (plant if a.action == "plant" else remove)(a.root, a.memory_dir)
    print(json.dumps(rec, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
