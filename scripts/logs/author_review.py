"""The author's approval of every AI-use log entry (Закон № 4742-IX, ст. 8 ч. 4; Положення КДПУ про ШІ).

Every AI-produced artefact is one JSON line in docs/logs/ai-use/<actor>.jsonl (scripts/logs/ai_log.py). The author
must check and approve EVERY entry; the thesis (scripts/thesis/gen_appendices.py) and check C14
(scripts/thesis/checks/meta.py) read the state from here.

Identity of an entry:
  entry id  "<file stem>:<physical line number>", e.g. "main:12";
  sha256    of the canonical JSON of the record (sort_keys, ensure_ascii=False, separators (",", ":"), UTF-8):
            robust to CRLF/LF and whitespace, but any content edit voids the approval.

Approvals: docs/logs/ai-use-approvals.jsonl, append-only, one line per approved entry:
  {"ts", "entry", "sha256", "package", "approved_by": "author", "basis", "recorded_by"}
It lies OUTSIDE docs/logs/ai-use/, so the *.jsonl globs of the generator and the checker never count it.
An entry is approved ONLY if its sha256 is in that file. The human_review field is written by whoever logged the
line, so no text in it (e.g. «approved by user …») counts as the author's approval.
Two records with identical content share a hash, so approving one approves both (their content is the same).

Review packages (the unit of review is the task that produced the artefacts): the log file stem; the files
main and delphi-panel are split by kind ("main/<kind>", "delphi-panel/<kind>"). Listed in sorted order.

Usage (from the repository root):
  python scripts/logs/author_review.py status [--json]
  python scripts/logs/author_review.py digest --out PATH
  python scripts/logs/author_review.py approve --package ID [--package ID ...] [--entry ENTRY_ID ...] \
      --basis "user answer «…», 2026-12-01" [--recorded-by main]
Options before the command: --log-dir DIR (default docs/logs/ai-use), --approvals FILE (default
docs/logs/ai-use-approvals.jsonl).
"""
import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOG_DIR = ROOT / "docs" / "logs" / "ai-use"
APPROVALS = ROOT / "docs" / "logs" / "ai-use-approvals.jsonl"
SPLIT_BY_KIND = ("main", "delphi-panel")
SHORTEN_AT = 300
_PATH = re.compile(r"(?<![\w@.])((?:\.claude|[A-Za-z_][\w-]*)/[\w./*-]*)")   # as in gen_appendices.py


# --- identity --------------------------------------------------------------------------------

def canonical(rec):
    return json.dumps(rec, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def entry_hash(rec):
    return hashlib.sha256(canonical(rec).encode("utf-8")).hexdigest()


def package_of(stem, rec):
    if stem in SPLIT_BY_KIND:
        return f"{stem}/{rec.get('kind') or 'unknown'}"
    return stem


def load_entries(log_dir=LOG_DIR):
    """[{entry, sha256, package, file, line, record}] of docs/logs/ai-use/*.jsonl, files sorted, lines in order."""
    out = []
    for p in sorted(Path(log_dir).glob("*.jsonl")):
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                rec = json.loads(line)
            except ValueError as e:
                raise ValueError(f"{p.name}:{n}: not JSON ({e})") from e
            if not isinstance(rec, dict):
                raise ValueError(f"{p.name}:{n}: not a JSON object")
            out.append({"entry": f"{p.stem}:{n}", "sha256": entry_hash(rec), "package": package_of(p.stem, rec),
                        "file": p.stem, "line": n, "record": rec})
    return out


# --- approvals and state ---------------------------------------------------------------------

def load_approvals(path=APPROVALS):
    """The set of approved sha256 values (empty if the file does not exist)."""
    path = Path(path)
    if not path.exists():
        return set()
    out = set()
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            rec = json.loads(line)
        except ValueError as e:
            raise ValueError(f"{path.name}:{n}: not JSON ({e})") from e
        sha = rec.get("sha256") if isinstance(rec, dict) else None
        if not isinstance(sha, str) or not re.fullmatch(r"[0-9a-f]{64}", sha):
            raise ValueError(f"{path.name}:{n}: no valid sha256")
        out.add(sha)
    return out


def is_approved(entry, approvals):
    return entry["sha256"] in approvals


def approval_state(log_dir=LOG_DIR, approvals_path=APPROVALS):
    """{total, approved, unapproved: [entry ids], packages: {id: {total, approved, unapproved}} (sorted)}."""
    entries = load_entries(log_dir)
    approvals = load_approvals(approvals_path)
    packages = {}
    unapproved = []
    for e in entries:
        pk = packages.setdefault(e["package"], {"total": 0, "approved": 0, "unapproved": 0})
        pk["total"] += 1
        if is_approved(e, approvals):
            pk["approved"] += 1
        else:
            pk["unapproved"] += 1
            unapproved.append(e["entry"])
    return {"total": len(entries), "approved": len(entries) - len(unapproved), "unapproved": unapproved,
            "packages": {k: packages[k] for k in sorted(packages)}}


# --- digest ----------------------------------------------------------------------------------

def outputs_text(value):
    if isinstance(value, (list, tuple)):
        return "; ".join(str(x) for x in value)
    return str(value)


def shorten(s, limit=SHORTEN_AT):
    """Text cut to `limit` characters; repository paths that fall after the cut are listed after it."""
    s = str(s)
    if len(s) <= limit:
        return s
    later = []
    for m in _PATH.finditer(s):
        if m.end() > limit and m.group(1) not in later:
            later.append(m.group(1))
    tail = f" … [скорочено; усього {len(s)} знаків"
    tail += ("; шляхи далі в тексті: " + ", ".join(later)) if later else ""
    return s[:limit].rstrip() + tail + "]"


def _uniq(values):
    seen = []
    for v in values:
        if v not in seen:
            seen.append(v)
    return seen


def render_digest(entries, approvals):
    """Markdown review document of the unapproved entries, grouped by package (only fields of the log)."""
    todo = [e for e in entries if not is_approved(e, approvals)]
    by_pkg = {}
    for e in todo:
        by_pkg.setdefault(e["package"], []).append(e)
    out = ["# Журнал використання ШІ: записи, які автор ще не схвалив", "",
           f"Записів у журналі: {len(entries)}; не схвалено автором: {len(todo)}; пакетів до перевірки: "
           f"{len(by_pkg)}.", "",
           "Пакет — завдання, яке створило ці результати (файл журналу; для main і delphi-panel — ще й вид). "
           "Нижче — лише поля журналу. Схвалення: `python scripts/logs/author_review.py approve --package <ID> "
           "--basis \"…\"`.", ""]
    for pkg in sorted(by_pkg):
        es = by_pkg[pkg]
        recs = [e["record"] for e in es]
        models = Counter(f"{r.get('model')} / {r.get('effort')}" for r in recs)
        kinds = Counter(str(r.get("kind")) for r in recs)
        out += [f"## {pkg}", "",
                f"- Записів до схвалення: {len(es)}",
                "- Моделі / рівні зусиль: " + "; ".join(f"{k} ({v})" for k, v in sorted(models.items())),
                "- Види: " + "; ".join(f"{k} ({v})" for k, v in sorted(kinds.items())),
                "", "Вхідні дані (inputs, без повторів):", ""]
        out += [f"- {shorten(i)}" for i in _uniq(outputs_text(r.get("inputs", "")) for r in recs)]
        out += ["", "Результати (outputs, без повторів):", ""]
        out += [f"- {shorten(o)}" for o in _uniq(outputs_text(r.get("outputs", "")) for r in recs)]
        out += ["", "Примітки перевірки (human_review, без повторів):", ""]
        out += [f"- {shorten(h)}" for h in _uniq(str(r.get("human_review", "")) for r in recs)]
        out += ["", "Записи: " + ", ".join(f"`{e['entry']}`" for e in es), ""]
    if not by_pkg:
        out += ["Усі записи журналу автор схвалив.", ""]
    return "\n".join(out)


# --- approve ---------------------------------------------------------------------------------

def approve(log_dir, approvals_path, packages=(), entry_ids=(), basis="", recorded_by="main"):
    """Append an approval line for every unapproved entry selected; returns the approved entry ids.

    Raises KeyError for unknown package or entry ids and ValueError for an empty basis (nothing is written then).
    """
    basis = (basis or "").strip()
    if not basis:
        raise ValueError("--basis must not be empty: state how the author approved (quote + date)")
    if not packages and not entry_ids:
        raise ValueError("select at least one --package or --entry")
    entries = load_entries(log_dir)
    known_pkgs = {e["package"] for e in entries}
    by_id = {e["entry"]: e for e in entries}
    unknown = [p for p in packages if p not in known_pkgs] + [i for i in entry_ids if i not in by_id]
    if unknown:
        raise KeyError("unknown package or entry ids: " + ", ".join(unknown))
    approvals = load_approvals(approvals_path)
    chosen = [e for e in entries if e["package"] in set(packages) or e["entry"] in set(entry_ids)]
    ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
    lines, done = [], []
    for e in chosen:
        if is_approved(e, approvals):
            continue
        approvals.add(e["sha256"])
        done.append(e["entry"])
        lines.append(json.dumps({"ts": ts, "entry": e["entry"], "sha256": e["sha256"], "package": e["package"],
                                 "approved_by": "author", "basis": basis, "recorded_by": recorded_by},
                                ensure_ascii=False))
    if lines:
        path = Path(approvals_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(lines) + "\n")
    return done


# --- CLI -------------------------------------------------------------------------------------

def print_status(st):
    print(f"AI-use log: {st['total']} entries; approved by the author: {st['approved']}; "
          f"not yet approved: {len(st['unapproved'])}")
    width = max([len("package")] + [len(k) for k in st["packages"]])
    print(f"{'package'.ljust(width)}  {'total':>6}  {'approved':>8}  {'unapproved':>10}")
    for k, v in st["packages"].items():
        print(f"{k.ljust(width)}  {v['total']:>6}  {v['approved']:>8}  {v['unapproved']:>10}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--log-dir", default=str(LOG_DIR))
    ap.add_argument("--approvals", default=str(APPROVALS))
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("status", help="totals and per-package approved/unapproved counts")
    s.add_argument("--json", action="store_true")
    d = sub.add_parser("digest", help="Markdown review document of the unapproved entries")
    d.add_argument("--out", required=True)
    a = sub.add_parser("approve", help="record the author's approval of packages or entries")
    a.add_argument("--package", action="append", default=[])
    a.add_argument("--entry", action="append", default=[])
    a.add_argument("--basis", required=True, help="how the author approved: a quote of the answer and the date")
    a.add_argument("--recorded-by", default="main")
    args = ap.parse_args(argv)

    if args.cmd == "status":
        st = approval_state(args.log_dir, args.approvals)
        if args.json:
            print(json.dumps(st, ensure_ascii=False, indent=2))
        else:
            print_status(st)
        return 0
    if args.cmd == "digest":
        md = render_digest(load_entries(args.log_dir), load_approvals(args.approvals))
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(md, encoding="utf-8", newline="\n")
        print(f"digest -> {out}")
        return 0
    try:
        done = approve(args.log_dir, args.approvals, args.package, args.entry, args.basis, args.recorded_by)
    except (KeyError, ValueError) as e:
        a.error(e.args[0] if e.args else str(e))       # exit 2
    print(f"approved: {len(done)} entries" + (f" ({', '.join(done)})" if done else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
