"""Checks 4 (structure), 7 (figures and tables), 8 (appendices), 9 (abbreviations), 12 (page budget)."""
import re
import sys
from pathlib import Path

from .core import Finding, finalize
from . import tex

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_thesis  # noqa: E402

# REG-60 with D14: skip Ґ Є І Ї Й О Ч Ь, use З.
APPENDIX_LETTERS = list("АБВГДЕЖЗИКЛМНПРСТУФХЦШЩЮЯ")
FORBIDDEN_LETTERS = set("ҐЄІЇЙОЧЬ")

# REG-64: the declaration form (Додаток В); the blank after «Я,» takes the author's name.
DECLARATION_FORM = (
    "розумію і підтримую політику Криворізького державного педагогічного університету з академічної "
    "доброчесності. Запевняю, що ця кваліфікаційна робота виконана самостійно, не містить академічного "
    "плагіату, фабрикації, фальсифікації. Я не @надавав і не @одержував недозволену допомогу під час "
    "підготовки цієї роботи. Використання ідей, результатів і текстів інших авторів мають покликання на "
    "відповідне джерело. Із чинними нормативними документами університету з питань академічної "
    "доброчесності, зокрема з Кодексом академічної доброчесності Криворізького державного педагогічного "
    "університету, @ознайомлений. Чітко усвідомлюю, що в разі виявлення у кваліфікаційній роботі порушення "
    "академічної доброчесності робота не допускається до захисту або оцінюється незадовільно.")
_VARIANTS = {"@надавав": r"надава(?:в\(ла\)|в|ла)", "@одержував": r"одержува(?:в\(ла\)|в|ла)",
             "@ознайомлений": r"ознайомлен(?:ий|а|ий\(а\))"}


def _form_rx():
    parts = []
    for w in DECLARATION_FORM.split():
        core = w.rstrip(".,")
        parts.append((_VARIANTS[core] if core in _VARIANTS else re.escape(core)) + re.escape(w[len(core):]))
    return re.compile(r"запевнення\s+я,.{0,160}?\s" + r"\s+".join(parts), re.I | re.S)


DECLARATION_RX = _form_rx()


def declaration_ok(text):
    t = build_thesis._norm(text.replace("\u00a0", " "))
    return bool(DECLARATION_RX.search(t))


TOC_RX = re.compile(r"^\\contentsline\s*\{chapter\}\{(.*)\}\{([^{}]*)\}\{[^{}]*\}%?\s*$", re.M)
TOC_KINDS = [("ANN", "анотація"), ("ABS", "abstract"), ("ABBR", "перелік умовних скорочень"), ("INTRO", "вступ"),
             ("CONCL", "висновки"), ("BIB", "список використаної літератури"),
             ("FACT", "список джерел фактологічного матеріалу"), ("APPS", "додатки")]
TOC_SEQUENCE = re.compile(r"^(ANN )?(ABS )?(ABBR )?INTRO (CH ){2,4}CONCL BIB (FACT )?(APPS (APP )+)?$")


def toc_entries(toc_text):
    """[(kind, title, page)] of the top-level ЗМІСТ entries."""
    out = []
    for m in TOC_RX.finditer(toc_text or ""):
        raw, page = m.group(1), m.group(2)
        num = re.search(r"\\numberline\s*\{([^}]*)\}", raw)
        title = re.sub(r"\\numberline\s*\{[^}]*\}|\\MakeUppercase\s*(\[\])?|[{}]", "", raw).strip()
        if num:
            kind = "CH" if num.group(1).strip().isdigit() else "APP"
        else:
            kind = next((k for k, t in TOC_KINDS if title.lower() == t), "OTHER")
        out.append((kind, title, int(page) if page.isdigit() else None))
    return out


def _lead_positions(src, heading):
    return [m.start() for m in re.finditer(r"\\textbf\{\s*" + re.escape(heading) + r"\.?\s*\}", src)]


def top_items(src):
    """Number of \\item at depth 1 of the first top-level enumerate in src."""
    depth, count, started = 0, 0, False
    for m in re.finditer(r"\\begin\{enumerate\}|\\end\{enumerate\}|\\item\b", src):
        tok = m.group(0)
        if tok.startswith("\\begin"):
            depth += 1
            started = True
        elif tok.startswith("\\end"):
            depth -= 1
            if depth == 0 and started:
                break
        elif depth == 1:
            count += 1
    return count


def check_structure(ctx):
    cid, title = "C04", "Structure"
    f = []
    spec = ctx.spec
    # heading sequence (REG-09) from build/main.toc
    toc = ctx.build / "main.toc"
    if toc.exists():
        kinds = [k for k, _t, _p in toc_entries(toc.read_text(encoding="utf-8", errors="replace"))]
        seq = " ".join(kinds) + " "
        if not TOC_SEQUENCE.match(seq):
            f.append(Finding("fail", f"heading sequence (REG-09) is {seq.strip()}; expected [Анотація, Abstract,] "
                                     "[Перелік,] Вступ, 2–4 розділи, Висновки, Список літератури, [Додатки]",
                             ctx.rel(toc)))
    else:
        f.append(Finding("expected", "no build/main.toc: heading sequence not checked"))
    # declaration (REG-10, REG-64): PDF page 2, else the source
    decl = next((u for u in ctx.units if u["id"] == "declaration"), None)
    if ctx.pdf_path:
        from .build_checks import page_texts
        pages = page_texts(ctx.pdf_path)
        if len(pages) < 2 or not declaration_ok(pages[1]):
            f.append(Finding("fail", "PDF page 2 is not the declaration form (REG-10, REG-64), verbatim",
                             ctx.rel(ctx.pdf_path)))
    elif decl and decl["file"].exists():
        if not declaration_ok(tex.detex(ctx.text(decl["file"]))):
            f.append(Finding("fail", "declaration text differs from the form (REG-64)", ctx.rel(decl["file"])))
    else:
        f.append(Finding("fail", "no declaration"))
    # Вступ components (framing § 2) in order
    intro = next((u for u in ctx.units if u["label"] == "sec:intro"), None)
    intro_src = tex.strip_comments(ctx.text(intro["file"]) or "") if intro else ""
    if intro:
        found = []
        for comp in intro["spec"].get("components") or []:
            pos = _lead_positions(intro_src, comp["heading"])
            if not pos:
                f.append(Finding("expected", f"Вступ: component «{comp['heading']}» missing",
                                 ctx.rel(intro["file"])))
            else:
                found.append((pos[0], comp["n"], comp["heading"]))
        order = [n for _p, n, _h in sorted(found)]
        if order != sorted(order):
            f.append(Finding("fail", "Вступ: components out of order: " + ", ".join(
                h for _p, _n, h in sorted(found)), ctx.rel(intro["file"])))
    # tasks = conclusion items
    n_tasks = len(spec.get("tasks") or {})
    if intro:
        # D51 item 6: tasks follow «Завдання дослідження»; the older combined lead is still accepted
        pos = (_lead_positions(intro_src, "Завдання дослідження")
               or _lead_positions(intro_src, "Мета і завдання дослідження"))
        if pos:
            nxt = re.search(r"\\textbf\{", intro_src[pos[0] + 8:])
            seg = intro_src[pos[0]: pos[0] + 8 + nxt.start()] if nxt else intro_src[pos[0]:]
            k = top_items(seg)
            if k == 0:
                f.append(Finding("expected", "Вступ: no enumerated tasks after «Завдання дослідження»",
                                 ctx.rel(intro["file"])))
            elif k != n_tasks:
                f.append(Finding("fail", f"Вступ lists {k} tasks, sections.yaml has {n_tasks}",
                                 ctx.rel(intro["file"])))
    concl = next((u for u in ctx.units if u["label"] == "sec:conclusions"), None)
    if concl and concl["file"].exists():
        k = top_items(tex.strip_comments(ctx.text(concl["file"])))
        if k == 0:
            f.append(Finding("expected", "ВИСНОВКИ: no enumerated conclusion items yet", ctx.rel(concl["file"])))
        elif k != n_tasks:
            f.append(Finding("fail", f"ВИСНОВКИ has {k} conclusion items, but there are {n_tasks} tasks",
                             ctx.rel(concl["file"])))
    # chapters: 2-4 (REG-11), each ends with «Висновки до розділу N» (REG-13)
    chapters = spec.get("chapters") or []
    if not 2 <= len(chapters) <= 4:
        f.append(Finding("fail", f"{len(chapters)} chapters; REG-11 requires 2–4"))
    for ch in chapters:
        path = ctx.root / ch["file"]
        if not path.exists():
            f.append(Finding("fail", f"chapter file missing: {ch['file']}"))
            continue
        src = "\n".join(tex.strip_comments(ctx.text(p) or "") for p in ctx.unit_files(path))
        heads = re.findall(r"\\(section|chapterconclusions)\b", src)
        if not heads or heads[-1] != "chapterconclusions":
            f.append(Finding("fail", f"chapter {ch['n']} does not end with «Висновки до розділу {ch['n']}» "
                                     "(\\chapterconclusions)", ctx.rel(path)))
    f += keyword_findings(ctx)
    return finalize(cid, title, f, ctx.mode)


# анотація and abstract: 5–8 keywords (sections.yaml abstract-uk / abstract-en; plan 2026-12-01, Task 7)
KEYWORD_UNITS = {"abstract-uk": "Ключові слова", "abstract-en": "Keywords"}
KEYWORDS_MIN, KEYWORDS_MAX = 5, 8
# the keyword list ends at a blank line, \end{…}, \par or a line break «\\» (review m2)
_KW_END_RX = re.compile(r"\n[ \t]*\n|\\end\{|\\par\b|\\\\")


def _split_top(text, seps=",;"):
    """Split on `seps` outside (), [] and {} (review m2: «explainable AI (XAI, interpretability)» is one)."""
    out, depth, cur = [], 0, []
    for ch in text:
        if ch in "([{":
            depth += 1
        elif ch in ")]}" and depth:
            depth -= 1
        if ch in seps and depth == 0:
            out.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    out.append("".join(cur))
    return out


def keywords(src, lead):
    """The keywords after «<lead>:» (also «\\textbf{<lead>}:») up to the end of the paragraph or a «\\\\»,
    split on «,» or «;» outside brackets; None if there is no lead."""
    src = tex.strip_comments(src)
    m = re.search(re.escape(lead) + r"\s*(?:\}\s*)?:", src)
    if not m:
        return None
    rest = src[m.end():]
    rest = rest[:e.start()] if (e := _KW_END_RX.search(rest)) else rest
    rest = re.sub(r"^\s*\}", "", rest)                          # the brace closing «\textbf{Ключові слова:}»
    plain = re.sub(r"\s+", " ", tex.detex(rest))
    words = [w.strip().rstrip(".").strip() for w in _split_top(plain)]
    return [w for w in words if w]


def keyword_findings(ctx):
    f = []
    for u in ctx.units:
        lead = KEYWORD_UNITS.get(u["id"])
        if not lead or not u["file"].exists():
            continue
        kw = keywords(ctx.text(u["file"]) or "", lead)
        if kw is None:
            f.append(Finding("expected", f"{u['id']}: no «{lead}:» line", ctx.rel(u["file"])))
        elif not KEYWORDS_MIN <= len(kw) <= KEYWORDS_MAX:
            f.append(Finding("expected", f"{u['id']}: {len(kw)} keywords after «{lead}:», expected "
                                         f"{KEYWORDS_MIN}–{KEYWORDS_MAX}", ctx.rel(u["file"])))
    return f


# ---------------------------------------------------------------------------------------------
# Check 7: figures and tables
# ---------------------------------------------------------------------------------------------
FLOAT_ENVS = ("figure", "figure*", "table", "table*", "longtable")
BORROWED_RX = re.compile(r"адаптовано|запозичено|\bза\s+(?:даними|матеріалами|джерелом|роботою)|джерело:", re.I)
# Style of D51/D56/D57 (kdpu-master.sty): figures centred and placed [htb] (or the class default, also htb);
# tables are in-text longtables, not floats; every head cell is \thd{...}. Level `expected` until the generators
# (T6b) and the hand-written tables (T7) are converted.
FIGURE_PLACEMENTS = {"", "htb"}
_HEAD_SKIP_RX = re.compile(r"\\(?:hline|toprule|midrule|bottomrule|endfirsthead|endhead|endfoot|endlastfoot)\b"
                           r"|\\cline\{[^}]*\}|\\tablecontinued\{[^}]*\}")


def _split_cells(text, seps):
    """Split on any of the separator strings at brace depth 0 (escaped characters never split)."""
    parts, depth, cur, i = [], 0, [], 0
    while i < len(text):
        c = text[i]
        if c == "\\" and text.startswith("\\\\", i) and depth == 0 and "\\\\" in seps:
            parts.append("".join(cur))
            cur = []
            i += 2
            continue
        if c == "\\":
            cur.append(text[i:i + 2])
            i += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
        elif depth == 0 and c in seps:
            parts.append("".join(cur))
            cur = []
            i += 1
            continue
        cur.append(c)
        i += 1
    parts.append("".join(cur))
    return parts


def _cell_ok(cell):
    """A head cell is empty, \\thd{...}, or \\multicolumn{n}{spec}{<a head cell>}."""
    c = cell.strip()
    if c in ("", "{}"):
        return True
    m = tex.command_spans(c, "multicolumn", 3)
    if m and m[0][0] == 0 and len(m[0][2]) == 3:
        s, e = m[0][2][2]
        return _cell_ok(c[s:e]) and not c[m[0][1]:].strip()
    return c.startswith("\\thd{") and tex.matching_brace(c, 4) == len(c)


def _head_rows(env, body):
    """Head rows of a table: in a longtable everything before \\endhead; in a tabular its first row."""
    if env == "longtable":
        cut = body.find("\\endhead")
        if cut < 0:
            cut = body.find("\\endfirsthead")
        if cut < 0:
            return []
        part = body[:cut]
    else:
        part = body
    rows = []
    for row in _split_cells(part, ("\\\\",)):
        row = re.sub(r"^\s*\[[^\]]*\]", "", row)          # \\[3pt]
        row = _HEAD_SKIP_RX.sub(" ", row)
        if not row.strip() or "\\caption" in row:
            continue
        rows.append(row)
        if env != "longtable":
            break
    return rows


def _table_bodies(env, body):
    """(env, inner text after the column spec) of a longtable, or of each tabular inside a table float."""
    if env == "longtable":
        inner = re.sub(r"^\\begin\{longtable\}(?:\[[^\]]*\])?\s*", "", body)
        if inner.startswith("{"):
            inner = inner[tex.matching_brace(inner, 0):]
        return [("longtable", inner)]
    out = []
    for s, e in tex.env_spans(body, ("tabular", "tabularx")):
        inner = re.sub(r"^\\begin\{tabularx?\}(?:\[[^\]]*\])?\s*", "", body[s:e])
        if body[s:e].startswith("\\begin{tabularx}") and inner.startswith("{"):
            inner = inner[tex.matching_brace(inner, 0):].lstrip()
        if inner.startswith("{"):
            inner = inner[tex.matching_brace(inner, 0):]
        out.append(("tabular", inner))
    return out


def style_findings(env, body, rel, line):
    f = []
    if env.startswith("figure"):
        m = re.match(r"\\begin\{figure\*?\}\s*(?:\[([^\]]*)\])?", body)
        placement = (m.group(1) or "").strip() if m else ""
        if placement not in FIGURE_PLACEMENTS:
            f.append(Finding("expected", f"figure placement [{placement}]: use [htb] or none (D56)", rel, line))
        if "\\centering" not in body:
            f.append(Finding("expected", "figure without \\centering (D51)", rel, line))
    if env.startswith("table"):
        f.append(Finding("expected", "table float: use an in-text longtable (D51, D56)", rel, line))
    if env.startswith("table") or env == "longtable":
        for kind, inner in _table_bodies(env, body):
            for row in _head_rows(kind, inner):
                bad = [c.strip() for c in _split_cells(row, "&") if not _cell_ok(c)]
                if bad:
                    f.append(Finding("expected", "head cell without \\thd: " + "; ".join(b[:40] for b in bad),
                                     rel, line))
    return f


def all_refs(ctx):
    refs = set()
    for p in ctx.document_files:
        for m in tex.REF_RX.finditer(tex.strip_comments(ctx.text(p) or "")):
            refs.update(k.strip() for k in m.group(1).split(","))
    return refs


def check_floats(ctx):
    f = []
    refs = all_refs(ctx)
    for u in ctx.selected_units():
        for p in ctx.unit_files(u):
            src = tex.strip_comments(ctx.text(p) or "")
            for s, e in tex.env_spans(src, FLOAT_ENVS):
                body = src[s:e]
                line = tex.line_no(src, s)
                env = re.match(r"\\begin\{([^}]*)\}", body).group(1)
                f += style_findings(env, body, ctx.rel(p), line)
                caps = tex.command_spans(body, "caption", 1) + tex.command_spans(body, "captionof", 2)
                if not caps:
                    f.append(Finding("expected", "float without a \\caption", ctx.rel(p), line))
                for _s, _e, args in caps:
                    if args:
                        cap = body[args[-1][0]:args[-1][1]]
                        if BORROWED_RX.search(cap) and not tex.CITE_RX.search(cap):
                            f.append(Finding("expected", "borrowed figure/table: the caption names no source "
                                                         "(\\cite)", ctx.rel(p), line))
                for lab in tex.LABEL_RX.findall(body):
                    if lab not in refs:
                        f.append(Finding("expected", f"{lab} is never referenced", ctx.rel(p), line))
    return finalize("C07", "Figures and tables", f, ctx.mode)


# ---------------------------------------------------------------------------------------------
# Check 8: appendices
# ---------------------------------------------------------------------------------------------
def check_appendices(ctx):
    f = []
    files = ctx.document_files
    order = []                                      # appendix labels in document order
    defined_in = {}
    for p in files:
        for lab in tex.LABEL_RX.findall(tex.strip_comments(ctx.text(p) or "")):
            if lab.startswith("app:"):
                order.append(lab)
                defined_in[lab] = p.resolve()
    labels = ctx.aux_labels
    if ctx.aux is None:
        f.append(Finding("expected", "no build/main.aux: appendix letters not checked"))
    for i, lab in enumerate(order):
        if ctx.aux is None:
            break
        got = labels.get(lab, (None, None))[0]
        want = APPENDIX_LETTERS[i] if i < len(APPENDIX_LETTERS) else None
        if got is None:
            f.append(Finding("fail", f"{lab}: not in main.aux (build first)"))
        elif got in FORBIDDEN_LETTERS or got != want:
            f.append(Finding("fail", f"{lab}: appendix letter «{got}», expected «{want}» (REG-60, D14)"))
    first = {}
    for fi, p in enumerate(files):
        src = tex.strip_comments(ctx.text(p) or "")
        for m in tex.REF_RX.finditer(src):
            for lab in (k.strip() for k in m.group(1).split(",")):
                if not lab.startswith("app:"):
                    continue
                if lab not in order:
                    f.append(Finding("fail", f"reference to an undefined appendix {lab}", ctx.rel(p),
                                     tex.line_no(src, m.start())))
                elif defined_in.get(lab) != p.resolve() and lab not in first:
                    first[lab] = (fi, m.start())
    for lab in order:
        if lab not in first:
            f.append(Finding("expected", f"{lab} is never referenced in the text (REG-59)",
                             ctx.rel(defined_in[lab])))
    by_ref = sorted(first, key=first.get)
    in_doc = [lab for lab in order if lab in first]
    if by_ref != in_doc:
        f.append(Finding("expected", "appendix order differs from the order of first references (REG-59): "
                                     f"referenced {', '.join(by_ref)}; placed {', '.join(in_doc)}"))
    return finalize("C08", "Appendices", f, ctx.mode)


# ---------------------------------------------------------------------------------------------
# Check 9: abbreviations
# ---------------------------------------------------------------------------------------------
# no letter of any case may follow, or backtracking finds «SQ» inside «SQLite»; «_» joins a code identifier
# («ALMOST_K», «STUCK_N»), which is not an abbreviation either
ABBR_RX = re.compile(r"(?<![\wʼ’'-])[A-ZА-ЯІЇЄҐ]{2,}(?![A-Za-zА-ЯІЇЄҐа-яіїєґ’'_])")
ROMAN_RX = re.compile(r"^M{0,4}(?:CM|CD|D?C{0,3})(?:XC|XL|L?X{0,3})(?:IX|IV|V?I{0,3})$")   # valid numerals only (not «LLM»)
ABBR_LIST_RX = re.compile(r"^\s*(.+?)\s+[–—]\s+\S", re.M)
ABBR_SKIP_IDS = ("title", "declaration", "abbreviations")
# glossary § 1.1 item 6: an identifier with a number («RQ-01», model names «GPT-4», record IDs «CHG-R3-P6-05»,
# scenario IDs «SC01», an elided ID «TT-…») is a designation;
# item 7: «9 ІФО 1.3.1-6» (or «9 ІФО …» for any code) is a code of the Standard. Neither is an abbreviation.
ABBR_IDENT_NEXT_RX = re.compile(r"-[A-Z]*\d|\d|-…")
ABBR_STANDARD_CODE_RX = re.compile(r"(?<=\d )ІФО(?= (?:\d|…))")
# a family entry of the list: «RQ-01–RQ-13», «E0–E5»
ABBR_FAMILY_RX = re.compile(r"^([A-ZА-ЯІЇЄҐ]+-?)\d+\s*[–-]\s*\1\d+$")


def check_abbreviations(ctx):
    f = []
    lst = next((u for u in ctx.units if u["id"] == "abbreviations"), None)
    if not lst or not lst["file"].exists():
        return finalize("C09", "Abbreviations", [Finding("warn", "no abbreviations list in sections.yaml")],
                        ctx.mode)
    raw = tex.strip_comments(ctx.text(lst["file"]))
    listed = {m.group(1).strip() for m in ABBR_LIST_RX.finditer(tex.detex(raw))}
    skip = {u["file"].resolve() for u in ctx.units if u["id"] in ABBR_SKIP_IDS}
    families = {a: re.compile(r"(?<![\wʼ’'-])" + re.escape(m.group(1)) + r"\d")
                for a in listed for m in [ABBR_FAMILY_RX.match(a)] if m}
    # a multi-word entry («CC BY», «AI Act») is matched as a phrase and masked, so its later words are not
    # counted as separate abbreviations («BY»); the longest phrase wins («CC BY» inside «CC BY-NC-ND»)
    phrases = {a: re.compile(r"(?<![\wʼ’'-])" + re.escape(a) + r"(?![A-Za-zА-ЯІЇЄҐа-яіїєґ’'_])")
               for a in sorted((a for a in listed if " " in a), key=len, reverse=True)}
    counts, first, family_counts = {}, {}, dict.fromkeys(families, 0)
    phrase_counts = dict.fromkeys(phrases, 0)
    for p in ctx.document_files:
        if p.resolve() in skip or p.name == "main.tex" or "macros" in p.name:
            continue
        plain = tex.detex(ctx.text(p) or "")
        for a, rx in phrases.items():
            phrase_counts[a] += len(rx.findall(plain))
            plain = rx.sub(lambda m: " " * len(m.group(0)), plain)   # same length: line numbers stay right
        for a, rx in families.items():
            family_counts[a] += len(rx.findall(plain))
        code_spans = {m.start() for m in ABBR_STANDARD_CODE_RX.finditer(plain)}
        for m in ABBR_RX.finditer(plain):
            a = m.group(0)
            if ROMAN_RX.match(a) or ABBR_IDENT_NEXT_RX.match(plain, m.end()) or m.start() in code_spans:
                continue
            counts[a] = counts.get(a, 0) + 1
            first.setdefault(a, (ctx.rel(p), tex.line_no(plain, m.start())))
    if tex.stub_spans(raw):
        used = sorted(a for a, n in counts.items() if n >= 2)
        f.append(Finding("expected", "the list is a \\stub; used two or more times: " + (", ".join(used) or "none"),
                         ctx.rel(lst["file"])))
        return finalize("C09", "Abbreviations", f, ctx.mode)
    for a, n in sorted(counts.items()):
        if n >= 2 and a not in listed and not any(e.startswith(a + " ") for e in listed):
            f.append(Finding("expected", f"«{a}» is used {n} times but is not in the list", *first[a]))
    for a in sorted(listed):
        if a in families:
            n = family_counts[a]
        else:
            n = phrase_counts.get(a, 0) + sum(c for k, c in counts.items() if k == a or a.startswith(k + " "))
        if n < 2:
            f.append(Finding("expected", f"«{a}» is listed but used {n} time(s) in the text (list only those used "
                                         "two or more times, glossary § 1.1)", ctx.rel(lst["file"])))
    return finalize("C09", "Abbreviations", f, ctx.mode)


# ---------------------------------------------------------------------------------------------
# Check 12: page budget. Section (±1 page) and chapter budgets: expected (fail in final, per the Task 2.2 brief,
# which overrides the softer sections.yaml «enforcement»); the main-text total only warns (REG-16 «як правило»).
# ---------------------------------------------------------------------------------------------
TOLERANCE = 1


def check_pages(ctx):
    """Spans come from page_map.compute (scripts/thesis/page_map.py prints the same numbers)."""
    import page_map
    f = []
    if ctx.aux is None:
        return finalize("C12", "Page budget", [Finding("warn", "no build/main.aux: page budget not checked")],
                        ctx.mode)
    toc = ctx.build / "main.toc"
    data = page_map.compute(ctx.aux, toc.read_text(encoding="utf-8", errors="replace") if toc.exists() else "",
                            ctx.spec)
    files = {u["id"]: u["file"] for u in ctx.units}
    for s in data.get("front", []):
        if s["ok"] is False:
            f.append(Finding("expected", f"{s['id']}: {s['pages']} pages, budget {s['min']}–{s['max']}",
                             ctx.rel(files[s['id']]) if s["id"] in files else ""))
    for s in data["sections"]:
        if s["start"] is None:
            f.append(Finding("warn", f"{s['id']}: label {s['label']} not in main.aux"))
        elif s["ok"] is False:
            f.append(Finding("expected", f"{s['id']}: about {s['pages']} pages, budget {s['min']}–{s['max']} "
                                         f"(±{TOLERANCE})", ctx.rel(files[s['id']]) if s["id"] in files else ""))
    for c in data["chapters"]:
        if c["ok"] is False:
            f.append(Finding("expected", f"chapter {c['n']}: {c['pages']} pages, budget {c['min']}–{c['max']}"))
    mt = data["main_text"]
    main = mt["pages"]
    if main is None:
        f.append(Finding("warn", "main-text page counter (kdpumainpages) not in main.aux"))
    elif mt["ok"] is False:
        f.append(Finding("warn", f"main text: {main} pages, planned {mt['min']}–{mt['max']} "
                                 "(REG-16: as a rule ≤ 70)"))
    if main is not None:
        f.append(Finding("info", f"main text {main} pages"))
    return finalize("C12", "Page budget", f, ctx.mode)
