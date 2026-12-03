"""Small helpers for reading LaTeX source: comments, braces, masks, detex, document order.

Every transformation keeps the line structure (masked characters become spaces, newlines stay),
so offsets in the processed text map to the same file:line as in the source.
"""
import re
from pathlib import Path

CITE_RX = re.compile(r"\\(?:[a-zA-Z]*cite[a-zA-Z]*)\*?(?:\s*\[[^\]]*\]){0,2}\s*\{([^}]*)\}")
REF_RX = re.compile(r"\\(?:ref|eqref|autoref|pageref|cref|Cref|nameref)\*?\{([^}]*)\}")
LABEL_RX = re.compile(r"\\label\{([^}]*)\}")
INPUT_RX = re.compile(r"\\(?:input|include|InputIfFileExists)\{([^}]+)\}")
MATH_ENVS = ("equation", "equation*", "align", "align*", "gather", "gather*", "multline", "multline*",
             "displaymath", "math")
CODE_ENVS = ("pythoncode", "verbatim", "lstlisting", "Piton")
# commands whose arguments are not running text: (name, number of mandatory arguments)
DROP_ARGS = {
    "label": 1, "ref": 1, "eqref": 1, "pageref": 1, "autoref": 1, "nameref": 1, "input": 1, "include": 1,
    "InputIfFileExists": 3, "includegraphics": 1, "url": 1, "href": 1, "begin": 1, "end": 1,
    "addbibresource": 1, "setlength": 2, "vspace": 1, "hspace": 1, "rule": 2, "newcommand": 2,
    "renewcommand": 2, "setcounter": 2, "addtocounter": 2, "texttt": 1, "piton": 1, "makebox": 1,
    "thispagestyle": 1, "pagestyle": 1, "newlength": 1, "settowidth": 2, "captionsetup": 1,
    "addcontentsline": 3, "hypersetup": 1, "phantomsection": 0, "kdpuplural": 1, "foreignlanguage": 1,
    "fcolorbox": 2, "color": 1, "textcolor": 1, "selectlanguage": 1, "tablecontinued": 1,
}


def strip_comments(text):
    """Remove % comments (an unescaped %), keep line breaks."""
    out = []
    for line in text.split("\n"):
        i = 0
        while True:
            j = line.find("%", i)
            if j < 0:
                out.append(line)
                break
            k, n = j - 1, 0
            while k >= 0 and line[k] == "\\":
                n += 1
                k -= 1
            if n % 2 == 0:
                out.append(line[:j])
                break
            i = j + 1
    return "\n".join(out)


def line_no(text, idx):
    return text.count("\n", 0, idx) + 1


def matching_brace(text, i):
    """i points at '{'; return the index just after the matching '}' (or len(text))."""
    depth = 0
    n = len(text)
    while i < n:
        c = text[i]
        if c == "\\":
            i += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return n


def _skip_ws(text, i):
    while i < len(text) and text[i] in " \t\n":
        i += 1
    return i


def command_spans(text, name, nargs=1):
    """Spans (start, end, args) of \\name[*][opt]{arg1}...{argN}; args are (start, end) inside the braces."""
    out = []
    for m in re.finditer(r"\\" + re.escape(name) + r"(?![A-Za-z@])\*?", text):
        i = m.end()
        args = []
        j = _skip_ws(text, i)
        while j < len(text) and text[j] == "[":
            close = text.find("]", j)
            if close < 0:
                break
            j = _skip_ws(text, close + 1)
        i = j if nargs else i
        for _ in range(nargs):
            j = _skip_ws(text, i)
            if j >= len(text) or text[j] != "{":
                break
            end = matching_brace(text, j)
            args.append((j + 1, end - 1))
            i = end
        out.append((m.start(), i, args))
    return out


def env_spans(text, envs):
    out = []
    for env in envs:
        e = re.escape(env)
        for m in re.finditer(r"\\begin\{" + e + r"\}.*?\\end\{" + e + r"\}", text, re.S):
            out.append((m.start(), m.end()))
    return out


def math_spans(text):
    spans = env_spans(text, MATH_ENVS)
    for rx in (r"(?<!\\)\$\$.+?(?<!\\)\$\$", r"(?<!\\)\$.+?(?<!\\)\$", r"\\\(.+?\\\)", r"\\\[.+?\\\]"):
        spans += [(m.start(), m.end()) for m in re.finditer(rx, text, re.S)]
    return spans


def blank(text, spans, fill=" "):
    """Replace every span with `fill` characters, keeping newlines."""
    chars = list(text)
    for s, e in spans:
        for k in range(s, min(e, len(chars))):
            if chars[k] != "\n":
                chars[k] = fill
    return "".join(chars)


def stub_spans(text):
    return [(s, e) for s, e, _a in command_spans(text, "stub", 1)]


def prose(text, drop_stubs=True, fill=" "):
    """Comment-free source with stubs, maths and code masked: what typography checks read."""
    text = strip_comments(text)
    spans = env_spans(text, CODE_ENVS) + math_spans(text)
    if drop_stubs:
        spans += stub_spans(text)
    return blank(text, spans, fill)


def detex(text, drop_stubs=True):
    """Plain running text, same line structure. Arguments of DROP_ARGS commands are removed."""
    text = prose(text, drop_stubs)
    spans = []
    for name, n in DROP_ARGS.items():
        spans += [(s, e) for s, e, _a in command_spans(text, name, n)]
    spans += [(m.start(), m.end()) for m in CITE_RX.finditer(text)]
    text = blank(text, spans)
    text = re.sub(r"\\([%&_#$])", r"\1", text)
    text = re.sub(r"\\[,;:! ]|~", " ", text)
    text = re.sub(r"\\\\(\[[^\]]*\])?", lambda m: " " * len(m.group(0)), text)
    text = re.sub(r"\\[A-Za-z@]+\*?", lambda m: " " * len(m.group(0)), text)
    text = re.sub(r"[{}]", " ", text)
    return text


def paragraphs(text):
    """(start offset, paragraph text) split on blank lines."""
    out, pos = [], 0
    for m in re.finditer(r"\n[ \t]*\n", text):
        out.append((pos, text[pos:m.start()]))
        pos = m.end()
    out.append((pos, text[pos:]))
    return [(s, p) for s, p in out if p.strip()]


SENT_RX = re.compile(r"(?<=[.!?…])\s+(?=[«(\"„A-ZА-ЯІЇЄҐ\\])")


def sentences(par):
    """(offset within the paragraph, sentence)."""
    out, pos = [], 0
    for m in SENT_RX.finditer(par):
        out.append((pos, par[pos:m.start()]))
        pos = m.end()
    out.append((pos, par[pos:]))
    return [(s, x) for s, x in out if x.strip()]


def document_files(thesis_dir):
    """.tex files in document order, following \\input/\\include/\\InputIfFileExists from main.tex."""
    thesis_dir = Path(thesis_dir)
    seen, order = set(), []

    def walk(path):
        if path in seen or not path.exists():
            return
        seen.add(path)
        order.append(path)
        for m in INPUT_RX.finditer(strip_comments(path.read_text(encoding="utf-8"))):
            name = m.group(1).strip()
            p = thesis_dir / name
            if p.suffix != ".tex":
                p = p.with_name(p.name + ".tex")
            walk(p)

    walk(thesis_dir / "main.tex")
    return order


AUX_LABEL_RX = re.compile(r"^\\newlabel\{([^}]*)\}\{\{(.*?)\}\{(\d+|[^}]*)\}", re.M)


def aux_labels(aux_text):
    """{label: (number-or-letter, page as int or None)} from main.aux (hyperref form)."""
    out = {}
    for m in AUX_LABEL_RX.finditer(aux_text or ""):
        page = m.group(3)
        out[m.group(1)] = (m.group(2), int(page) if page.isdigit() else None)
    return out
