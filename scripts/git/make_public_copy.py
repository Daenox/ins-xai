"""Build a CLEANED public copy of this private repository (D42 Q3.1: code MIT, texts and data CC BY 4.0).

Usage:
  python scripts/git/make_public_copy.py --target DIR [--ref HEAD] [--policy scripts/git/public_copy_policy.json]
         [--overlay scripts/git/public_copy_overlay | --no-overlay] [--report-dir DIR] [--repo .]

What it does (it never publishes, pushes or commits anything):
  1. Lists the files committed at --ref (`git ls-tree -r`, i.e. tracked files only; untracked, ignored and
     uncommitted working-tree edits never reach the copy) and reads their blobs from git.
  2. Classifies each path with the ordered rules of the policy: the first matching rule wins (include or
     exclude, each with a reason); a path matched by no rule is excluded (fail-closed).
  3. Applies the policy's transforms (json_drop_keys: e.g. abstracts out of raw search responses, D45),
     keeping the JSON layout when json.dumps reproduces it; then scans every included text file with the policy's scan rules: `redact` replaces the match in the copy,
     `report` only records it, `block` drops the file from the copy and makes the run fail. Matches are stored
     masked (never the clear text of an e-mail, phone, path user name or key).
  4. Adds the overlay files (LICENSE, LICENSE-CC-BY-4.0, README.md) at the root of the copy.
  5. Writes manifest.json (every path: status, reason, size, sha256) and scan-report.json to the report
     directory, which lies OUTSIDE the copy (default: <target>.report).
Refuses a target inside the repository, and a non-empty target that is not a previous copy.
Exit code 1 if any `block` rule fired or an unredacted e-mail remains.
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import git_guard  # noqa: E402  (secret patterns are reused, not copied)

DEFAULT_POLICY = HERE / "public_copy_policy.json"
DEFAULT_OVERLAY = HERE / "public_copy_overlay"
MARKER = "copy-target.txt"  # in the REPORT dir: the target it wrote, so a re-run may replace that target
ACTIONS = {"include", "exclude"}
SCAN_ACTIONS = {"report", "redact", "block"}
TEXT_SCAN_LIMIT = 20 * 1024 * 1024
SHA256_HEX = re.compile(r"\b[0-9a-f]{64}\b")
EMPTY_SHA256 = hashlib.sha256(b"").hexdigest()  # every empty file has this hash: says nothing about which file


# --- policy -------------------------------------------------------------------------------------

def glob_to_regex(pattern):
    """`**` spans any number of path segments, `*` and `?` stay inside one segment."""
    out, i = [], 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif pattern.startswith("**", i):
            out.append(".*")
            i += 2
        elif pattern[i] == "*":
            out.append("[^/]*")
            i += 1
        elif pattern[i] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(pattern[i]))
            i += 1
    return re.compile("".join(out) + r"\Z", re.DOTALL)


def glob_match(pattern, path):
    return glob_to_regex(pattern).match(path) is not None


def load_policy_dict(data):
    rules = []
    for n, r in enumerate(data.get("rules", [])):
        if r.get("action") not in ACTIONS:
            raise ValueError(f"rule {n}: action must be one of {sorted(ACTIONS)}")
        if not r.get("reason", "").strip():
            raise ValueError(f"rule {n}: every rule needs a reason")
        pats = r.get("patterns") or []
        if not pats:
            raise ValueError(f"rule {n}: patterns are empty")
        rules.append({"action": r["action"], "reason": r["reason"], "patterns": pats,
                      "_rx": [glob_to_regex(p) for p in pats]})
    scan = []
    for s in data.get("scan_rules", []):
        if s.get("action") not in SCAN_ACTIONS:
            raise ValueError(f"scan rule {s.get('id')}: action must be one of {sorted(SCAN_ACTIONS)}")
        if not s.get("id"):
            raise ValueError("scan rule without id")
        rule = dict(s)
        if s.get("builtin") == "git_guard":
            rule["_kind"] = "git_guard"
        elif s.get("regex"):
            rule["_rx"] = re.compile(s["regex"])
            rule["_allow"] = re.compile(s["allow_regex"]) if s.get("allow_regex") else None
            rule["_kind"] = "regex"
        else:
            raise ValueError(f"scan rule {s['id']}: needs regex or builtin")
        if s["action"] == "redact" and "replacement" not in s:
            raise ValueError(f"scan rule {s['id']}: redact needs a replacement")
        scan.append(rule)
    transforms = []
    for tr in data.get("transforms", []):
        if tr.get("kind") != "json_drop_keys":
            raise ValueError(f"transform {tr.get('id')}: kind must be json_drop_keys")
        if not tr.get("id") or not tr.get("keys") or not tr.get("patterns") or not tr.get("reason", "").strip():
            raise ValueError(f"transform {tr.get('id')}: needs id, keys, patterns and a reason")
        transforms.append(dict(tr, _rx=[glob_to_regex(p) for p in tr["patterns"]]))
    expected_absent = []
    for e in data.get("expected_absent", []):
        if not e.get("patterns") or not e.get("reason", "").strip():
            raise ValueError("expected_absent entries need patterns and a reason")
        expected_absent.append(([glob_to_regex(x) for x in e["patterns"]], e["reason"]))
    return {"version": data.get("version", 1), "rules": rules, "scan_rules": scan, "transforms": transforms,
            "expected_absent": expected_absent,
            "large_file_mb": float(data.get("large_file_mb", 50)),
            "skip_scan": [glob_to_regex(p) for p in data.get("skip_scan_patterns", [])]}


# --- transforms ---------------------------------------------------------------------------------

def _drop_keys(obj, keys):
    """Return (copy of obj without the given keys at any depth, number of keys removed)."""
    if isinstance(obj, dict):
        out, n = {}, 0
        for k, v in obj.items():
            if k in keys:
                n += 1
                continue
            out[k], m = _drop_keys(v, keys)
            n += m
        return out, n
    if isinstance(obj, list):
        items = [_drop_keys(v, keys) for v in obj]
        return [v for v, _ in items], sum(m for _, m in items)
    return obj, 0


def _json_layout(text, obj):
    """The json.dumps arguments that reproduce `text` exactly from `obj`, or None."""
    for indent in (2, None, 1, 4):
        for ensure_ascii in (False, True):
            dumped = json.dumps(obj, indent=indent, ensure_ascii=ensure_ascii)
            for tail in ("", "\n"):
                if dumped + tail == text:
                    return {"indent": indent, "ensure_ascii": ensure_ascii, "tail": tail}
    return None


def json_drop_keys(text, keys):
    """Drop keys from a JSON document, keeping its layout when json.dumps reproduces it.

    Returns (new_text, keys_removed, reformatted). Raises ValueError for text that is not JSON.
    """
    obj = json.loads(text)
    new, n = _drop_keys(obj, set(keys))
    if n == 0:
        return text, 0, False
    layout = _json_layout(text, obj)
    if layout:
        return json.dumps(new, indent=layout["indent"], ensure_ascii=layout["ensure_ascii"]) + layout["tail"], n, False
    return json.dumps(new, indent=2, ensure_ascii=False) + "\n", n, True


def load_policy(path):
    return load_policy_dict(json.loads(Path(path).read_text(encoding="utf-8")))


def classify(path, rules):
    for r in rules:
        if any(rx.match(path) for rx in r["_rx"]):
            return r["action"], r["reason"]
    return "exclude", "no include rule matched (fail-closed default)"


# --- git ----------------------------------------------------------------------------------------

def _git(repo, *args, input_bytes=None):
    return subprocess.run(["git", "-c", "core.quotepath=off", *args], cwd=repo, input=input_bytes,
                          capture_output=True, check=True).stdout


def tree_entries(repo, ref):
    """(path, mode, blob sha1) of every file committed at ref."""
    out = _git(repo, "ls-tree", "-r", "-z", "--full-tree", ref)
    entries = []
    for rec in out.split(b"\0"):
        if not rec:
            continue
        meta, path = rec.split(b"\t", 1)
        mode, _type, sha = meta.decode().split()
        entries.append((path.decode("utf-8"), mode, sha))
    return entries


def read_blobs(repo, shas):
    """Read many blobs with one `git cat-file --batch` process."""
    if not shas:
        return {}
    proc = subprocess.Popen(["git", "cat-file", "--batch"], cwd=repo, stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE)
    out, _ = proc.communicate(("\n".join(shas) + "\n").encode())
    blobs, pos = {}, 0
    for sha in shas:
        nl = out.index(b"\n", pos)
        header = out[pos:nl].split()
        size = int(header[2])
        blobs[sha] = out[nl + 1:nl + 1 + size]
        pos = nl + 1 + size + 1
    return blobs


# --- scanning -----------------------------------------------------------------------------------

def is_text(data):
    if b"\0" in data[:8192]:
        return False
    try:
        data.decode("utf-8")
        return True
    except UnicodeDecodeError:
        return False


def _line_of(text, offset):
    return text.count("\n", 0, offset) + 1


def scan_text(text, scan_rules):
    """Return (new_text, hits, redactions). Hits carry the rule id, line and a MASKED match."""
    hits, redactions = [], {}
    for rule in scan_rules:
        mask = rule.get("mask", f"<{rule['id']}>")
        if rule["_kind"] == "git_guard":
            data = text.encode("utf-8")
            labels = git_guard.content_problems(data)
            if labels:
                lines = sorted({_line_of(text, m.start()) for _, rx in git_guard.SECRET_PATTERNS
                                for m in re.finditer(rx.pattern.decode(), text)}
                               | {_line_of(text, m.start()) for m in
                                  re.finditer(git_guard.KEY_ASSIGNMENT.pattern.decode(), text)})
                for label, line in zip(labels, lines or [0] * len(labels)):
                    hits.append({"rule": rule["id"], "line": line, "match": f"{mask} ({label})"})
            continue
        spans = []
        for m in rule["_rx"].finditer(text):
            if rule["_allow"] and rule["_allow"].search(m.group(0)):
                continue
            spans.append((m.start(), m.end()))
            hits.append({"rule": rule["id"], "line": _line_of(text, m.start()), "match": mask})
        if rule["action"] == "redact" and spans:
            parts, last = [], 0
            for a, b in spans:
                parts.append(text[last:a])
                parts.append(rule["replacement"])
                last = b
            parts.append(text[last:])
            text = "".join(parts)
            redactions[rule["id"]] = len(spans)
    return text, hits, redactions


# --- the copy -----------------------------------------------------------------------------------

def _inside(child, parent):
    child, parent = Path(child).resolve(), Path(parent).resolve()
    return child == parent or parent in child.parents


def check_target(repo, target, report_dir):
    if _inside(target, repo):
        raise ValueError(f"target {target} is inside the repository {repo}; choose a directory outside it")
    target = Path(target)
    if target.exists():
        if not target.is_dir():
            raise ValueError(f"target {target} exists and is not a directory")
        marker = Path(report_dir) / MARKER
        ours = marker.exists() and marker.read_text(encoding="utf-8").strip() == str(target.resolve())
        if any(target.iterdir()) and not ours:
            raise ValueError(f"target {target} is not empty and is not a previous public copy")


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def make_copy(repo, policy, target, overlay_dir=None, report_dir=None, ref="HEAD"):
    repo = Path(_git(repo, "rev-parse", "--show-toplevel").decode().strip())
    target = Path(target)
    report_dir = Path(report_dir) if report_dir else target.with_name(target.name + ".report")
    check_target(repo, target, report_dir)
    if _inside(report_dir, repo) or _inside(report_dir, target):
        raise ValueError("report directory must be outside both the repository and the copy")
    commit = _git(repo, "rev-parse", ref).decode().strip()

    entries = tree_entries(repo, ref)
    tracked = {p for p, _, _ in entries}
    overlay = {}
    if overlay_dir:
        for f in sorted(Path(overlay_dir).rglob("*")):
            if f.is_file():
                rel = f.relative_to(overlay_dir).as_posix()
                if rel in tracked:
                    raise ValueError(f"overlay file {rel} would shadow a tracked file")
                overlay[rel] = f.read_bytes()

    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True)
    report_dir.mkdir(parents=True, exist_ok=True)
    (report_dir / MARKER).write_text(str(target.resolve()) + "\n", encoding="utf-8")

    wanted = [(p, m, s) for p, m, s in entries if m in ("100644", "100755")]
    blobs = read_blobs(repo, sorted({s for _, _, s in wanted}))
    limit = policy["large_file_mb"] * 1024 * 1024

    rows, hits_all, large = [], [], []
    original_sha = {}  # path -> sha256 of the committed blob
    items = [(p, m, blobs[s], None) for p, m, s in wanted]
    items += [(p, "100644", data, "overlay: added for the public copy") for p, data in overlay.items()]
    for path, mode, data, overlay_reason in sorted(items, key=lambda x: x[0]):
        original_sha[path] = _sha(data)
        row = {"path": path, "size": len(data), "sha256": original_sha[path]}
        if overlay_reason:
            action, reason = "include", overlay_reason
        else:
            action, reason = classify(path, policy["rules"])
        if action == "exclude":
            row.update(status="excluded", reason=reason)
            rows.append(row)
            continue
        out, failed = data, None
        for tr in policy["transforms"]:
            if not any(rx.match(path) for rx in tr["_rx"]):
                continue
            try:
                new_text, n, reformatted = json_drop_keys(out.decode("utf-8"), tr["keys"])
            except ValueError as e:  # includes UnicodeDecodeError and json.JSONDecodeError
                failed = f"transform {tr['id']} failed: {type(e).__name__}"
                break
            if n:
                out = new_text.encode("utf-8")
                row.setdefault("transforms", {})[tr["id"]] = n
                if reformatted:
                    row["reformatted"] = True
        if failed:
            row.update(status="excluded", reason=failed)
            rows.append(row)
            continue
        skip = any(rx.match(path) for rx in policy["skip_scan"])
        if is_text(out) and len(out) <= TEXT_SCAN_LIMIT and not skip:
            text = out.decode("utf-8")
            new_text, hits, redactions = scan_text(text, policy["scan_rules"])
            for h in hits:
                h["path"] = path
            hits_all.extend(hits)
            blocked = [h for h in hits if _rule(policy, h["rule"])["action"] == "block"]
            if blocked:
                row.update(status="excluded", reason=f"blocked by scan rule {blocked[0]['rule']}")
                rows.append(row)
                continue
            if redactions:
                out = new_text.encode("utf-8")
                row["redactions"] = redactions
        elif not is_text(out):
            row["binary"] = True
        if out != data:
            row.update(sha256_original=original_sha[path], sha256=_sha(out), size=len(out))
        dest = target / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(out)
        if mode == "100755":
            dest.chmod(dest.stat().st_mode | 0o111)
        row.update(status="included", reason=reason)
        if len(out) > limit:
            large.append({"path": path, "size": len(out)})
        rows.append(row)

    # sha256 values cited in included text files, for files that are excluded or changed in the copy
    by_path = {r["path"]: r for r in rows}
    cited = {}
    for r in rows:
        if r["status"] != "included" or r.get("binary"):
            continue
        p = target / r["path"]
        if p.stat().st_size > TEXT_SCAN_LIMIT:
            continue
        for h in set(SHA256_HEX.findall(p.read_text(encoding="utf-8", errors="replace"))):
            cited.setdefault(h, []).append(r["path"])
    hash_refs = []
    for path, sha in sorted(original_sha.items()):
        r = by_path[path]
        state = "excluded" if r["status"] == "excluded" else ("modified" if "sha256_original" in r else None)
        if state and sha in cited and sha != EMPTY_SHA256:
            hash_refs.append({"path": path, "state": state, "referenced_in": sorted(cited[sha])})

    findings = {}
    for h in hits_all:
        f = findings.setdefault(h["rule"], {"count": 0, "files": {}, "action": _rule(policy, h["rule"])["action"]})
        f["count"] += 1
        f["files"][h["path"]] = f["files"].get(h["path"], 0) + 1
    email_rules = [s for s in policy["scan_rules"] if s["id"] == "email"]
    remaining = 0
    if email_rules and email_rules[0]["action"] != "redact":
        remaining = findings.get("email", {}).get("count", 0)
    blocked = sum(f["count"] for f in findings.values() if f["action"] == "block")

    inc = [r for r in rows if r["status"] == "included"]
    transformed = {}
    for r in inc:
        for tid, n in r.get("transforms", {}).items():
            agg = transformed.setdefault(tid, {"files": 0, "keys_removed": 0})
            agg["files"] += 1
            agg["keys_removed"] += n
    summary = {
        "ref": ref, "commit": commit, "target": str(target),
        "included": len(inc), "excluded": len(rows) - len(inc),
        "included_bytes": sum(r["size"] for r in inc),
        "excluded_bytes": sum(r["size"] for r in rows if r["status"] == "excluded"),
        "findings": findings, "remaining_emails": remaining, "blocked": blocked,
        "large_files": large, "hash_refs": hash_refs, "transformed": transformed,
        "skipped_modes": sorted({m for _, m, _ in entries if m not in ("100644", "100755")}),
        "ok": blocked == 0 and remaining == 0,
    }
    manifest_path = report_dir / "manifest.json"
    scan_path = report_dir / "scan-report.json"
    manifest_path.write_text(json.dumps({"commit": commit, "ref": ref, "files": rows},
                                        ensure_ascii=False, indent=1), encoding="utf-8")
    scan_path.write_text(json.dumps({"summary": summary, "hits": hits_all}, ensure_ascii=False, indent=1),
                         encoding="utf-8")
    summary["manifest"] = str(manifest_path)
    summary["scan_report"] = str(scan_path)
    return summary


def _rule(policy, rule_id):
    return next(s for s in policy["scan_rules"] if s["id"] == rule_id)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--target", required=True)
    ap.add_argument("--ref", default="HEAD")
    ap.add_argument("--policy", default=str(DEFAULT_POLICY))
    ap.add_argument("--overlay", default=str(DEFAULT_OVERLAY))
    ap.add_argument("--no-overlay", action="store_true")
    ap.add_argument("--report-dir")
    a = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        s = make_copy(a.repo, load_policy(a.policy), a.target,
                      overlay_dir=None if a.no_overlay else a.overlay, report_dir=a.report_dir, ref=a.ref)
    except ValueError as e:
        print(f"make_public_copy: REFUSED: {e}")
        return 2
    print(f"commit {s['commit'][:12]}: included {s['included']} files ({s['included_bytes']} bytes), "
          f"excluded {s['excluded']} ({s['excluded_bytes']} bytes)")
    for rid, f in sorted(s["findings"].items()):
        print(f"  scan {rid} [{f['action']}]: {f['count']} hits in {len(f['files'])} files")
    for f in s["large_files"]:
        print(f"  LARGE: {f['path']} {f['size']} bytes")
    for tid, agg in sorted(s["transformed"].items()):
        print(f"  transform {tid}: {agg['files']} files, {agg['keys_removed']} keys removed")
    print(f"  hash references to excluded/modified files: {len(s['hash_refs'])}")
    print(f"manifest: {s['manifest']}\nscan report: {s['scan_report']}")
    print("OK" if s["ok"] else "BLOCKED: see scan report")
    return 0 if s["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
