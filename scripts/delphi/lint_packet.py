"""Lint of Delphi packets and item banks (docs/specs/delphi-protocol.md 4.2, 4.4-4.6, 5.4-5.6, 6.3; findings N7).

WHAT IS CHECKED
  proposal files (P<k>.md): the 4.2 template (title "# P<k>. ...", a "Статус:" line, headings 1-5 in order, optional 6),
      anchors [P<k>-§1.n] in section 1 (well formed, unique, numbered 1..n), N2 (>= 3 bullets in 4 and 5; word ratio
      pros/cons in [0,67; 1,5]), N3 (>= 1 alternative), <= 1 000 words plus at most ONE table (<= 15 data rows) or ONE
      fenced block, a caption for every block quote («ілюстративний приклад зі специфікації, а не результат роботи
      системи»).
  00-instructions.md: <= 800 words; the verbatim strings of 5.1-5.3 (REQUIRED_PHRASES).
  01-context.md: <= 900 words including the glossary; <= 25 glossary terms (bullets under "## Глосарій").
  every file: <= 50 000 characters and <= 1 500 lines; N1 evaluative stems; forbidden terms (Delphi design, author,
      institution, thesis, project paths, literature-candidate markers); internal bookkeeping IDs; typography N10.
  Track A packet: <= 8 500 words in total (instructions + context + proposal files).
  items (bank): <= 30 words, no «щоб»/«оскільки», <= 1 negation, N1, typography, at least one packet anchor that exists
      in the item's own proposal file (P8: in the scenario file), no duplicate texts, no sentinel keys in the public
      bank; anchors that no item cites are reported as warnings.
  sentinels (needs the private key): present; not the highest number of the block; cite an anchor; word count within
      the range of the block's other items; internal fields filled like the other items (N7).

WORD-COUNTING RULE (frozen in A1)
  Anchors "[P3-§1.2]" are removed; fenced code blocks (``` ... ```) are not counted; in proposal files the one allowed
  table or fenced block is not counted. A word is a maximal run of Unicode letters/digits, possibly joined by the
  apostrophe (’ or ') or a hyphen ("розв’язав", "7–9" = 2 words, "так-от" = 1). Punctuation-only tokens (dashes, «»)
  are not words. Headings, list markers' text, table cells outside the excluded table and the status line count.

TYPOGRAPHY RULE (N10), applied outside «…» quotations, inline `code` and fenced blocks
  no straight double quote; no straight apostrophe between letters; no decimal point between digits (decimal comma);
  no em dash "—" and no spaced hyphen " - " (the dash is «–»).

Usage: python scripts/delphi/lint_packet.py <packet_dir> [--bank items.json] [--scenarios p8-scenarios.json]
                                            [--key sentinels.private.json] [--track A|B|S]
Exit code 1 if any error is found.
"""
import argparse
import json
import re
import sys
from collections import namedtuple
from pathlib import Path

Finding = namedtuple("Finding", "level file line code msg")

MAX_CHARS, MAX_LINES = 50000, 1500
CAP_INSTRUCTIONS, CAP_CONTEXT, CAP_PROPOSAL, CAP_TRACK_A, CAP_P8 = 800, 900, 1000, 8500, 2000
GLOSSARY_MAX, TABLE_ROWS_MAX, ITEM_WORDS_MAX = 25, 15, 30
N2_MIN, N2_MAX = 0.67, 1.5

ANCHOR_RE = re.compile(r"\[((?:P[1-8]|X1)-§\d+(?:\.\d+)*)\]")
WORD_RE = re.compile(r"[^\W_]+(?:[’'\-][^\W_]+)*")
CAPTION = "ілюстративний приклад зі специфікації, а не результат роботи системи"

N1_STEMS = ["інноваційн", "ефективн", "унікальн", "найкращ", "оптимальн", "надійн", "зручн", "потужн", "сучасн",
            "революційн", "гарантує", "забезпечує високу", "значно", "суттєво покращ", "безсумнівно", "очевидно",
            "легко", "інтуїтивно зрозуміл"]
FORBIDDEN = ["сентинел", "sentinel", "контрольне твердження", "контрольні твердження", "пастк", "дельфі", "delphi",
             "консенсус", "гіпотез", "робоче припущення", "магістер", "дисертац", "кваліфікаційн", "дипломн", "кдпу",
             "криворіз", "харченко", "семеріков", "науковий керівник", "claude", "anthropic", "cand:", ".py", "project/",
             "docs/", "materials/", "scripts/", "my_thesis", "kharchenko", "claude.md", "flaw_kind"]
BOOKKEEPING = [r"\bD\d{1,2}\b", r"\bWP\d+[a-z]?\b", r"\bA-[A-Z]+-\d", r"\bAIP-\d", r"\bM-P?\d+\b", r"\bC-?\d{1,2}\b",
               r"\bSDD-\d", r"\bS-[A-C]\b", r"\bS-\d{2}\b", r"\bDX-\d", r"\bG[0-3]\b", r"\bT-\d+\b", r"\bV-C-\d",
               r"\bOQ-\d", r"\bPL[12]\b", r"\bP(?:0[1-9]|1[0-2])\b", r"\bRQ-D\d"]
BOOKKEEPING_RE = [re.compile(p) for p in BOOKKEEPING]

REQUIRED_PHRASES = [
    "Кожне твердження описує одне проєктне рішення. Більшість тверджень відповідає матеріалам пакета; деякі описують "
    "варіанти, яких у пакеті немає. Оцінюйте доцільність самого рішення.",
    "Наскільки доцільним є описане рішення для інтелектуальної навчальної системи з інформатики для учнів 7–9 класів?",
    "Зовсім недоцільно", "Радше недоцільно", "Ні доцільно, ні недоцільно", "Радше доцільно", "Цілком доцільно",
    "Не називайте у відповідях свою роль чи ідентифікатор",
    "поза межами моєї основної компетентності",
    "Коментар (необов’язково)", "Головний ризик", "Що змінити", "Нові твердження для оцінювання",
]
PROPOSAL_HEADINGS = ["## 1. Що пропонується", "## 2. Яку проблему це розв’язує", "## 3. Розглянуті альтернативи",
                     "## 4. Можливі переваги", "## 5. Можливі недоліки та ризики"]
OPTIONAL_HEADING = "## 6. Терміни"


# ------------------------------------------------------------------------------------------------ helpers

def _f(level, file, line, code, msg):
    return Finding(level, file, line, code, msg)


def _fenced_mask(lines):
    """True for lines inside (or delimiting) a ``` fenced block."""
    mask, inside = [], False
    for ln in lines:
        if ln.lstrip().startswith("```"):
            mask.append(True)
            inside = not inside
        else:
            mask.append(inside)
    return mask


def strip_quotes(line):
    """Replace the content of «…» quotations (nested ones included) by spaces."""
    out, depth = [], 0
    for ch in line:
        if ch == "«":
            depth += 1
            out.append(ch if depth == 1 else " ")
        elif ch == "»" and depth:
            depth -= 1
            out.append(ch if depth == 0 else " ")
        else:
            out.append(" " if depth else ch)
    return "".join(out)


def _strip_code_spans(line):
    return re.sub(r"`[^`]*`", " ", line)


def count_words(text):
    text = ANCHOR_RE.sub(" ", text)
    lines = text.split("\n")
    mask = _fenced_mask(lines)
    return sum(len(WORD_RE.findall(ln)) for ln, m in zip(lines, mask) if not m)


def _blocks(lines):
    """[(kind, start, end)] of tables (consecutive '|' lines) and fenced blocks (inclusive line indices)."""
    blocks, i = [], 0
    while i < len(lines):
        s = lines[i].lstrip()
        if s.startswith("```"):
            j = i + 1
            while j < len(lines) and not lines[j].lstrip().startswith("```"):
                j += 1
            blocks.append(("fenced", i, min(j, len(lines) - 1)))
            i = j + 1
        elif s.startswith("|"):
            j = i
            while j + 1 < len(lines) and lines[j + 1].lstrip().startswith("|"):
                j += 1
            blocks.append(("table", i, j))
            i = j + 1
        else:
            i += 1
    return blocks


def proposal_word_count(text):
    lines = text.split("\n")
    blocks = _blocks(lines)
    skip = set()
    if blocks:
        _, a, b = blocks[0]
        skip = set(range(a, b + 1))
    kept = "\n".join(ln for i, ln in enumerate(lines) if i not in skip)
    return count_words(kept)


def _sections(lines):
    """{heading_line_text: (start_index, end_index_exclusive)} for '## ' headings."""
    idx = [i for i, ln in enumerate(lines) if ln.startswith("## ")]
    out = {}
    for n, i in enumerate(idx):
        end = idx[n + 1] if n + 1 < len(idx) else len(lines)
        out[lines[i].strip()] = (i, end)
    return out


def proposal_anchors(text):
    lines = text.split("\n")
    sec = _sections(lines).get(PROPOSAL_HEADINGS[0])
    if not sec:
        return []
    found = []
    for ln in lines[sec[0] + 1:sec[1]]:
        found += ANCHOR_RE.findall(ln)
    return found


def _bullets(lines):
    return [ln for ln in lines if ln.lstrip().startswith("- ")]


# ------------------------------------------------------------------------------------------------ language

def lint_text(name, text, check_size=False):
    out = []
    lines = text.split("\n")
    if check_size:
        if len(text) > MAX_CHARS or len(text.splitlines()) > MAX_LINES:
            out.append(_f("error", name, 0, "size", f"{len(text)} characters / {len(text.splitlines())} lines "
                                                      f"(limit {MAX_CHARS} / {MAX_LINES})"))
    mask = _fenced_mask(lines)
    for no, (ln, fenced) in enumerate(zip(lines, mask), start=1):
        if fenced:
            continue
        plain = ANCHOR_RE.sub(" ", _strip_code_spans(ln))
        low = plain.lower()
        for stem in N1_STEMS:
            if re.search(r"(?<![^\W\d_])" + re.escape(stem), low):
                out.append(_f("error", name, no, "n1", f"evaluative stem «{stem}»"))
        for term in FORBIDDEN:
            if term in low:
                out.append(_f("error", name, no, "forbidden", f"forbidden term «{term}»"))
        for rx in BOOKKEEPING_RE:
            m = rx.search(plain)
            if m:
                out.append(_f("error", name, no, "bookkeeping", f"internal ID «{m.group(0)}»"))
        typo = strip_quotes(plain)
        if '"' in typo:
            out.append(_f("error", name, no, "quotes", "straight double quote; use «…»"))
        if re.search(r"[^\W\d_]'[^\W\d_]", typo):
            out.append(_f("error", name, no, "apostrophe", "straight apostrophe; use ’"))
        if re.search(r"(?<![\w.§])\d+\.\d+(?![.\d])", typo):
            out.append(_f("error", name, no, "decimal", "decimal point; use a decimal comma"))
        if "—" in typo or re.search(r"\S - ", typo):
            out.append(_f("error", name, no, "dash", "use the dash «–»"))
    return out


# ------------------------------------------------------------------------------------------------ files

def lint_proposal(name, text):
    out = lint_text(name, text, check_size=True)
    m = re.fullmatch(r"P([1-8])\.md", Path(name).name)
    k = m.group(1) if m else "?"
    lines = text.split("\n")
    nonempty = [ln for ln in lines if ln.strip()]
    if not nonempty or not re.match(rf"^# P{k}\. \S", nonempty[0]):
        out.append(_f("error", name, 1, "headings", f"the first line must be '# P{k}. <назва>'"))
    if not any(ln.startswith("Статус: ") for ln in nonempty[:4]):
        out.append(_f("error", name, 2, "status", "a 'Статус: ...' line is required under the title"))
    h2 = [ln.strip() for ln in lines if ln.startswith("## ")]
    expected = PROPOSAL_HEADINGS + ([OPTIONAL_HEADING] if OPTIONAL_HEADING in h2 else [])
    if h2 != expected:
        out.append(_f("error", name, 0, "headings", f"headings {h2} differ from the template {expected}"))
    secs = _sections(lines)
    anchors = proposal_anchors(text)
    want = [f"P{k}-§1.{i}" for i in range(1, len(anchors) + 1)]
    if not anchors or anchors != want:
        out.append(_f("error", name, 0, "anchors", f"section 1 anchors {anchors} must be {want or ['P'+k+'-§1.1', '...']}"))

    def sec_lines(h):
        s = secs.get(h)
        return lines[s[0] + 1:s[1]] if s else []
    pros, cons = sec_lines(PROPOSAL_HEADINGS[3]), sec_lines(PROPOSAL_HEADINGS[4])
    if len(_bullets(pros)) < 3 or len(_bullets(cons)) < 3:
        out.append(_f("error", name, 0, "n2-bullets", "sections 4 and 5 need at least 3 bullets each"))
    wp, wc = count_words("\n".join(_bullets(pros))), count_words("\n".join(_bullets(cons)))
    if wp and wc and not (N2_MIN <= wp / wc <= N2_MAX):
        out.append(_f("error", name, 0, "n2-ratio", f"pros/cons word ratio {wp}/{wc} = {wp / wc:.2f} outside [0,67; 1,5]"))
    if not _bullets(sec_lines(PROPOSAL_HEADINGS[2])):
        out.append(_f("error", name, 0, "n3", "section 3 needs at least one alternative (bullet)"))
    blocks = _blocks(lines)
    if len(blocks) > 1:
        out.append(_f("error", name, blocks[1][1] + 1, "one-table", "at most one table or one fenced block per proposal"))
    for kind, a, b in blocks:
        if kind == "table":
            rows = [ln for ln in lines[a:b + 1] if not re.match(r"^\s*\|[\s:|-]+\|\s*$", ln)]
            if len(rows) - 1 > TABLE_ROWS_MAX:
                out.append(_f("error", name, a + 1, "table-rows", f"table has {len(rows) - 1} data rows (max {TABLE_ROWS_MAX})"))
    words = proposal_word_count(text)
    if words > CAP_PROPOSAL:
        out.append(_f("error", name, 0, "words", f"{words} words (max {CAP_PROPOSAL} outside the one table)"))
    i = 0
    while i < len(lines):
        if lines[i].startswith(">"):
            j = i
            while j + 1 < len(lines) and lines[j + 1].startswith(">"):
                j += 1
            window = " ".join(lines[i:j + 5]).lower()
            if CAPTION not in window:
                out.append(_f("error", name, i + 1, "caption", "a block quote needs the caption «" + CAPTION + "»"))
            i = j + 1
        else:
            i += 1
    return out


def lint_instructions(name, text):
    out = lint_text(name, text, check_size=True)
    for ph in REQUIRED_PHRASES:
        if ph not in text:
            out.append(_f("error", name, 0, "required-phrase", f"missing verbatim text: «{ph[:60]}…»"))
    w = count_words(text)
    if w > CAP_INSTRUCTIONS:
        out.append(_f("error", name, 0, "words", f"{w} words (max {CAP_INSTRUCTIONS})"))
    return out


def glossary_terms(text):
    lines = text.split("\n")
    s = _sections(lines).get("## Глосарій")
    return _bullets(lines[s[0] + 1:s[1]]) if s else []


def lint_context(name, text, cap=CAP_CONTEXT):
    out = lint_text(name, text, check_size=True)
    n = len(glossary_terms(text))
    if n > GLOSSARY_MAX:
        out.append(_f("error", name, 0, "glossary", f"{n} glossary terms (max {GLOSSARY_MAX})"))
    w = count_words(text)
    if w > cap:
        out.append(_f("error", name, 0, "words", f"{w} words (max {cap})"))
    return out


# ------------------------------------------------------------------------------------------------ items

def _tokens(text):
    return [t.lower() for t in WORD_RE.findall(text)]


def lint_items(bank, anchors_by_proposal):
    out, cited, seen = [], set(), {}
    for p in bank.get("proposals", []):
        pid = p.get("proposal_id")
        for it in p.get("items", []):
            iid = it.get("item_id")
            label = f"items:{iid}"
            for key in ("sentinel", "flaw_kind"):
                if key in it:
                    out.append(_f("error", label, 0, "sentinel-marker", f"public bank item carries '{key}'"))
            text = it.get("text", "")
            if count_words(text) > ITEM_WORDS_MAX:
                out.append(_f("error", label, 0, "item-length", f"{count_words(text)} words (max {ITEM_WORDS_MAX})"))
            toks = _tokens(text)
            if "щоб" in toks or "оскільки" in toks:
                out.append(_f("error", label, 0, "item-justification", "no «щоб»/«оскільки» inside an item (I3)"))
            if sum(t in ("не", "ні", "ані") for t in toks) > 1:
                out.append(_f("error", label, 0, "item-negation", "at most one negation (I4)"))
            out += [f._replace(file=label) for f in lint_text(label, text)]
            norm = " ".join(toks)
            if norm in seen:
                out.append(_f("error", label, 0, "item-duplicate", f"same text as {seen[norm]}"))
            seen[norm] = iid
            refs = it.get("packet_refs") or []
            valid = anchors_by_proposal.get(pid, [])
            if not refs:
                out.append(_f("error", label, 0, "item-anchor", "no packet anchor (I6, N7)"))
            for r in refs:
                if not r.startswith(f"{pid}-") or r not in valid:
                    out.append(_f("error", label, 0, "item-anchor", f"anchor {r} does not exist in {pid}"))
                cited.add(r)
    for pid, anchors in sorted(anchors_by_proposal.items()):
        for a in anchors:
            if a not in cited:
                out.append(_f("warning", pid, 0, "uncited-anchor", f"anchor {a} is not cited by any item"))
    return out


def _num(iid):
    m = re.fullmatch(r"P[1-8]\.(\d+)", iid)
    return int(m.group(1)) if m else None


def check_sentinels(bank, key):
    out = []
    items = {it["item_id"]: (p, it) for p in bank["proposals"] for it in p.get("items", [])}
    sent_ids = {s["item_id"] for s in key.get("sentinels", [])}
    for s in key.get("sentinels", []):
        sid = s["item_id"]
        if sid not in items:
            out.append(_f("error", "key", 0, "sentinel-missing", f"{sid} is not in the bank"))
            continue
        p, it = items[sid]
        others = [o for o in p["items"] if o["item_id"] not in sent_ids]
        nums = [_num(o["item_id"]) for o in p["items"] if _num(o["item_id"]) is not None]
        if nums and _num(sid) == max(nums):
            out.append(_f("error", "key", 0, "sentinel-position", f"{sid} has the highest number of its block"))
        if not it.get("packet_refs"):
            out.append(_f("error", "key", 0, "sentinel-anchor", f"{sid} cites no anchor"))
        if others:
            lens = [count_words(o["text"]) for o in others]
            w = count_words(it["text"])
            if not (min(lens) <= w <= max(lens)):
                out.append(_f("error", "key", 0, "sentinel-length", f"{sid}: {w} words outside {min(lens)}..{max(lens)}"))
            for fld in ("claims", "spec_ids"):
                if all(o.get(fld) for o in others) and not it.get(fld):
                    out.append(_f("error", "key", 0, "sentinel-internal", f"{sid}: empty '{fld}' unlike the other items"))
    return out


# ------------------------------------------------------------------------------------------------ packet dir

def scenario_anchors(scenarios):
    return [x["anchor"] for x in scenarios.get("scenarios", []) + scenarios.get("screens", [])]


def lint_packet_dir(packet_dir, bank=None, track="A", scenarios=None, key=None):
    d = Path(packet_dir)
    out, anchors, total = [], {}, 0
    for f in sorted(d.iterdir()):
        if f.is_dir():
            if f.name not in ("P8-img", "img"):
                out.append(_f("error", f.name, 0, "files", "unexpected directory in the packet"))
            continue
        if f.suffix != ".md":
            out.append(_f("error", f.name, 0, "files", "unexpected file in the packet"))
            continue
        raw = f.read_bytes()
        if raw.startswith(b"\xef\xbb\xbf") or b"\r\n" in raw:
            out.append(_f("error", f.name, 0, "encoding", "UTF-8 without BOM and LF line endings required"))
        text = raw.decode("utf-8").lstrip("﻿")
        if f.name == "00-instructions.md":
            out += lint_instructions(f.name, text)
            total += count_words(text)
        elif f.name == "01-context.md":
            out += lint_context(f.name, text)
            total += count_words(text)
        elif re.fullmatch(r"P[1-7]\.md", f.name):
            out += lint_proposal(f.name, text)
            anchors[f.stem] = proposal_anchors(text)
            total += proposal_word_count(text)
        else:
            out += lint_text(f.name, text, check_size=True)
            if f.name == "X1.md":  # S0 smoke proposal: its anchors resolve the smoke item (not a template check)
                anchors["X1"] = proposal_anchors(text)
    if track == "A" and total > CAP_TRACK_A:
        out.append(_f("error", "packet", 0, "words", f"Track A packet has {total} words (max {CAP_TRACK_A})"))
    if bank is not None:
        sub = {"proposals": [p for p in bank["proposals"] if p.get("track", "A") == track]}
        if track == "B" and scenarios is not None and not (d / "P8.md").exists():
            anchors["P8"] = scenario_anchors(scenarios)
        out += lint_items(sub, {k: v for k, v in anchors.items() if any(p["proposal_id"] == k for p in sub["proposals"])})
    if key is not None and bank is not None:
        out += check_sentinels(bank, key)
    return out, total


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("packet_dir")
    ap.add_argument("--bank")
    ap.add_argument("--scenarios")
    ap.add_argument("--key")
    ap.add_argument("--track", default="A", choices=["A", "B", "S"])
    a = ap.parse_args(argv)
    load = lambda p: json.loads(Path(p).read_text(encoding="utf-8")) if p else None  # noqa: E731
    findings, total = lint_packet_dir(a.packet_dir, load(a.bank), a.track, load(a.scenarios), load(a.key))
    for f in findings:
        print(f"{f.level.upper():7} {f.file}:{f.line} [{f.code}] {f.msg}")
    errors = sum(f.level == "error" for f in findings)
    print(f"words (track total): {total}; errors: {errors}; warnings: {len(findings) - errors}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
