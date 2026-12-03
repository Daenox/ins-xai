"""Create missing LaTeX stub files for the thesis from my_thesis/specs/sections.yaml.

Usage:  python scripts/thesis/gen_stubs.py [--root REPO] [--spec PATH] [--dry-run]

What is generated (only files that do not exist yet; existing files are never touched):
  - chapters[]                 -> chapter wrapper: \\kdpuchapter{title}\\label{...} + \\input of the
                                  chapter's section files in document order;
  - sections[] with 'chapter'  -> \\section{title}\\label{labels[0]} + \\stub{...};
                                  ids ending in '-concl' -> \\chapterconclusions\\label{...} + \\stub{...};
  - appendices[]               -> \\appendixsection{title}\\label{label} + \\stub{...}.
Front and back matter (title page, declaration, abstracts, abbreviations, Вступ, Висновки, the
bibliography in main.tex) are hand-written forms and are skipped.
File paths in the YAML are relative to the repository root and must lie under my_thesis/ with
Latin-only names. \\input paths are written relative to my_thesis/ (the directory of main.tex).
"""
import argparse
import re
import sys
from pathlib import PurePosixPath, Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
THESIS = "my_thesis"
_SAFE_PATH = re.compile(r"\A[A-Za-z0-9_./-]+\Z")
_TEX_SPECIAL = {"&": r"\&", "%": r"\%", "#": r"\#", "_": r"\_", "$": r"\$"}

HEADER = "% Заглушку створено scripts/thesis/gen_stubs.py з my_thesis/specs/sections.yaml (id: {id}).\n"


def tex_escape(text):
    return "".join(_TEX_SPECIAL.get(ch, ch) for ch in str(text))


def _check_path(path):
    p = str(path)
    if not _SAFE_PATH.match(p) or not p.startswith(THESIS + "/") or ".." in PurePosixPath(p).parts \
            or not p.endswith(".tex"):
        raise ValueError(f"unsafe or non-Latin stub path in sections.yaml: {p!r}")
    return p


def _input_path(path):
    """my_thesis/chapters/ch1/s1-1.tex -> chapters/ch1/s1-1"""
    return str(PurePosixPath(path).relative_to(THESIS).with_suffix(""))


def _stub_line(sid, kind):
    return (f"\\stub{{{kind} ще не написано (специфікація: specs/sections.yaml, "
            f"id {tex_escape(sid)}).}}\n")


def _first_label(entry):
    labels = entry.get("labels") or []
    if isinstance(labels, str):
        return labels
    return labels[0] if labels else entry.get("label", "")


def plan_stubs(spec):
    """Return a list of (repo-relative path, file content) for every stub the spec defines."""
    sections = spec.get("sections") or []
    plan = []
    for ch in spec.get("chapters") or []:
        path = _check_path(ch["file"])
        n = ch["n"]
        body = [HEADER.format(id=f"ch{n}"),
                f"\\kdpuchapter{{{tex_escape(ch['title'])}}}\\label{{{ch['label']}}}\n\n"]
        for s in sections:
            if s.get("chapter") == n:
                body.append(f"\\input{{{_input_path(_check_path(s['file']))}}}\n")
        plan.append((path, "".join(body)))
    for s in sections:
        if s.get("chapter") is None:
            continue
        path = _check_path(s["file"])
        label = _first_label(s)
        if str(s["id"]).endswith("-concl"):
            text = (HEADER.format(id=s["id"]) + f"\\chapterconclusions\\label{{{label}}}\n\n"
                    + _stub_line(s["id"], "Висновки до розділу"))
        else:
            text = (HEADER.format(id=s["id"])
                    + f"\\section{{{tex_escape(s['title'])}}}\\label{{{label}}}\n\n"
                    + _stub_line(s["id"], "Підрозділ"))
        plan.append((path, text))
    for a in spec.get("appendices") or []:
        path = _check_path(a["file"])
        text = (HEADER.format(id=a["label"])
                + f"\\appendixsection{{{tex_escape(a['title'])}}}\\label{{{a['label']}}}\n\n"
                + _stub_line(a["label"], "Додаток"))
        plan.append((path, text))
    return plan


def write_stubs(spec, root=ROOT, dry_run=False):
    """Write missing stubs under root. Returns (created, skipped) lists of repo-relative paths."""
    created, skipped = [], []
    for rel, text in plan_stubs(spec):
        target = Path(root) / rel
        if target.exists():
            skipped.append(rel)
            continue
        if not dry_run:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8", newline="\n")
        created.append(rel)
    return created, skipped


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(ROOT), help="repository root")
    ap.add_argument("--spec", help="sections.yaml (default: <root>/my_thesis/specs/sections.yaml)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    spec_path = Path(a.spec) if a.spec else Path(a.root) / THESIS / "specs" / "sections.yaml"
    spec = yaml.safe_load(spec_path.read_text(encoding="utf-8"))
    created, skipped = write_stubs(spec, a.root, a.dry_run)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(f"created {len(created)}, kept {len(skipped)} existing" + (" (dry run)" if a.dry_run else ""))
    for rel in created:
        print("  +", rel)
    return 0


if __name__ == "__main__":
    sys.exit(main())
