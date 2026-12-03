"""Extract named top-level functions, classes and assignments of Project/ modules as code listings.

Usage:  python scripts/thesis/gen_code_listings.py [--check] [--project DIR] [--out-dir DIR]
                                                   [--only module:name ...]

Each name listed in LISTINGS (or given with --only) is looked up among the module's top-level statements by
`ast`; its exact source lines (decorators and trailing same-line comments included, nothing reformatted) are
written to my_thesis/generated/code/<module>__<name>.py, which the appendices app:code and app:explanations
include with piton's \\PitonInputFile. Files in the output directory that are no longer listed are removed.

A name that does not exist (or exists twice) is an error (ListingError, exit code 1) and nothing is written,
so a renamed or deleted function cannot leave a stale listing in the thesis. --check writes nothing and
exits 1 if any listing differs from the code; scripts/tests/test_gen_code_listings.py runs that check.
"""
import argparse
import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / "Project"
OUT_DIR = ROOT / "my_thesis" / "generated" / "code"

# module (file Project/<module>.py) -> top-level names, in listing order
LISTINGS: dict[str, tuple[str, ...]] = {
    "student_model": ("posterior", "transition", "update", "trace"),
    "selector": ("RuleCheck", "Exclusion", "Decision"),
    "explain": ("explain_mastery",),
    "guards": ("validate_refs", "invalid_line_refs", "allowed_hint_level"),
    "ai_tutor": ("SYSTEM_PROMPT", "RESPONSE_SCHEMA"),
}


class ListingError(LookupError):
    """A listed name is missing from its module or defined more than once."""


def _names(node: ast.stmt) -> list[str]:
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return [node.name]
    if isinstance(node, ast.Assign):
        return [t.id for t in node.targets if isinstance(t, ast.Name)]
    if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
        return [node.target.id]
    return []


def extract(source: str, name: str, module: str = "<module>") -> str:
    """Exact source lines of the top-level def/class/assignment `name`, ending with a newline."""
    tree = ast.parse(source)
    found = [node for node in tree.body if name in _names(node)]
    if not found:
        raise ListingError(f"{module}: top-level name «{name}» not found")
    if len(found) > 1:
        raise ListingError(f"{module}: top-level name «{name}» is defined {len(found)} times")
    node = found[0]
    first = min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", [])])
    lines = source.splitlines()
    return "\n".join(lines[first - 1:node.end_lineno]) + "\n"


def output_name(module: str, name: str) -> str:
    return f"{module}__{name}.py"


def _render(project: Path, listings) -> dict[str, str]:
    """{file name: text} for every listed name; all errors are collected and raised together."""
    out, errors = {}, []
    for module, names in listings.items():
        path = Path(project) / f"{module}.py"
        if not path.exists():
            errors.append(f"{module}: file {path} not found")
            continue
        source = path.read_text(encoding="utf-8")
        for name in names:
            try:
                out[output_name(module, name)] = extract(source, name, module)
            except ListingError as e:
                errors.append(str(e))
    if errors:
        raise ListingError("; ".join(errors))
    return out


def generate(project: Path, out_dir: Path, listings=None) -> list[Path]:
    """Write every listing (LF line endings); remove *.py files in out_dir that are no longer listed."""
    files = _render(project, LISTINGS if listings is None else listings)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for stale in out_dir.glob("*.py"):
        if stale.name not in files:
            stale.unlink()
    written = []
    for fname, text in files.items():
        p = out_dir / fname
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        written.append(p)
    return written


def check(project: Path, out_dir: Path, listings=None) -> list[str]:
    """Problems (missing, stale or extra listing files); [] when the listings match the code."""
    try:
        files = _render(project, LISTINGS if listings is None else listings)
    except ListingError as e:
        return [str(e)]
    out_dir = Path(out_dir)
    problems = []
    for fname, text in files.items():
        p = out_dir / fname
        if not p.exists():
            problems.append(f"{fname}: missing (run scripts/thesis/gen_code_listings.py)")
        elif p.read_text(encoding="utf-8") != text:
            problems.append(f"{fname}: differs from the code (run scripts/thesis/gen_code_listings.py)")
    if out_dir.exists():
        problems += [f"{p.name}: not listed any more" for p in out_dir.glob("*.py") if p.name not in files]
    return problems


def _parse_only(items):
    listings: dict[str, tuple[str, ...]] = {}
    for item in items:
        module, _, name = item.partition(":")
        if not module or not name:
            raise SystemExit(f"--only expects module:name, got «{item}»")
        listings[module] = listings.get(module, ()) + (name,)
    return listings


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="compare only, write nothing")
    ap.add_argument("--project", default=str(PROJECT))
    ap.add_argument("--out-dir", default=str(OUT_DIR))
    ap.add_argument("--only", nargs="+", metavar="MODULE:NAME", help="instead of LISTINGS")
    args = ap.parse_args(argv)
    listings = _parse_only(args.only) if args.only else LISTINGS
    if args.check:
        problems = check(Path(args.project), Path(args.out_dir), listings)
        for p in problems:
            print(p, file=sys.stderr)
        return 1 if problems else 0
    try:
        written = generate(Path(args.project), Path(args.out_dir), listings)
    except ListingError as e:
        print(f"ListingError: {e}", file=sys.stderr)
        return 1
    for p in written:
        print(p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
