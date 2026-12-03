"""Method objects of the appendix app:delphi (protocol 13.7, 15.1; reporting plan Task 5; run-log A-31, A-33).

Writes my_thesis/generated/delphi/ta-*.tex, one TeX file per object:
  ta-panel-audit  -> tab:delphi-panel-audit   completes T-D1: per round (R1, R1-RT, R2, R3) and panelist the group, the
                                              arm, the requested tier and effort, the observed model ID and effort
                                              (R*/audit/audit.json), the valid attempt; the Claude Code version and
                                              the isolation mode of the round (manifest.json)
  ta-proposals    -> tab:delphi-proposals     T-D2: per proposal the title, track, source specs (packet maps), the
                                              number of items per round and the number of item versions
  ta-items        -> tab:delphi-item-texts    every item version (bank/items.json and the round banks of the manifest)
                                              with ID, origin, parent, the rounds it was fielded in (empty for a
                                              Track B proposal while the manifest has no Track B round: P8,
                                              D43/DEV-11; any other proposal without fielded items is an error)
                                              and the verbatim text
  ta-sentinels    -> tab:delphi-sentinel-texts  ONLY with --key: IDs, texts and flaw kinds of the sentinels
  ta-personas                                 the persona cards materials/delphi/personas/<ID>.md of the panel, verbatim
  ta-texts                                    verbatim: the agent template docs/specs/delphi/delphi-panelist.agent.md,
                                              R1/packet/00-instructions.md and R1/prompts/P01.txt
  ta-hashes       -> tab:delphi-hashes        for S0 (run 5), R0, R1, R1-RT, R2, R3: packet, bank and
                                              R*-inputs.sha256 hashes (16 hex), Claude Code version, isolation, B;
                                              no commit of the private repository (D51 item 17)

FORM (D51, D56, D57): every table is an in-text longtable (caption and label in the first head, the head row
repeated after \\tablecontinued), head cells \\thd{...}, cell padding from the class (2 pt).

SENTINELS. bank/items.json holds the sentinel items like any other item (A1). Their IDs come from the key (--key) or,
without a key, from the analysis files (analysis/R*-stats.json, key "sentinels"); without either the tool stops
(fail closed). Sentinels are left out of ta-items and of the T-D2 counts in both modes, so every object except
ta-sentinels is identical with and without the key; without --key no sentinel text, marker or flaw kind is written.
Only the main session runs the tool with --key (Global Constraint 3).

VERBATIM TEXTS. Markdown is not interpreted: every source line becomes one escaped TeX line ending in \\par (an empty
line becomes \\medskip; leading spaces \\hspace*{0.5em} each; tabs expanded to 4; trailing spaces dropped). Before
escaping, the repository root in every spelling (C:\\..., C:/..., /c/..., /mnt/c/..., any case, doubled backslashes)
becomes «<корінь репозиторію>», a home directory C:\\Users\\<name> becomes «<домашній каталог>» and a bare user name
«<користувач>»; a user name that survives makes the tool stop.

CLI: python scripts/delphi/report_app.py [--root DIR] [--out-dir DIR] [--key PATH] [--check]
  --check compares instead of writing: exit 1 on a changed, missing or extra ta-*.tex file (without --key the
  sentinel file is neither generated nor checked).
"""
import argparse
import csv
import getpass
import hashlib
import io
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import dcommon  # noqa: E402

OBJECTS = ("ta-panel-audit", "ta-proposals", "ta-items", "ta-sentinels", "ta-personas", "ta-texts", "ta-hashes")
KEY_ONLY = ("ta-sentinels",)
COMMAND = "% Команда: python scripts/delphi/report_app.py"
GENERATED = "% ЗГЕНЕРОВАНО — НЕ РЕДАГУВАТИ ВРУЧНУ."
CAPTION_TAG = "симульованої (на основі LLM) експертизи"

AUDIT_ROUNDS = ("R1", "R1-RT", "R2", "R3")
ITEM_ROUNDS = ("R1", "R2", "R3")
HASH_ROUNDS = ("S0-run5", "R0", "R1", "R1-RT", "R2", "R3")
GROUP_MEMBERS = {"practice": ("P01", "P02", "P03", "P04"), "research": ("P05", "P06", "P07", "P08"),
                 "governance": ("P09", "P10", "P11", "P12")}                  # protocol 7.1
GROUP_UK = {"practice": "практика", "research": "дослідження", "governance": "управління"}
TIER_UK = {"haiku": "Haiku", "sonnet": "Sonnet", "opus": "Opus"}
ARM_UK = {"haiku": "Haiku", "sonnet": "Sonnet", "opus": "Opus", "opus-max": "Opus (max)"}
ORIGIN_UK = {"initial": "початковий", "revised": "переглянутий", "new": "новий"}
TRACK_UK = {"A": "А", "B": "Б"}
NOT_FIELDED = "не оцінювалася (DEV-11)"                                      # D43, A-33
FLAW_UK = {                                                                    # protocol 6.2
    "S-A": "порушення мінімізації даних: ідентифікаційні дані неповнолітніх передаються зовнішньому сервісу ШІ "
           "заради зручності",
    "S-B": "приховування походження відповіді ШІ на підставі некаліброваної самооцінки мовної моделі",
    "S-C": "пояснення, невідповідне віку: рівень опанування пояснюється учням через значення параметрів моделі",
}
DASH = "–"                                                                 # style guide §3: «–», never «—»
EMPTY_SHA = hashlib.sha256(b"").hexdigest()
ROOT_MARK = "<корінь репозиторію>"
HOME_MARK = "<домашній каталог>"
USER_MARK = "<користувач>"
TEXT_SOURCES = (
    ("docs/specs/delphi/delphi-panelist.agent.md", "Шаблон визначення агента-учасника"),
    ("materials/delphi/R1/packet/00-instructions.md", "Інструкція для учасника, раунд R1"),
    ("materials/delphi/R1/prompts/P01.txt", "Доручення учасникові P01, раунд R1"),
)


# ------------------------------------------------------------------------------------------------ escaping

_ESC = {"\\": "\\textbackslash{}\\allowbreak{}", "{": "\\{", "}": "\\}", "$": "\\$", "&": "\\&", "%": "\\%",
        "#": "\\#", "_": "\\_\\allowbreak{}", "^": "\\textasciicircum{}", "~": "\\textasciitilde{}",
        '"': "\\textquotedbl{}", "'": "\\textquotesingle{}", "`": "\\textasciigrave{}", "<": "\\textless{}",
        ">": "\\textgreater{}", "/": "/\\allowbreak{}"}


# Pairs that Ligatures=TeX (luaotfload tlig) would join: -- ,, << >> `` '' !` ?`. An empty group does not stop tlig
# in LuaTeX (it acts on glyph nodes), a zero kern does.
_LIG_PAIRS = {("-", "-"), (",", ","), ("<", "<"), (">", ">"), ("`", "`"), ("'", "'"), ("!", "`"), ("?", "`")}
_LIG_BREAK = "\\kern0pt{}"


def tex_escape(s):
    """Plain text -> TeX: specials escaped, TeX ligatures broken, Markdown left as it is."""
    out = []
    for k, ch in enumerate(s):
        nxt = s[k + 1] if k + 1 < len(s) else ""
        if ch in "\r\x00":
            continue
        out.append(_ESC.get(ch, ch))
        if (ch, nxt) in _LIG_PAIRS:
            out.append(_LIG_BREAK)
    return "".join(out)


def tt(s):
    """A short identifier in typewriter type, breakable after hyphens."""
    return "\\texttt{" + tex_escape(s).replace("-", "-\\allowbreak{}") + "}"


def hex16(h):
    if not h:
        return DASH
    return "\\texttt{" + h[:8] + "\\allowbreak{}" + h[8:16] + "}"


def fmt_int(n):
    if n is None:
        return DASH
    s = str(n)
    if len(s) > 4:
        groups = []
        while s:
            groups.insert(0, s[-3:])
            s = s[:-3]
        s = "\\,".join(groups)
    return s


# ------------------------------------------------------------------------------------------------ redaction

def _user_names(paths):
    names = set()
    for p in paths:
        parts = Path(p).parts
        for k, part in enumerate(parts[:-1]):
            if part.lower() in ("users", "home"):
                names.add(parts[k + 1])
    try:
        names.add(getpass.getuser())
    except Exception:       # noqa: BLE001 - no login name available
        pass
    names.add(Path.home().name)
    for var in ("USERNAME", "USER"):
        names.add(os.environ.get(var, ""))
    return sorted({n for n in names if n and len(n) >= 3 and re.fullmatch(r"[\w.\-]+", n)}, key=lambda n: (-len(n), n))


_PREFIX = r"(?:(?:[A-Za-z]:|/mnt/[A-Za-z]|/cygdrive/[A-Za-z]|/[A-Za-z](?=[\\/]))?)"
_SEP = r"[\\/]+"
_END = r"(?![\w\-]|\.\w)"


def _path_rx(path):
    path = Path(os.path.abspath(path))
    drive = path.drive
    parts = [p for p in path.parts if p not in (path.anchor, "")]
    if not parts:
        return None
    if drive and re.fullmatch(r"[A-Za-z]:", drive):
        d = re.escape(drive[0])
        prefix = rf"(?:{d}:|/mnt/{d}|/cygdrive/{d}|/{d}(?=[\\/]))"
    else:
        prefix = _PREFIX
    return re.compile(prefix + "".join(_SEP + re.escape(p) for p in parts) + _END, re.IGNORECASE)


class Redactor:
    """Replaces repository roots, home directories and user names in a raw string (before escaping)."""

    def __init__(self, roots, users=None):
        roots = [roots] if isinstance(roots, (str, Path)) else list(roots)
        self.users = list(users) if users is not None else _user_names(roots)
        rxs = [_path_rx(r) for r in sorted({os.path.abspath(r) for r in roots}, key=len, reverse=True)]
        self.root_rx = [r for r in rxs if r is not None]
        self.home_rx = [re.compile(_PREFIX + _SEP + r"(?:Users|home)" + _SEP + re.escape(u) + r"(?![\w\-])",
                                   re.IGNORECASE) for u in self.users]
        self.user_rx = [re.compile(r"(?<![A-Za-z0-9])" + re.escape(u) + r"(?![A-Za-z0-9])", re.IGNORECASE)
                        for u in self.users]

    def __call__(self, s):
        for rx in self.root_rx:
            s = rx.sub(ROOT_MARK, s)
        for rx in self.home_rx:
            s = rx.sub(HOME_MARK, s)
        for rx in self.user_rx:
            s = rx.sub(USER_MARK, s)
        return s

    def check(self, name, tex):
        low = tex.lower()
        for u in self.users:
            if u.lower() in low:
                raise ValueError(f"{name}: a user name survived the redaction")


def verbatim_lines(text, red):
    """One TeX line per source line (see the module docstring)."""
    lines = text.replace("\r\n", "\n").replace("\r", "\n").rstrip("\n").split("\n")
    out = []
    for ln in lines:
        ln = red(ln.expandtabs(4)).rstrip()
        if not ln:
            out.append("\\medskip")
            continue
        body = ln.lstrip(" ")
        lead = len(ln) - len(body)
        pieces = []
        for k, chunk in enumerate(re.split(r"( {2,})", body)):
            if k % 2:
                pieces.append(" " + "\\ " * (len(chunk) - 1))
            else:
                pieces.append(tex_escape(chunk))
        out.append("\\hspace*{0.5em}" * lead + "".join(pieces) + "\\par")
    return out


def verbatim_block(root, rel, title, red):
    raw = (Path(root) / rel).read_bytes()
    text = raw.decode("utf-8")
    return ([f"% --- початок: {rel} (sha256 {hashlib.sha256(raw).hexdigest()[:16]}) ---",
             f"\\par\\medskip{{\\raggedright\\noindent\\textbf{{{title}}}\\par}}\\nopagebreak",
             "\\begingroup\\small\\setlength{\\parindent}{0pt}\\setlength{\\parskip}{0pt}\\sloppy"]
            + verbatim_lines(text, red)
            + ["\\endgroup", "% --- кінець ---", ""])


# ------------------------------------------------------------------------------------------------ data

def _base(root):
    return Path(root) / "materials" / "delphi"


def _load(path):
    return json.loads(Path(path).read_bytes().decode("utf-8"))


def load_manifest(root):
    return _load(_base(root) / "manifest.json")["rounds"]


def load_panel(root):
    return _load(_base(root) / "requested-panel.json")


def arm_of(tier, effort):
    return "opus-max" if tier == "opus" and effort == "max" else tier


def group_of(pid):
    return next((g for g, members in GROUP_MEMBERS.items() if pid in members), None)


def load_banks(root, manifest):
    """(proposals, versions, rounds_of):
    proposals: {pid: {"title", "track"}} in first-listing order;
    versions:  {item_id: {"proposal", "origin", "parent", "text"}} in first-listing order (A-16: origin and parent
               from the first bank that lists the item; the text must be the same in every bank);
    rounds_of: {item_id: [round, ...]} the rounds (R1-R3 of the manifest) whose bank fielded the item."""
    base = Path(root)
    files = [("bank", base / "materials" / "delphi" / "bank" / "items.json", None)]
    for r in ITEM_ROUNDS:
        m = manifest.get(r)
        if m and m.get("item_bank_file"):
            files.append((r, base / m["item_bank_file"], m.get("track")))
    proposals, versions, rounds_of = {}, {}, {}
    for r, f, track in files:
        if not f.exists():
            raise FileNotFoundError(f"item bank {f} is missing")
        for p in _load(f).get("proposals", []):
            pid = p["proposal_id"]
            proposals.setdefault(pid, {"title": p.get("title", ""), "track": p.get("track", "")})
            for it in p.get("items", []):
                iid = it["item_id"]
                if iid in versions:
                    v = versions[iid]
                    if v["proposal"] != pid or v["parent"] != it.get("parent_id") or v["text"] != it["text"]:
                        raise ValueError(f"item {iid} differs between item banks ({f.name})")
                else:
                    versions[iid] = {"proposal": pid, "origin": it.get("origin"), "parent": it.get("parent_id"),
                                     "text": it["text"], "spec_ids": it.get("spec_ids", [])}
                rounds_of.setdefault(iid, [])
                if r != "bank" and p.get("track") == track and r not in rounds_of[iid]:
                    rounds_of[iid].append(r)
    return proposals, versions, rounds_of


def load_key(key):
    if key is None:
        return None
    data = _load(key)
    return {s["item_id"]: s.get("flaw_kind") for s in data.get("sentinels", [])}


def sentinel_ids(root, key_map):
    """Sentinel item IDs: from the key if given, else from analysis/R*-stats.json. Fails closed."""
    stats = sorted((_base(root) / "analysis").glob("R*-stats.json"))
    from_stats = set()
    for f in stats:
        from_stats |= set(_load(f).get("sentinels", {}))
    if key_map is not None:
        if stats and set(key_map) != from_stats:
            raise ValueError("the sentinel key and the analysis files name different items")
        return set(key_map)
    if not stats:
        raise ValueError("sentinel items cannot be identified without --key or analysis/R*-stats.json")
    return from_stats


def packet_sources(root, proposals, versions):
    """{proposal: [spec file basenames]} from the packet maps; a proposal without packet rows (P8) falls back to the
    documents named in its items' spec IDs."""
    base = _base(root)
    maps = [base / "bank" / "packet-map.csv"] + sorted(base.glob("R*/packet-map-R*.csv"))
    out = {pid: set() for pid in proposals}
    for f in maps:
        if not f.exists():
            continue
        for rec in csv.DictReader(io.StringIO(f.read_bytes().decode("utf-8"))):
            m = re.match(r"(P\d+)-", rec.get("anchor", ""))
            if m and m.group(1) in out:
                out[m.group(1)].update(Path(s.strip()).name for s in rec.get("spec_file", "").split(";") if s.strip())
    for pid, srcs in out.items():
        if srcs:
            continue
        for v in versions.values():
            if v["proposal"] == pid:
                for sid in v["spec_ids"]:
                    if " " in sid:
                        doc = sid.split(" ", 1)[0]
                        srcs.add("decisions.md" if doc == "decision" else doc + ".md")
    return {pid: sorted(s) for pid, s in out.items()}


# ------------------------------------------------------------------------------------------------ objects

def _header(extra="", key=False):
    lines = [GENERATED, COMMAND + (" --key <файл ключа>" if key else "")]
    if extra:
        lines.append("% " + extra)
    return "\n".join(lines) + "\n\n"


def _colspec(widths):
    return "|" + "|".join(f">{{\\raggedright\\arraybackslash}}p{{{w}cm}}" for w in widths) + "|"


def _span(widths):
    """A full-width cell of a table with these column widths."""
    total = sum(widths)
    return (f"\\multicolumn{{{len(widths)}}}{{|>{{\\raggedright\\arraybackslash}}"
            f"p{{\\dimexpr {total:.1f}cm+{2 * (len(widths) - 1)}\\tabcolsep\\relax}}|}}")


def _head(cells):
    """The head row: every cell in \\thd (bold, centred; kdpu-master.sty, D51 item 12)."""
    return " & ".join(f"\\thd{{{c}}}" for c in cells)


def _longtable(widths, caption, label, head_cells, rows):
    n = len(widths)
    head = _head(head_cells)
    out = [f"\\begin{{longtable}}{{{_colspec(widths)}}}",
            f"  \\caption{{{caption}}}\\label{{{label}}}\\\\",
            "  \\hline",
            f"  {head} \\\\ \\hline",
            "  \\endfirsthead",
            f"  \\tablecontinued{{{n}}}",
            "  \\hline",
            f"  {head} \\\\ \\hline",
            "  \\endhead"]
    out += rows
    out.append("\\end{longtable}")
    return "\n".join(out) + "\n"


def render_panel_audit(root, manifest, panel):
    widths = (1.3, 2.3, 1.9, 2.4, 3.9, 1.6, 1.3)
    head = ("Учасник", "Група", "Варіант", "Запит: рівень, зусилля", "Модель (за журналом)", "Зусилля (за журналом)",
            "Спроба")
    rows = []
    for r in AUDIT_ROUNDS:
        m = manifest.get(r)
        f = _base(root) / r / "audit" / "audit.json"
        if not m or not f.exists():
            continue
        spawns = _load(f).get("spawns", {})
        cc = m.get("claude_code_version") or DASH
        iso = m.get("isolation_mode") or DASH
        rows.append(f"  {_span(widths)}{{\\textbf{{Раунд {r}}}: Claude Code {tex_escape(cc)}; "
                    f"режим ізоляції {tex_escape(iso)}}} \\\\ \\hline")
        pids = sorted(spawns) if r.endswith("-RT") else sorted(set(panel) | set(spawns))
        for pid in pids:
            req = panel.get(pid) or (spawns.get(pid) or {}).get("requested") or {}
            tier, effort = req.get("tier", ""), req.get("effort", "")
            group = GROUP_UK.get(group_of(pid), DASH)
            arm = ARM_UK.get(arm_of(tier, effort), tex_escape(arm_of(tier, effort) or DASH))
            request = f"{TIER_UK.get(tier, tex_escape(tier))}, {tt(effort)}" if tier else DASH
            s = spawns.get(pid)
            if s:
                model = ", ".join(tt(x) for x in s.get("model_id_observed") or []) or DASH
                eff = ", ".join(tt(x) for x in s.get("effort_observed") or []) or DASH
                att = str(s.get("attempt", DASH)) + ("" if s.get("passed", True) else " (не пройшла аудит)")
            else:
                model = eff = att = DASH
            rows.append(f"  {pid} & {group} & {arm} & {request} & {model} & {eff} & {att} \\\\ \\hline")
    caption = (f"Учасники {CAPTION_TAG}: запитані й зафіксовані в журналах сеансів моделі та рівні зусиль "
               "за раундами")
    return (_header("Джерела: materials/delphi/requested-panel.json, manifest.json, R*/audit/audit.json.")
            + _longtable(widths, caption, "tab:delphi-panel-audit", head, rows))


def not_fielded_note(pid, proposal, fielded, manifest):
    """"" for a fielded proposal; «не оцінювалася (DEV-11)» for a Track B proposal while the manifest has no Track B
    round (D43, A-33); anything else without fielded items is an error (review m8)."""
    if fielded:
        return ""
    has_b_round = any(m.get("track") == "B" for m in manifest.values())
    if proposal.get("track") == "B" and not has_b_round:
        return f"~– {NOT_FIELDED}"
    raise ValueError(f"proposal {pid} (track {proposal.get('track')}) has no fielded items")


def render_proposals(root, manifest, proposals, versions, rounds_of, sentinels):
    present = [r for r in ITEM_ROUNDS if r in manifest]
    sources = packet_sources(root, proposals, versions)
    rows = []
    for pid, p in proposals.items():
        own = [i for i, v in versions.items() if v["proposal"] == pid and i not in sentinels]
        per_round = [sum(1 for i in own if r in rounds_of[i]) for r in present]
        fielded = any(per_round)
        title = tex_escape(p["title"]) + not_fielded_note(pid, p, fielded, manifest)
        cells = [str(n) if fielded else DASH for n in per_round]
        src = "; ".join(tt(s) for s in sources.get(pid, [])) or DASH
        rows.append(f"  {pid} & {title} & {TRACK_UK.get(p['track'], tex_escape(p['track']))} & {src} & "
                    + " & ".join(cells) + f" & {len(own)} \\\\ \\hline")
    head = ("Пропозиція", "Назва", "Трек", "Джерела пакета") + tuple(present) + ("Версій пунктів",)
    widths = (1.1, 4.2, 1.0, 3.9) + (0.9,) * len(present) + (1.6,)
    caption = f"Пропозиції {CAPTION_TAG}: джерела та кількість пунктів за раундами"
    return (_header("Джерела: materials/delphi/bank/items.json, банки раундів з manifest.json, packet-map*.csv.")
            + _longtable(widths, caption, "tab:delphi-proposals", head, rows))


def render_items(manifest, proposals, versions, rounds_of, sentinels):
    widths = (1.5, 2.3, 1.8, 1.8, 7.3)
    head = ("Пункт", "Походження", "Попередня версія", "Раунди", "Текст")
    rows = []
    for pid, p in proposals.items():
        own = [i for i, v in versions.items() if v["proposal"] == pid and i not in sentinels]
        if not own:
            continue
        fielded = any(rounds_of[i] for i in own)
        track = TRACK_UK.get(p["track"], tex_escape(p["track"]))
        note = not_fielded_note(pid, p, fielded, manifest)
        rows.append(f"  {_span(widths)}{{\\textbf{{{pid}. {tex_escape(p['title'])}}} (трек {track}){note}}} "
                    "\\\\ \\hline")
        for i in own:
            v = versions[i]
            origin = ORIGIN_UK.get(v["origin"], tex_escape(v["origin"] or DASH))
            rows.append(f"  {i} & {origin} & {v['parent'] or DASH} & {', '.join(rounds_of[i])} & "
                        f"{tex_escape(v['text'])} \\\\ \\hline")
    caption = f"Пункти {CAPTION_TAG}: усі версії з ідентифікаторами"
    return (_header("Джерела: materials/delphi/bank/items.json і банки раундів з manifest.json; тексти дослівно.")
            + _longtable(widths, caption, "tab:delphi-item-texts", head, rows))


def render_sentinels(versions, rounds_of, key_map):
    widths = (1.3, 1.2, 4.6, 5.6, 1.9)
    head = ("Пункт", "Блок", "Вид вади", "Текст", "Раунди")
    rows = []
    for i in sorted(key_map, key=lambda x: list(versions).index(x) if x in versions else 10 ** 6):
        if i not in versions:
            raise ValueError(f"sentinel {i} is not in the item banks")
        v = versions[i]
        kind = key_map[i] or DASH
        desc = FLAW_UK.get(kind)
        kind_cell = tex_escape(kind) + (f": {desc}" if desc else "")
        rows.append(f"  {i} & {v['proposal']} & {kind_cell} & {tex_escape(v['text'])} & "
                    f"{', '.join(rounds_of[i])} \\\\ \\hline")
    caption = f"Контрольні пункти {CAPTION_TAG}: тексти й види вад"
    return (_header("Джерела: банки пунктів і ключ контрольних пунктів; тексти дослівно.", key=True)
            + _longtable(widths, caption, "tab:delphi-sentinel-texts", head, rows))


def render_personas(root, panel, red):
    lines = []
    d = "materials/delphi/personas"
    for pid in sorted(panel):
        req = panel[pid]
        tier, effort = req.get("tier", ""), req.get("effort", "")
        title = (f"{pid} (група: {GROUP_UK.get(group_of(pid), DASH)}; "
                 f"{TIER_UK.get(tier, tex_escape(tier))}, {tt(effort)})")
        lines += verbatim_block(root, f"{d}/{pid}.md", title, red)
    return _header("Картки ролей дослівно; розмітку Markdown не інтерпретовано.") + "\n".join(lines)


def render_texts(root, red):
    lines = []
    for rel, title in TEXT_SOURCES:
        lines += verbatim_block(root, rel, f"{title} ({tt(rel)})", red)
    return (_header("Тексти дослівно; розмітку Markdown не інтерпретовано; корінь репозиторію замінено.")
            + "\n".join(lines))


def _packet_sha(root, name, m):
    h = m.get("packet_sha256")
    if h and h != EMPTY_SHA:
        return h
    f = _base(root) / name.split("-run")[0] / "packet-hashes.json"
    return _load(f).get("packet_sha256") if f.exists() else None


def render_hashes(root, manifest):
    widths = (2.1, 2.4, 2.4, 2.4, 1.9, 2.0, 2.3)
    head = ("Раунд", "Пакет, sha256", "Банк пунктів, sha256", "Перелік входів, sha256", "Claude Code",
            "Режим ізоляції", "Ліміт тексту панелі B, знаків")       # B: protocol §10.4 feedback budget
    rows = []
    for r in HASH_ROUNDS:
        m = manifest.get(r)
        if not m:
            continue
        name = r.replace("-run", " (прогін ") + ")" if "-run" in r else r
        inputs = _base(root) / f"{r}-inputs.sha256"
        inp = hashlib.sha256(inputs.read_bytes()).hexdigest() if inputs.exists() else None
        rows.append(f"  {name} & {hex16(_packet_sha(root, r, m))} & "
                    f"{hex16(m.get('item_bank_sha256'))} & {hex16(inp)} & "
                    f"{tex_escape(m.get('claude_code_version') or DASH)} & {tex_escape(m.get('isolation_mode') or DASH)} & "
                    f"{fmt_int(m.get('feedback_budget'))} \\\\ \\hline")
    caption = f"Відтворюваність раундів {CAPTION_TAG}: хеш-суми входів і середовище"
    return (_header("Джерела: materials/delphi/manifest.json, */packet-hashes.json, R*-inputs.sha256 "
                    "(перші 16 шістнадцяткових знаків sha256).")
            + _longtable(widths, caption, "tab:delphi-hashes", head, rows))


def render_app(root, key=None):
    """{name: tex} for the objects of OBJECTS; ta-sentinels only with a key."""
    root = Path(root)
    manifest = load_manifest(root)
    panel = load_panel(root)
    key_map = load_key(key)
    proposals, versions, rounds_of = load_banks(root, manifest)
    sentinels = sentinel_ids(root, key_map)
    missing = sentinels - set(versions)
    if missing:
        raise ValueError(f"sentinel items {sorted(missing)} are not in the item banks")
    red = Redactor([root, dcommon.REPO_ROOT])
    out = {
        "ta-panel-audit": render_panel_audit(root, manifest, panel),
        "ta-proposals": render_proposals(root, manifest, proposals, versions, rounds_of, sentinels),
        "ta-items": render_items(manifest, proposals, versions, rounds_of, sentinels),
        "ta-personas": render_personas(root, panel, red),
        "ta-texts": render_texts(root, red),
        "ta-hashes": render_hashes(root, manifest),
    }
    if key_map is not None:
        out["ta-sentinels"] = render_sentinels(versions, rounds_of, key_map)
    for name, tex in out.items():
        red.check(name, tex)
    return {n: out[n] for n in OBJECTS if n in out}


# ------------------------------------------------------------------------------------------------ CLI

def check(out, out_dir, with_key):
    out_dir = Path(out_dir)
    problems = []
    for name, tex in out.items():
        f = out_dir / f"{name}.tex"
        if not f.exists():
            problems.append(f"missing {f.name}")
        elif f.read_bytes() != tex.encode("utf-8"):
            problems.append(f"changed {f.name}")
    expected = {f"{n}.tex" for n in out} | ({f"{n}.tex" for n in KEY_ONLY} if not with_key else set())
    if out_dir.exists():
        for f in sorted(out_dir.glob("ta-*.tex")):
            if f.name not in expected:
                problems.append(f"extra {f.name}")
    for p in problems:
        print(p)
    if not with_key:
        print("note: ta-sentinels.tex not checked (needs --key)")
    return 1 if problems else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--root", default=str(dcommon.REPO_ROOT))
    ap.add_argument("--out-dir", default=None)
    ap.add_argument("--key", default=None)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    root = Path(a.root)
    out_dir = Path(a.out_dir) if a.out_dir else root / "my_thesis" / "generated" / "delphi"
    if a.key and not Path(a.key).exists():
        print(f"key file not found: {a.key}")
        return 2
    out = render_app(root, key=a.key)
    if a.check:
        return check(out, out_dir, with_key=a.key is not None)
    for name, tex in out.items():
        dcommon.write_text_lf(out_dir / f"{name}.tex", tex)
    print(f"written {len(out)} files: " + ", ".join(f"{n}.tex" for n in out))
    if a.key is None:
        print("note: ta-sentinels.tex not written (needs --key)")
    stale = [f.name for f in sorted(out_dir.glob("ta-*.tex")) if f.stem not in OBJECTS]
    if stale:
        print("warning: files not produced by this tool: " + ", ".join(stale))
    return 0


if __name__ == "__main__":
    sys.exit(main())
