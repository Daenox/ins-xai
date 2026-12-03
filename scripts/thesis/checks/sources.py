"""Check 2 (citations and the bibliography) and check 13 (self-reuse of publications A and B)."""
import json
import re
from collections import defaultdict

from .core import Finding, finalize
from . import tex

KEY_PREFIX_RX = re.compile(r"^(?:own|stored|cand):")
OWN_KEYS = {"A": "kharchenko2026", "B": "kharchenko2026b"}
ENTRY_RX = re.compile(r"^@(\w+)\s*\{\s*([^,\s]+)\s*,", re.M)


def _field(body, name):
    m = re.search(r"^\s*" + name + r"\s*=\s*[{\"](.*?)[}\"]\s*,?\s*$", body, re.M | re.I)
    return m.group(1) if m else ""


def parse_bib_files(paths):
    """[(key, doi, title, file, line)] for every entry (comments and @string/@preamble ignored).
    The title element carries the author field too («title / author»): different works by different
    authors may share an official title (the six model programmes «Інформатика. 7–9 класи»)."""
    out = []
    for p in paths:
        text = p.read_text(encoding="utf-8")
        ms = list(ENTRY_RX.finditer(text))
        for i, m in enumerate(ms):
            if m.group(1).lower() in ("string", "preamble", "comment"):
                continue
            body = text[m.end(): ms[i + 1].start() if i + 1 < len(ms) else len(text)]
            title = re.sub(r"[{}\s]+", " ", _field(body, "title")).strip().lower()
            author = re.sub(r"[{}\s]+", " ", _field(body, "author")).strip().lower()
            out.append((m.group(2), _field(body, "doi").strip().lower(),
                        f"{title} / {author}" if title and author else title, p,
                        tex.line_no(text, m.start())))
    return out


def cites_in(ctx, files):
    """{key: [(file, line)]} for \\cite-like commands outside comments."""
    out = defaultdict(list)
    for p in files:
        src = tex.strip_comments(ctx.text(p) or "")
        for m in tex.CITE_RX.finditer(src):
            for k in m.group(1).split(","):
                k = k.strip()
                if k and k != "*":
                    out[k].append((ctx.rel(p), tex.line_no(src, m.start())))
    return out


CITE_POST_RX = re.compile(r"\\(?:[a-zA-Z]*cite[a-zA-Z]*)\*?\s*(?:\[([^\]]*)\])?\s*(?:\[([^\]]*)\])?\s*\{([^}]*)\}")
ANNOTATION_RX = re.compile(r"анотаці|abstract", re.I)
SECTION_RX = re.compile(r"розд\.")
LOCATOR_CSV = "docs/state/cite-locators.csv"


def postnotes_in(ctx, files):
    """[(key, postnote, file, line)] for \\cite-like commands with a postnote, outside comments."""
    out = []
    for p in files:
        src = tex.strip_comments(ctx.text(p) or "")
        for m in CITE_POST_RX.finditer(src):
            post = (m.group(2) if m.group(2) is not None else m.group(1)) or ""
            if not post.strip():
                continue
            for k in m.group(3).split(","):
                if k.strip():
                    out.append((k.strip(), post.strip(), ctx.rel(p), tex.line_no(src, m.start())))
    return out


def recorded_section_locators(ctx):
    """{(key, postnote)} of section locators with a recorded reason in the locator CSV (D51 item 3, D57):
    rows the tool keeps (no usable pagination) and approved rows whose final postnote keeps a section."""
    import csv
    path = ctx.root / LOCATOR_CSV
    if not path.exists():
        return set()
    out = set()
    with open(path, encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            st = r.get("status", "")
            post = r.get("old_postnote", "") if st == "keep" else r.get("proposed_postnote", "") if st == "approved" else ""
            if post and SECTION_RX.search(post):
                out.add((r.get("key", ""), post.strip()))
    return out


def bib_paths(ctx):
    main = ctx.text(ctx.thesis / "main.tex") or ""
    paths = [ctx.thesis / m for m in re.findall(r"\\addbibresource\{([^}]+)\}", tex.strip_comments(main))]
    return [p for p in paths if p.exists()]


def check_citations(ctx):
    cid, title = "C02", "Citations"
    f = []
    entries = parse_bib_files(bib_paths(ctx))
    bib_keys = {e[0] for e in entries}
    files = ctx.document_files if not ctx.section else [p for u in ctx.selected_units() for p in ctx.unit_files(u)]
    cited = cites_in(ctx, files)
    for key, places in sorted(cited.items()):
        file, line = places[0]
        src = ctx.root / "materials" / "sources" / key
        if key not in bib_keys:
            f.append(Finding("fail", f"cited key {key} is not in any bib file", file, line))
        meta = src / "meta.json"
        if not meta.exists():
            f.append(Finding("fail", f"cited key {key}: no materials/sources/{key}/meta.json", file, line))
        else:
            try:
                ok = json.loads(meta.read_text(encoding="utf-8")).get("verified") is True
            except ValueError:
                ok = False
            if not ok:
                f.append(Finding("fail", f"cited key {key}: meta.json is not verified: true", file, line))
        if not (src / "notes.md").exists():
            f.append(Finding("fail", f"cited key {key}: no materials/sources/{key}/notes.md", file, line))
    # locators (D51 items 2, 3): no «анотація»; a section only where no page can be given, with a recorded reason
    recorded = recorded_section_locators(ctx)
    for key, post, file, line in postnotes_in(ctx, files):
        if ANNOTATION_RX.search(post):
            f.append(Finding("fail", f"{key}: «анотація»/abstract locator «{post}» (D51: give a page or none)",
                             file, line))
        elif SECTION_RX.search(post) and (key, post) not in recorded \
                and any((ctx.root / "materials" / "sources" / key).glob("*.pdf")):
            f.append(Finding("expected", f"{key}: section locator «{post}» although a PDF is stored; give the page "
                                         f"or record the reason in {LOCATOR_CSV}", file, line))
    if not ctx.section:
        for what, idx in (("key", 0), ("DOI", 1), ("title", 2)):
            seen = {}
            for e in entries:
                v = e[idx]
                if not v:
                    continue
                if v in seen:
                    f.append(Finding("fail", f"duplicate bib {what} «{v}»: {seen[v]} and {e[0]}",
                                     ctx.rel(e[3]), e[4]))
                else:
                    seen[v] = e[0]
        for key, _doi, _t, p, line in entries:
            if key not in cited:
                f.append(Finding("expected", f"bib entry {key} is never cited", ctx.rel(p), line))
    for u in ctx.selected_units():
        spec = u["spec"]
        if not u["file"].exists():
            continue
        here = cites_in(ctx, ctx.unit_files(u))
        need = spec.get("min_unique_cites") or 0
        if len(here) < need:
            f.append(Finding("expected", f"{u['id']}: {len(here)} unique sources cited, sections.yaml asks for "
                                         f"at least {need}", ctx.rel(u["file"])))
        missing = [KEY_PREFIX_RX.sub("", k) for k in spec.get("required_keys") or []]
        missing = [k for k in missing if k not in here]
        if missing:
            f.append(Finding("expected", f"{u['id']}: required sources not cited: {', '.join(missing)}",
                             ctx.rel(u["file"])))
    return finalize(cid, title, f, ctx.mode)


# ---------------------------------------------------------------------------------------------
# Check 13: self-reuse (law Art. 8 ч. 6; framing § 2 components 9-11; style guide § 7)
# ---------------------------------------------------------------------------------------------
REUSE_COMPONENTS = ("Публікації", "Особистий внесок здобувача",
                    "Використання власних раніше опублікованих результатів")


def check_selfreuse(ctx):
    cid, title = "C13", "Self-reuse (A, B)"
    f = []
    for u in ctx.selected_units():
        flags = u["spec"].get("reuse_flag") or []
        if not flags or not u["file"].exists():
            continue
        here = cites_in(ctx, ctx.unit_files(u))
        for flag in flags:
            key = OWN_KEYS.get(flag)
            if key and key not in here:
                f.append(Finding("expected", f"{u['id']}: reuse flag {flag} but {key} is not cited",
                                 ctx.rel(u["file"])))
    intro = next((u for u in ctx.units if u["label"] == "sec:intro"), None)
    if intro and (not ctx.section or intro in ctx.selected_units()):
        src = tex.strip_comments(ctx.text(intro["file"]) or "")
        for comp in REUSE_COMPONENTS:
            if not re.search(r"\\textbf\{\s*" + re.escape(comp) + r"\.?\s*\}", src):
                f.append(Finding("expected", f"Вступ: no «{comp}» paragraph", ctx.rel(intro["file"])))
    return finalize(cid, title, f, ctx.mode)
