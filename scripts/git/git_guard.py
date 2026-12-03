"""Pre-commit guard: scan STAGED git blobs for secrets, forbidden files and oversized files.

Usage:  python scripts/git/git_guard.py [--repo PATH] [--max-mb 95]
Exit code 1 (and a list of problems) if anything must not be committed.
Only the index (staged content) is inspected, hidden files included; deletions are ignored.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

MAX_BYTES_DEFAULT = 95 * 1024 * 1024
CONTENT_SCAN_LIMIT = 5 * 1024 * 1024  # larger blobs are size-checked only

ENV_ALLOWED = {".env.example", ".env.sample", ".env.template"}
DB_SUFFIXES = {".db", ".sqlite", ".sqlite3"}

SECRET_PATTERNS = [
    ("Google API key", re.compile(rb"AIza[0-9A-Za-z_\-]{35}")),
    ("Anthropic key", re.compile(rb"sk-ant-[A-Za-z0-9_\-]{20,}")),
    ("GitHub token", re.compile(rb"(ghp_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{22,})")),
    ("private key", re.compile(rb"-----BEGIN (RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----")),
]
KEY_ASSIGNMENT = re.compile(rb"\b(GEMINI|ANTHROPIC|OPENAI|GOOGLE)_API_KEY\s*=\s*['\"]?([^\s'\"]+)")
PLACEHOLDER = re.compile(rb"^(your[-_]|<|\$|change[-_]?me|xxx|\.\.\.)", re.IGNORECASE)
# Delphi smoke-test canaries (scripts/delphi/canaries.py) must never be committed in agent-visible config.
CANARY = re.compile(rb"DLPH-[0-9A-F]{8}")


def _git(repo, *args, input_bytes=None):
    return subprocess.run(["git", "-c", "core.quotepath=off", *args], cwd=repo,
                          input=input_bytes, capture_output=True, check=True).stdout


def staged_paths(repo):
    """Paths added or modified in the index (deletions excluded)."""
    out = _git(repo, "diff", "--cached", "--name-status", "--no-renames", "-z")
    fields = out.split(b"\0")
    paths = []
    for status, path in zip(fields[0::2], fields[1::2]):
        if status and not status.startswith(b"D"):
            paths.append(path.decode("utf-8"))
    return paths


def name_problem(path):
    name = PurePosixPath(path).name
    if name == ".env" or (name.startswith(".env.") and name not in ENV_ALLOWED):
        return "environment file (secrets)"
    if name == "settings.local.json":
        return "local settings file"
    if PurePosixPath(path).suffix.lower() in DB_SUFFIXES:
        return "database file"
    return None


def content_problems(data):
    found = [label for label, rx in SECRET_PATTERNS if rx.search(data)]
    for m in KEY_ASSIGNMENT.finditer(data):
        if not PLACEHOLDER.match(m.group(2)):
            found.append(m.group(1).decode() + "_API_KEY value")
    return found


def scan(repo, max_bytes=MAX_BYTES_DEFAULT):
    repo = Path(repo)
    problems = []
    for path in staged_paths(repo):
        why = name_problem(path)
        if why:
            problems.append(f"{path}: {why}")
            continue
        size = int(_git(repo, "cat-file", "-s", f":{path}").strip())
        if size > max_bytes:
            problems.append(f"{path}: size {size} bytes exceeds limit {max_bytes}")
            continue
        if size <= CONTENT_SCAN_LIMIT:
            data = _git(repo, "cat-file", "blob", f":{path}")
            for label in content_problems(data):
                problems.append(f"{path}: possible secret ({label})")
            agent_config = path == "CLAUDE.md" or path.startswith(".claude/")
            if agent_config and CANARY.search(data):
                problems.append(f"{path}: Delphi canary left in (run scripts/delphi/canaries.py remove)")
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--max-mb", type=float, default=95)
    args = ap.parse_args(argv)
    problems = scan(args.repo, int(args.max_mb * 1024 * 1024))
    if problems:
        sys.stdout.reconfigure(encoding="utf-8")
        print("git_guard: BLOCKED")
        for p in problems:
            print("  -", p)
        return 1
    print("git_guard: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
