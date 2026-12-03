"""Form checks of generated tables and figures (D51, D56, D57), shared by the tests of the generators
(gen_appendices, report_tables, report_app, gen_test_summary, sim_output).

style_problems(tex) -> list of problems (empty = the form is right):
  - no table floats: every table is an in-text longtable;
  - no local \\tabcolsep (kdpu-master.sty sets 2 pt for all tables, D57);
  - every longtable: caption and label before \\endfirsthead; \\tablecontinued{<number of columns>} between
    \\endfirsthead and \\endhead; the same head rows in both heads; every head cell is \\thd{...} (also inside
    \\multicolumn) or empty; notes (\\kdputablefont) only after the table;
  - every figure: placement [htb] (D56) and \\centering.
"""
import re

BS = "\\"


def strip_comments(tex):
    """TeX without comments (an escaped \\% stays)."""
    return "\n".join(re.sub(r"(?<!\\)%.*", "", ln) for ln in tex.split("\n"))


def matching(s, i):
    """Index just after the brace group that opens at s[i] == «{»."""
    assert s[i] == "{", (s[i:i + 20])
    depth, k = 0, i
    while k < len(s):
        c = s[k]
        if c == BS:
            k += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return k + 1
        k += 1
    raise ValueError("unbalanced braces: " + s[i:i + 40])


def ncols(spec):
    """Number of columns of a tabular/longtable column specification."""
    n, k = 0, 0
    while k < len(spec):
        c = spec[k]
        if c == "|" or c.isspace():
            k += 1
        elif c in "><@!":
            k = matching(spec, k + 1)
        elif c == "*":
            e1 = matching(spec, k + 1)
            e2 = matching(spec, e1)
            n += int(spec[k + 2:e1 - 1]) * ncols(spec[e1 + 1:e2 - 1])
            k = e2
        elif c in "pmb":
            n += 1
            k = matching(spec, k + 1)
        elif c in "lcrX":
            n += 1
            k += 1
        else:
            raise ValueError(f"column type {c!r} in {spec!r}")
    return n


def split_top(text, sep):
    """Split at brace depth 0 on `sep` («&» or the row end «\\\\»)."""
    parts, cur, depth, k = [], [], 0, 0
    while k < len(text):
        if depth == 0 and text.startswith(sep, k):
            parts.append("".join(cur))
            cur = []
            k += len(sep)
            continue
        c = text[k]
        if c == BS:
            cur.append(text[k:k + 2])
            k += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
        cur.append(c)
        k += 1
    parts.append("".join(cur))
    return parts


def head_cell_ok(cell):
    c = cell.strip()
    if c in ("", "{}"):
        return True
    if c.startswith(BS + "multicolumn{"):
        e1 = matching(c, len(BS + "multicolumn"))
        e2 = matching(c, e1)
        e3 = matching(c, e2)
        return not c[e3:].strip() and head_cell_ok(c[e2 + 1:e3 - 1])
    return c.startswith(BS + "thd{") and matching(c, 4) == len(c)


def head_rows(part):
    rows = []
    for r in split_top(part, BS + BS):
        r = re.sub(r"\\hline|\\cline\{[^}]*\}|\\tablecontinued\{[^}]*\}", " ", r)
        r = re.sub(r"^\s*\[[^\]]*\]", "", r)
        if not r.strip() or BS + "caption" in r:
            continue
        rows.append(" ".join(r.split()))
    return rows


def longtables(tex):
    """(column spec, inner text) of every longtable."""
    body = strip_comments(tex)
    out = []
    for m in re.finditer(r"\\begin\{longtable\}", body):
        end = body.index(BS + "end{longtable}", m.end())
        lt = body[m.end():end]
        e = matching(lt, 0)
        out.append((lt[1:e - 1], lt[e:]))
    return out


def style_problems(tex):
    body = strip_comments(tex)
    problems = []
    if re.search(r"\\begin\{table\*?\}", body):
        problems.append("table float (use an in-text longtable)")
    if re.search(r"\\setlength\{?\\tabcolsep", body):
        problems.append("local \\tabcolsep")
    for spec, inner in longtables(tex):
        n = ncols(spec)
        if BS + "endfirsthead" not in inner or BS + "endhead" not in inner:
            problems.append("longtable without \\endfirsthead and \\endhead")
            continue
        first, rest = inner.split(BS + "endfirsthead", 1)
        cont, rows = rest.split(BS + "endhead", 1)
        if BS + "caption{" not in first or BS + "label{" not in first:
            problems.append("caption or label not in the first head")
        if BS + "caption" in cont + rows:
            problems.append("caption outside the first head")
        tc = re.findall(r"\\tablecontinued\{(\d+)\}", cont)
        if tc != [str(n)]:
            problems.append(f"\\tablecontinued {tc} for {n} columns")
        h1, h2 = head_rows(first), head_rows(cont)
        if not h1:
            problems.append("no head row")
        if h1 != h2:
            problems.append(f"head rows differ: {h1} / {h2}")
        for r in h1 + h2:
            bad = [c.strip() for c in split_top(r, "&") if not head_cell_ok(c)]
            if bad:
                problems.append("head cells without \\thd: " + "; ".join(b[:40] for b in bad))
        if BS + "kdputablefont" in inner:
            problems.append("notes inside the longtable")
    for m in re.finditer(r"\\begin\{figure\*?\}", body):
        end = body.index(BS + "end{figure", m.end())
        fig = body[m.start():end]
        if not re.match(r"\\begin\{figure\*?\}\[htb\]", fig):
            problems.append("figure placement is not [htb]: " + fig[:30])
        if BS + "centering" not in fig:
            problems.append("figure without \\centering")
    return problems


def thd_row(*cells):
    """The head row as the generators print it: «\\thd{a} & \\thd{b}»."""
    return " & ".join(BS + "thd{" + c + "}" for c in cells)
