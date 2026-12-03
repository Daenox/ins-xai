"""Check that every repository path the thesis prints exists in the PUBLIC copy (D45 (2)).

Usage:
  python scripts/git/check_thesis_paths.py [--repo .] [--thesis my_thesis] [--ref HEAD]
         [--policy scripts/git/public_copy_policy.json] [--all] [--json OUT]

The thesis is not published; every path or file name it prints must point to the public repository
(https://github.com/Daenox/ins-xai) and exist there. This script:
  1. reads every .tex file under the thesis directory (generated/ included, build/ skipped), drops comments,
     and collects paths printed by \\texttt, \\path, \\url, \\nolinkurl, \\href, \\verb, \\lstinline and in
     verbatim-like environments (\\_ and similar escapes undone);
  2. resolves each one against the files committed at --ref: exact file, directory, or (for names such as
     `student_model.py` or `content/curriculum.json`) a unique-or-not suffix match;
  3. classifies the matches with the public-copy policy (scripts/git/public_copy_policy.json).
A path is OK if at least one match is included in the public copy, or if it matches the policy's
`expected_absent` list (files created locally, e.g. the database or .env). Problems are printed as
`file:line → path → reason`; exit code 1 if there is any.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_public_copy import DEFAULT_POLICY, classify, load_policy  # noqa: E402

ARG_MACROS = ("texttt", "path", "url", "nolinkurl", "href", "filepath")
INLINE_VERB = ("verb", "lstinline")
VERBATIM_ENVS = ("verbatim", "verbatim*", "Verbatim", "BVerbatim", "lstlisting", "minted", "alltt")
EXTENSIONS = {"py", "json", "jsonl", "md", "csv", "txt", "tex", "html", "yaml", "yml", "sha256", "log", "ini",
              "toml", "sty", "bib", "png", "pdf", "db", "cfg", "js", "css", "example", "sh", "bat", "docx", "xml"}
TOKEN_OK = re.compile(r"[A-Za-z0-9_.\-/]+\Z")
REPO_URL = re.compile(r"https?://github\.com/Daenox/ins-xai/(?:blob|tree)/[^/]+/(.+)")
COMMENT = re.compile(r"(?<!\\)%")
BEGIN = re.compile(r"\\begin\{(" + "|".join(re.escape(e) for e in VERBATIM_ENVS) + r")\}")
MACRO = re.compile(r"\\(" + "|".join(ARG_MACROS) + r")\*?(?:\[[^\]]*\])?\{")
VERB = re.compile(r"\\(" + "|".join(INLINE_VERB) + r")\*?([^A-Za-z\s{])")
STRIP_POINT = "),.;:»\"'"


# --- extraction ---------------------------------------------------------------------------------

def _balanced(text, start):
    """Content of the brace group whose `{` is at text[start - 1]; None if it is not closed on this line."""
    depth, i = 1, start
    while i < len(text):
        c = text[i]
        if c == "\\":
            i += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return text[start:i], i + 1
        i += 1
    return None, len(text)


def _detex(s):
    """Undo the LaTeX escapes a printed path may carry."""
    for a, b in (("\\textbackslash{}", "\\"), ("\\textbackslash", "\\"), ("\\allowbreak", ""), ("\\-", ""),
                 ("\\slash", "/"), ("\\_", "_"), ("\\%", "%"), ("\\#", "#"), ("\\&", "&"), ("\\$", "$")):
        s = s.replace(a, b)
    s = re.sub(r"\\[A-Za-z@]+\*?", " ", s)
    return s.replace("{", "").replace("}", "").replace("~", " ")


def _candidates(text):
    """Path-like tokens in a piece of printed text."""
    out = []
    for raw in re.split(r"[\s,;()«»\"']+", text):
        tok = raw.rstrip(STRIP_POINT)
        if not tok:
            continue
        m = REPO_URL.match(tok)
        if m:
            out.append(m.group(1))
            continue
        if "://" in tok or tok.startswith(("-", "/")) or not TOKEN_OK.match(tok) or tok in (".", ".."):
            continue  # URLs, options, web routes such as /api/check, non-path text
        if tok.rstrip("/").rsplit("/", 1)[-1].isdigit():
            continue  # record-schema ids such as decision/1
        name = tok.rstrip("/").rsplit("/", 1)[-1]
        ext = name.rsplit(".", 1)[-1].lower() if "." in name.lstrip(".") else ""
        dotfile = re.fullmatch(r"\.[A-Za-z][\w.-]*", name) is not None
        has_dir = "/" in tok.strip("/") or tok.endswith("/")
        has_letters = re.search(r"[A-Za-z]{2}", tok) is not None
        if re.match(r"\d+(\.\d+)+", tok) or re.match(r"10\.\d{4,}/", tok):
            continue  # versions, IP addresses, DOIs
        if has_letters and (has_dir or ext in EXTENSIONS or dotfile):
            out.append(tok)
    return out


def extract_paths(tex):
    """[(line number, path)] for every path the .tex text prints (comments ignored)."""
    found, env = [], None
    for n, line in enumerate(tex.splitlines(), 1):
        if env:
            if f"\\end{{{env}}}" in line:
                env = None
                continue
            found += [(n, p) for p in _candidates(line)]
            continue
        line = COMMENT.split(line, 1)[0]
        m = BEGIN.search(line)
        if m:
            env = m.group(1)
            line = line[:m.start()]
        pos = 0
        while True:
            mm, mv = MACRO.search(line, pos), VERB.search(line, pos)
            if mv and (not mm or mv.start() < mm.start()):
                end = line.find(mv.group(2), mv.end())
                end = len(line) if end < 0 else end
                found += [(n, p) for p in _candidates(line[mv.end():end])]
                pos = end + 1
                continue
            if not mm:
                break
            body, pos = _balanced(line, mm.end())
            if body is not None:
                found += [(n, p) for p in _candidates(_detex(body))]
    return found


# --- resolution ---------------------------------------------------------------------------------

def head_files(repo, ref="HEAD"):
    out = subprocess.run(["git", "-c", "core.quotepath=off", "ls-tree", "-r", "-z", "--name-only", "--full-tree",
                          ref], cwd=repo, capture_output=True, check=True).stdout
    return [p.decode("utf-8") for p in out.split(b"\0") if p]


def _normalise(path):
    p = path
    while p.startswith(("./", "../")):
        p = p.split("/", 1)[1]
    return p.rstrip("/")


def resolve(path, files, rules, expected_absent=()):
    cand = _normalise(path)
    want_dir = path.endswith("/")
    targets = []  # (resolved name, [files under it])
    if not want_dir and cand in files:
        targets = [(cand, [cand])]
    if not want_dir and (not targets or "/" not in cand):  # a bare name may mean any file of that name
        targets += [(f, [f]) for f in files if f.endswith("/" + cand)]
    if not targets:
        under = [f for f in files if f.startswith(cand + "/")]
        if under:
            targets = [(cand + "/", under)]
    if not targets:
        dirs = {}
        for f in files:
            i = ("/" + f).find("/" + cand + "/")
            if i >= 0:
                dirs.setdefault(f[:i] + cand + "/", []).append(f)
        targets = sorted(dirs.items())
    if not targets:
        for rxs, reason in expected_absent:
            if any(rx.match(cand) for rx in rxs):
                return {"ok": True, "resolved": [], "expected_absent": True, "reason": f"expected absent: {reason}"}
        return {"ok": False, "resolved": [], "reason": "not in the repository at HEAD"}
    first_reason = None
    for _, under in targets:
        for f in under:
            action, reason = classify(f, rules)
            if action == "include":
                return {"ok": True, "resolved": [t for t, _ in targets], "reason": "in the public copy"}
            first_reason = first_reason or reason
    return {"ok": False, "resolved": [t for t, _ in targets],
            "reason": f"excluded from the public copy: {first_reason}"}


def check(repo, thesis_dir, policy, ref="HEAD"):
    repo, thesis_dir = Path(repo), Path(thesis_dir)
    files = head_files(repo, ref)
    results = []
    for tex in sorted(thesis_dir.rglob("*.tex")):
        rel_thesis = tex.relative_to(thesis_dir).as_posix()
        if rel_thesis.startswith("build/"):
            continue
        shown = tex.relative_to(repo).as_posix() if tex.is_relative_to(repo) else str(tex)
        for line, path in extract_paths(tex.read_text(encoding="utf-8")):
            r = resolve(path, files, policy["rules"], policy.get("expected_absent", ()))
            results.append({"file": shown, "line": line, "path": path, **r})
    return results


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--thesis")
    ap.add_argument("--ref", default="HEAD")
    ap.add_argument("--policy", default=str(DEFAULT_POLICY))
    ap.add_argument("--all", action="store_true", help="also list the paths that are fine")
    ap.add_argument("--json", help="write every result to this JSON file")
    a = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    repo = Path(a.repo).resolve()
    results = check(repo, Path(a.thesis) if a.thesis else repo / "my_thesis", load_policy(a.policy), a.ref)
    if a.json:
        Path(a.json).write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    bad = [r for r in results if not r["ok"]]
    for r in results if a.all else bad:
        mark = "" if r["ok"] else "PROBLEM "
        print(f"{mark}{r['file']}:{r['line']} → {r['path']} → {r['reason']}")
    absent = [r for r in results if r.get("expected_absent")]
    if not a.all:
        for r in absent:
            print(f"note {r['file']}:{r['line']} → {r['path']} → {r['reason']}")
    print(f"{len(results)} printed paths, {len(absent)} expected absent, {len(bad)} not in the public copy "
          f"({len({r['path'] for r in bad})} distinct)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
