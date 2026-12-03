"""Copy the persona cards of docs/specs/delphi-protocol.md §7.5–7.6 into materials/delphi/personas/<ID>.md.

Usage:  python scripts/delphi/extract_personas.py [--protocol FILE] [--out DIR] [--check]

A card is a bold header line «**<ID> — …**» (ID = P01…P12, PL1, PL2, S0) followed directly by one
blockquote line «> <text>»; the file holds <text> + "\\n" (UTF-8, LF), byte-identical to the protocol.
--check compares the files on disk with the protocol and exits 1 on any mismatch, missing or extra file.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dcommon import REPO_ROOT, write_text_lf  # noqa: E402

PROTOCOL = REPO_ROOT / "docs" / "specs" / "delphi-protocol.md"
OUT_DIR = REPO_ROOT / "materials" / "delphi" / "personas"
CARD_RE = re.compile(r"^\*\*(P\d\d|PL\d|S0) — [^\n]*\*\*\n> ([^\n]*)$", re.M)


def extract_cards(text):
    """Ordered {id: card text} in protocol order; ValueError on a duplicate id."""
    cards = {}
    for m in CARD_RE.finditer(text.replace("\r\n", "\n")):
        pid, body = m.group(1), m.group(2)
        if pid in cards:
            raise ValueError(f"duplicate persona card {pid}")
        cards[pid] = body
    return cards


def write_personas(text, out_dir=OUT_DIR):
    """Write <ID>.md for every card; returns the ids written."""
    cards = extract_cards(text)
    for pid, body in cards.items():
        write_text_lf(Path(out_dir) / f"{pid}.md", body + "\n")
    return list(cards)


def check_personas(text, out_dir=OUT_DIR):
    """Problems (strings naming the id) between the protocol cards and the files in out_dir; [] if identical."""
    out_dir = Path(out_dir)
    cards = extract_cards(text)
    problems = []
    for pid, body in cards.items():
        f = out_dir / f"{pid}.md"
        if not f.exists():
            problems.append(f"{pid}: missing file {f}")
        elif f.read_bytes() != (body + "\n").encode("utf-8"):
            problems.append(f"{pid}: {f} differs from the protocol card")
    for f in sorted(out_dir.glob("*.md")) if out_dir.exists() else []:
        if f.stem not in cards:
            problems.append(f"{f.stem}: extra file {f} has no card in the protocol")
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--protocol", default=str(PROTOCOL))
    ap.add_argument("--out", default=str(OUT_DIR))
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    text = Path(a.protocol).read_text(encoding="utf-8")
    if a.check:
        problems = check_personas(text, a.out)
        for p in problems:
            print("MISMATCH:", p)
        print("OK: persona files match the protocol" if not problems else f"{len(problems)} problem(s)")
        return 1 if problems else 0
    ids = write_personas(text, a.out)
    print(f"wrote {len(ids)} persona files to {a.out}: {', '.join(ids)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
