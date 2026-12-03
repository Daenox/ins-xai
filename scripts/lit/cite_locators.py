"""Citation locators: find «анотація» and «розд.» postnotes and propose exact pages (author items 2–3, D51).

Task T4/T10 of docs/plans/2026-12-02-author-revisions.md.

    python scripts/lit/cite_locators.py scan   [--root R] [--out all-cites.csv]
    python scripts/lit/cite_locators.py locate [--root R] --out docs/state/cite-locators.csv [--skip k1,k2]
    python scripts/lit/cite_locators.py apply  [--root R] --csv docs/state/cite-locators.csv [--dry-run]

scan    every \\cite[post]{keys} / \\cite[pre][post]{keys} in my_thesis/**/*.tex (comments and generated/ skipped),
        with its «% src: key#row» marker and the class of each postnote part: annotation («анотація»,
        «abstract»), section («розд.»), page («с.»), legal (дод., ст., ч., п., рец., постанова, Стандарт),
        box_table (Box, табл., рис.), other.
locate  for annotation, section and box/table postnotes: an annotation part is always dropped (item 2). For a
        section (or box/table) part, the quotes of the matching notes.md rows (src marker, «Сторінка» cell) are
        searched in the stored PDF of the cited version (letters-only normalisation, so hyphenation, ligatures,
        quotes and whitespace do not matter; fuzzy ratio >= 0.85). The PDF page is mapped to the printed page:
          printed  page numbers in the header/footer band, accepted only if they lie inside meta.json `pages`;
          offset   no usable printed numbers, but the PDF has exactly as many pages as meta.json `pages` spans;
          pdf      neither: the PDF page is reported as «PDF n» and the section locator stays.
        Literature-plan § 2.2: preprint/AAM pagination is never attached to a VoR record. So only a VoR (notes
        header «версія: VoR …») can be approved; an AAM whose page count equals the VoR's is marked `review`
        (author's decision), and an AAM whose notes say the pagination is not reproduced keeps its section.
        Status: approved (certain) | check (low confidence, verify by hand) | review (author) | keep | skip.
apply   rewrites only rows with status `approved`: the \\cite command (code part of the line only; «% src:»
        comments untouched) and, where a page replaced a section, the «Сторінка» cell of the notes.md rows used
        («с. N (розд. X)»). Idempotent: an already rewritten cite or cell is left as it is.
"""
from __future__ import annotations

import argparse
import csv
import difflib
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
THRESHOLD = 0.85
HIGH = 0.95
DEFAULT_SKIP = ("khajah2016", "piech2015")          # switching to published versions (T8, R1-037)
# Sources with several PDFs whose notes do not name the cited file in a «цитована версія … `x.pdf`» phrase.
CITED_PDF = {"hines2024": "ceur/camlis24-paper03.pdf"}   # notes: «цитати дослівно з неї» (CEUR version)

CITE_RX = re.compile(r"\\(?:cite|parencite|textcite|footcite)\*?(?:\[([^\]]*)\])?(?:\[([^\]]*)\])?\{([^}]*)\}")
SRC_PAIR_RX = re.compile(r"([A-Za-z][A-Za-z0-9_-]*)#(\w+)")
LEGAL_PREFIXES = ("дод.", "ст.", "ч.", "п.", "рец.", "постанова", "стандарт", "розпорядження", "абз.")
BOX_PREFIXES = ("box", "табл.", "рис.", "fig", "table")

CSV_FIELDS = ["id", "file", "line", "occurrence", "key", "src", "old_cite", "old_postnote", "classes",
              "proposed_postnote", "new_cite", "fallback_postnote", "notes_rows", "notes_page", "pdf", "pdf_page",
              "printed_page", "method", "version", "score", "confidence", "snippet", "status", "reason"]


# ------------------------------------------------------------------ classification

def classify_part(part: str) -> str:
    p = part.replace("~", " ").strip().lower()
    if "анотац" in p or "abstract" in p:
        return "annotation"
    if p.startswith("розд."):
        return "section"
    if re.match(r"с\.\s", p + " ") and not p.startswith("ст."):
        return "page"
    if p.startswith(BOX_PREFIXES):
        return "box_table"
    if p.startswith(LEGAL_PREFIXES):
        return "legal"
    return "other"


def split_parts(post: str) -> list[str]:
    return [x.strip() for x in post.split(";") if x.strip()]


def classify(post: str) -> list[str]:
    return [classify_part(x) for x in split_parts(post)]


# ------------------------------------------------------------------ scan

def split_comment(line: str) -> tuple[str, str]:
    """(code, comment) at the first unescaped %."""
    i = 0
    while True:
        j = line.find("%", i)
        if j < 0:
            return line, ""
        k, bs = j - 1, 0
        while k >= 0 and line[k] == "\\":
            bs += 1
            k -= 1
        if bs % 2 == 0:
            return line[:j], line[j:]
        i = j + 1


def src_of(comment: str) -> str:
    m = re.search(r"src:\s*([^%]*)", comment)
    return m.group(1).strip() if m else ""


def tex_files(root: Path):
    base = root / "my_thesis"
    for p in sorted(base.rglob("*.tex")):
        rel = p.relative_to(base).parts
        if "generated" in rel or "build" in rel:
            continue
        yield p


def scan(root) -> list[dict]:
    root = Path(root)
    out = []
    for p in tex_files(root):
        lines = p.read_text(encoding="utf-8").split("\n")
        rel = p.relative_to(root).as_posix()
        for n, line in enumerate(lines, 1):
            code, comment = split_comment(line)
            if "\\" not in code:
                continue
            src = src_of(comment)                # one sentence per line (style guide): marker on the same line
            seen = Counter()
            for m in CITE_RX.finditer(code):
                a, b, keys = m.group(1), m.group(2), m.group(3)
                if a is None:
                    continue
                pre, post = (a, b) if b is not None else ("", a)
                cite = m.group(0)
                occ = seen[cite]
                seen[cite] += 1
                ks = [k.strip() for k in keys.split(",") if k.strip()]
                out.append({"file": rel, "line": n, "occurrence": occ, "cite": cite, "pre": pre, "post": post,
                            "keys": ks, "key": ",".join(ks), "src": src, "classes": classify(post)})
    return out


# ------------------------------------------------------------------ notes.md

def parse_notes(path: Path) -> dict:
    rows, header, in_table = {}, [], False
    for i, line in enumerate(path.read_text(encoding="utf-8").split("\n")):
        s = line.strip()
        if s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if cells and cells[0] == "ID":
                in_table = True
                continue
            if len(cells) >= 4 and cells[0] and not set(cells[0]) <= set("-: "):
                rows[cells[0]] = {"claim": cells[1], "page": cells[2], "quote": " | ".join(cells[3:]), "line": i}
        elif not in_table:
            header.append(line)
    head = "\n".join(header)
    m = re.search(r"версія:\s*([^\n]*)", head)
    version_text = m.group(1).strip() if m else ""
    version = "vor" if re.match(r"\**VoR\b", version_text) else ("aam" if version_text else "")
    mismatch = bool(re.search(r"не\s+(збігається|відтворює)", head, re.I))
    return {"rows": rows, "header": head, "version": version, "version_text": version_text, "mismatch": mismatch}


def quote_segments(quote: str) -> list[str]:
    parts = re.findall(r'"([^"]+)"|“([^”]+)”', quote)
    texts = [a or b for a, b in parts] or [quote]
    segs = []
    for t in texts:
        for s in re.split(r"…|\.\.\.|\. \. \.", t):
            if len(re.findall(r"\w+", s)) >= 4:
                segs.append(s.strip())
    return segs


def ids_of(text: str) -> set[str]:
    """Section/box identifiers of a postnote part or a notes «Сторінка» cell."""
    t = text.replace("~", " ")
    out = set()
    for seg in t.split(";"):
        low = seg.strip().lower()
        if "анотац" in low or "abstract" in low:
            out.add("a:")
        if low.startswith("розд."):
            body = re.sub(r"\([^)]*\)", "", low[5:])
            out |= {"s:" + x for x in re.findall(r"\d+(?:\.\d+)*", body.split("«")[0])}
            out |= {"t:" + re.sub(r"\W+", "", x.lower()) for x in re.findall(r"«([^»]+)»", seg)}
        for kind, num in re.findall(r"(box|табл\.|рис\.)\s*(\d+)", low):
            out.add(f"b:{kind}{num}")
    return out


# ------------------------------------------------------------------ PDF search

def letters(text: str) -> str:
    return "".join(c for ch in text for c in unicodedata.normalize("NFKC", ch).lower() if c.isalnum())


class PdfIndex:
    def __init__(self, path: Path):
        import pymupdf
        self.path = Path(path)
        doc = pymupdf.open(str(path))
        self.n = len(doc)
        self.texts, chars, self.page_of, self.pos_of = [], [], [], []
        self.bands = []
        for i, page in enumerate(doc):
            text = page.get_text("text")
            self.texts.append(text)
            for j, ch in enumerate(text):
                for c in unicodedata.normalize("NFKC", ch).lower():
                    if c.isalnum():
                        chars.append(c)
                        self.page_of.append(i + 1)
                        self.pos_of.append(j)
            h = page.rect.height
            nums = {w[4] for w in page.get_text("words") if (w[3] < 0.08 * h or w[1] > 0.92 * h)
                    and re.fullmatch(r"\d{1,6}", w[4])}
            self.bands.append({int(x) for x in nums})
        doc.close()
        self.s = "".join(chars)

    def find(self, quote: str) -> dict:
        q = letters(quote)
        miss = {"score": 0.0, "pdf_pages": [], "snippet": ""}
        if len(q) < 15:
            return miss
        st = self.s.find(q)
        if st >= 0:
            return self._hit(st, st + len(q), 1.0)
        k, votes = 10, Counter()
        for off in range(0, len(q) - k + 1, 4):
            sh, pos, hits = q[off:off + k], 0, 0
            while hits < 40:
                pos = self.s.find(sh, pos)
                if pos < 0:
                    break
                votes[pos - off] += 1
                pos += 1
                hits += 1
        best = (0.0, 0, 0)
        for cand, _ in votes.most_common(6):
            for shift in range(-12, 13):
                a = max(0, cand + shift)
                for ln in (len(q), int(len(q) * 0.95), int(len(q) * 1.05)):
                    win = self.s[a:a + ln]
                    if not win:
                        continue
                    r = difflib.SequenceMatcher(None, q, win, autojunk=False).ratio()
                    if r > best[0]:
                        best = (r, a, a + len(win))
            # a quote interrupted by a running head/foot at a page break: cover it with matching blocks
            ra = max(0, cand - 200)
            region = self.s[ra:cand + len(q) + 200]
            blocks = [b for b in difflib.SequenceMatcher(None, q, region, autojunk=False).get_matching_blocks()
                      if b.size >= 4]
            if blocks:
                cov = sum(b.size for b in blocks) / len(q)
                st, en = ra + blocks[0].b, ra + blocks[-1].b + blocks[-1].size
                if en - st <= len(q) + 150 and cov > best[0]:
                    best = (cov, st, en)
        if best[0] == 0.0:
            return miss
        return self._hit(best[1], best[2], best[0])

    def _hit(self, a: int, b: int, score: float) -> dict:
        b = max(a + 1, min(b, len(self.s)))
        p1, p2 = self.page_of[a], self.page_of[b - 1]
        if p1 == p2:
            snip = self.texts[p1 - 1][self.pos_of[a]:self.pos_of[b - 1] + 1]
        else:
            snip = self.texts[p1 - 1][self.pos_of[a]:] + " … " + self.texts[p2 - 1][:self.pos_of[b - 1] + 1]
        snip = re.sub(r"\s+", " ", snip).strip()
        return {"score": round(score, 3), "pdf_pages": sorted({p1, p2}), "snippet": snip[:220]}

    def printed_offset(self):
        votes = Counter()
        for i, nums in enumerate(self.bands):
            for off in {x - (i + 1) for x in nums}:
                votes[off] += 1
        if not votes:
            return None
        off, v = votes.most_common(1)[0]
        return off if v >= max(2, 0.4 * self.n) else None


def page_range(pages: str):
    m = re.fullmatch(r"\s*(\d+)\s*(?:[-–—]\s*(\d+))?\s*", pages or "")
    if not m:
        return None
    s = int(m.group(1))
    return s, int(m.group(2) or s)


def page_mapper(idx: PdfIndex, pages: str):
    """(method, fn pdf_page -> printed page or None)."""
    rng = page_range(pages)
    off = idx.printed_offset()
    if off is not None:
        nums = [i + 1 + off for i, b in enumerate(idx.bands) if (i + 1 + off) in b]
        if rng and nums and rng[0] <= min(nums) and max(nums) <= rng[1]:
            return "printed", lambda p: p + off if rng[0] <= p + off <= rng[1] else None
        if not rng and off == 0 and not pages:
            return "printed-unvalidated", lambda p: p
    if rng and rng[1] - rng[0] + 1 == idx.n:
        return "offset", lambda p: rng[0] + p - 1
    return "pdf", lambda p: None


def format_pages(pages) -> str:
    ps = sorted(set(pages))
    runs, start, prev = [], ps[0], ps[0]
    for p in ps[1:]:
        if p == prev + 1:
            prev = p
            continue
        runs.append((start, prev))
        start = prev = p
    runs.append((start, prev))
    return "с.~" + ", ".join(f"{a}" if a == b else f"{a}–{b}" for a, b in runs)


# ------------------------------------------------------------------ locate

def cited_pdf(src_dir: Path, header: str, key: str):
    """(path or None, reason)."""
    pdfs = sorted(p for p in src_dir.rglob("*.pdf"))
    if not pdfs:
        return None, "no stored PDF"
    if key in CITED_PDF and (src_dir / CITED_PDF[key]).exists():
        return src_dir / CITED_PDF[key], ""
    for line in header.split("\n"):
        m = re.search(r"цитована версія", line, re.I)
        if m:
            names = re.findall(r"`([^`]+\.pdf)`", line[m.end():])
            for nm in names:
                if (src_dir / nm).exists():
                    return src_dir / nm, ""
    excluded = {nm for nm in re.findall(r"`([^`]+\.pdf)`[^`\n]{0,200}?не цитується", header)}
    left = [p for p in pdfs if p.relative_to(src_dir).as_posix() not in excluded]
    if not left:
        return None, "stored PDF is not the cited version (notes: «не цитується»)"
    if len(left) > 1:
        names = [p.relative_to(src_dir).as_posix() for p in left]
        pick = src_dir / "file.pdf" if "file.pdf" in names else left[0]
        return pick, f"several PDFs ({', '.join(names)}); used {pick.name}"
    return left[0], ""


def build_cite(cite: dict, post: str) -> str:
    keys = ",".join(cite["keys"])
    if cite["pre"]:
        return f"\\cite[{cite['pre']}][{post}]{{{keys}}}"
    return f"\\cite[{post}]{{{keys}}}" if post else f"\\cite{{{keys}}}"


def locate(root, cites, skip=DEFAULT_SKIP) -> list[dict]:
    root = Path(root)
    skip = set(skip or ())
    cache_notes, cache_pdf = {}, {}
    out = []
    for c in cites:
        if not ({"annotation", "section", "box_table"} & set(c["classes"])):
            continue
        key = c["key"]
        parts = split_parts(c["post"])
        fallback = "; ".join(p for p, k in zip(parts, c["classes"]) if k != "annotation")
        row = {f: "" for f in CSV_FIELDS}
        row.update({"file": c["file"], "line": c["line"], "occurrence": c["occurrence"], "key": key,
                    "src": c["src"], "old_cite": c["cite"], "old_postnote": c["post"],
                    "classes": "+".join(c["classes"]), "fallback_postnote": fallback})
        out.append(row)

        def finish(post, status, reason, row=row, c=c):
            row["proposed_postnote"] = post
            row["new_cite"] = build_cite(c, post)
            row["status"] = status
            row["reason"] = reason

        if key in skip:
            finish(c["post"], "skip", "skipped: source switches to its published version (T8)")
            continue
        need_page = [(p, k) for p, k in zip(parts, c["classes"]) if k in ("section", "box_table")]
        dropped = len(fallback) != len(c["post"]) or fallback != c["post"]
        if not need_page:
            finish(fallback, "approved", "annotation postnote dropped (author item 2)")
            continue
        keep_status = "approved" if dropped else "keep"
        keep_note = "annotation dropped; " if dropped else ""
        if len(c["keys"]) > 1:
            finish(fallback, keep_status, keep_note + "locator kept: several keys in one \\cite")
            continue
        src_dir = root / "materials" / "sources" / key
        if not (src_dir / "notes.md").exists():
            finish(fallback, keep_status, keep_note + "locator kept: no notes.md")
            continue
        if key not in cache_notes:
            cache_notes[key] = parse_notes(src_dir / "notes.md")
        notes = cache_notes[key]
        row["version"] = notes["version"] or "?"
        pdf, why = cited_pdf(src_dir, notes["header"], key)
        if pdf is None:
            finish(fallback, keep_status, keep_note + f"locator kept: {why}")
            continue
        row["pdf"] = pdf.relative_to(root).as_posix()
        src_rows = [r for k, r in SRC_PAIR_RX.findall(c["src"]) if k == key and r in notes["rows"]]
        if not src_rows:
            finish(fallback, keep_status, keep_note + "locator kept: no src row for this key")
            continue
        want = set().union(*(ids_of(p) for p, _ in need_page))
        if "annotation" in c["classes"]:     # the abstract's claim keeps a locator: the page the abstract is on
            want.add("a:")
        chosen = [r for r in src_rows if ids_of(notes["rows"][r]["page"]) & want]
        low_reasons = []
        if not chosen:
            chosen = src_rows
            low_reasons.append("rows not matched by section; all src rows used")
        if pdf not in cache_pdf:
            cache_pdf[pdf] = PdfIndex(pdf)
        idx = cache_pdf[pdf]
        meta = json.loads((src_dir / "meta.json").read_text(encoding="utf-8"))
        method, fn = page_mapper(idx, meta.get("pages", ""))
        row["method"] = method
        pdf_pages, scores, snippets, used, row_pages = set(), [], [], [], {}
        for r in chosen:
            segs = quote_segments(notes["rows"][r]["quote"])
            hits = [idx.find(s) for s in segs]
            good = [h for h in hits if h["score"] >= THRESHOLD]
            if not good:
                low_reasons.append(f"row {r}: quote not found (best {max([h['score'] for h in hits] or [0])})")
                continue
            if len(good) < len(hits):
                low_reasons.append(f"row {r}: {len(hits) - len(good)} quote segment(s) not found")
            used.append(r)
            row_pages[r] = set()
            for h in good:
                pdf_pages |= set(h["pdf_pages"])
                row_pages[r] |= set(h["pdf_pages"])
                scores.append(h["score"])
            snippets.append(max(good, key=lambda h: len(h["snippet"]))["snippet"])
        row["notes_rows"] = ";".join(used)
        row["snippet"] = " || ".join(snippets)[:400]
        if not used:
            finish(fallback, keep_status, keep_note + "locator kept: " + "; ".join(low_reasons))
            continue
        row["score"] = f"{min(scores):.3f}"
        row["pdf_page"] = ", ".join(str(p) for p in sorted(pdf_pages))
        printed = [fn(p) for p in sorted(pdf_pages)]
        if method == "pdf" or None in printed:
            row["printed_page"] = "PDF " + row["pdf_page"]
            finish(fallback, keep_status, keep_note + "locator kept: PDF pagination is not the bibliographic one "
                   f"(meta pages {meta.get('pages') or '—'}, PDF {idx.n} pp)")
            continue
        page_str = format_pages(printed)
        row["printed_page"] = page_str.replace("с.~", "")
        new_parts, placed = [], False
        for p, k in zip(parts, c["classes"]):
            if k == "annotation":
                continue
            if k == "section":
                if not placed:
                    new_parts.append(page_str)
                    placed = True
                continue
            new_parts.append(p)
        if not placed:
            i = next(i for i, p in enumerate(new_parts) if classify_part(p) == "box_table")
            new_parts[i] = page_str + ", " + new_parts[i]
        proposed = "; ".join(new_parts)
        row["notes_page"] = ";".join(f"{r}=" + format_pages([fn(x) for x in row_pages[r]]).replace("с.~", "")
                                     for r in used)
        conf = "high" if (method == "printed" and min(scores) >= HIGH and not low_reasons) else "low"
        row["confidence"] = conf
        extra = "; ".join(low_reasons)
        if notes["version"] != "vor":
            if notes["mismatch"]:
                row["printed_page"] = "PDF " + row["pdf_page"]
                row["notes_page"] = ""
                finish(fallback, keep_status, keep_note + "locator kept: AAM/preprint, notes say its pagination "
                       "does not reproduce the VoR")
            else:
                finish(proposed, "review", f"AAM/preprint ({notes['version_text'][:80]}); {method} page needs the "
                       "author's acceptance that this version reproduces the VoR pagination (lit-plan § 2.2)"
                       + ("; " + extra if extra else ""))
            continue
        if conf == "high":
            finish(proposed, "approved", f"VoR, printed page, score {row['score']}")
        else:
            finish(proposed, "check", f"VoR, {method} page" + ("; " + extra if extra else "")
                   + ("; " + why if why else ""))
    for i, r in enumerate(out, 1):
        r["id"] = i
    return out


def carry_decisions(rows, previous) -> list[dict]:
    """Copy hand-made decisions (reason starting «[manual]») from a previous CSV onto rows with the same
    file, key, old cite, src marker and proposal; anything that changed is decided afresh."""
    def sig(r):
        return (r["file"], r["key"], r["old_cite"], r["src"], r["proposed_postnote"])
    manual = {sig(p): p for p in previous if p.get("reason", "").startswith("[manual]")}
    for r in rows:
        p = manual.get(sig(r))
        if p:
            r["status"], r["reason"] = p["status"], p["reason"]
    return rows


# ------------------------------------------------------------------ CSV

def write_csv(rows, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=CSV_FIELDS, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


# ------------------------------------------------------------------ apply

def read_raw(path: Path) -> str:
    """Text with its own line endings (the thesis' .tex files are CRLF in the working tree, notes.md LF)."""
    with open(path, encoding="utf-8", newline="") as fh:
        return fh.read()


def write_raw(path: Path, text: str) -> None:
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def _replace_nth(code: str, old: str, new: str, n: int):
    pos = -1
    for _ in range(n + 1):
        pos = code.find(old, pos + 1)
        if pos < 0:
            return None
    return code[:pos] + new + code[pos + len(old):]


def update_notes_cell(path: Path, rid: str, page: str, dry_run: bool) -> str:
    """'changed' | 'already' | 'missing'."""
    lines = read_raw(path).split("\n")
    for i, line in enumerate(lines):
        s = line.strip()
        if not s.startswith("|"):
            continue
        cells = s.strip("|").split("|")
        if len(cells) >= 4 and cells[0].strip() == rid:
            cell = cells[2].strip()
            if re.match(r"с\.\s", cell):
                return "already"
            cells[2] = f" с. {page} ({cell}) "
            lines[i] = "|" + "|".join(cells) + "|" + ("\r" if line.endswith("\r") else "")
            if not dry_run:
                write_raw(path, "\n".join(lines))
            return "changed"
    return "missing"


def apply(root, csv_path, dry_run=False) -> dict:
    root = Path(root)
    rows = [r for r in read_csv(csv_path) if r["status"] == "approved" and r["new_cite"] != r["old_cite"]]
    rep = {"changed": 0, "already": 0, "missing": [], "ambiguous": [], "notes_changed": 0, "notes_already": 0}
    by_file = {}
    for r in rows:
        by_file.setdefault(r["file"], []).append(r)
    for rel, rs in by_file.items():
        path = root / rel
        lines = read_raw(path).split("\n")          # CRLF kept: "\r" stays at the end of the code/comment
        # identical cites on one line: the later occurrence first, so earlier indices stay valid
        for r in sorted(rs, key=lambda r: -int(r["occurrence"] or 0)):
            n0 = int(r["line"]) - 1
            old, new, occ = r["old_cite"], r["new_cite"], int(r["occurrence"] or 0)
            cand = [i for i, ln in enumerate(lines) if old in split_comment(ln)[0]]
            if n0 < len(lines) and n0 in cand:
                target = n0
            else:
                same_src = [i for i in cand if src_of(split_comment(lines[i])[1]) == r["src"]]
                target = same_src[0] if len(same_src) == 1 else (cand[0] if len(cand) == 1 and not r["src"] else None)
                if target is None and cand:
                    rep["ambiguous"].append(r["id"])
                    continue
            if target is None:
                done = [i for i, ln in enumerate(lines) if new in split_comment(ln)[0]
                        and (not r["src"] or src_of(split_comment(ln)[1]) == r["src"])]
                if done:
                    rep["already"] += 1
                else:
                    rep["missing"].append(r["id"])
                continue
            code, comment = split_comment(lines[target])
            k = min(occ, code.count(old) - 1)
            new_code = _replace_nth(code, old, new, k)
            lines[target] = new_code + comment
            rep["changed"] += 1
        if not dry_run:
            write_raw(path, "\n".join(lines))
    for r in rows:
        if not r.get("notes_page"):
            continue
        notes = root / "materials" / "sources" / r["key"] / "notes.md"
        for item in r["notes_page"].split(";"):          # "row=page;row=page", each row its own page
            rid, _, page = item.partition("=")
            res = update_notes_cell(notes, rid.strip(), page.strip(), dry_run)
            if res == "changed":
                rep["notes_changed"] += 1
            elif res == "already":
                rep["notes_already"] += 1
    return rep


# ------------------------------------------------------------------ CLI

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan")
    s.add_argument("--root", default=str(ROOT))
    s.add_argument("--out")
    lo = sub.add_parser("locate")
    lo.add_argument("--root", default=str(ROOT))
    lo.add_argument("--out", required=True)
    lo.add_argument("--skip", default=",".join(DEFAULT_SKIP))
    lo.add_argument("--previous", help="earlier CSV whose «[manual]» decisions are carried over")
    a = sub.add_parser("apply")
    a.add_argument("--root", default=str(ROOT))
    a.add_argument("--csv", required=True)
    a.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    root = Path(args.root)
    if args.cmd == "scan":
        cites = scan(root)
        parts = Counter(k for c in cites for k in c["classes"])
        print(f"cites with a postnote: {len(cites)}")
        for k, v in sorted(parts.items()):
            keys = {c["key"] for c in cites if k in c["classes"]}
            print(f"  {k}: {v} postnote parts, {len(keys)} keys")
        if args.out:
            with open(args.out, "w", encoding="utf-8", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["file", "line", "occurrence", "key", "src", "cite", "pre", "post", "classes"])
                for c in cites:
                    w.writerow([c["file"], c["line"], c["occurrence"], c["key"], c["src"], c["cite"], c["pre"],
                                c["post"], "+".join(c["classes"])])
        return 0
    if args.cmd == "locate":
        skip = {x.strip() for x in args.skip.split(",") if x.strip()}
        rows = locate(root, scan(root), skip)
        if args.previous and Path(args.previous).exists():
            rows = carry_decisions(rows, read_csv(args.previous))
        write_csv(rows, args.out)
        st = Counter(r["status"] for r in rows)
        print(f"{len(rows)} rows -> {args.out}: " + ", ".join(f"{k} {v}" for k, v in sorted(st.items())))
        return 0
    rep = apply(root, args.csv, dry_run=args.dry_run)
    print(json.dumps(rep, ensure_ascii=False))
    return 1 if (rep["missing"] or rep["ambiguous"]) else 0


if __name__ == "__main__":
    sys.exit(main())
