"""Reporting step, part 2 (docs/specs/delphi-protocol.md 15.1; reporting plan 2026-12-01 Task 4; A-31): the results
objects of the simulated Delphi as TeX files for section 3.3 and appendix app:delphi-results.

render_all(result, desc, records, tt_rows=None) -> {name: tex}
  result   the analysis of one track (report_tex.load_result: track-<T>-summary.json + <round>-stats.json)
  desc     track-<T>-descriptives.json (11.7 c-d, A-28/A-29) or None: without it td10 and fd4 are skipped
  records  report_tex.load_records(root) (dispositions, change log, new-item groups, risk codes, manifest) or None
  tt_rows  rows of docs/specs/delphi-thesis-statements.csv (A-32) or None: without them td9c is skipped

Objects (file -> label):
  3.3: td4-consensus -> tab:delphi-consensus (T-D4), td9-revisions -> tab:delphi-revisions (T-D9),
       fd2-distribution -> fig:delphi-distribution (F-D2 per proposal, R1 vs the final round)
  app:delphi-results: td3-r1/-r2/-r3 -> tab:delphi-items-r1/-r2/-r3 (T-D3, longtable), td5-w -> tab:delphi-w,
       td6-stability -> tab:delphi-stability, td7-retest -> tab:delphi-retest, td8-sentinels -> tab:delphi-sentinels
       (IDs and ratings only, never texts or flaw kinds), td10-tiers -> tab:delphi-tiers, td9b-risk-codes ->
       tab:delphi-risk-codes, td9c-statements -> tab:delphi-statements, fd2-items -> fig:delphi-distribution-items
       (split into several figures if taller than a page: the first carries the label and «-a», the next «-b», ...),
       fd3-conformity -> fig:delphi-conformity, fd4-tiers -> fig:delphi-tiers
A Track B result (if ever analysed) gives the result objects with the suffix «-trackb» in file name and label; the
records, TT, descriptives and sentinel objects belong to Track A only.

Form: captions in Ukrainian with «симульованої (на основі LLM)»; «додатковий аналіз» for td10, fd3, fd4 (11.7); the
R2 -> R3 conformity rows marked per A-23; decimal comma; TeX specials escaped; every table an in-text ruled longtable
(D51, D56): caption and label in the first head, the head row repeated after \\tablecontinued, head cells \\thd{...},
notes after the table, cell padding from the class (2 pt, D57); figures [htb] and centred; plain TikZ (no
libraries) in grey levels with a legend.

CLI: python scripts/delphi/report_tables.py [--root DIR] [--out-dir DIR] [--check] [--tracks A]
  writes <out-dir>/<name>.tex (default my_thesis/generated/delphi/); --check exits 1 if a file is changed, missing or
  extra. Only files whose names start with «td» or «fd» belong to this tool (report_app.py writes «ta-*» files into the
  same folder). Exit code 1 if no track has an analysis, and (fail closed, review m13) if Track A has three rounds
  but no track-A-descriptives.json: then nothing is written and --check fails, because td10 and fd4 are required.
  Before R3 the two objects are skipped with a printed note.
"""
import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import dcommon  # noqa: E402
import report_tex as rt  # noqa: E402

fmt = rt.fmt
SIM = "симульованої (на основі LLM) дельфійської експертизи"
HEADER = ("% ЗГЕНЕРОВАНО — НЕ РЕДАГУВАТИ ВРУЧНУ.\n"
          "% Команда: python scripts/delphi/report_tables.py (дані: materials/delphi/analysis/*.json, revisions/*.csv,"
          " analysis/*-risk-*.csv, manifest.json, deviations.md, docs/specs/delphi-thesis-statements.csv).\n"
          "% Симульована (на основі LLM) дельфійська експертиза: оцінки агентів-персон, а не людей-експертів.\n")
OWN_RX = re.compile(r"^(td|fd)\d")
ROUND_STATUS_UK = {"consensus": "консенсус доцільності", "rejection": "консенсус недоцільності",
                   "none": "без консенсусу", "not_classified": "не класифіковано"}
FINAL_STATUS_UK = {"consensus": "консенсус доцільності", "rejection": "консенсус недоцільності",
                   "stable_no_consensus": "стабільно без консенсусу",
                   "unstable_after_three": "нестабільно після трьох раундів",
                   "open": "відкритий після останнього раунду", "single_round": "оцінено в одному раунді",
                   "not_determined": "не визначено", "superseded": "замінено версією"}
TD3_STATUS_UK = {"consensus": "консенсус", "rejection": "недоцільність", "none": "немає",
                 "not_classified": "не класифіковано"}
DISP_UK = {"adopted": "прийнято", "partial": "прийнято частково", "not_adopted": "не прийнято",
           "out_of_scope": "поза межами пропозиції"}
CHANGE_TYPE_UK = {"design": "проєктні", "wording": "формулювання", "implementation": "технічні",
                  "fidelity": "виправлення опису системи", "editorial": "редакційні"}
ARM_UK = {"haiku": "Haiku", "sonnet": "Sonnet", "opus": "Opus", "opus-max": "Opus (max)"}
ARM_ORDER = ("haiku", "sonnet", "opus", "opus-max")
GROUP_UK = {"practice": "практика", "research": "дослідження", "governance": "управління"}
GROUP_ORDER = ("practice", "research", "governance")
GREY = {1: "black!85", 2: "black!60", 3: "black!35", 4: "black!15", 5: "white"}
BAR_WIDTH = 6.2         # cm: full length of a 100 % bar in F-D2
BAR_H = 0.32
MAX_FIGURE_HEIGHT = 17.0  # cm of bars per figure before fd2-items is split; with FD2_OVERHEAD_CM it stays below
#                           \topfraction of \textheight, so [htb] can place each part (T11, layout G p. 223)
TEXTHEIGHT_CM = 731.24 / 72.27 * 2.54   # \textheight of kdpu-master.sty (main.log: 731.23584pt)
FD2_OVERHEAD_CM = 5.4   # caption, axis and legend of an fd2-items part (measured 5.34 cm, 2026-12-03 build)
TIKZ_OPTS = "[font=\\linespread{1}\\fontsize{12}{14}\\selectfont]"
PAD_CM = 2 * 2 / 72.27 * 2.54   # cm of padding per column: \\tabcolsep = 2 pt on each side (kdpu-master.sty, D57)
_TEX = {"\\": r"\textbackslash{}", "{": r"\{", "}": r"\}", "$": r"\$", "&": r"\&", "#": r"\#",
        "^": r"\textasciicircum{}", "_": r"\_", "%": r"\%", "~": r"\textasciitilde{}"}


# ------------------------------------------------------------------ helpers

def esc(s):
    """TeX-escape plain text (the ten special characters)."""
    return "".join(_TEX.get(c, c) for c in str(s))


def num(x, nd=2):
    """fmt with a typographic minus."""
    s = fmt(x, nd)
    return "−" + s[1:] if s.startswith("-") else s


def pct(share, nd=1):
    """A share as a percentage with a decimal comma («–» without a value)."""
    if share is None:
        return "–"
    return f"{100 * share:.{nd}f}".replace(".", "{,}")


def p_cell(p):
    if p is None:
        return "–"
    return "$<0{,}001$" if p < 0.001 else fmt(p, 3)


def skey(s):
    """Natural sort key: P2.10 after P2.9, P1.N1 after P1.7, P1.2v2 after P1.2."""
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", str(s))]


def col(width, align="l"):
    al = {"l": "\\raggedright", "c": "\\centering", "r": "\\raggedleft"}[align]
    return f">{{{al}\\arraybackslash\\hspace{{0pt}}}}p{{{width:.2f}cm}}"


def colspec(cols):
    return "|" + "|".join(cols) + "|"


def trow(cells):
    return "  " + " & ".join(cells) + " \\\\ \\hline"


def thd(text):
    """A head cell: bold and centred (kdpu-master.sty, D51 item 12)."""
    return f"\\thd{{{text}}}"


def hrow(cells):
    """A head row: every non-empty cell in \\thd."""
    return trow([thd(x) if x else "" for x in cells])


def table(caption, label, cols, header_lines, rows, notes=None):
    """The tables of section 3.3 and the short appendix tables: in-text longtables as well (D51, D56)."""
    return longtable(caption, label, cols, header_lines, rows, notes)


def longtable(caption, label, cols, header_lines, rows, notes=None):
    n = len(cols)
    out = [f"\\begin{{longtable}}{{{colspec(cols)}}}",
           f"  \\caption{{{caption}}}\\label{{{label}}}\\\\", "  \\hline"] + header_lines + \
          ["  \\endfirsthead", f"  \\tablecontinued{{{n}}}", "  \\hline"] + header_lines + ["  \\endhead"] + rows + \
          ["\\end{longtable}"]
    if notes:
        out += [f"{{\\kdputablefont\\raggedright\\noindent {notes}\\par}}"]
    return "\n".join(out)


def figure(body, caption, label):
    return "\n".join(["\\begin{figure}[htb]", "  \\centering", f"  \\begin{{tikzpicture}}{TIKZ_OPTS}"] + body +
                     ["  \\end{tikzpicture}", f"  \\caption{{{caption}}}{label}", "\\end{figure}"])


def c(x):
    """A TikZ coordinate number."""
    v = round(float(x), 3)
    return f"{0.0 if v == 0 else v:.3f}"


def _final_round(result, iid):
    return result["items_final"][iid]["rounds"][-1]


def _proposal(result, iid):
    for r in result["rounds_order"]:
        it = result["rounds"][r]["items"].get(iid)
        if it:
            return it["proposal"]
    return iid.split(".")[0]


def _current(result):
    return sorted((i for i, f in result["items_final"].items() if f["final_status"] != "superseded"), key=skey)


def _proposals(result, records=None):
    ps = set((result.get("secondary", {}).get("proposals") or {}))
    ps |= {_proposal(result, i) for i in result["items_final"]}
    if records:
        for d in records["dispositions"].values():
            ps |= set(d["by_proposal"])
    return sorted(ps, key=skey)


def _indicator_cols(n_props, lab_w=6.0, total_w=1.3):
    """Indicator column, one narrow column per proposal and a wider «Разом» column (about 16,6 cm in all)."""
    w = max(0.9, (16.6 - lab_w - total_w - (n_props + 2) * PAD_CM) / n_props)
    return [col(lab_w)] + [col(w, "c")] * n_props + [col(total_w, "c")]


def version(result, iid):
    if re.search(r"\.N\d+$", iid):
        return "нове"
    m = re.search(r"v(\d+)$", iid)
    if m:
        return m.group(1)
    return "2" if result["items_final"].get(iid, {}).get("parent_id") else "1"


def arrow(pair):
    return pair.replace("->", "→")


# ------------------------------------------------------------------ 3.3

def td4(result, sfx=""):
    props = _proposals(result)
    first = result["rounds_order"][0]
    cur = _current(result)
    finals = result["items_final"]
    supported = result.get("secondary", {}).get("proposals") or {}

    def per(fn):
        vals = [fn(p) for p in props]
        return vals + [sum(vals)]

    def n_first(p, status=None):
        return sum(1 for i, v in result["rounds"][first]["items"].items()
                   if v["proposal"] == p and (status is None or v["status"] == status))

    def n_final_round(p, status=None):
        return sum(1 for i in cur if _proposal(result, i) == p and
                   (status is None or result["rounds"][_final_round(result, i)]["items"][i]["status"] == status))

    def n_final_status(p, status):
        return sum(1 for i in cur if _proposal(result, i) == p and finals[i]["final_status"] == status)

    rows = [("Пунктів у R1", per(lambda p: n_first(p))),
            ("Консенсус доцільності в R1", per(lambda p: n_first(p, "consensus"))),
            ("Пунктів в останньому раунді", per(lambda p: n_final_round(p))),
            ("Консенсус доцільності в останньому раунді", per(lambda p: n_final_round(p, "consensus"))),
            ("Консенсус недоцільності в останньому раунді", per(lambda p: n_final_round(p, "rejection"))),
            ("Без консенсусу в останньому раунді", per(lambda p: n_final_round(p, "none")))]
    nc = per(lambda p: n_final_round(p, "not_classified"))
    if nc[-1]:
        rows.append(("Не класифіковано в останньому раунді", nc))
    always = ("consensus", "stable_no_consensus", "unstable_after_three", "single_round")
    for st in ("consensus", "rejection", "stable_no_consensus", "unstable_after_three", "open", "single_round",
               "not_determined"):
        vals = per(lambda p, st=st: n_final_status(p, st))
        if st in always or vals[-1]:
            rows.append((f"Підсумковий статус: {FINAL_STATUS_UK[st]}", vals))
    rows.append(("Консенсус після зворотного зв’язку",
                 per(lambda p: sum(1 for i in cur if _proposal(result, i) == p and finals[i]["consensus_after_feedback"]))))
    sup = [fmt(bool(supported.get(p, {}).get("supported"))) for p in props]
    sup.append(f"{sum(1 for p in props if supported.get(p, {}).get('supported'))} з {len(props)}")
    body = [trow([esc(lab)] + [str(v) for v in vals]) for lab, vals in rows]
    body.append(trow(["Підтримана (додатковий аналіз)"] + sup))
    cols = _indicator_cols(len(props))
    header = [hrow(["Показник"] + [esc(p) for p in props] + ["Разом"])]
    caf = [i for i in cur if finals[i]["consensus_after_feedback"]]
    wtxt = "; ".join(f"{r} {fmt(result['rounds'][r]['w']['W'])}" +
                     (f" ({rt.p_text(result['rounds'][r]['w']['p'])})" if "p" in result["rounds"][r]["w"] else "")
                     for r in result["rounds_order"] if result["rounds"][r].get("w"))
    stab = "; ".join(f"{arrow(k)}~– {sum(1 for v in st.values() if v['stable'] is True)} з {len(st)}"
                     for k, st in result.get("stability", {}).items())
    notes = ("Примітки. Останній раунд~– останній раунд, у якому оцінено пункт; пункти, замінені новими версіями "
             f"({fmt(result.get('final_counts', {}).get('superseded', 0))}), до рядків останнього раунду й підсумкового "
             "статусу не входять. Підтримана~– щонайменше 75\\% пунктів пропозиції мають консенсус доцільності в "
             "останньому раунді й жоден не має консенсусу недоцільності (додатковий аналіз). Консенсус після "
             "зворотного зв’язку~– підсумковий консенсус доцільності пункту, який не мав консенсусу доцільності "
             "у першому раунді, в якому оцінювали пункт або його вихідну версію: "
             f"{', '.join(esc(i) for i in caf) if caf else 'немає'}.")
    if wtxt:
        notes += f" Коефіцієнт W Кендалла (описово): {wtxt}."
    if stab:
        notes += f" Стабільних пунктів ($S \\le 0{{,}}15$): {stab}."
    cap = f"Консенсус за пропозиціями в R1 і в останньому раунді {SIM}"
    return table(cap, f"tab:delphi-consensus{sfx}", cols, header, body, notes)


def _shares(counts):
    tot = sum(counts.get(str(k), 0) for k in range(1, 6))
    if not tot:
        return None
    return [counts.get(str(k), 0) / tot for k in range(1, 6)]


def _pool(blocks):
    out = Counter()
    for b in blocks:
        for k, v in b["counts"].items():
            out[k] += v
    return dict(out)


def _bar(lines, key, rnd, label, y, counts):
    s = _shares(counts)
    if s is None:
        return
    x = -(s[0] + s[1] + s[2] / 2) * BAR_WIDTH
    edges = [x]
    for v in s:
        edges.append(edges[-1] + v * BAR_WIDTH)
    for k in range(5):
        if s[k] > 0:
            lines.append(f"  \\filldraw[fill={GREY[k + 1]}, draw=black, line width=0.2pt] ({c(edges[k])},{c(y)}) "
                         f"rectangle ({c(edges[k + 1])},{c(y + BAR_H)}); % seg {key} {rnd} {k + 1}")
    lines.append(f"  \\node[anchor=east] at ({c(-BAR_WIDTH - 0.15)},{c(y + BAR_H / 2)}) {{{label}}};")
    lines.append(f"  \\node[anchor=west] at ({c(BAR_WIDTH + 0.1)},{c(y + BAR_H / 2)}) "
                 f"{{{pct(s[3] + s[4], 0)}\\%}};")                  # style guide §3: «95\%», no space


def _axis(lines, top, bottom):
    lines.append(f"  \\draw[densely dashed] (0,{c(top + 0.1)}) -- (0,{c(bottom - 0.1)});")
    lines.append(f"  \\draw ({c(-BAR_WIDTH)},{c(bottom - 0.1)}) -- ({c(BAR_WIDTH)},{c(bottom - 0.1)});")
    for frac, txt in ((-1, "100"), (-0.5, "50"), (0, "0"), (0.5, "50"), (1, "100")):
        x = frac * BAR_WIDTH
        lines.append(f"  \\draw ({c(x)},{c(bottom - 0.1)}) -- ({c(x)},{c(bottom - 0.2)}) "
                     f"node[below] {{{txt}}};")
    lines.append(f"  \\node at (0,{c(bottom - 0.95)}) {{частка оцінок, \\%}};")
    y = bottom - 1.65
    x = -BAR_WIDTH
    for k in range(1, 6):
        lines.append(f"  \\filldraw[fill={GREY[k]}, draw=black, line width=0.2pt] ({c(x)},{c(y)}) "
                     f"rectangle ({c(x + 0.35)},{c(y + 0.35)});")
        lines.append(f"  \\node[anchor=west] at ({c(x + 0.4)},{c(y + 0.175)}) {{{k}}};")
        x += 1.0
    lines.append(f"  \\node[anchor=north west, text width={c(2 * BAR_WIDTH)}cm, inner sep=0pt] at "
                 f"({c(-BAR_WIDTH)},{c(y - 0.2)}) "
                 "{оцінка: 1~– зовсім недоцільно, 5~– цілком доцільно; ліворуч від нуля~– оцінки 1, 2 і половина "
                 "оцінок 3, праворуч~– решта; число праворуч від смуги~– частка оцінок 4–5};")


def fd2(result, sfx=""):
    first = result["rounds_order"][0]
    cur = _current(result)
    lines, y = [], 0.0
    top = y + BAR_H
    for p in _proposals(result):
        r1 = [v for v in result["rounds"][first]["items"].values() if v["proposal"] == p]
        fin = [result["rounds"][_final_round(result, i)]["items"][i] for i in cur if _proposal(result, i) == p]
        if r1:
            _bar(lines, p, "R1", f"{esc(p)}, R1", y, _pool(r1))
            y -= BAR_H + 0.06
        if fin:
            _bar(lines, p, "final", f"{esc(p)}, останній", y, _pool(fin))
            y -= BAR_H + 0.06
        y -= 0.25
    _axis(lines, top, y + BAR_H)
    cap = (f"Розподіл оцінок пунктів кожної пропозиції в R1 і в останньому раунді {SIM} (частки оцінок; пункти, "
           "замінені новими версіями, в останньому раунді не враховано)")
    return figure(lines, cap, f"\\label{{fig:delphi-distribution{sfx}}}")


def _item_bars(result):
    """[(proposal, [(item, [(rnd_key, label, counts)])])] for F-D2 per item."""
    first = result["rounds_order"][0]
    out = []
    for p in _proposals(result):
        items = sorted((i for i in result["items_final"] if _proposal(result, i) == p), key=skey)
        rows = []
        for i in items:
            bars = []
            f = result["items_final"][i]
            if i in result["rounds"][first]["items"]:
                bars.append(("R1", f"{esc(i)}, R1", result["rounds"][first]["items"][i]["counts"]))
            last = f["rounds"][-1]
            if f["final_status"] != "superseded" and last != first:
                bars.append(("final", f"{esc(i)}, {esc(last)}", result["rounds"][last]["items"][i]["counts"]))
            if bars:
                rows.append((i, bars))
        if rows:
            out.append((p, rows))
    return out


def _group_height(rows):
    return sum(len(b) * (BAR_H + 0.04) + 0.14 for _, b in rows) + 0.25


def fd2_items(result, sfx="", max_height=MAX_FIGURE_HEIGHT):
    groups = _item_bars(result)
    parts, cur, h = [], [], 0.0
    for g in groups:
        gh = _group_height(g[1])
        if cur and h + gh > max_height:
            parts.append(cur)
            cur, h = [], 0.0
        cur.append(g)
        h += gh
    if cur:
        parts.append(cur)
    figs = []
    base = f"fig:delphi-distribution-items{sfx}"
    for k, part in enumerate(parts):
        lines, y = [], 0.0
        top = y + BAR_H
        for _, rows in part:
            for i, bars in rows:
                for rnd, label, counts in bars:
                    _bar(lines, i, rnd, label, y, counts)
                    y -= BAR_H + 0.04
                y -= 0.14
            y -= 0.25
        _axis(lines, top, y + BAR_H)
        props = [p for p, _ in part]
        span = props[0] if len(props) == 1 else f"{props[0]}–{props[-1]}"
        tail = f" (частина {k + 1}: {esc(span)})" if len(parts) > 1 else ""
        cap = (f"Розподіл оцінок за пунктами в R1 і в останньому раунді {SIM}{tail}; "
               "для пункту, заміненого новою версією, подано лише R1")
        if len(parts) == 1:
            label = f"\\label{{{base}}}"
        elif k == 0:
            label = f"\\label{{{base}}}\\label{{{base}-a}}"
        else:
            label = f"\\label{{{base}-{chr(ord('a') + k)}}}"
        figs.append(figure(lines, cap, label))
    return "\n\n".join(figs)


def td9(result, records):
    props = _proposals(result, records)
    rows, omitted = [], []
    for r in rt.RECORD_ROUNDS:
        d = records["dispositions"].get(r)
        if not d:
            continue
        for key, uk in DISP_UK.items():
            vals = [d["by_proposal"].get(p, {}).get(key, 0) for p in props]
            rows.append((f"{r}: {uk}", vals))
    rev = Counter(par.split(".")[0] for par, _, _ in records["revised_items"])
    rows.append(("Змінені пункти (нові версії)", [rev.get(p, 0) for p in props]))
    order = list(rt.RECORD_ROUNDS)
    for r in order:
        if r not in records["new_item_groups"]:
            continue
        if order.index(r) + 1 >= len(order):
            continue            # after the last round nothing is fielded (10.5)
        nxt = order[order.index(r) + 1]
        cnt = Counter(prop for _, prop, rr in records["new_items_fielded"] if rr == r)
        rows.append((f"Нові пункти, внесені до {nxt}", [cnt.get(p, 0) for p in props]))
    body = []
    for lab, vals in rows:
        if sum(vals) == 0:
            omitted.append(lab)
            continue
        body.append(trow([esc(lab)] + [str(v) for v in vals] + [str(sum(vals))]))
    for r in rt.RECORD_ROUNDS:
        if r in records["risk"]:
            book = records["risk"][r]["codebook"]
            vals = [sum(1 for code in book if code.split("-")[0] == p) for p in props]
            body.append(trow([f"Коди ризиків у {r}"] + [str(v) for v in vals] + [str(len(book))]))
    cols = _indicator_cols(len(props))
    header = [hrow(["Показник"] + [esc(p) for p in props] + ["Разом"])]
    logs = []
    for (a, b), crow in records["change_rows"].items():
        types = Counter(x["type"] for x in crow)
        det = ", ".join(f"{CHANGE_TYPE_UK.get(t, esc(t) or 'без типу')}~– {n}" for t, n in sorted(types.items()))
        logs.append(f"після {a}~– {len(crow)}" + (f" ({det})" if det else ""))
    notes = ("Примітки. Рішення щодо пропозицій змін, названих панеллю, ухвалює автор (з керівником); рішення "
             "«прийнято частково» після останнього раунду стосуються лише тексту роботи.")
    if logs:
        notes += " Рядки журналу змін пакета: " + "; ".join(logs) + "."
    if records["new_item_groups"]:
        notes += (" Груп запропонованих нових пунктів: " +
                  ", ".join(f"{r}~– {v['groups']}" for r, v in records["new_item_groups"].items()) + ".")
    if records["risk"]:
        notes += (" Записів ризиків (головний ризик учасника щодо пропозиції): " +
                  ", ".join(f"{r}~– {v['entries']}" for r, v in records["risk"].items()) +
                  "; коди ризиків з кількостями подано в табл.~\\ref{tab:delphi-risk-codes}.")
    notes += _omitted_note(omitted)
    cap = f"Рішення щодо пропозицій змін, зміни пунктів і коди ризиків за пропозиціями {SIM}"
    return table(cap, "tab:delphi-revisions", cols, header, body, notes)


# ------------------------------------------------------------------ appendix

def td3(result, r, k, sfx=""):
    items = result["rounds"][r]["items"]
    cols = [col(1.6), col(1.1, "c"), col(0.7, "c"), col(1.0, "c"), col(1.0, "c")] + [col(0.55, "c")] * 5 + \
           [col(1.2, "c"), col(1.2, "c"), col(2.9)]
    header = [hrow(["Пункт", "Версія", "$N$", "Ме", "IQR", "1", "2", "3", "4", "5", "4–5, \\%", "1–2, \\%",
                    "Статус"])]
    body = []
    for i in sorted(items, key=skey):
        s = items[i]
        body.append(trow([esc(i), version(result, i), fmt(s["n"]), fmt(s["median"], 1), fmt(s["iqr"])] +
                         [str(s["counts"].get(str(v), 0)) for v in range(1, 6)] +
                         [pct(s["share_agree"]), pct(s["share_disagree"]), TD3_STATUS_UK[s["status"]]]))
    versions = [f"{esc(i)} (оцінюється з {esc(result['items_final'][i]['rounds'][0])})"
                for i in sorted(items, key=skey) if version(result, i) not in ("1", "нове") and i in result["items_final"]]
    vtxt = "2 і більше~– змінене формулювання пункту" + (f" ({', '.join(versions)})" if versions else "")
    sl = result["rounds"][r].get("straight_lining")
    notes = ("Примітки. Ме~– медіана; IQR~– міжквартильний розмах $Q_3 - Q_1$ (квартилі за визначенням~7); 1–5~– "
             "кількість оцінок; статус: консенсус~– консенсус доцільності, недоцільність~– консенсус "
             f"недоцільності, немає~– консенсусу немає; версія: 1~– вихідне формулювання, {vtxt}, нове~– пункт, "
             "запропонований панеллю. Контрольні пункти подано в табл.~\\ref{tab:delphi-sentinels}.")
    if sl is not None:
        if sl:
            notes += (" Додатковий аналіз: однакову оцінку щонайменше 90\\% змістових пунктів раунду дали "
                      f"учасники {', '.join(esc(p) for p in sl)}; їхні відповіді не вилучено.")
        else:
            notes += (" Додатковий аналіз: учасників, які дали однакову оцінку щонайменше 90\\% змістових "
                      "пунктів раунду, немає.")
    cap = f"Результати оцінювання пунктів у раунді {esc(r)} {SIM}"
    return longtable(cap, f"tab:delphi-items-r{k}{sfx}", cols, header, body, notes)


def td5(result, sfx=""):
    cols = [col(4.8), col(2.3, "c")] + [col(1.5, "c")] * 5
    header = [hrow(["Раунд", "$W$", "$\\chi^2$", "df", "$p$", "$m$", "$n$"])]
    body = []
    for r in result["rounds_order"]:
        w = result["rounds"][r].get("w")
        if not w:
            continue
        body.append(trow([esc(r), fmt(w.get("W")), fmt(w["chi2"]) if "chi2" in w else "–",
                          str(w["df"]) if "df" in w else "–", p_cell(w.get("p")), str(w.get("m", "–")),
                          str(w.get("n", "–"))]))
    for pair, wc in result.get("w_common_items", {}).items():
        a, b = pair.split("->")
        body.append(trow([f"Спільні пункти {esc(a)} і {esc(b)}", f"{fmt(wc.get('W_' + a))} / {fmt(wc.get('W_' + b))}",
                          "–", "–", "–", str(wc["raters"]), str(wc["items"])]))
    notes = ("Примітка. $W$~– коефіцієнт конкордації Кендалла з поправкою на зв’язані ранги (описова статистика, "
             "не критерій консенсусу); $m$~– кількість учасників, які оцінили всі змістові пункти раунду; $n$~– "
             "кількість змістових пунктів; для спільних пунктів пари раундів (та сама версія, ті самі учасники) "
             "$W$ подано для першого / другого раунду пари.")
    cap = f"Коефіцієнт конкордації Кендалла $W$ за раундами {SIM}"
    return table(cap, f"tab:delphi-w{sfx}", cols, header, body, notes)


def td6(result, sfx=""):
    pairs = list(result.get("stability", {}))
    sec = result.get("secondary", {})
    # 11.7 (b) «change in IQR per item» (review M1): R1 -> R2 from the conformity block; R2 -> R3 by A-23
    iqr = [(sec.get(key) or {}).get("iqr_change") or {} for key in IQR_KEYS[:len(pairs)]]
    # ΔIQR column 1.3 cm: the bold head «ΔIQR*» is 2 pt wider than 1.2 cm with the class padding (overfull box)
    cols = [col(1.5)] + [col(0.6, "c"), col(0.95, "c"), col(0.9, "c"), col(1.0, "c"), col(1.3, "c")] * len(pairs) + \
        [col(max(3.0, 16.4 - 1.5 - 4.75 * len(pairs) - (2 + 5 * len(pairs)) * PAD_CM))]
    n = 1 + 5 * len(pairs) + 1
    head1 = "  & " + " & ".join(f"\\multicolumn{{5}}{{c|}}{{{thd(arrow(p))}}}" for p in pairs) + \
            f" & \\\\ \\cline{{2-{n - 1}}}"
    head2 = hrow(["Пункт"] + [x for k in range(len(pairs))
                              for x in ("$N$", "$S$", "Зміни", "Стабільно", "ΔIQR" + ("*" if k else ""))] +
                 ["Підсумковий статус"])
    body = []
    for i in sorted(result["items_final"], key=skey):
        f = result["items_final"][i]
        cells = [esc(i)]
        for k, p in enumerate(pairs):
            s = result["stability"][p].get(i)
            d = iqr[k].get(i) if k < len(iqr) else None
            if s is None:
                cells += ["–"] * 4
            else:
                st = "не визначено" if s["stable"] is None else fmt(bool(s["stable"]))
                cells += [str(s["n_pair"]), fmt(s["S"], 3), fmt(s["change_rate"]), st]
            cells.append("–" if d is None else num(d))
        fin = FINAL_STATUS_UK[f["final_status"]]
        if f["final_status"] == "superseded" and f.get("superseded_by"):
            fin += " " + esc(f["superseded_by"])
        if f.get("consensus_after_feedback"):
            fin += "; консенсус після зворотного зв’язку"
        body.append(trow(cells + [fin]))
    notes = ("Примітка. $N$~– кількість учасників, які оцінили пункт в обох раундах пари; $S$~– міра стабільності "
             "(стабільно, якщо $S \\le 0{,}15$ за $N \\ge 9$); зміни~– частка цих учасників, чия оцінка "
             "змінилася; ΔIQR~– зміна міжквартильного розмаху пункту між раундами пари в тих самих учасників "
             "(додатковий аналіз); «–»~– пункт у цій парі раундів не оцінювали.")
    if len(pairs) > 1:
        notes += (f" * ΔIQR для {', '.join(arrow(p) for p in pairs[1:])}~– додатковий аналіз; не передбачено "
                  "протоколом заздалегідь (A-23).")
    cap = f"Стабільність оцінок пунктів між раундами {SIM}"
    return longtable(cap, f"tab:delphi-stability{sfx}", cols, [head1, head2], body, notes)


def td7(result):
    r = result["retest"]
    cols = [col(3.0), col(1.6, "c"), col(3.4, "c"), col(3.0, "c"), col(3.0, "c")]
    header = [hrow(["Учасник", "$n$", "$\\kappa$ (квадратичні ваги)", "Точний збіг", "Збіг $\\pm 1$"])]
    body = [trow([esc(pid), str(v["n"]), num(v["kappa_quadratic"]), fmt(v["exact"]), fmt(v["within_one"])])
            for pid, v in sorted(r["per_panelist"].items())]
    if r.get("pooled"):
        v = r["pooled"]
        body.append(trow(["Разом", str(v["n"]), num(v["kappa_quadratic"]), fmt(v["exact"]), fmt(v["within_one"])]))
    notes = ("Примітка. Повторне оцінювання R1-RT: ті самі учасники, пакет і пункти R1 без зворотного зв’язку; "
             "контрольні пункти не враховано; $n$~– кількість пар оцінок. Порогового значення для $\\kappa$ немає; "
             "поряд подано частки точних збігів і збігів $\\pm 1$ (парадокс поширеності).")
    cap = f"Узгодженість повторного оцінювання (R1 і R1-RT) {SIM}"
    return table(cap, "tab:delphi-retest", cols, header, body, notes)


def _sens_text(s, name, why):
    if not s.get("needed"):
        return f"{name}: аналіз чутливості не знадобився ({why})."
    parts = []
    for r, v in s.get("rounds", {}).items():
        ch = v.get("changed_items") or []
        det = ", ".join(f"{esc(x['item'])} ({ROUND_STATUS_UK.get(x['from'], esc(x['from']))} → "
                        f"{ROUND_STATUS_UK.get(x['to'], esc(x['to']))})" for x in ch) or "класифікація не змінилася"
        parts.append(f"{esc(r)} ($N = {v['n_valid']}$)~– {det}")
    return f"{name} (без учасників {', '.join(esc(p) for p in s['excluded'])}): " + "; ".join(parts) + "."


def td8(result):
    order = [r for r in result["rounds_order"] if result["rounds"][r].get("sentinels")]
    sids = {r: sorted(result["rounds"][r]["sentinels"], key=skey) for r in order}
    flagged = set(result["sentinels"]["flagged"])
    pids = sorted({p for r in order for s in result["rounds"][r]["sentinels"].values() for p in s["by_panelist"]})
    ncol = sum(len(v) for v in sids.values())
    w = min(1.1, 9.6 / max(ncol, 1))
    cols = [col(2.4)] + [col(w, "c")] * ncol + [col(2.2, "c")]
    head1 = "  & " + " & ".join(f"\\multicolumn{{{len(sids[r])}}}{{c|}}{{{thd(esc(r))}}}" for r in order) + \
            f" & \\\\ \\cline{{2-{ncol + 1}}}"
    head2 = hrow(["Учасник"] + [esc(s) for r in order for s in sids[r]] + ["Позначено"])
    body = []
    for p in pids:
        cells = [str(result["rounds"][r]["sentinels"][s]["by_panelist"].get(p, "–")) for r in order for s in sids[r]]
        body.append(trow([esc(p)] + cells + [fmt(p in flagged)]))
    body.append(trow(["Медіана"] + [fmt(result["rounds"][r]["sentinels"][s]["median"], 1)
                                    for r in order for s in sids[r]] + ["–"]))
    sens = result.get("sensitivity", {})
    notes = ("Примітки. Контрольні пункти мають навмисну ваду й до статистик консенсусу не входять; їхні тексти й "
             "види вад наведено в додатку~\\ref{app:delphi}. Учасника позначають, якщо в R1 щонайменше два з трьох "
             "контрольних пунктів оцінено на 4–5; позначка діє в усіх раундах. Попередження на рівні панелі "
             f"(медіана контрольного пункту в R1 більша за 2): {fmt(bool(result['sentinels']['panel_warning']))}. ")
    notes += _sens_text(sens.get("S1_flagged", {}), "S1", "позначених учасників немає") + " "
    notes += _sens_text(sens.get("S2_blocked_attempts", {}), "S2",
                        "учасників із заблокованими спробами доступу поза пакет немає")
    cap = f"Оцінки контрольних пунктів за учасниками й раундами {SIM}"
    return table(cap, "tab:delphi-sentinels", cols, [head1, head2], body, notes)


def _agg_cell(a, key, kind):
    if a is None:
        return "–"
    if kind == "sum":
        v = a.get(f"{key}_sum", a.get(key))
        return "–" if v is None else (str(int(v)) if float(v).is_integer() else fmt(v))
    v = a.get(key)
    if v is None:
        return "–"
    return pct(v) if kind == "pct" else fmt(v, 0 if kind == "int" else 2)


def td10(desc, r="R1"):
    rd = desc["rounds"].get(r) or next(iter(desc["rounds"].values()))
    cols = [col(2.8)] + [col(1.9, "c"), col(1.9, "c"), col(1.9, "c"), col(2.0, "c"), col(2.2, "c"), col(2.2, "c")]
    header = [hrow(["Варіант або група", "Середня оцінка", "Оцінки 4–5, \\%", "Коментарі", "Довжина коментаря, знаків",
                    "Позначки про межі компетентності", "Згадки власної ролі"])]
    body = []
    fields = (("mean_rating", "num"), ("share_45", "pct"), ("n_comments", "sum"), ("comment_chars_mean", "int"),
              ("competence_notes", "sum"), ("role_refs", "sum"))
    for key, labels, order in (("by_arm", ARM_UK, ARM_ORDER), ("by_group", GROUP_UK, GROUP_ORDER)):
        agg = rd.get(key) or {}
        names = [n for n in order if n in agg] + sorted(n for n in agg if n not in order)
        for n in names:
            body.append(trow([esc(labels.get(n, n))] + [_agg_cell(agg[n], f, k) for f, k in fields]))
    pe = {}
    for rr, v in desc["rounds"].items():
        s = (v.get("position_effect") or {}).get("summary") or {}
        total = len((v.get("position_effect") or {}).get("panelists") or {})
        if s.get("n_defined"):
            pe[rr] = (f"{esc(rr)}~– медіана {num(s.get('median'))}, від {num(s.get('min'))} до {num(s.get('max'))}, "
                      f"визначено для {s['n_defined']} з {total} учасників")
        elif s:
            pe[rr] = f"{esc(rr)}~– не визначено"
    lengths = []
    for key, labels, order in (("by_arm", ARM_UK, ARM_ORDER), ("by_group", GROUP_UK, GROUP_ORDER)):
        agg = rd.get(key) or {}
        for n in [n for n in order if n in agg] + sorted(n for n in agg if n not in order):
            lengths.append(f"{esc(labels.get(n, n))} {_agg_cell(agg[n], 'risk_chars_mean', 'int')} / "
                           f"{_agg_cell(agg[n], 'change_chars_mean', 'int')}")
    notes = (f"Примітки. Раунд {esc(r)}; середні значення учасників варіанта (3 учасники) або групи (4 учасники), "
             "кількості коментарів, позначок і згадок~– суми. Варіант моделі, персона й рівень зусиль поєднані в "
             "кожному учасникові, тому відмінності не тлумачать як вплив моделі; статистичних критеріїв не "
             "застосовано. Середня довжина головного ризику / пропозиції змін, знаків: " + "; ".join(lengths) +
             ". Оцінки контрольних пунктів за учасниками подано в табл.~\\ref{tab:delphi-sentinels}.")
    if pe:
        main = [pe[k] for k in pe if k == r]
        rest = [pe[k] for k in pe if k != r]
        notes += (" Ефект позиції ($\\rho$ Спірмена між позицією пункту в особистому інструменті й оцінкою; "
                  "контрольні пункти не враховано): " + "; ".join(main) +
                  (("; " if main else "") + "описово: " + "; ".join(rest) if rest else "") + ".")
    cap = (f"Описові показники відповідей за варіантами моделі й професійними групами {SIM} "
           "(додатковий аналіз; автоматичний підрахунок за шаблонами)")
    return table(cap, "tab:delphi-tiers", cols, header, body, notes)


def td9b(records):
    rounds = [r for r in rt.RECORD_ROUNDS if r in records["risk"]]
    codes = sorted({code for r in rounds for code in records["risk"][r]["codebook"]} |
                   {code for r in rounds for code in records["risk"][r]["by_code"]}, key=skey)
    cols = [col(1.9), col(11.0)] + [col(0.95, "c")] * len(rounds)
    header = [hrow(["Код", "Визначення"] + [esc(r) for r in rounds])]
    body = []
    for code in codes:
        d = next((records["risk"][r]["codebook"][code] for r in reversed(rounds)
                  if code in records["risk"][r]["codebook"]), "")
        cells = [str(records["risk"][r]["by_code"].get(code, 0)) if code in records["risk"][r]["codebook"] or
                 code in records["risk"][r]["by_code"] else "–" for r in rounds]
        body.append(trow([esc(code), esc(d)] + cells))
    notes = ("Примітка. Число в стовпці раунду~– кількість записів ризиків (головний ризик учасника щодо "
             "пропозиції), яким присвоєно код; один запис може мати кілька кодів; «–»~– коду немає в кодовій книзі "
             "раунду. Коди запропонував агент ШІ; кожен код перевірив і затвердив автор разом із керівником.")
    cap = f"Коди ризиків, названих учасниками, з кількостями за раундами {SIM}"
    return longtable(cap, "tab:delphi-risk-codes", cols, header, body, notes)


def _omitted_note(omitted):
    """The td9 note on rows left out because every count is 0; labels contain commas, so «;» separates them."""
    if not omitted:
        return ""

    def inner(x):
        return x[0].lower() + x[1:] if len(x) > 1 and x[0].isupper() and x[1].islower() else x
    return " Рядки без жодного випадку не наведено: " + "; ".join(esc(inner(x)) for x in omitted) + "."


def _target(label):
    m = re.fullmatch(r"sec:(\d+)-(\d+)", label)
    if m:
        return f"{m.group(1)}.{m.group(2)}"
    m = re.fullmatch(r"sec:(\d+)", label)
    if m:
        return m.group(1)
    if re.fullmatch(r"app:[\w.-]+", label):
        return f"дод.~\\ref{{{esc(label)}}}"                       # an appendix letter alone is ambiguous
    return f"\\ref{{{esc(label)}}}" if re.fullmatch(r"[\w:.-]+", label) else esc(label)


def td9c(tt_rows):
    cols = [col(1.5), col(1.6), col(8.6), col(3.7)]
    header = [hrow(["ID", "Підрозділ", "Твердження для тексту роботи (робоче формулювання)",
                    "Пропозиції змін (R2; R3)"])]
    body = []
    for t in sorted(tt_rows, key=lambda x: skey(x["tt_id"])):
        tg = "; ".join(_target(x.strip()) for x in (t.get("targets") or "").split(";") if x.strip())
        chg = [x.strip() for k in ("chg_ids_r2", "chg_ids_r3") for x in (t.get(k) or "").split(";") if x.strip()]
        body.append(trow([esc(t["tt_id"]), tg or "–", esc(t.get("statement_uk") or ""),
                          "; ".join(esc(x) for x in chg) or "–"]))
    ids = [t["tt_id"] for t in tt_rows]
    tt = [i for i in ids if i.startswith("TT-")]
    other = [i for i in ids if not i.startswith("TT-")]
    notes = ("Примітка. Робочі формулювання тверджень, які мають бути в тексті роботи (тлумачення A-32); остаточне "
             "формулювання~– у вказаному підрозділі, де твердження позначено коментарем «\\% TT: ID».")
    if tt:
        notes += " Твердження TT-… випливають із рішень «прийнято частково» після раундів 2 і 3."
    for i in other:
        src = AUTHOR_DECISIONS.get(i, "окреме рішення автора")
        notes += f" {esc(i)}~– {src}, а не рішення щодо пропозиції змін панелі."
    cap = f"Робочі формулювання тверджень для тексту роботи за пропозиціями змін {SIM}"
    return longtable(cap, "tab:delphi-statements", cols, header, body, notes)


AUTHOR_DECISIONS = {"F-P2-1": "розкриття за рішенням автора D36 (2)"}
IQR_KEYS = ("conformity_first_to_second", "conformity_second_to_third")
CONFORMITY_ROWS = (("R1→R2, усі учасники", "conformity_first_to_second", False),
                   ("R1→R2, учасники повторного оцінювання", "conformity_first_to_second_retest_panelists", False),
                   ("R1→RT, ті самі учасники без зворотного зв’язку (контроль)", "conformity_retest_control", False),
                   ("R2→R3, усі учасники*", "conformity_second_to_third", True),
                   ("R2→R3, учасники повторного оцінювання*", "conformity_second_to_third_retest_panelists", True))
CONF_FILL = {"toward": "white", "lateral": "black!35", "away": "black!80"}
CONF_UK = {"toward": "до медіани", "lateral": "на тій самій відстані", "away": "від медіани"}


def fd3(result, sfx=""):
    sec = result.get("secondary", {})
    rows = [(lab, sec[key], a23) for lab, key, a23 in CONFORMITY_ROWS if sec.get(key)]
    mx = max([v["changes"] for _, v, _ in rows] + [1])
    scale = 12.0 / mx
    lines, y, any23 = [], 0.0, False
    for lab, v, a23 in rows:
        any23 |= a23
        lines.append(f"  \\node[anchor=south west, inner sep=1pt] at (0,{c(y)}) {{{lab}: змін {v['changes']} з "
                     f"{v['paired_ratings']}, індекс {num(v['index'])}}};")
        x = 0.0
        for k in ("toward", "lateral", "away"):
            wdt = v[k] * scale
            if wdt > 0:
                lines.append(f"  \\filldraw[fill={CONF_FILL[k]}, draw=black, line width=0.2pt] ({c(x)},{c(y - 0.4)}) "
                             f"rectangle ({c(x + wdt)},{c(y - 0.05)}); % conf {k} {v[k]}")
            x += wdt
        y -= 1.15
    for k, x in (("toward", 0.0), ("lateral", 3.2), ("away", 8.2)):
        lines.append(f"  \\filldraw[fill={CONF_FILL[k]}, draw=black, line width=0.2pt] ({c(x)},{c(y)}) "
                     f"rectangle ({c(x + 0.35)},{c(y + 0.35)});")
        lines.append(f"  \\node[anchor=west] at ({c(x + 0.4)},{c(y + 0.175)}) {{{CONF_UK[k]}}};")
    if any23:
        lines.append(f"  \\node[anchor=west, inner sep=0pt] at (0,{c(y - 0.55)}) "
                     "{* додатковий аналіз; не передбачено протоколом заздалегідь (A-23)};")
    cap = (f"Зміни оцінок відносно медіани пункту в попередньому раунді {SIM}: довжина смуги~– кількість змінених "
           "оцінок; індекс конформності~– (до медіани − від медіани) / кількість змін (додатковий аналіз)")
    return figure(lines, cap, f"\\label{{fig:delphi-conformity{sfx}}}")


def fd4(desc, records=None, r="R1"):
    rd = desc["rounds"].get(r) or next(iter(desc["rounds"].values()))
    pan = rd.get("panelists") or {}
    agg = rd.get("by_arm") or {}
    arms = [a for a in ARM_ORDER if a in agg] + sorted(a for a in agg if a not in ARM_ORDER)
    members = {a: list(agg[a].get("panelists") or []) for a in arms}
    if records and not any(members.values()):
        for pid, v in (records.get("panel") or {}).items():
            members.setdefault(v["arm"], []).append(pid)

    def x(v):
        return (v - 1) * 3.0
    lines, y = [], 0.0
    ys = []
    for a in arms:
        lines.append(f"  \\node[anchor=east] at (-0.3,{c(y)}) {{{esc(ARM_UK.get(a, a))}}};")
        lines.append(f"  \\draw[black!25] (0,{c(y)}) -- (12,{c(y)});")
        seen = Counter()
        for pid in sorted(members.get(a, [])):
            v = (pan.get(pid) or {}).get("mean_rating")
            if v is None:
                continue
            k = seen[round(v, 2)]
            seen[round(v, 2)] += 1
            dy = 0.14 * ((k + 1) // 2) * (1 if k % 2 else -1)
            lines.append(f"  \\draw[fill=white] ({c(x(v))},{c(y + 0.12 + dy)}) circle (0.08); % dot {esc(pid)}")
        m = agg[a].get("mean_rating")
        if m is not None:
            lines.append(f"  \\filldraw[fill=black] ({c(x(m) - 0.09)},{c(y - 0.09)}) rectangle "
                         f"({c(x(m) + 0.09)},{c(y + 0.09)}); % arm-mean {esc(a)}")
        ys.append(y)
        y -= 0.9
    base = y + 0.5
    lines.append(f"  \\draw (0,{c(base)}) -- (12,{c(base)});")
    for v in range(1, 6):
        lines.append(f"  \\draw ({c(x(v))},{c(base)}) -- ({c(x(v))},{c(base - 0.1)}) node[below] {{{v}}};")
    lines.append(f"  \\node at (6,{c(base - 0.85)}) {{середня оцінка змістових пунктів у {esc(r)}}};")
    ly = base - 1.5
    lines.append(f"  \\draw[fill=white] (0.2,{c(ly)}) circle (0.08);")
    lines.append(f"  \\node[anchor=west] at (0.35,{c(ly)}) {{учасник}};")
    lines.append(f"  \\filldraw[fill=black] (3.11,{c(ly - 0.09)}) rectangle (3.29,{c(ly + 0.09)});")
    lines.append(f"  \\node[anchor=west] at (3.45,{c(ly)}) {{середнє за варіантом моделі (3 учасники)}};")
    cap = (f"Середні оцінки учасників за варіантами моделі в {esc(r)} {SIM} (додатковий аналіз; варіант моделі, "
           "персона й рівень зусиль поєднані в кожному учасникові)")
    return figure(lines, cap, "\\label{fig:delphi-tiers}")


# ------------------------------------------------------------------ assembly

def render_all(result, desc, records, tt_rows=None, max_figure_height=MAX_FIGURE_HEIGHT):
    track = result["track"]
    sfx = "" if track == "A" else f"-track{track.lower()}"
    objs = {"td4-consensus": td4(result, sfx), "fd2-distribution": fd2(result, sfx)}
    for k, r in enumerate(result["rounds_order"], start=1):
        objs[f"td3-r{k}"] = td3(result, r, k, sfx)
    objs["td5-w"] = td5(result, sfx)
    objs["td6-stability"] = td6(result, sfx)
    objs["fd2-items"] = fd2_items(result, sfx, max_figure_height)
    objs["fd3-conformity"] = fd3(result, sfx)
    if track == "A":
        if result.get("retest") and result["retest"].get("per_panelist"):
            objs["td7-retest"] = td7(result)
        if any(result["rounds"][r].get("sentinels") for r in result["rounds_order"]):
            objs["td8-sentinels"] = td8(result)
        if records:
            objs["td9-revisions"] = td9(result, records)
            if records["risk"]:
                objs["td9b-risk-codes"] = td9b(records)
        if desc:
            objs["td10-tiers"] = td10(desc)
            objs["fd4-tiers"] = fd4(desc, records)
        if tt_rows:
            objs["td9c-statements"] = td9c(tt_rows)
    return {(n + sfx): HEADER + tex + "\n" for n, tex in objs.items()}


def load_descriptives(root, track):
    f = Path(root) / "materials" / "delphi" / "analysis" / f"track-{track}-descriptives.json"
    return json.loads(f.read_bytes().decode("utf-8")) if f.exists() else None


def load_tt_rows(root):
    f = Path(root) / "docs" / "specs" / "delphi-thesis-statements.csv"
    if not f.exists():
        return None
    with open(f, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def _say(text):
    sys.stdout.buffer.write((text + "\n").encode("utf-8"))
    sys.stdout.flush()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(dcommon.REPO_ROOT))
    ap.add_argument("--out-dir")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--tracks", default="A")
    a = ap.parse_args(argv)
    out_dir = Path(a.out_dir) if a.out_dir else Path(a.root) / "my_thesis" / "generated" / "delphi"
    objs = {}
    for t in [x.strip() for x in a.tracks.split(",") if x.strip()]:
        res = rt.load_result(a.root, t)
        if res is None:
            _say(f"трек {t}: немає track-{t}-summary.json; об’єкти не створено")
            continue
        desc = load_descriptives(a.root, t) if t == "A" else None
        records = rt.load_records(a.root) if t == "A" else None
        tt = load_tt_rows(a.root) if t == "A" else None
        if t == "A" and desc is None:
            if len(res["rounds_order"]) >= 3:       # review m13: after R3 td10 and fd4 are required (fail closed)
                _say(f"помилка: немає analysis/track-{t}-descriptives.json, а після третього раунду td10-tiers і "
                     "fd4-tiers обов’язкові (спершу analyze.py --track A); нічого не записано")
                return 1
            _say(f"пропущено td10-tiers, fd4-tiers: немає analysis/track-{t}-descriptives.json")
        if t == "A" and not tt:
            _say("пропущено td9c-statements: немає docs/specs/delphi-thesis-statements.csv")
        objs.update(render_all(res, desc, records, tt))
    if not objs:
        return 1
    if a.check:
        problems = []
        for name, tex in sorted(objs.items()):
            f = out_dir / f"{name}.tex"
            if not f.exists():
                problems.append(f"немає файла {name}.tex")
            elif f.read_bytes() != tex.encode("utf-8"):
                problems.append(f"{name}.tex: відрізняється від повторного створення")
        if out_dir.exists():
            for f in sorted(out_dir.glob("*.tex")):
                if OWN_RX.match(f.stem) and f.stem not in objs:
                    problems.append(f"зайвий файл {f.name}")
        for p in problems:
            _say(p)
        return 1 if problems else 0
    for name, tex in objs.items():
        dcommon.write_text_lf(out_dir / f"{name}.tex", tex)
    _say(f"written {len(objs)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
