"""Page map of the built thesis: label → page, section and chapter spans against the budgets, main-text pages.

Usage:
  python scripts/thesis/page_map.py [--aux my_thesis/build/main.aux] [--json] [--root <dir>]

Reads main.aux (labels, the kdpumainpages counter), main.toc next to it (the first page of the bibliography,
where the last main-text unit ends) and my_thesis/specs/sections.yaml (budgets). A span runs from the unit's
first label to the start of the next main-text unit, as check C12 measures it (C12 uses compute() below):
sections may deviate from their budget by ±1 page, chapters not at all; the main-text total is the
kdpumainpages counter against main_text.pages (REG-16: as a rule ≤ 70; it only warns in C12).
A helper, not a check: the exit code is 0 whatever the spans are (2 only if main.aux is missing).
"""
import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import yaml  # noqa: E402

from checks import tex  # noqa: E402

ROOT = HERE.parents[1]
TOLERANCE = 1                                      # sections: ±1 page (C12); chapters: none
MAIN_RX = re.compile(r"\\setcounter\{kdpumainpages@totc\}\{(-?\d+)\}")


def _ok(length, lo, hi, tol):
    if lo is None or hi is None:
        return None
    return lo - tol <= length <= hi + tol


def compute(aux_text, toc_text, spec):
    """{labels, sections, chapters, main_text, end} from the aux and toc texts and the parsed sections.yaml."""
    from checks.structure import toc_entries
    labels = tex.aux_labels(aux_text)
    entries = toc_entries(toc_text or "")
    end = next((p for k, _t, p in entries if k == "BIB"), None) or labels.get("LastPage", (None, None))[1]
    units = []
    for s in spec.get("sections", []):
        if s.get("counts_in_main") and s.get("file") and not s["file"].endswith("main.tex"):
            label = (s.get("labels") or [None])[0] or s["id"]
            units.append((s, label, labels.get(label, (None, None))[1]))
    sections = []
    for i, (s, label, start) in enumerate(units):
        nxt = next((st for _s, _l, st in units[i + 1:] if st is not None), end)
        pages = s.get("pages") or {}
        lo, hi = pages.get("min"), pages.get("max")
        row = {"id": s["id"], "label": label, "start": start, "end": None, "pages": None, "min": lo, "max": hi,
               "ok": None}
        if start is not None and nxt is not None:
            row.update(end=nxt - 1, pages=nxt - start, ok=_ok(nxt - start, lo, hi, TOLERANCE))
        sections.append(row)
    # front matter (review F1, 2026-12-02): a unit with a page budget runs from its label to the next unit in
    # document order whose label is in main.aux; no tolerance (the анотація must stay on one page)
    ordered = [(s, labels.get((s.get("labels") or [None])[0] or "", (None, None))[1])
               for s in spec.get("sections", [])]
    front = []
    for i, (s, start) in enumerate(ordered):
        pages = s.get("pages") or {}
        if s.get("part") != "front" or not pages or not s.get("labels"):
            continue
        lo, hi = pages.get("min"), pages.get("max")
        row = {"id": s["id"], "label": s["labels"][0], "start": start, "end": None, "pages": None, "min": lo,
               "max": hi, "ok": None}
        nxt = next((st for _s, st in ordered[i + 1:] if st is not None), None)
        if start is not None and nxt is not None:
            row.update(end=nxt - 1, pages=nxt - start, ok=_ok(nxt - start, lo, hi, 0))
        front.append(row)
    chapters = []
    chs = spec.get("chapters") or []
    concl = labels.get("sec:conclusions", (None, None))[1]
    for i, ch in enumerate(chs):
        start = labels.get(ch["label"], (None, None))[1]
        nxt = labels.get(chs[i + 1]["label"], (None, None))[1] if i + 1 < len(chs) else concl
        p = ch.get("pages") or {}
        row = {"n": ch["n"], "label": ch["label"], "start": start, "end": None, "pages": None,
               "min": p.get("min"), "max": p.get("max"), "ok": None}
        if start is not None and nxt is not None:
            row.update(end=nxt - 1, pages=nxt - start, ok=_ok(nxt - start, p.get("min"), p.get("max"), 0))
        chapters.append(row)
    m = MAIN_RX.search(aux_text or "")
    main = int(m.group(1)) if m else None
    budget = (spec.get("main_text") or {}).get("pages") or {}
    main_text = {"pages": main, "min": budget.get("min"), "max": budget.get("max"),
                 "ok": None if main is None else _ok(main, budget.get("min"), budget.get("max"), 0)}
    return {"labels": {k: v[1] for k, v in labels.items()}, "front": front, "sections": sections,
            "chapters": chapters, "main_text": main_text, "end": end}


def _mark(ok, length, lo):
    if ok is None:
        return "?"
    if ok:
        return "ok"
    return "UNDER" if lo is not None and length < lo else "OVER"


def _span(row):
    if row["pages"] is None:
        return "not in main.aux"
    if row["pages"] <= 0:                          # starts on the page where the next unit starts
        return f"p. {row['start']}"
    return f"pp. {row['start']}–{row['end']}"


def render(data):
    out = ["Labels (page):"]
    for lab, page in sorted(data["labels"].items(), key=lambda kv: (kv[1] is None, kv[1] or 0, kv[0])):
        out.append(f"  {page if page is not None else '?':>4}  {lab}")
    out += ["", "Front matter (budget, no tolerance):"]
    for s in data.get("front", []):
        span = _span(s)
        out.append(f"  {s['id']:<14} {span:<16} {s['pages'] if s['pages'] is not None else '?':>3} pp  "
                   f"budget {s['min']}–{s['max']:<4} {_mark(s['ok'], s['pages'], s['min'])}")
    out += ["", f"Sections (budget ±{TOLERANCE}):"]
    for s in data["sections"]:
        span = _span(s)
        bud = f"{s['min']}–{s['max']}" if s["min"] is not None else "-"
        out.append(f"  {s['id']:<14} {span:<16} {s['pages'] if s['pages'] is not None else '?':>3} pp  "
                   f"budget {bud:<6} {_mark(s['ok'], s['pages'], s['min'])}")
    out += ["", "Chapters:"]
    for c in data["chapters"]:
        span = _span(c)
        out.append(f"  chapter {c['n']:<6} {span:<16} {c['pages'] if c['pages'] is not None else '?':>3} pp  "
                   f"budget {c['min']}–{c['max']}  {_mark(c['ok'], c['pages'], c['min'])}")
    m = data["main_text"]
    out += ["", f"main text: {m['pages'] if m['pages'] is not None else '?'} pp (planned {m['min']}–{m['max']}; "
                f"REG-16: as a rule ≤ 70) {_mark(m['ok'], m['pages'], m['min'])}"]
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--aux", help="default: <root>/my_thesis/build/main.aux")
    ap.add_argument("--spec", help="default: <root>/my_thesis/specs/sections.yaml")
    ap.add_argument("--json", action="store_true", help="print JSON instead of the table")
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    root = Path(a.root)
    aux = Path(a.aux) if a.aux else root / "my_thesis" / "build" / "main.aux"
    spec_path = Path(a.spec) if a.spec else root / "my_thesis" / "specs" / "sections.yaml"
    if not aux.exists():
        print(f"no {aux}: build the thesis first", file=sys.stderr)
        return 2
    toc = aux.with_suffix(".toc")
    data = compute(aux.read_text(encoding="utf-8", errors="replace"),
                   toc.read_text(encoding="utf-8", errors="replace") if toc.exists() else "",
                   yaml.safe_load(spec_path.read_text(encoding="utf-8")))
    data["aux"] = str(aux)
    print(json.dumps(data, ensure_ascii=False, indent=2) if a.json else render(data))
    return 0


if __name__ == "__main__":
    sys.exit(main())
