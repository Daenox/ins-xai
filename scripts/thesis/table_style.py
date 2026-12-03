"""Restyle the hand-written table and figure blocks of the thesis (author items 11, 13, 18; D56, D57).

Usage:
  python scripts/thesis/table_style.py [--root my_thesis] [--dirs chapters appendices]
                                       [--write] [--check] [--diff out.diff] [--report out.txt]

Task T7 of docs/plans/2026-12-02-author-revisions.md. Without --write nothing is changed (dry run: the report,
and the unified diff when --diff is given). Only `<root>/chapters/**` and `<root>/appendices/**` are read;
`generated/**` belongs to the generators.

What it does (format only; wording, numbers and citations inside tables are never touched):
  * a `table` float with one `tabular` becomes an in-text `longtable` with the same column spec: caption and label
    in the first head (`\\caption{..}\\label{..}\\\\ \\hline <head> \\endfirsthead`), the head row repeated after
    `\\tablecontinued{<ncols>}` in `\\endhead`; text after the tabular (notes) stays after the longtable;
    `\\centering`, `\\setlength{\\tabcolsep}{..}` and `\\kdpuapptextfont` lines of the float are dropped;
  * the head row cells of every longtable it converts or finds (first head and `\\endhead`) become `\\thd{..}`;
    in a `\\multicolumn` cell the text argument is wrapped;
  * local `\\tabcolsep` settings are removed: `{\\setlength{\\tabcolsep}{3pt}` before a longtable with the `}` after
    it, or `\\begingroup\\setlength{\\tabcolsep}{4pt}` with the `\\endgroup` after it (D57: 2 pt is set in the sty);
  * `figure` floats get the placement `[htb]` (D56) and a `\\centering` line.

What it will NOT do: a block it cannot convert safely is flagged in the report and left byte-for-byte untouched:
  cline, two-row-head, no-head-row, multiple-tabular, worksheet (И.7), no-tabular, tabularx, no-caption, no-label,
  caption-after, unknown-preamble, comment-in-head, head-colcount, unsupported-head-cell, no-head, no-endhead,
  no-tablecontinued, bare-tabular, tabcolsep-wrapper, tabcolsep-left.
Applying it twice changes nothing (idempotent). Exit code 0; with --check 1 if a run would still change something.
"""
import argparse
import difflib
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DEFAULT_DIRS = ("chapters", "appendices")
# the И.7 worksheet (app-lessons) is a printed form with several tabulars, empty cells and \cline: never converted
WORKSHEET_LABELS = {"tab:lessons-ai-sheet"}

FIG_PLACEMENT = "[htb]"


@dataclass
class Flag:
    line: int
    code: str
    label: str | None
    msg: str
    file: str = ""


@dataclass
class Result:
    text: str
    flags: list = field(default_factory=list)
    notes: list = field(default_factory=list)
    changes: list = field(default_factory=list)
    original: str = ""


# ---------------------------------------------------------------------------------------------- scanning helpers

def _has_unescaped_percent(s):
    i = 0
    while i < len(s):
        if s[i] == "\\":
            i += 2
            continue
        if s[i] == "%":
            return True
        i += 1
    return False


def split_comment(line):
    """(code, comment) of one line; the comment starts at the first unescaped %."""
    i = 0
    while i < len(line):
        if line[i] == "\\":
            i += 2
            continue
        if line[i] == "%":
            return line[:i], line[i:]
        i += 1
    return line, ""


def in_comment(s, i):
    return _has_unescaped_percent(s[s.rfind("\n", 0, i) + 1:i])


def read_group(s, i):
    """s[i] == '{': index just after the matching '}' (escapes skipped); -1 if unbalanced."""
    assert s[i] == "{"
    depth = 0
    j = i
    while j < len(s):
        c = s[j]
        if c == "\\":
            j += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return j + 1
        j += 1
    return -1


def find_cmd(s, cmd, start=0):
    """Index of the first occurrence of `cmd` (not part of a longer control word, not in a comment) or -1."""
    pat = re.compile(re.escape(cmd) + r"(?![A-Za-z])")
    for m in pat.finditer(s, start):
        if not in_comment(s, m.start()):
            return m.start()
    return -1


def find_row_end(s, start):
    """Index of the row-ending `\\\\` at brace depth 0 (comments skipped) or -1."""
    depth = 0
    i = start
    while i < len(s):
        c = s[i]
        if c == "\\":
            if s[i + 1:i + 2] == "\\" and depth == 0:
                return i
            i += 2
            continue
        if c == "%":
            nl = s.find("\n", i)
            if nl < 0:
                return -1
            i = nl
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
        i += 1
    return -1


def split_cells(row):
    cells, depth, last, i = [], 0, 0, 0
    while i < len(row):
        c = row[i]
        if c == "\\":
            i += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
        elif c == "&" and depth == 0:
            cells.append(row[last:i])
            last = i + 1
        i += 1
    cells.append(row[last:])
    return cells


def count_columns(spec):
    """Number of columns of a tabular/longtable column spec (`*{n}{..}`, `>{..}`, `@{..}`, p{..} handled)."""
    n, i = 0, 0
    while i < len(spec):
        c = spec[i]
        if c in "lcrX":
            n += 1
            i += 1
        elif c in "pmb":
            n += 1
            i += 1
            while i < len(spec) and spec[i].isspace():
                i += 1
            if i < len(spec) and spec[i] == "{":
                i = read_group(spec, i)
        elif c in "><@!":
            i += 1
            while i < len(spec) and spec[i].isspace():
                i += 1
            if i < len(spec) and spec[i] == "{":
                i = read_group(spec, i)
        elif c == "*":
            i += 1
            j = read_group(spec, i)
            reps = int(spec[i + 1:j - 1].strip())
            k = read_group(spec, j)
            n += reps * count_columns(spec[j + 1:k - 1])
            i = k
        else:
            i += 1
        if i < 0:
            raise ValueError("unbalanced column spec")
    return n


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


# ---------------------------------------------------------------------------------------------- head rows

class Unsupported(Exception):
    def __init__(self, code, msg):
        super().__init__(msg)
        self.code, self.msg = code, msg


_MC = re.compile(r"\\multicolumn\s*\{")


def _multicolumn_parts(core):
    """For a cell `\\multicolumn{n}{spec}{text}`: (n, text_group_start, text_group_end) else None."""
    m = _MC.match(core)
    if not m:
        return None
    a = m.end() - 1
    b = read_group(core, a)
    if b < 0:
        return None
    n_txt = core[a + 1:b - 1].strip()
    j = b
    for step in range(2):        # the column-spec group, then the text group
        while j < len(core) and core[j].isspace():
            j += 1
        if j >= len(core) or core[j] != "{":
            return None
        c = read_group(core, j)
        if c < 0:
            return None
        if step == 0:
            j = c
    if core[c:].strip():
        return None
    try:
        n = int(n_txt)
    except ValueError:
        return None
    return n, j, c


def cell_span(cell):
    core = cell.strip()
    if core.startswith("\\multicolumn"):
        parts = _multicolumn_parts(core)
        if parts is None:
            raise Unsupported("unsupported-head-cell", f"cannot parse head cell {core[:40]!r}")
        return parts[0]
    return 1


def _wrap_text(text):
    core = text.strip()
    if not core:
        return text
    if core.startswith("\\thd{") and read_group(core, 4) == len(core):
        return text
    lead = text[:len(text) - len(text.lstrip())]
    trail = text[len(text.rstrip()):]
    return f"{lead}\\thd{{{core}}}{trail}"


def wrap_cell(cell):
    core = cell.strip()
    if not core:
        return cell
    lead = cell[:len(cell) - len(cell.lstrip())]
    trail = cell[len(cell.rstrip()):]
    if core.startswith("\\multicolumn"):
        parts = _multicolumn_parts(core)
        if parts is None:
            raise Unsupported("unsupported-head-cell", f"cannot parse head cell {core[:40]!r}")
        _, j, c = parts
        return lead + core[:j + 1] + _wrap_text(core[j + 1:c - 1]) + "}" + trail
    return lead + _wrap_text(core) + trail


_HLINE = re.compile(r"\\hline(?![A-Za-z])")


@dataclass
class Head:
    row_start: int      # index in the segment: first char after the opening \hline
    row_end: int        # index of the row-ending \\
    after: int          # index just after the \hline that closes the head row
    new_row: str        # head row text with \thd cells


def parse_head(seg, ncols, base=0):
    """Locate and rewrite the head row of `seg` (starting at the opening \\hline). Raises Unsupported."""
    m = re.match(r"(?:\s|%[^\n]*)*\\hline(?![A-Za-z])", seg[base:])   # a `% TT:` marker may follow the caption row
    if not m:
        raise Unsupported("no-head-row", "no \\hline before the first row")
    row_start = base + m.end()
    end = find_row_end(seg, row_start)
    if end < 0:
        raise Unsupported("no-head-row", "the first row is not terminated by \\\\")
    raw = seg[row_start:end]
    if _has_unescaped_percent(raw):
        raise Unsupported("comment-in-head", "a % comment inside the head row")
    cells = split_cells(raw)
    if all(not c.strip() for c in cells):
        raise Unsupported("no-head-row", "the first row is empty")
    spans = [cell_span(c) for c in cells]
    if ncols > 1 and len(cells) == 1 and spans[0] == ncols:
        raise Unsupported("no-head-row", "the first row is one cell spanning all columns (a title, not a head)")
    if any(1 < s < ncols for s in spans):
        raise Unsupported("two-row-head", "the head row has a \\multicolumn over part of the columns (grouped head)")
    if sum(spans) != ncols:
        raise Unsupported("head-colcount", f"head row has {sum(spans)} columns, the column spec {ncols}")
    j = end + 2
    mm = re.match(r"\[[^\]]*\]", seg[j:])
    if mm:
        j += mm.end()
    m2 = re.match(r"(?:\s|%[^\n]*)*\\hline(?![A-Za-z])", seg[j:])
    if not m2:
        raise Unsupported("two-row-head", "the head row is not followed by \\hline (a second head row, or \\cline)")
    new_row = "&".join(wrap_cell(c) for c in cells)
    return Head(row_start, end, j + m2.end(), new_row)


# ---------------------------------------------------------------------------------------------- blocks

_BEGIN = re.compile(r"\\begin\{(table|figure|longtable|tabular|tabularx)\}")


def find_blocks(text):
    """Top-level (kind, start, end) of table, figure, longtable and bare tabular environments, comments skipped."""
    out, pos = [], 0
    while True:
        m = _BEGIN.search(text, pos)
        if not m:
            return out
        if in_comment(text, m.start()):
            pos = m.end()
            continue
        kind = m.group(1)
        end_tok = f"\\end{{{kind}}}"
        e = text.find(end_tok, m.end())
        if e < 0:
            raise ValueError(f"unclosed \\begin{{{kind}}} at line {line_of(text, m.start())}")
        out.append((kind, m.start(), e + len(end_tok)))
        pos = e + len(end_tok)


def _label(s):
    m = re.search(r"\\label\{([^}]*)\}", s)
    return m.group(1) if m else None


def _flag(line, code, label, msg):
    return Flag(line, code, label, msg)


def _caption_block(pre):
    """(caption_start, label_end, label) of `\\caption..` followed by `\\label{..}`; raises Unsupported."""
    cs = find_cmd(pre, "\\caption")
    if cs < 0:
        raise Unsupported("no-caption", "no \\caption before the tabular")
    j = cs + len("\\caption")
    if pre[j:j + 1] == "[":
        j = pre.index("]", j) + 1
    if pre[j:j + 1] != "{":
        raise Unsupported("no-caption", "cannot parse \\caption")
    j = read_group(pre, j)
    m = re.match(r"(?:[ \t]*(?:%[^\n]*)?\n)?[ \t]*\\label\{([^}]*)\}", pre[j:])
    if not m:
        raise Unsupported("no-label", "\\label does not directly follow \\caption")
    return cs, j + m.end(), m.group(1)


_TABCOLSEP_SET = re.compile(r"\\setlength\{\\tabcolsep\}\{[^}]*\}")


def convert_table(block, line, notes):
    """Rewrite a `table` float as a longtable. Returns (new_text, change_text). Raises Unsupported."""
    m = re.match(r"\\begin\{table\}(\[[^\]]*\])?", block)
    inner = block[m.end():-len("\\end{table}")]
    label = _label(inner)
    if label in WORKSHEET_LABELS:
        raise Unsupported("worksheet", "printed worksheet form (И.7): several tabulars, empty cells, \\cline")
    if find_cmd(inner, "\\begin{tabularx}") >= 0:
        raise Unsupported("tabularx", "tabularx has X columns that a longtable cannot take")
    tabs = [x.start() for x in re.finditer(r"\\begin\{tabular\}", inner) if not in_comment(inner, x.start())]
    if len(tabs) > 1:
        raise Unsupported("multiple-tabular", f"{len(tabs)} tabulars in one float")
    if not tabs:
        raise Unsupported("no-tabular", "a table float without a tabular")
    if find_cmd(inner, "\\cline") >= 0:
        raise Unsupported("cline", "\\cline in the table (the head or the body needs a human decision)")
    t0 = tabs[0]
    te = inner.find("\\end{tabular}", t0)
    sp = t0 + len("\\begin{tabular}")
    while inner[sp].isspace():
        sp += 1
    if inner[sp] == "[":
        sp = inner.index("]", sp) + 1
    sg = read_group(inner, sp)
    spec = inner[sp + 1:sg - 1]
    pre, body, post = inner[:t0], inner[sg:te], inner[te + len("\\end{tabular}"):]
    if find_cmd(post, "\\caption") >= 0:
        raise Unsupported("caption-after", "\\caption after the tabular")
    cs, le, label = _caption_block(pre)
    keep = []
    after_label = pre[le:]
    nl = after_label.find("\n")
    other_lines = pre[:cs].split("\n") + (after_label[nl + 1:].split("\n") if nl >= 0 else [])
    for ln in other_lines:
        code, comment = split_comment(ln)
        c = code.strip()
        if not c:
            if comment.strip():
                keep.append(ln.strip())
            continue
        if c == "\\centering" or _TABCOLSEP_SET.fullmatch(c):
            if comment.strip().startswith(("% src", "% TT")):
                keep.append(comment.strip())
            continue
        if c == "\\kdpuapptextfont":
            notes.append(f"{label}: dropped \\kdpuapptextfont (a float resets the font; a longtable in the text does not)")
            if comment.strip().startswith(("% src", "% TT")):
                keep.append(comment.strip())
            continue
        raise Unsupported("unknown-preamble", f"unknown line before the tabular: {c[:50]!r}")
    cap_line_end = pre.find("\n", le)
    rest_of_label_line = pre[le:cap_line_end] if cap_line_end >= 0 else pre[le:]
    if rest_of_label_line.strip() and not rest_of_label_line.strip().startswith("%"):
        raise Unsupported("unknown-preamble", "text after \\label on the same line")
    ncols = count_columns(spec)
    head = parse_head(body, ncols)
    head_part = body[:head.row_start] + head.new_row + body[head.row_end:head.after]
    head_block = head_part.strip()
    rest = body[head.after:]
    mc = re.match(r"[ \t]*(%[^\n]*)?", rest)
    first_comment = mc.group(1) or ""
    rest = rest[mc.end():]
    if rest.startswith("\n"):
        rest = rest[1:]
    caption_text = pre[cs:le]
    out = []
    out.extend(keep)
    out.append(f"\\begin{{longtable}}{{{spec}}}")
    out.append(f"  {caption_text}\\\\{rest_of_label_line}")
    out.append(f"  {head_block}" + (f" {first_comment}" if first_comment else ""))
    out.append("  \\endfirsthead")
    out.append(f"  \\tablecontinued{{{ncols}}}")
    out.append(f"  {head_block}")
    out.append("  \\endhead")
    body_rest = rest.rstrip()
    if body_rest:
        out.append(body_rest)
    out.append("\\end{longtable}")
    text = "\n".join(out)
    tail = post.strip("\n")
    if tail.strip():
        text += "\n\n" + "\n".join(re.sub(r"^  ", "", ln) for ln in tail.split("\n")).strip("\n")
        notes.append(f"{label}: text after the tabular moved after the longtable; check the paragraph indent")
    return text, f"table {label} -> longtable ({ncols} columns)"


def convert_longtable(block, notes):
    """Wrap the head cells of an existing longtable in \\thd. Returns (new_text, change|None). Raises Unsupported."""
    m = re.match(r"\\begin\{longtable\}\s*(\[[^\]]*\])?\s*\{", block)
    if not m:
        raise Unsupported("no-head", "cannot parse the longtable column spec")
    sg = read_group(block, m.end() - 1)
    spec = block[m.end():sg - 1]
    ncols = count_columns(spec)
    body_end = block.rfind("\\end{longtable}")
    body = block[sg:body_end]
    label = _label(body)
    ef = find_cmd(body, "\\endfirsthead")
    if ef < 0:
        raise Unsupported("no-head", "longtable without \\endfirsthead")
    eh = find_cmd(body, "\\endhead", ef)
    if eh < 0:
        raise Unsupported("no-endhead", "longtable without \\endhead")
    seg1, seg2 = body[:ef], body[ef + len("\\endfirsthead"):eh]
    # first head: caption row, then the head row
    cs = find_cmd(seg1, "\\caption")
    if cs < 0:
        raise Unsupported("no-caption", "longtable without \\caption in the first head")
    j = seg1.find("\\\\", cs)
    h1_base = j + 2 if j >= 0 else 0
    # second head: \tablecontinued{n}
    k = find_cmd(seg2, "\\tablecontinued")
    if k < 0:
        raise Unsupported("no-tablecontinued", "\\endhead without \\tablecontinued")
    mk = re.match(r"\\tablecontinued\{(\d+)\}", seg2[k:])
    if not mk:
        raise Unsupported("no-tablecontinued", "cannot parse \\tablecontinued")
    if int(mk.group(1)) != ncols:
        raise Unsupported("head-colcount", f"\\tablecontinued{{{mk.group(1)}}} but the column spec has {ncols} columns")
    h2_base = k + mk.end()
    h1 = parse_head(seg1, ncols, h1_base)
    leftover = re.sub(r"%[^\n]*", "", seg1[h1.after:]).strip()
    if leftover:
        raise Unsupported("two-row-head", f"text between the head row and \\endfirsthead: {leftover[:40]!r}")
    h2 = parse_head(seg2, ncols, h2_base)
    leftover = re.sub(r"%[^\n]*", "", seg2[h2.after:]).strip()
    if leftover:
        raise Unsupported("two-row-head", f"text between the repeated head row and \\endhead: {leftover[:40]!r}")
    new1 = seg1[:h1.row_start] + h1.new_row + seg1[h1.row_end:]
    new2 = seg2[:h2.row_start] + h2.new_row + seg2[h2.row_end:]
    new_body = new1 + "\\endfirsthead" + new2 + body[eh:]
    new_block = block[:sg] + new_body + block[body_end:]
    return new_block, (f"longtable {label}: head cells -> \\thd" if new_block != block else None)


def convert_figure(block):
    m = re.match(r"\\begin\{figure\}(\[[^\]]*\])?", block)
    rest = block[m.end():]
    changes = []
    if (m.group(1) or "") != FIG_PLACEMENT:
        changes.append(f"placement {m.group(1) or '(none)'} -> {FIG_PLACEMENT}")
    has_centering = any(re.match(r"\s*\\centering(?![A-Za-z])", split_comment(ln)[0])
                        for ln in rest.split("\n"))
    if not has_centering:
        rest = "\n  \\centering" + rest
        changes.append("added \\centering")
    return f"\\begin{{figure}}{FIG_PLACEMENT}" + rest, changes


_WRAP_BEFORE = re.compile(r"(?:^|\n)([ \t]*(?:\{|\\begingroup)[ \t]*\\setlength\{\\tabcolsep\}\{[^}]*\}[ \t]*\n[ \t]*)\Z")


def convert(text, name=""):
    """Restyle all table and figure blocks of one file's text. Returns a Result (text, flags, notes, changes)."""
    res = Result(text, original=text)
    out, pos = [], 0
    handled = []        # spans of blocks, to find tabcolsep settings outside them
    for kind, s, e in find_blocks(text):
        line = line_of(text, s)
        block = text[s:e]
        if kind in ("tabular", "tabularx"):
            res.flags.append(_flag(line, "bare-tabular", None, f"{kind} outside a table or longtable (not converted)"))
            handled.append((s, e))
            continue
        if kind == "figure":
            new, changes = convert_figure(block)
            if new != block:
                out.append(text[pos:s])
                out.append(new)
                pos = e
                res.changes.append(f"{name}:{line}: figure {_label(block)}: " + "; ".join(changes))
            handled.append((s, e))
            continue
        if kind == "table":
            try:
                new, change = convert_table(block, line, res.notes)
            except Unsupported as ex:
                res.flags.append(_flag(line, ex.code, _label(block), ex.msg))
            else:
                out.append(text[pos:s])
                out.append(new)
                pos = e
                res.changes.append(f"{name}:{line}: {change}")
            handled.append((s, e))
            continue
        # longtable, with an optional tabcolsep wrapper around it
        bs, be = s, e
        wrap_kind = None
        mw = _WRAP_BEFORE.search(text[pos:s])
        if mw:
            wrap_kind = "brace" if mw.group(1).lstrip().startswith("{") else "group"
            bs = pos + mw.start(1)
            if wrap_kind == "brace":
                if text[e:e + 1] == "}":
                    be = e + 1
                else:
                    wrap_kind = None
                    res.flags.append(_flag(line, "tabcolsep-wrapper", _label(block),
                                           "`{\\setlength{\\tabcolsep}..` before the longtable without `}` right after it"))
            else:
                mg = re.match(r"\s*\\endgroup", text[e:])
                if mg:
                    be = e + mg.end()
                else:
                    wrap_kind = None
                    res.flags.append(_flag(line, "tabcolsep-wrapper", _label(block),
                                           "\\begingroup\\setlength{\\tabcolsep}.. without \\endgroup after the longtable"))
            if wrap_kind is None:
                bs = s
        try:
            new, change = convert_longtable(block, res.notes)
        except Unsupported as ex:
            res.flags.append(_flag(line, ex.code, _label(block), ex.msg))
            handled.append((bs, be))
            continue
        if wrap_kind or change:
            out.append(text[pos:bs])
            out.append(new)
            pos = be
            what = []
            if change:
                what.append(change)
            if wrap_kind:
                what.append("removed local \\tabcolsep")
            res.changes.append(f"{name}:{line}: " + "; ".join(what))
        handled.append((bs, be))
    out.append(text[pos:])
    new_text = "".join(out)
    # a brace/group wrapper removed leaves a blank-free join: the longtable line directly follows the previous text
    res.text = new_text
    # tabcolsep assignments outside every handled block are left alone: report them
    for m in re.finditer(r"\\setlength\{\\tabcolsep\}|\\tabcolsep\s*=|\\addtolength\{\\tabcolsep\}", text):
        if in_comment(text, m.start()):
            continue
        if any(a <= m.start() < b for a, b in handled):
            continue
        res.flags.append(_flag(line_of(text, m.start()), "tabcolsep-left", None,
                               "a \\tabcolsep setting outside any table block (remove by hand)"))
    # tabcolsep settings inside flagged blocks stay with the block; nothing else to do
    res.flags.sort(key=lambda f: f.line)
    return res


# ---------------------------------------------------------------------------------------------- files, CLI

def process_tree(root, write=False, dirs=DEFAULT_DIRS):
    """{path: Result} for every .tex file under root/<dirs>; files are rewritten only with write=True."""
    root = Path(root)
    results = {}
    for d in dirs:
        for path in sorted((root / d).rglob("*.tex")):
            raw = path.read_bytes().decode("utf-8")
            crlf = "\r\n" in raw
            text = raw.replace("\r\n", "\n")
            rel = path.relative_to(root).as_posix()
            res = convert(text, rel)
            for f in res.flags:
                f.file = rel
            results[path] = res
            if write and res.text != text:
                data = res.text.replace("\n", "\r\n") if crlf else res.text
                path.write_bytes(data.encode("utf-8"))
    return results


def format_report(root, results):
    root = Path(root)
    lines = []
    n_changed = sum(1 for r in results.values() if r.text != r.original)
    for path, r in results.items():
        for c in r.changes:
            lines.append("CHANGE " + c)
    for path, r in results.items():
        for n in r.notes:
            lines.append(f"NOTE   {path.relative_to(root).as_posix()}: {n}")
    for path, r in results.items():
        for f in r.flags:
            lines.append(f"FLAG   {f.file}:{f.line} [{f.code}] {f.label or '-'}: {f.msg}")
    nfl = sum(len(r.flags) for r in results.values())
    nch = sum(len(r.changes) for r in results.values())
    lines.append(f"{nch} blocks changed in {n_changed} files, {nfl} blocks flagged for a human")
    return "\n".join(lines)


def unified_diff(results, root):
    root = Path(root)
    chunks = []
    for path, r in results.items():
        orig = r.original
        if orig == r.text:
            continue
        rel = path.relative_to(root).as_posix()
        chunks.extend(difflib.unified_diff(orig.splitlines(keepends=True), r.text.splitlines(keepends=True),
                                           f"a/{rel}", f"b/{rel}"))
    return "".join(chunks)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(REPO / "my_thesis"))
    ap.add_argument("--dirs", nargs="+", default=list(DEFAULT_DIRS))
    ap.add_argument("--write", action="store_true", help="rewrite the files (default: dry run)")
    ap.add_argument("--check", action="store_true", help="exit 1 if a run would still change something")
    ap.add_argument("--diff", help="write a unified diff of the changes to this file")
    ap.add_argument("--report", help="also write the report to this file")
    a = ap.parse_args(argv)
    root = Path(a.root)
    results = process_tree(root, write=a.write, dirs=tuple(a.dirs))
    report = format_report(root, results)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(report)
    if a.report:
        Path(a.report).write_text(report + "\n", encoding="utf-8")
    if a.diff:
        Path(a.diff).write_text(unified_diff(results, root), encoding="utf-8")
    pending = any(r.text != r.original for r in results.values())
    return 1 if (a.check and pending and not a.write) else 0


if __name__ == "__main__":
    sys.exit(main())
