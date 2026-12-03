"""Qualitative records between Delphi rounds (docs/specs/delphi-protocol.md 10.2, amendment A1; plan
docs/plans/2026-11-30-delphi-r2.md Tasks 3, 4 and interpretations A-01...A-14; R2 -> R3 and the final round: plan
docs/plans/2026-12-01-delphi-r3.md Task 1 and interpretations A-15...A-27).

Rounds and modes:
  R1 -> R2      records, cap and lot of new items, versions and new items, change rows of every kind (A-01...A-14).
  R2 -> R3      no new items (A-10): every remaining candidate group becomes not_fielded; the R3 bank holds only the
                items open after R2 (analyze.open_after(root, "R2"), called at run time) plus the sentinels, in R2 order,
                each carried at its R2 version as origin "initial" with change_note null (A-15, A-16); change rows only
                [implementation] and [fidelity] (A-17); a version only of a carried item.
  R3 (final)    FINAL_ROUNDS: no --next; skeletons write no revisions CSV, check has the records stage only, the
                digest has no change sections; groups become not_fielded (A-24); dispositions carry no change_ids,
                «прийнято» is impossible and «прийнято частково» is thesis-only (A-26, A-08); the records stage also
                requires a code on every RISK row and an example_id on every codebook row (A-25).

Part A - inputs for the main session's qualitative pass:
  pool       --round R1 [--check]   analysis/<R>-comment-pool.json = dcommon.dump_json(feedback.build_pool(...)) over the
                                    round's valid responses (first valid attempt; attempts failed by the round's
                                    audit.json are skipped). Byte-identical to `feedback.py --pool-out` for the same
                                    responses. --check recomputes and compares (exit 1 on any difference).
  worksheets --round R1             (bank: the round's own bank, round_bank_path; --bank overrides)
                                    analysis/<R>-worksheets/P<k>.md, one per proposal of the round's track: (1) item
                                    table (ID, text, median, IQR, share of 4-5, status; sentinels omitted - the private
                                    key is read at run time), (2) every CHG entry, (3) every NEW entry with the rationale
                                    of its first panelist, (4) item comments only for items whose status is not
                                    «consensus», (5) every RISK entry. No panelist IDs.
  skeletons  --round R1 --next R2   revisions/<R>-dispositions.csv, revisions/<R>-new-item-assignments.csv,
                                    revisions/<R>-to-<next>.csv (header only), analysis/<R>-risk-codes.csv,
                                    analysis/<R>-risk-codebook.csv (header only). Never overwrites (exit 1, nothing
                                    written, if any target exists). Final round (--round R3, no --next): the same
                                    without the revisions CSV.

Part B - cap, lot, next bank and mechanical checks:
  groups --round R1 [--finalize]    revisions/<R>-new-item-groups.csv (group_id,new_ids,proposal,distinct_panelists,
                                    decision,resulting_item_id,reason) from the assignments CSV and the recorded pool's
                                    panelist map; new_ids joined by ';'. Without --finalize: decision candidate (>= 2
                                    distinct panelists) or not_candidate_single; existing declined_* decisions and
                                    reasons of unchanged groups are kept. --finalize: declines are validated (reason;
                                    candidates only), then the remaining candidates are ordered by (-distinct, proposal
                                    number, lot(master, R, "new-item-lot", "+".join(sorted(new_ids)))) and accepted
                                    greedily up to 2 per proposal and 8 per round -> included with P<k>.N<j> in selection
                                    order, else not_selected_cap. After R2 and R3 (NO_NEW_ITEMS_AFTER) every remaining
                                    candidate becomes not_fielded with NOT_FIELDED_REASON and no item ID (A-10, A-24).
                                    Idempotent.
  codebook-lot --round R1           analysis/<R>-risk-codebook.csv example_id = sorted members[lot(master, R,
                                    "risk-example", "+".join(sorted members)) mod n] (codes in the codes CSV split on ';').
  next-bank --round R1 --next R2    <next>/items-<next>.json from the round's bank and revisions/<R>-to-<next>-items.json:
                                    next round's track only, bank_version = <next>, same master_seed, parents replaced in
                                    place (origin revised, parent_id; other fields default to the parent's), new items
                                    appended (origin new, fixed change_note). Pairs R1 -> R2 and R2 -> R3 only.
  next-bank --round R2 --next R3    R3/items-R3.json: the R2 bank filtered to analyze.open_after(root, "R2") plus the
                                    sentinels of --key (A-15, A-16); versions only of carried items; no new items.
  check --round R1 --next R2 --stage records|changes|freeze [--proposal Pk]
  check --round R3 --stage records  (final round: records only)
                                    Mechanical checks of the records; stages are cumulative (records < changes < freeze);
                                    --proposal limits the records stage. Prints «qual check: OK» or the problems (exit 1).
                                    changes/freeze also require finalized groups equal to a fresh cap-and-lot run;
                                    a [wording] version needs R1 status «none» and >= 2 distinct panelists among the
                                    triggers on the parent item or the CHG/RISK entries of its proposal; [editorial]
                                    rows name anchors, never a whole P<k>.md; [fidelity] rows (a correction of a
                                    passage that misdescribes the system; no triggers needed; may version items; rule
                                    (a) does not apply) name code/spec evidence (Project/… or docs/specs/<f>.md#… /
                                    §…) and a packet anchor in `affected`, and the rationale names the evidence file;
                                    every changes.md entry (any markup: the
                                    line with a CH ID and the lines up to the next ID or heading) has <= 80 words and
                                    every CSV ID has an entry.
                                    R2 -> R3 (A-17): [design], [wording] and [editorial] rows, any [implementation]
                                    row other than CH-R2-01 on 00-instructions.md, new items, versions of items not
                                    carried into R3, included groups, the disposition «прийнято» and change_ids
                                    naming a non-[fidelity] row (policy rule 3) are refused; the freeze rebuilds the
                                    R3 bank, applies the stimulus rule to R3 items only and requires each R3 item to
                                    equal its R2 item except origin and change_note (closed items are not missing).
  digest --round R1 --next R2       reviews/<R>-qual-review.md for the author (no panelist IDs); --round R3 without
                                    --next: no change sections.
  mark-reviewed --round R1 --by TEXT --date YYYY-MM-DD [--target dispositions|codes]
                                    reviewed_by = "<by>, <date>" in every row of the dispositions (default) or risk codes.

Shared helpers: load_round_responses(root, round_code) and lot(master, round_code, purpose, name) =
int(sha256(f"{master}|{round}|{purpose}|{name}")[:8], 16) (A-09; `name` is "+".join(sorted(member IDs))).

All files are written as UTF-8 without BOM, with LF line endings. Global options: --root (project root, default the
repository), --bank (default materials/delphi/bank/items.json), --key (default materials/delphi/bank/sentinels.private.json).
"""
import argparse
import csv
import hashlib
import io
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_instrument as BI  # noqa: E402
import dcommon  # noqa: E402
import feedback as FB  # noqa: E402
import validate as V  # noqa: E402

DISPOSITIONS_HEADER = ["chg_id", "proposal", "disposition", "rationale", "change_ids", "reviewed_by"]
ASSIGNMENTS_HEADER = ["new_id", "proposal", "group_id"]
REVISIONS_HEADER = ["change_id", "item", "trigger_comment_ids", "change", "rationale", "affected", "commit"]
RISK_CODES_HEADER = ["risk_id", "proposal", "codes", "reviewed_by"]
CODEBOOK_HEADER = ["code", "definition", "example_id"]
FINAL_ROUNDS = ("R3", "R3-B")                          # protocol 10.5: no R4; records only, no change rows (A-26)


class QualError(Exception):
    """A user-facing error of the CLI (exit 1)."""


# ------------------------------------------------------------------ paths and loading

def delphi_dir(root):
    return Path(root) / "materials" / "delphi"


def resolve(root, path, default_rel):
    if path is None:
        return Path(root) / default_rel
    p = Path(path)
    return p if p.is_absolute() else Path(root) / p


def load_json(path):
    return json.loads(Path(path).read_bytes().decode("utf-8"))


def load_bank(root, bank_path=None):
    return load_json(resolve(root, bank_path, "materials/delphi/bank/items.json"))


def load_sentinels(root, key_path=None):
    """Sentinel item IDs from the private key (empty set if the key file does not exist)."""
    f = resolve(root, key_path, "materials/delphi/bank/sentinels.private.json")
    if not f.exists():
        return set()
    return {s["item_id"] for s in load_json(f).get("sentinels", [])}


def lot(master, round_code, purpose, name):
    """A-09: int(sha256(f"{master}|{round}|{purpose}|{name}")[:8], 16)."""
    return int(hashlib.sha256(f"{master}|{round_code}|{purpose}|{name}".encode("utf-8")).hexdigest()[:8], 16)


def audit_failed_names(root, round_code):
    """Response file names (P05.json, P05.try2.json) of attempts that the round's audit.json failed."""
    import analyze  # noqa: PLC0415  (one definition shared with analyze.load_study and feedback.load_previous_responses)
    return analyze.audit_failed_dir(delphi_dir(root) / round_code)[0]


def load_round_responses(root, round_code, panelists=None):
    """{pid: response} - first valid attempt per panelist; audit-failed attempts skipped; empty comments removed."""
    rd = delphi_dir(root) / round_code
    sel = V.select_valid_attempts(rd, panelists or dcommon.PANELISTS, audit_failed=audit_failed_names(root, round_code))
    return {pid: V.normalize_response(e["response"]) for pid, e in sel.items() if e["status"] == "valid"}


def build_round_pool(root, round_code, bank_path=None):
    bank = load_bank(root, bank_path)
    return FB.build_pool(load_round_responses(root, round_code), round_code, bank["master_seed"])


def pool_path(root, round_code):
    return delphi_dir(root) / "analysis" / f"{round_code}-comment-pool.json"


def round_proposals(bank, round_code):
    """Proposals of the round's track that carry items, in proposal-number order."""
    track = BI.ROUND_TRACK.get(round_code, "A")
    props = [p for p in bank["proposals"] if p.get("track", track) == track and p.get("items")]
    return sorted(props, key=lambda p: proposal_number(p["proposal_id"]))


def proposal_number(pid):
    m = re.fullmatch(r"P(\d+)", str(pid))
    return int(m.group(1)) if m else 99


# ------------------------------------------------------------------ CSV helpers

def csv_text(rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    for r in rows:
        w.writerow(r)
    return buf.getvalue()


def read_csv_dicts(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, header, rows):
    dcommon.write_text_lf(path, csv_text([header] + [[r.get(h, "") for h in header] if isinstance(r, dict) else r
                                                     for r in rows]))


# ------------------------------------------------------------------ pool

def cmd_pool(root, round_code, check=False, bank_path=None):
    text = dcommon.dump_json(build_round_pool(root, round_code, bank_path))
    out = pool_path(root, round_code)
    if check:
        if not out.exists():
            raise QualError(f"немає файла {out}")
        if out.read_bytes() != text.encode("utf-8"):
            raise QualError(f"{out.name}: відрізняється від повторного обчислення")
        return f"qual pool: OK ({out.name})"
    dcommon.write_text_lf(out, text)
    pool = json.loads(text)
    counts = {}
    for e in pool["entries"]:
        counts[e["kind"]] = counts.get(e["kind"], 0) + 1
    return f"written {out.name}: {len(pool['entries'])} entries " + json.dumps(counts, ensure_ascii=False)


# ------------------------------------------------------------------ worksheets

def _cell(text):
    return str(text).replace("\r", " ").replace("\n", " ").replace("|", "\\|")


def _num(x, digits=None):
    if x is None:
        return "—"
    if digits is not None:
        return f"{x:.{digits}f}".replace(".", ",")
    return f"{x:g}".replace(".", ",")


def _rationale(entry, responses):
    """Rationale of a NEW entry from the response of its first panelist (anonymised), or None."""
    pid = entry["panelists"][0]
    for p in responses.get(pid, {}).get("proposals", []):
        if p["proposal_id"] != entry["proposal"]:
            continue
        for n in p.get("new_items", []):
            if isinstance(n.get("text"), str) and FB.normalize_text(FB.anonymize(n["text"])) == entry["norm"]:
                r = n.get("rationale")
                return FB.anonymize(r) if isinstance(r, str) and r.strip() else None
    return None


def _entry_line(e):
    n = len(e["panelists"])
    return f"- **{e['id']}** (учасників: {n}): {_cell(e['text'])}"


def render_worksheet(round_code, proposal, pool, stats, sentinels, responses):
    pid = proposal["proposal_id"]
    entries = [e for e in pool["entries"] if e["proposal"] == pid]
    items = [it for it in proposal["items"] if it["item_id"] not in sentinels]
    st = stats.get("items", {})
    out = [f"# Робочий аркуш {pid}: {proposal.get('title', '')} (раунд {round_code})", "",
           "Згенеровано `scripts/delphi/qual.py worksheets`; тексти учасників подано дослівно, без ідентифікаторів "
           "учасників. Кількість учасників – кількість різних авторів однакового (після нормалізації) тексту.", "",
           f"## 1. Твердження (статистика раунду {round_code})", "",
           "| ID | Текст | Медіана | IQR | Частка 4–5 | Статус |", "|---|---|---|---|---|---|"]
    for it in items:
        s = st.get(it["item_id"], {})
        out.append(f"| {it['item_id']} | {_cell(it['text'])} | {_num(s.get('median'))} | {_num(s.get('iqr'))} | "
                   f"{_num(s.get('share_agree'), 2)} | {s.get('status', '—')} |")
    out += ["", "## 2. Що змінити (CHG)", ""]
    out += [_entry_line(e) for e in entries if e["kind"] == "CHG"] or ["(записів немає)"]
    out += ["", "## 3. Нові твердження (NEW)", ""]
    news = [e for e in entries if e["kind"] == "NEW"]
    for e in news:
        out.append(_entry_line(e))
        r = _rationale(e, responses)
        out.append(f"  - Обґрунтування: {_cell(r) if r else '—'}")
    if not news:
        out.append("(записів немає)")
    out += ["", "## 4. Коментарі до тверджень без консенсусу", ""]
    open_items = [it for it in items if st.get(it["item_id"], {}).get("status") != "consensus"]
    for it in open_items:
        out += [f"### {it['item_id']} – статус: {st.get(it['item_id'], {}).get('status', '—')}", ""]
        cs = [e for e in entries if e["kind"] == "C" and e["item"] == it["item_id"]]
        out += [_entry_line(e) for e in cs] or ["(коментарів немає)"]
        out.append("")
    if not open_items:
        out += ["(усі твердження цієї пропозиції досягли консенсусу)", ""]
    out += ["## 5. Головні ризики (RISK)", ""]
    out += [_entry_line(e) for e in entries if e["kind"] == "RISK"] or ["(записів немає)"]
    return "\n".join(out).rstrip("\n") + "\n"


def cmd_worksheets(root, round_code, bank_path=None, key_path=None):
    bank = load_bank(root, round_bank_path(root, round_code, bank_path))
    sentinels = load_sentinels(root, key_path)
    responses = load_round_responses(root, round_code)
    pool = FB.build_pool(responses, round_code, bank["master_seed"])
    pf = pool_path(root, round_code)
    if pf.exists() and pf.read_bytes() != dcommon.dump_json(pool).encode("utf-8"):
        raise QualError(f"{pf.name} не відповідає відповідям раунду; перегенеруйте його (qual.py pool)")
    stats_file = delphi_dir(root) / "analysis" / f"{round_code}-stats.json"
    if not stats_file.exists():
        raise QualError(f"немає {stats_file} (спочатку analyze.py)")
    stats = load_json(stats_file)
    out_dir = delphi_dir(root) / "analysis" / f"{round_code}-worksheets"
    written = []
    for p in round_proposals(bank, round_code):
        f = out_dir / f"{p['proposal_id']}.md"
        dcommon.write_text_lf(f, render_worksheet(round_code, p, pool, stats, sentinels, responses))
        written.append(f.name)
    return f"written {len(written)} worksheets: " + ", ".join(written)


# ------------------------------------------------------------------ skeletons

def check_next_round(round_code, next_round):
    """--next is given for every round except the final one (protocol 10.5: no R4); QualError otherwise."""
    if round_code in FINAL_ROUNDS:
        if next_round is not None:
            raise QualError(f"раунд {round_code} – останній (§10.5): наступного раунду немає, --next не задають")
    elif not next_round:
        raise QualError(f"для раунду {round_code} потрібен --next (наступний раунд)")


def skeleton_paths(root, round_code, next_round):
    """The skeleton files; no revisions CSV when next_round is None (the final round)."""
    d = delphi_dir(root)
    paths = {"dispositions": d / "revisions" / f"{round_code}-dispositions.csv",
             "assignments": d / "revisions" / f"{round_code}-new-item-assignments.csv",
             "revisions": d / "revisions" / f"{round_code}-to-{next_round}.csv",
             "risk_codes": d / "analysis" / f"{round_code}-risk-codes.csv",
             "codebook": d / "analysis" / f"{round_code}-risk-codebook.csv"}
    if next_round is None:
        del paths["revisions"]
    return paths


def cmd_skeletons(root, round_code, next_round=None, bank_path=None):
    check_next_round(round_code, next_round)
    paths = skeleton_paths(root, round_code, next_round)
    existing = [str(p) for p in paths.values() if p.exists()]
    if existing:
        raise QualError("файли вже існують (skeletons ніколи не перезаписує): " + ", ".join(existing))
    pool = build_round_pool(root, round_code, bank_path)
    es = pool["entries"]
    chg = [[e["id"], e["proposal"], "", "", "", ""] for e in es if e["kind"] == "CHG"]
    new = [[e["id"], e["proposal"], ""] for e in es if e["kind"] == "NEW"]
    risk = [[e["id"], e["proposal"], "", ""] for e in es if e["kind"] == "RISK"]
    write_csv(paths["dispositions"], DISPOSITIONS_HEADER, chg)
    write_csv(paths["assignments"], ASSIGNMENTS_HEADER, new)
    if "revisions" in paths:
        write_csv(paths["revisions"], REVISIONS_HEADER, [])
    write_csv(paths["risk_codes"], RISK_CODES_HEADER, risk)
    write_csv(paths["codebook"], CODEBOOK_HEADER, [])
    return f"written skeletons: {len(chg)} CHG, {len(new)} NEW, {len(risk)} RISK rows"


# ================================================================== part B: groups, cap and lot, next bank, checks

GROUPS_HEADER = ["group_id", "new_ids", "proposal", "distinct_panelists", "decision", "resulting_item_id", "reason"]
DECISIONS = ("candidate", "not_candidate_single", "declined_duplicate", "declined_out_of_scope", "included",
             "not_selected_cap", "not_fielded")
NO_NEW_ITEMS_AFTER = ("R2", "R2-B", "R3", "R3-B")      # A-10, A-24: no new items are fielded after these rounds
_NF_R2 = "у раунді 3 нових тверджень немає (§10.5; A-10)"
_NF_R3 = "наступного раунду немає (§10.5)"
NOT_FIELDED_REASON = {"R2": _NF_R2, "R2-B": _NF_R2, "R3": _NF_R3, "R3-B": _NF_R3}
NO_CHANGE_KINDS_R3 = ("design", "wording", "editorial")  # A-17: R2 -> R3 permits [implementation] and [fidelity] only
DISPOSITION_VALUES = ("прийнято", "прийнято частково", "не прийнято", "поза межами пропозиції")
TAGS = ("implementation", "design", "wording", "editorial", "fidelity")
NEW_ITEM_NOTE = "Нове твердження, запропоноване кількома учасниками."
CAP_PER_PROPOSAL = 2
CAP_PER_ROUND = 8
MAX_TEXT = 300                 # one-line rationale / change text after the tag
MAX_CHANGE_MD_WORDS = 80
MAX_ITEM_WORDS = 30
MAX_NOTE_WORDS = 80
THESIS_ONLY_PREFIX = "Текст роботи"
_TAG_RE = re.compile(r"^\[([a-z]+)\]\s*(.*)$", re.S)
_MAP_RE = re.compile(r"^\s*(P[1-8]\.N?\d+(?:v[2-9])?)\s*->\s*(P[1-8]\.N?\d+(?:v[2-9])?)\s*$")
_SHA_RE = re.compile(r"^[0-9a-f]{7,40}$")
_EVIDENCE_RE = re.compile(r"^(?:Project/\S+|docs/specs/[^#\s]+\.md(?:#\S+|\s+§\S+))$")
_ANCHOR_TOKEN_RE = re.compile(r"^(?:P[1-8]|X1)-§\d+(?:\.\d+)*$")
_PROPOSAL_FILE_RE = re.compile(r"^(?:P[1-8]|X1)\.md$")
_PACKET_TOKEN_RE = re.compile(r"^(?:(?:00-instructions|01-context|changes|P[1-8]|X1)\.md|(?:P[1-8]|X1)-§\d+(?:\.\d+)*)$")


def _lint():
    import lint_packet  # noqa: PLC0415  (frozen tool; imported lazily)
    return lint_packet


def _build_packet():
    import build_packet  # noqa: PLC0415
    return build_packet


def count_words(text):
    return _lint().count_words(text)


def round_bank_path(root, round_code, override=None):
    """The item bank the round was fielded with: bank/items.json for R1 (A1), else <R>/items-<R>.json."""
    if override:
        return resolve(root, override, "")
    d = delphi_dir(root)
    own = d / round_code / f"items-{round_code}.json"
    return own if round_code not in ("R1", "R1-RT") and own.exists() else d / "bank" / "items.json"


def load_pool_file(root, round_code):
    f = pool_path(root, round_code)
    if not f.exists():
        raise QualError(f"немає {f} (спочатку qual.py pool)")
    return load_json(f)


def revisions_dir(root):
    return delphi_dir(root) / "revisions"


def _split(cell, sep=";"):
    return [t.strip() for t in (cell or "").split(sep) if t.strip()]


def _one_line(text):
    return "\n" not in text and "\r" not in text


def _new_ids_name(ids):
    return "+".join(sorted(ids))


# ------------------------------------------------------------------ groups

def _assignment_groups(root, round_code, pool):
    """{group_id: {"new_ids", "proposal", "distinct"}} from the assignments CSV; raises on unassigned NEW entries."""
    f = revisions_dir(root) / f"{round_code}-new-item-assignments.csv"
    if not f.exists():
        raise QualError(f"немає {f}")
    by_id = {e["id"]: e for e in pool["entries"] if e["kind"] == "NEW"}
    rows = read_csv_dicts(f)
    seen, problems, groups = set(), [], {}
    for r in rows:
        nid, gid = r["new_id"], (r.get("group_id") or "").strip()
        if nid not in by_id:
            problems.append(f"{nid}: немає в пулі")
            continue
        if nid in seen:
            problems.append(f"{nid}: більше одного рядка")
        seen.add(nid)
        if not gid:
            problems.append(f"{nid}: не призначено групу")
            continue
        g = groups.setdefault(gid, {"new_ids": [], "proposals": set(), "panelists": set()})
        g["new_ids"].append(nid)
        g["proposals"].add(by_id[nid]["proposal"])
        g["panelists"].update(by_id[nid]["panelists"])
    problems += [f"{nid}: немає в файлі призначень" for nid in sorted(set(by_id) - seen)]
    out = {}
    for gid, g in groups.items():
        if len(g["proposals"]) != 1:
            problems.append(f"{gid}: записи з різних пропозицій {sorted(g['proposals'])}")
            continue
        prop = next(iter(g["proposals"]))
        if not re.fullmatch(rf"G-{re.escape(prop)}-\d\d", gid):
            problems.append(f"{gid}: ідентифікатор групи має бути G-{prop}-<nn>")
        out[gid] = {"new_ids": sorted(g["new_ids"]), "proposal": prop, "distinct": len(g["panelists"])}
    if problems:
        raise QualError("; ".join(problems))
    return out


def _group_sort_key(gid, g):
    return (proposal_number(g["proposal"]), gid)


def groups_path(root, round_code):
    return revisions_dir(root) / f"{round_code}-new-item-groups.csv"


def cmd_groups(root, round_code, finalize=False, bank_path=None):
    pool = load_pool_file(root, round_code)
    groups = _assignment_groups(root, round_code, pool)
    path = groups_path(root, round_code)
    existing = {r["group_id"]: r for r in read_csv_dicts(path)} if path.exists() else {}
    drift = declined_group_drift(existing, groups)
    if drift:
        raise QualError("; ".join(drift))
    rows = []
    for gid in sorted(groups, key=lambda x: _group_sort_key(x, groups[x])):
        g = groups[gid]
        row = {"group_id": gid, "new_ids": ";".join(g["new_ids"]), "proposal": g["proposal"],
               "distinct_panelists": str(g["distinct"]),
               "decision": "candidate" if g["distinct"] >= 2 else "not_candidate_single",
               "resulting_item_id": "", "reason": ""}
        old = existing.get(gid)
        if old and old.get("new_ids") == row["new_ids"]:
            dec = old.get("decision", "")
            if dec.startswith("declined_") or (finalize and dec in DECISIONS):
                row["decision"], row["reason"] = dec, old.get("reason", "")
        rows.append(row)
    if finalize:
        if not path.exists():
            raise QualError(f"немає {path} (спочатку qual.py groups без --finalize)")
        rows = finalize_groups(rows, load_bank(root, round_bank_path(root, round_code, bank_path))["master_seed"],
                               round_code)
    write_csv(path, GROUPS_HEADER, rows)
    counts = {}
    for r in rows:
        counts[r["decision"]] = counts.get(r["decision"], 0) + 1
    return f"written {path.name}: {len(rows)} groups " + json.dumps(counts, ensure_ascii=False)


def declined_group_drift(existing_rows, groups):
    """A recorded decline is never dropped silently: problems for declined groups whose membership changed or that
    no longer exist in the assignments (review finding 5)."""
    problems = []
    for gid, old in existing_rows.items():
        if not (old.get("decision") or "").startswith("declined_"):
            continue
        g = groups.get(gid)
        if g is None:
            problems.append(f"{gid}: відхилену групу ({old['decision']}) більше немає в призначеннях; "
                            f"видаліть її рядок з файла груп свідомо")
        elif ";".join(g["new_ids"]) != old.get("new_ids"):
            problems.append(f"{gid}: склад відхиленої групи ({old['decision']}) змінено: {old.get('new_ids')} -> "
                            f"{';'.join(g['new_ids'])}; перегляньте відхилення й поверніть рішення candidate вручну")
    return problems


def finalize_groups(rows, master, round_code):
    """Declines first (validated), then the cap: order by (-distinct, proposal number, lot), greedy 2/proposal, 8/round.

    After a round in NO_NEW_ITEMS_AFTER (R2: A-10; R3: no R4) nothing is fielded: every remaining candidate becomes
    not_fielded with NOT_FIELDED_REASON[round] and an empty resulting_item_id (A-24)."""
    problems = []
    for r in rows:
        d, n = r["decision"], int(r["distinct_panelists"])
        if d not in DECISIONS:
            problems.append(f"{r['group_id']}: невідоме рішення {d!r}")
        if d.startswith("declined_"):
            if n < 2:
                problems.append(f"{r['group_id']}: відхилити можна лише кандидата (учасників: {n})")
            if not (r.get("reason") or "").strip():
                problems.append(f"{r['group_id']}: відхилення без причини")
        elif d == "not_candidate_single" and n >= 2:
            problems.append(f"{r['group_id']}: {n} учасників – це кандидат")
    if problems:
        raise QualError("; ".join(problems))
    for r in rows:
        if r["decision"] in ("candidate", "included", "not_selected_cap", "not_fielded"):
            r["decision"], r["resulting_item_id"], r["reason"] = "candidate", "", ""
        elif r["decision"] == "not_candidate_single":
            r["resulting_item_id"] = ""
    cands = [r for r in rows if r["decision"] == "candidate"]
    if round_code in NO_NEW_ITEMS_AFTER:
        for r in cands:
            r["decision"], r["reason"] = "not_fielded", NOT_FIELDED_REASON[round_code]
        return rows
    cands.sort(key=lambda r: (-int(r["distinct_panelists"]), proposal_number(r["proposal"]),
                              lot(master, round_code, "new-item-lot", _new_ids_name(_split(r["new_ids"])))))
    per, total = {}, 0
    for r in cands:
        p = r["proposal"]
        if per.get(p, 0) >= CAP_PER_PROPOSAL:
            r["decision"], r["reason"] = "not_selected_cap", f"ліміт {CAP_PER_PROPOSAL} нових тверджень на пропозицію"
        elif total >= CAP_PER_ROUND:
            r["decision"], r["reason"] = "not_selected_cap", f"ліміт {CAP_PER_ROUND} нових тверджень на раунд"
        else:
            per[p] = per.get(p, 0) + 1
            total += 1
            r["decision"], r["resulting_item_id"] = "included", f"{p}.N{per[p]}"
    return rows


# ------------------------------------------------------------------ risk codebook lot

def risk_paths(root, round_code):
    d = delphi_dir(root) / "analysis"
    return d / f"{round_code}-risk-codes.csv", d / f"{round_code}-risk-codebook.csv"


def cmd_codebook_lot(root, round_code, bank_path=None):
    codes_f, book_f = risk_paths(root, round_code)
    codes, book = read_csv_dicts(codes_f), read_csv_dicts(book_f)
    known = [r["code"] for r in book]
    members = {c: [] for c in known}
    problems = []
    for r in codes:
        for c in _split(r.get("codes")):
            if c not in members:
                problems.append(f"{r['risk_id']}: код {c} відсутній у кодовій книзі")
                continue
            members[c].append(r["risk_id"])
    problems += [f"{c}: код не призначено жодному запису" for c, m in members.items() if not m]
    if problems:
        raise QualError("; ".join(problems))
    master = load_bank(root, round_bank_path(root, round_code, bank_path))["master_seed"]
    for r in book:
        m = sorted(set(members[r["code"]]))
        r["example_id"] = m[lot(master, round_code, "risk-example", _new_ids_name(m)) % len(m)]
    write_csv(book_f, CODEBOOK_HEADER, book)
    return f"written {book_f.name}: {len(book)} codes with example_id"


# ------------------------------------------------------------------ next bank

def edits_path(root, round_code, next_round):
    return revisions_dir(root) / f"{round_code}-to-{next_round}-items.json"


def load_edits(root, round_code, next_round):
    f = edits_path(root, round_code, next_round)
    if not f.exists():
        return {"revised": [], "new": []}
    e = load_json(f)
    return {"revised": e.get("revised") or [], "new": e.get("new") or []}


def _copy(obj):
    return json.loads(json.dumps(obj))


def build_next_bank(bank, edits, next_round, carried=None, sentinels=()):
    """The next round's bank: the next round's track only, parents replaced in place, N items appended (R2), or the
    open-item bank of R3 (_build_r3_bank). Other rounds are refused (review finding 8)."""
    if next_round == "R3":
        return _build_r3_bank(bank, edits, carried, sentinels)
    if next_round != "R2":
        raise ValueError(f"next-bank будує лише R2 і R3; банк {next_round} не передбачено")
    track = BI.ROUND_TRACK.get(next_round, "A")
    revised = {}
    for r in edits.get("revised", []):
        if r["parent_id"] in revised:
            raise ValueError(f"{r['parent_id']}: більше однієї нової версії")
        revised[r["parent_id"]] = r
    out = {"bank_version": next_round, "master_seed": bank["master_seed"], "proposals": []}
    used = set()
    for p in bank["proposals"]:
        if p.get("track", track) != track:
            continue
        np_ = {k: (v if k != "items" else []) for k, v in json.loads(json.dumps(p)).items()}
        for it in p.get("items", []):
            r = revised.get(it["item_id"])
            if r is None:
                np_["items"].append(json.loads(json.dumps(it)))
                continue
            used.add(it["item_id"])
            child = json.loads(json.dumps(it))
            child.update(item_id=r["item_id"], text=r["text"], origin="revised", change_note=r["change_note"],
                         parent_id=it["item_id"])
            for k in ("packet_refs", "claims", "spec_ids"):
                if r.get(k) is not None:
                    child[k] = list(r[k])
            np_["items"].append(child)
        for n in edits.get("new", []):
            if n["proposal_id"] != p["proposal_id"]:
                continue
            np_["items"].append({"item_id": n["item_id"], "text": n["text"], "origin": "new",
                                 "packet_refs": list(n.get("packet_refs") or []), "images": [],
                                 "change_note": NEW_ITEM_NOTE, "claims": list(n.get("claims") or []),
                                 "spec_ids": list(n.get("spec_ids") or []), "parent_id": None})
        out["proposals"].append(np_)
    missing = sorted(set(revised) - used)
    if missing:
        raise ValueError(f"немає батьківських тверджень у банку: {', '.join(missing)}")
    props = {p["proposal_id"] for p in out["proposals"]}
    stray = [n["item_id"] for n in edits.get("new", []) if n["proposal_id"] not in props]
    if stray:
        raise ValueError(f"нові твердження поза пропозиціями банку: {', '.join(stray)}")
    problems = BI.check_bank(out)
    if problems:
        raise ValueError("bank: " + "; ".join(problems))
    return out


def _build_r3_bank(bank, edits, carried, sentinels):
    """R3 (protocol 10.5; A-15, A-16): the R2 bank (`bank`) restricted to `carried` (the items open after R2,
    analyze.open_after) and `sentinels`, in R2 order, Track A only; proposals left without items are dropped. Each kept
    item is a deep copy with origin "initial" and change_note null, every other field (parent_id included) unchanged.
    edits["revised"] may version a carried, non-sentinel item in place ([fidelity], A-17); edits["new"] must be empty
    (A-10). bank_version "R3", the same master_seed."""
    if carried is None:
        raise ValueError("банк R3 потребує переліку відкритих після R2 тверджень (analyze.open_after; A-15)")
    carried, sentinels = list(carried), set(sentinels)
    if edits.get("new"):
        raise ValueError("у раунді 3 нових тверджень немає (A-10): "
                         + ", ".join(str(n.get("item_id")) for n in edits["new"]))
    track = BI.ROUND_TRACK["R3"]
    props = [p for p in bank["proposals"] if p.get("track", track) == track]
    known = {it["item_id"] for p in props for it in p.get("items", [])}
    keep = set(carried) | sentinels
    unknown = sorted(keep - known)
    if unknown:
        raise ValueError(f"немає в банку раунду 2: {', '.join(unknown)}")
    revised = {}
    for r in edits.get("revised", []):
        parent = r["parent_id"]
        if parent in revised:
            raise ValueError(f"{parent}: більше однієї нової версії")
        if parent in sentinels:
            raise ValueError(f"{parent}: контрольне твердження не змінюється (§6.3)")
        if parent not in carried:
            raise ValueError(f"{parent}: не перенесено в R3 (закрите після R2); нова версія можлива лише для "
                             f"відкритого твердження (A-15, A-17)")
        revised[parent] = r
    out = {"bank_version": "R3", "master_seed": bank["master_seed"], "proposals": []}
    for p in props:
        np_ = {k: (v if k != "items" else []) for k, v in _copy(p).items()}
        for it in p.get("items", []):
            if it["item_id"] not in keep:
                continue
            child = _copy(it)
            r = revised.get(it["item_id"])
            if r is None:
                child["origin"], child["change_note"] = "initial", None
            else:
                child.update(item_id=r["item_id"], text=r["text"], origin="revised", change_note=r["change_note"],
                             parent_id=it["item_id"])
                for k in ("packet_refs", "claims", "spec_ids"):
                    if r.get(k) is not None:
                        child[k] = list(r[k])
            np_["items"].append(child)
        if np_["items"]:
            out["proposals"].append(np_)
    problems = BI.check_bank(out)
    if problems:
        raise ValueError("bank: " + "; ".join(problems))
    return out


def next_bank_path(root, next_round):
    return delphi_dir(root) / next_round / f"items-{next_round}.json"


NEXT_BANK_PAIRS = (("R1", "R2"), ("R2", "R3"))


def open_after_round(root, round_code):
    """The items open after `round_code` (analyze.open_after, plan 2026-12-01 Task 2), looked up at call time."""
    import analyze  # noqa: PLC0415  (module attribute read at call time; tests monkeypatch it)
    fn = getattr(analyze, "open_after", None)
    if fn is None:
        raise QualError("analyze.open_after недоступна (потрібна версія analyze.py для R3)")
    return list(fn(Path(root), round_code))


def cmd_next_bank(root, round_code, next_round, bank_path=None, key_path=None):
    if (round_code, next_round) not in NEXT_BANK_PAIRS:
        raise QualError(f"next-bank будує лише {', '.join(f'{a} -> {b}' for a, b in NEXT_BANK_PAIRS)}; "
                        f"не {round_code} -> {next_round}")
    bank = load_bank(root, round_bank_path(root, round_code, bank_path))
    edits = load_edits(root, round_code, next_round)
    if next_round == "R3":
        sentinels = load_sentinels(root, key_path)
        if not sentinels:
            raise QualError("немає ключа контрольних тверджень (--key): банк R3 має містити їх (§10.5)")
        nb = build_next_bank(bank, edits, next_round, carried=open_after_round(root, round_code), sentinels=sentinels)
    else:
        nb = build_next_bank(bank, edits, next_round)
    out = next_bank_path(root, next_round)
    dcommon.write_text_lf(out, dcommon.dump_json(nb))
    counts = {}
    for p in nb["proposals"]:
        for it in p["items"]:
            counts[it["origin"]] = counts.get(it["origin"], 0) + 1
    return f"written {out.relative_to(Path(root)).as_posix()}: " + json.dumps(counts, ensure_ascii=False)


# ------------------------------------------------------------------ checks

def parse_item_mappings(cell):
    """'P3.2 -> P3.2v2; P5.1 -> P5.1v2' -> ([(parent, child)], [unparsable parts])."""
    maps, bad = [], []
    for part in _split(cell):
        m = _MAP_RE.match(part)
        if m:
            maps.append((m.group(1), m.group(2)))
        else:
            bad.append(part)
    return maps, bad


def _next_version(parent):
    m = re.fullmatch(r"(P[1-8]\.N?\d+)(?:v([2-9]))?", parent)
    if not m:
        return None
    return f"{m.group(1)}v{int(m.group(2) or 1) + 1}"


def _tag(change):
    m = _TAG_RE.match(change or "")
    return (m.group(1), m.group(2).strip()) if m else (None, (change or "").strip())


def revision_commit_problems(rows):
    """Freeze: `commit` filled; a hex SHA, or `inputs-freeze` only when `affected` lists packet files/anchors only."""
    problems = []
    for r in rows:
        cid, commit = r.get("change_id"), (r.get("commit") or "").strip()
        tokens = _split(r.get("affected"))
        if not commit:
            problems.append(f"{cid}: стовпець commit порожній")
        elif commit == "inputs-freeze":
            if not tokens or not all(_PACKET_TOKEN_RE.match(t) for t in tokens):
                problems.append(f"{cid}: inputs-freeze дозволено лише для змін, що стосуються тільки файлів або "
                                f"якорів пакета (affected: {r.get('affected')!r})")
        elif not _SHA_RE.match(commit):
            problems.append(f"{cid}: commit {commit!r} не є SHA коміту")
    return problems


_CH_ID_RE = re.compile(r"CH-R\d(?:-B)?-\d{2,3}")


def changes_md_problems(text, change_ids=None):
    """changes.md entries: an entry starts at ANY line that contains a change ID (keyed by the first ID on the line,
    whatever the markup: bullet, bold, numbered list, heading, table row) and runs over the following lines until the
    next line with an ID or a heading without one; blank lines do not end it. Each entry (ID included) has at most 80
    words (lint_packet.count_words). With `change_ids`, every listed ID needs an entry (review finding 2)."""
    problems, entries, cur = [], [], None
    for ln in text.split("\n"):
        m = _CH_ID_RE.search(ln)
        if m:
            cur = [m.group(0), [ln]]
            entries.append(cur)
        elif ln.lstrip().startswith("#"):
            cur = None
        elif cur is not None:
            cur[1].append(ln)
    seen = {}
    for cid, lines in entries:
        seen[cid] = seen.get(cid, 0) + 1
        n = count_words("\n".join(lines))
        if n > MAX_CHANGE_MD_WORDS:
            problems.append(f"changes.md: запис {cid} має {n} слів (не більше {MAX_CHANGE_MD_WORDS})")
    problems += [f"changes.md: запис {cid} трапляється {k} рази" for cid, k in seen.items() if k > 1]
    problems += [f"changes.md: немає запису для {cid}" for cid in (change_ids or []) if cid not in seen]
    return problems


class _Ctx:
    """Everything the checks read, loaded once."""

    def __init__(self, root, round_code, next_round, bank_path=None, key_path=None):
        self.root, self.round, self.next = Path(root), round_code, next_round
        self.pool = load_pool_file(root, round_code)
        self.entries = {e["id"]: e for e in self.pool["entries"]}
        self.bank = load_bank(root, round_bank_path(root, round_code, bank_path))
        self.items = {it["item_id"]: (p["proposal_id"], it) for p in self.bank["proposals"] for it in p.get("items", [])}
        self.sentinels = load_sentinels(root, key_path)
        sf = delphi_dir(root) / "analysis" / f"{round_code}-stats.json"
        self.stats = load_json(sf).get("items", {}) if sf.exists() else {}
        rd = revisions_dir(root)
        self.disp_f = rd / f"{round_code}-dispositions.csv"
        self.assign_f = rd / f"{round_code}-new-item-assignments.csv"
        self.groups_f = groups_path(root, round_code)
        self.final = round_code in FINAL_ROUNDS
        self.revs_f = None if next_round is None else rd / f"{round_code}-to-{next_round}.csv"
        self._carried = None

    def carried(self):
        """Items open after this round (analyze.open_after), loaded once and only when a check needs them."""
        if self._carried is None:
            self._carried = open_after_round(self.root, self.round)
        return self._carried

    def panelists_of(self, ids):
        out = set()
        for i in ids:
            out.update(self.entries.get(i, {}).get("panelists", []))
        return out


def _check_records(c, proposal=None):
    problems = []
    chg = [e for e in c.pool["entries"] if e["kind"] == "CHG" and (proposal is None or e["proposal"] == proposal)]
    if not c.disp_f.exists():
        problems.append(f"немає {c.disp_f.name}")
    rows = read_csv_dicts(c.disp_f) if c.disp_f.exists() else []
    by_id = {}
    for r in rows:
        if r["chg_id"] in by_id:
            problems.append(f"{r['chg_id']}: більше одного рішення")
        by_id[r["chg_id"]] = r
        if r["chg_id"] not in c.entries or c.entries[r["chg_id"]]["kind"] != "CHG":
            problems.append(f"{r['chg_id']}: немає такого запису CHG у пулі")
    for e in chg:
        r = by_id.get(e["id"])
        if r is None:
            if c.disp_f.exists():
                problems.append(f"{e['id']}: немає рішення")
            continue
        if r.get("proposal") != e["proposal"]:
            problems.append(f"{e['id']}: пропозиція {r.get('proposal')!r}, а в пулі {e['proposal']}")
        d, rat = (r.get("disposition") or "").strip(), r.get("rationale") or ""
        if d not in DISPOSITION_VALUES:
            problems.append(f"{e['id']}: рішення {d!r} не належить до {', '.join(DISPOSITION_VALUES)}")
        if not rat.strip():
            problems.append(f"{e['id']}: порожнє обґрунтування")
        elif not _one_line(rat) or len(rat) > MAX_TEXT:
            problems.append(f"{e['id']}: обґрунтування має бути одним рядком до {MAX_TEXT} символів ({len(rat)})")
        if c.final:                       # A-26 covers every disposition with change_ids (review RV-03: once)
            problems += _final_disposition_problems(e["id"], d, rat, r)
        elif d in ("не прийнято", "поза межами пропозиції") and _split(r.get("change_ids")):
            problems.append(f"{e['id']}: рішення «{d}» не може мати change_ids")
    if c.final:                           # no freeze stage after the final round (A-25; review RV-06)
        problems += risk_code_problems(c.root, c.round, reviewed=False, proposal=proposal)
    # NEW entries: exactly one group each
    news = [e for e in c.pool["entries"] if e["kind"] == "NEW" and (proposal is None or e["proposal"] == proposal)]
    if not c.assign_f.exists():
        return problems + [f"немає {c.assign_f.name}"]
    arows = read_csv_dicts(c.assign_f)
    seen = {}
    for r in arows:
        seen.setdefault(r["new_id"], []).append(r)
    for e in news:
        rs = seen.get(e["id"], [])
        if len(rs) != 1:
            problems.append(f"{e['id']}: має належати рівно одній групі (рядків: {len(rs)})")
            continue
        gid = (rs[0].get("group_id") or "").strip()
        if not re.fullmatch(rf"G-{re.escape(e['proposal'])}-\d\d", gid):
            problems.append(f"{e['id']}: група {gid!r} має мати вигляд G-{e['proposal']}-<nn>")
    if c.groups_f.exists():
        problems += _check_groups_file(c, proposal)
        if c.final:                       # no later stage: the groups must already be final
            problems += _check_groups_final(c)
    elif c.final and news:
        problems.append(f"немає {c.groups_f.name} (qual.py groups --finalize)")
    return problems


def _final_disposition_problems(chg_id, disposition, rationale, row):
    """A-26: after the final round no change rows exist, so a disposition never names change IDs, «прийнято» is
    impossible, and «прийнято частково» is thesis-only (rationale «Текст роботи: розділ …», A-08)."""
    problems = []
    if _split(row.get("change_ids")):
        problems.append(f"{chg_id}: після останнього раунду змін немає – change_ids має бути порожнім (A-26)")
    if disposition == "прийнято":
        problems.append(f"{chg_id}: після останнього раунду рішення «прийнято» неможливе; лише «прийнято частково» "
                        f"для тексту роботи або «не прийнято» (A-26)")
    elif disposition == "прийнято частково" and not rationale.startswith(THESIS_ONLY_PREFIX):
        problems.append(f"{chg_id}: «прийнято частково» після останнього раунду – лише для тексту роботи "
                        f"(обґрунтування починається «{THESIS_ONLY_PREFIX}: розділ …», A-08, A-26)")
    return problems


def _check_groups_file(c, proposal=None):
    problems = []
    try:
        groups = _assignment_groups(c.root, c.round, c.pool)
    except QualError as e:
        return [f"групи: {e}"]
    rows = read_csv_dicts(c.groups_f)
    by_gid = {r["group_id"]: r for r in rows}
    problems += declined_group_drift(by_gid, groups)
    for gid in sorted(set(groups) - set(by_gid)):
        problems.append(f"{gid}: немає у файлі груп (запустіть qual.py groups)")
    per, total = {}, 0
    for r in rows:
        gid = r["group_id"]
        if proposal is not None and r.get("proposal") != proposal:
            continue
        g = groups.get(gid)
        if g is None:
            problems.append(f"{gid}: немає такої групи у файлі призначень")
            continue
        if r.get("new_ids") != ";".join(g["new_ids"]) or r.get("distinct_panelists") != str(g["distinct"]):
            problems.append(f"{gid}: склад або кількість учасників не відповідає призначенням (запустіть qual.py groups)")
        d, n = r.get("decision"), g["distinct"]
        if d not in DECISIONS:
            problems.append(f"{gid}: невідоме рішення {d!r}")
        if d and d.startswith("declined_"):
            if n < 2:
                problems.append(f"{gid}: відхилити можна лише кандидата")
            if not (r.get("reason") or "").strip():
                problems.append(f"{gid}: відхилення без причини")
        if d == "not_candidate_single" and n >= 2:
            problems.append(f"{gid}: {n} учасників – це кандидат")
        if d in ("included", "not_selected_cap") and c.round in NO_NEW_ITEMS_AFTER:
            problems.append(f"{gid}: рішення {d} неможливе – після раунду {c.round} нових тверджень не додають "
                            f"(A-10, A-24): лише not_fielded, not_candidate_single або declined_*")
        if d == "not_fielded":
            if c.round not in NO_NEW_ITEMS_AFTER:
                problems.append(f"{gid}: not_fielded лише після раундів {', '.join(NO_NEW_ITEMS_AFTER)}")
            if n < 2:
                problems.append(f"{gid}: not_fielded лише для кандидата (учасників: {n})")
        if d == "included":
            per[r["proposal"]] = per.get(r["proposal"], 0) + 1
            total += 1
            if not re.fullmatch(rf"{re.escape(r['proposal'])}\.N\d", r.get("resulting_item_id") or ""):
                problems.append(f"{gid}: включена група без ідентифікатора {r['proposal']}.N<j>")
        elif r.get("resulting_item_id"):
            problems.append(f"{gid}: resulting_item_id заповнено для рішення {d}")
    problems += [f"{p}: включено {n} нових тверджень (не більше {CAP_PER_PROPOSAL})"
                 for p, n in per.items() if n > CAP_PER_PROPOSAL]
    if proposal is None and total > CAP_PER_ROUND:
        problems.append(f"включено {total} нових тверджень (не більше {CAP_PER_ROUND} на раунд)")
    return problems


def fidelity_row_problems(cid, row):
    """[fidelity] (decisions.md D29 (2); policy rule 1 (a)): a correction of a passage that misdescribes the system.
    No triggers are needed. `affected` names >= 1 evidence token (Project/<path>, docs/specs/<file>.md#… or
    docs/specs/<file>.md §…) and >= 1 packet anchor (P<k>-§…); the rationale names the evidence (the file name, with or
    without extension, of at least one evidence token)."""
    tokens = _split(row.get("affected"))
    evidence = [t for t in tokens if _EVIDENCE_RE.match(t)]
    problems = []
    if not evidence:
        problems.append(f"{cid}: зміна [fidelity] потребує доказу в affected: шлях у коді (Project/…) або якір "
                        f"специфікації (docs/specs/<файл>.md#… чи docs/specs/<файл>.md §…)")
    if not any(_ANCHOR_TOKEN_RE.match(t) for t in tokens):
        problems.append(f"{cid}: зміна [fidelity] потребує якоря пакета (P<k>-§…) в affected")
    rat = (row.get("rationale") or "").casefold()
    names = set()
    for t in evidence:
        name = re.split(r"[#\s]", t, maxsplit=1)[0].rsplit("/", 1)[-1]
        names |= {name.casefold(), name.rsplit(".", 1)[0].casefold()}
    if not rat.strip() or (evidence and not any(n and n in rat for n in names)):
        problems.append(f"{cid}: обґрунтування зміни [fidelity] має називати доказ "
                        f"({', '.join(sorted(n for n in names if '.' in n)) or 'шлях у коді або специфікацію'})")
    return problems


def rule_a_triggers(c, parent, triggers):
    """Triggers that count for rule (a) of a wording change of `parent`: comments on the parent item itself and
    «що змінити» / «головний ризик» entries of its proposal (review finding 7); other items, proposals and NEW
    suggestions do not count."""
    prop = c.items.get(parent, (parent.split(".")[0], None))[0]
    out = []
    for t in triggers:
        e = c.entries.get(t)
        if e and ((e["kind"] == "C" and e["item"] == parent) or (e["kind"] in ("CHG", "RISK") and e["proposal"] == prop)):
            out.append(t)
    return out


def _check_groups_final(c):
    """Changes/freeze (review finding 1): the groups file is finalized - no «candidate» row - and every decision and
    resulting_item_id equals a fresh application of the cap and lot to the same rows (declines kept)."""
    if not c.groups_f.exists():
        return []
    rows = read_csv_dicts(c.groups_f)
    problems = [f"{r['group_id']}: рішення candidate – групи не фіналізовано (qual.py groups --finalize)"
                for r in rows if r.get("decision") == "candidate"]
    try:
        fresh = finalize_groups([dict(r) for r in rows], c.bank["master_seed"], c.round)
    except QualError as e:
        return problems + [f"групи: {e}"]
    for old, new in zip(rows, fresh):
        if (old.get("decision"), old.get("resulting_item_id") or "") != (new["decision"], new["resulting_item_id"]):
            problems.append(f"{old['group_id']}: {old.get('decision')}/{old.get('resulting_item_id') or '—'} не "
                            f"відповідає ліміту й жеребу ({new['decision']}/{new['resulting_item_id'] or '—'})")
    return problems


def _check_changes(c):
    problems = _check_groups_final(c)
    if not c.revs_f.exists():
        return problems + [f"немає {c.revs_f.name}"]
    rows = read_csv_dicts(c.revs_f)
    if rows and list(rows[0]) != REVISIONS_HEADER:
        problems.append(f"{c.revs_f.name}: заголовок має бути {','.join(REVISIONS_HEADER)}")
    ids, mappings, wording_maps, tags = [], set(), set(), {}
    for n, r in enumerate(rows, start=1):
        cid = r.get("change_id") or ""
        ids.append(cid)
        if not re.fullmatch(rf"CH-{re.escape(c.round)}-\d\d", cid):
            problems.append(f"{cid!r}: ідентифікатор має вигляд CH-{c.round}-<nn>")
        elif cid != f"CH-{c.round}-{n:02d}":
            problems.append(f"{cid}: ідентифікатори мають іти підряд (очікувано CH-{c.round}-{n:02d})")
        tag, body = _tag(r.get("change"))
        tags[cid] = tag
        if tag not in TAGS:
            problems.append(f"{cid}: зміна має починатися з тегу [{'] / ['.join(TAGS)}]")
        elif c.next == "R3" and tag in NO_CHANGE_KINDS_R3:
            problems.append(f"{cid}: зміна [{tag}] між R2 і R3 не дозволена (A-12/A-17): лише [implementation] "
                            f"(CH-R2-01) і [fidelity] (доведений хибний опис системи)")
        if not body or not _one_line(body) or len(body) > MAX_TEXT:
            problems.append(f"{cid}: текст зміни після тегу – один рядок до {MAX_TEXT} символів ({len(body)})")
        rat = r.get("rationale") or ""
        if not rat.strip() or not _one_line(rat) or len(rat) > MAX_TEXT:
            problems.append(f"{cid}: обґрунтування – один непорожній рядок до {MAX_TEXT} символів ({len(rat)})")
        trig = _split(r.get("trigger_comment_ids"))
        for t in trig:
            e = c.entries.get(t)
            if e is None:
                problems.append(f"{cid}: тригера {t} немає в пулі")
            elif e["kind"] == "C" and e["item"] in c.sentinels:
                problems.append(f"{cid}: коментар {t} до контрольного твердження не може бути тригером (§6.3)")
        if tag == "implementation" and trig:
            problems.append(f"{cid}: зміна [implementation] не має тригерів")
        if c.next == "R3" and tag == "implementation" and (
                cid != f"CH-{c.round}-01" or _split(r.get("affected")) != ["00-instructions.md"]):
            problems.append(f"{cid}: між R2 і R3 зміна [implementation] можлива лише як CH-{c.round}-01 для "
                            f"00-instructions.md (A-17; affected: {r.get('affected')!r}); інші зміни – лише "
                            f"[fidelity]")
        if tag in ("design", "wording") and not trig:
            problems.append(f"{cid}: зміна [{tag}] потребує тригерів")
        if tag in ("editorial", "fidelity"):
            whole = [t for t in _split(r.get("affected")) if _PROPOSAL_FILE_RE.match(t)]
            if whole:
                problems.append(f"{cid}: зміна [{tag}] має називати якорі або розділи (P<k>-§…), а не весь файл "
                                f"{', '.join(whole)} (перевірка суттєвості поабзацна)")
        if tag == "fidelity":
            problems += fidelity_row_problems(cid, r)
        maps, bad = parse_item_mappings(r.get("item"))
        problems += [f"{cid}: незрозуміле відображення {b!r} (очікувано «P<k>.<n> -> P<k>.<n>v2»)" for b in bad]
        for parent, child in maps:
            mappings.add((parent, child))
            if parent not in c.items:
                problems.append(f"{cid}: твердження {parent} немає в банку раунду {c.round}")
            if parent in c.sentinels:
                problems.append(f"{cid}: контрольне твердження {parent} не змінюється")
            if child != _next_version(parent):
                problems.append(f"{cid}: нова версія {parent} має бути {_next_version(parent)}, а не {child}")
            if tag in ("implementation", "editorial"):
                problems.append(f"{cid}: зміна [{tag}] не створює нову версію ({parent} -> {child})")
            if tag == "wording":
                wording_maps.add((parent, child))
                st = c.stats.get(parent, {}).get("status")
                if st != "none":
                    problems.append(f"{cid}: зміна формулювання {parent} лише для твердження без консенсусу "
                                    f"(правило a: статус раунду {c.round} «none»); статус {st or 'відсутній'}")
                k = len(c.panelists_of(rule_a_triggers(c, parent, trig)))
                if k < 2:
                    problems.append(f"{cid}: зміна формулювання {parent} потребує ≥ 2 різних учасників серед "
                                    f"тригерів про це твердження або його пропозицію (правило a); є {k}")
    known = set(ids)
    edits = load_edits(c.root, c.round, c.next)
    if c.next == "R3":
        problems += _r3_edit_problems(c, mappings, edits)
    # dispositions vs change IDs
    for r in read_csv_dicts(c.disp_f) if c.disp_f.exists() else []:
        d, cids = (r.get("disposition") or "").strip(), _split(r.get("change_ids"))
        for x in cids:
            if x not in known:
                problems.append(f"{r['chg_id']}: зміни {x} немає в {c.revs_f.name}")
        if d == "прийнято" and not cids:
            problems.append(f"{r['chg_id']}: рішення «прийнято» потребує change_ids")
        if d == "прийнято частково" and not cids and not (r.get("rationale") or "").startswith(THESIS_ONLY_PREFIX):
            problems.append(f"{r['chg_id']}: «прийнято частково» без change_ids – лише для тексту роботи "
                            f"(обґрунтування починається «{THESIS_ONLY_PREFIX}: розділ …», A-08)")
        if c.next == "R3":                # A-17; R3 change policy rule 3 (review RV-07)
            if d == "прийнято":
                problems.append(f"{r['chg_id']}: між R2 і R3 рішення «прийнято» неможливе (A-17; правило 3 політики "
                                f"змін R3): лише «прийнято частково» (текст роботи або рядок [fidelity]) чи "
                                f"«не прийнято»")
            other = [x for x in cids if x in tags and tags[x] != "fidelity"]
            if other:
                problems.append(f"{r['chg_id']}: change_ids між R2 і R3 можуть називати лише рядки [fidelity] "
                                f"(A-17), а не {', '.join(other)}")
    # item edits vs CSV mappings and included groups
    emaps = {(r.get("parent_id"), r.get("item_id")) for r in edits["revised"]}
    for parent, child in sorted(mappings - emaps):
        problems.append(f"{child}: є в {c.revs_f.name} ({parent} -> {child}), але немає в "
                        f"{edits_path(c.root, c.round, c.next).name}")
    for parent, child in sorted(emaps - mappings):
        problems.append(f"{child}: є в {edits_path(c.root, c.round, c.next).name}, але жоден рядок "
                        f"{c.revs_f.name} не відображає {parent} -> {child}")
    for r in edits["revised"]:
        iid = r.get("item_id")
        if r.get("parent_id") in c.sentinels:
            problems.append(f"{iid}: контрольне твердження {r.get('parent_id')} не змінюється")
        problems += _item_text_problems(iid, r.get("text"))
        note = r.get("change_note") or ""
        if not note.strip():
            problems.append(f"{iid}: порожній change_note")
        elif count_words(note) > MAX_NOTE_WORDS:
            problems.append(f"{iid}: change_note має {count_words(note)} слів (не більше {MAX_NOTE_WORDS})")
    included = {}
    if c.groups_f.exists():
        included = {r["resulting_item_id"]: r["proposal"] for r in read_csv_dicts(c.groups_f)
                    if r.get("decision") == "included"}
    else:
        problems.append(f"немає {c.groups_f.name}")
    enew = {r.get("item_id"): r.get("proposal_id") for r in edits["new"]}
    for iid in sorted(set(included) - set(enew)):
        problems.append(f"{iid}: включена група без нового твердження в {edits_path(c.root, c.round, c.next).name}")
    for iid in sorted(set(enew) - set(included)):
        problems.append(f"{iid}: нове твердження без включеної групи")
    for r in edits["new"]:
        iid, prop = r.get("item_id"), r.get("proposal_id")
        if iid in included and included[iid] != prop:
            problems.append(f"{iid}: пропозиція {prop}, а група належить {included[iid]}")
        problems += _item_text_problems(iid, r.get("text"))
        refs = r.get("packet_refs") or []
        if not refs:
            problems.append(f"{iid}: нове твердження має посилатися хоча б на один якір своєї пропозиції (A-07)")
        problems += [f"{iid}: якір {x} не належить пропозиції {prop}" for x in refs if not x.startswith(f"{prop}-§")]
        for k in ("claims", "spec_ids"):
            if not r.get(k):
                problems.append(f"{iid}: порожнє поле {k}")
    return problems


def _r3_edit_problems(c, mappings, edits):
    """R2 -> R3 (A-10, A-15, A-17): no new items; a version (CSV mapping or edits["revised"]) only of an item carried
    into R3 (open after R2, analyze.open_after). Included groups are refused by _check_groups_file."""
    problems = [f"{n.get('item_id')}: у раунді 3 нових тверджень немає (A-10)" for n in edits["new"]]
    parents = {p for p, _ in mappings} | {r.get("parent_id") for r in edits["revised"]}
    if not parents:
        return problems
    carried = set(c.carried())
    for parent in sorted(p for p in parents if p and p not in carried and p not in c.sentinels):
        problems.append(f"{parent}: не перенесено в R3 (закрите після R2) – нову версію створювати не можна "
                        f"(A-15, A-17)")
    return problems


def _item_text_problems(iid, text):
    if not isinstance(text, str) or not text.strip():
        return [f"{iid}: порожній текст"]
    n = count_words(text)
    return [f"{iid}: текст має {n} слів (не більше {MAX_ITEM_WORDS})"] if n > MAX_ITEM_WORDS else []


def risk_code_problems(root, round_code, reviewed=True, proposal=None):
    """A-25: every row of analysis/<R>-risk-codes.csv has a code (and, with `reviewed`, reviewed_by), and every row of
    analysis/<R>-risk-codebook.csv has an example_id (qual.py codebook-lot). Used by the freeze stage and, without
    reviewed_by (mark-reviewed comes after the check), by the final round's records stage (review RV-06)."""
    problems = []
    codes_f, book_f = risk_paths(root, round_code)
    if codes_f.exists():
        for r in read_csv_dicts(codes_f):
            if proposal is not None and r.get("proposal") != proposal:
                continue
            if reviewed and not (r.get("reviewed_by") or "").strip():
                problems.append(f"{r['risk_id']}: reviewed_by кодів ризику не заповнено")
            if not _split(r.get("codes")):
                problems.append(f"{r['risk_id']}: немає коду ризику")
    else:
        problems.append(f"немає {codes_f.name}")
    if book_f.exists():
        problems += [f"{r['code']}: example_id кодової книги не заповнено (qual.py codebook-lot)"
                     for r in read_csv_dicts(book_f)
                     if not (r.get("example_id") or "").strip()
                     and (proposal is None or r.get("code", "").startswith(f"{proposal}-"))]
    else:
        problems.append(f"немає {book_f.name}")
    return problems


def _check_freeze(c):
    problems = []
    for r in read_csv_dicts(c.disp_f) if c.disp_f.exists() else []:
        if not (r.get("reviewed_by") or "").strip():
            problems.append(f"{r['chg_id']}: reviewed_by не заповнено")
    problems += risk_code_problems(c.root, c.round)
    rows = read_csv_dicts(c.revs_f) if c.revs_f.exists() else []
    problems += revision_commit_problems(rows)
    # the next bank equals a fresh rebuild
    nb_f = next_bank_path(c.root, c.next)
    edits = load_edits(c.root, c.round, c.next)
    r3 = c.next == "R3"
    keep = None                       # R3: the R2 items that go into R3 (carried and sentinels); else all
    try:
        if r3:
            if not c.sentinels:
                return problems + ["немає ключа контрольних тверджень (--key): банк R3 має містити їх (§10.5)"]
            keep = set(c.carried()) | c.sentinels
            fresh = build_next_bank(c.bank, edits, c.next, carried=c.carried(), sentinels=c.sentinels)
        else:
            fresh = build_next_bank(c.bank, edits, c.next)
    except ValueError as e:
        return problems + [f"next-bank: {e}"]
    if not nb_f.exists():
        problems.append(f"немає {nb_f.name} (qual.py next-bank)")
        nb = fresh
    else:
        nb = load_json(nb_f)
        if nb_f.read_bytes() != dcommon.dump_json(fresh).encode("utf-8"):
            problems.append(f"{nb_f.name} не збігається з повторною побудовою (qual.py next-bank)")
    # packet diff: every hunk mapped, changes.md names exactly the CSV IDs, entries <= 80 words
    prev_dir, new_dir = delphi_dir(c.root) / c.round / "packet", delphi_dir(c.root) / c.next / "packet"
    material = set()
    if not new_dir.exists():
        problems.append(f"немає {new_dir}")
    else:
        diff = _build_packet().diff_packets(prev_dir, new_dir, c.revs_f, nb)
        for h in diff["unmapped"]:
            problems.append(f"unmapped hunk (не зіставлено зі зміною): {h['file']} {h['section']}")
            material.update(h["sections"])
        problems += [f"changes.md: немає {x}" for x in diff["changes_md_missing"]]
        problems += [f"changes.md: невідомий ідентифікатор {x}" for x in diff["changes_md_unknown"]]
        tags = {r["change_id"]: _tag(r.get("change"))[0] for r in rows}
        for h in diff["mapped"]:
            if any(tags.get(x) != "editorial" for x in h["change_ids"]):
                material.update(h["sections"])
        ch = new_dir / "changes.md"
        if ch.exists():
            problems += changes_md_problems(ch.read_bytes().decode("utf-8"), [r["change_id"] for r in rows])
    # stimulus rule
    revised = {r["parent_id"]: r["item_id"] for r in edits["revised"]}
    wording = set()
    for r in rows:
        if _tag(r.get("change"))[0] == "wording":
            wording.update(parse_item_mappings(r.get("item"))[0])
    track = BI.ROUND_TRACK.get(c.next, "A")
    prev_items = {it["item_id"]: it for p in c.bank["proposals"] if p.get("track", track) == track
                  for it in p.get("items", []) if keep is None or it["item_id"] in keep}
    for iid, it in prev_items.items():
        hit = sorted(set(it.get("packet_refs") or []) & material)
        if not hit:
            continue
        if iid in c.sentinels:
            problems.append(f"{iid}: змінено пасаж {', '.join(hit)}, на який посилається контрольне твердження")
        elif iid not in revised:
            problems.append(f"{iid}: пасаж {', '.join(hit)} змінено суттєво – потрібна нова версія твердження")
    for parent, child in revised.items():
        refs = set((prev_items.get(parent) or {}).get("packet_refs") or [])
        if not (refs & material) and (parent, child) not in wording:
            problems.append(f"{child}: нова версія не обґрунтована ні суттєвою зміною пасажу, ні зміною [wording]")
    # carried items identical to the previous bank (R3: except origin and change_note, A-16); sentinels present and
    # unchanged; items closed after R2 are not carried into R3 and are not missing
    new_items = {it["item_id"]: it for p in nb.get("proposals", []) for it in p.get("items", [])}

    def comparable(item):
        return {k: v for k, v in item.items() if k not in ("origin", "change_note")} if r3 else item

    for iid, it in prev_items.items():
        if iid in revised:
            continue
        cur = new_items.get(iid)
        if cur is None:
            problems.append(f"{iid}: перенесеного твердження немає в {nb_f.name}")
        elif comparable(cur) != comparable(it):
            what = "контрольне твердження" if iid in c.sentinels else "перенесене твердження"
            problems.append(f"{iid}: {what} відрізняється від банку раунду {c.round}")
    return problems


def check_problems(root, round_code, next_round=None, stage="records", proposal=None, bank_path=None, key_path=None):
    """Problems of the qualitative records at a stage (records ⊂ changes ⊂ freeze); empty list = OK.

    The final round (FINAL_ROUNDS) has no next round and only the records stage (A-26); every other round needs
    next_round (QualError otherwise)."""
    if stage not in ("records", "changes", "freeze"):
        raise ValueError(f"unknown stage {stage!r}")
    check_next_round(round_code, next_round)
    if round_code in FINAL_ROUNDS and stage != "records":
        raise QualError(f"після останнього раунду {round_code} змін немає (A-26): можлива лише стадія records")
    c = _Ctx(root, round_code, next_round, bank_path, key_path)
    problems = _check_records(c, proposal if stage == "records" else None)
    if stage in ("changes", "freeze"):
        problems += _check_changes(c)
    if stage == "freeze":
        problems += _check_freeze(c)
    return list(dict.fromkeys(problems))


# ------------------------------------------------------------------ digest, mark-reviewed

def _anon(text):
    return _cell(FB.anonymize(str(text or "")))


def render_digest(c):
    """The author's digest; for the final round (c.final) without change rows, versions or new items (A-26)."""
    disp = read_csv_dicts(c.disp_f) if c.disp_f.exists() else []
    groups = read_csv_dicts(c.groups_f) if c.groups_f.exists() else []
    if c.final:
        revs, edits = [], {"revised": [], "new": []}
    else:
        revs = read_csv_dicts(c.revs_f) if c.revs_f.exists() else []
        edits = load_edits(c.root, c.round, c.next)
    counts = {}
    for r in disp:
        k = (r.get("disposition") or "").strip() or "(без рішення)"
        counts[k] = counts.get(k, 0) + 1
    gcounts = {}
    for r in groups:
        gcounts[r.get("decision")] = gcounts.get(r.get("decision"), 0) + 1
    tcounts = {}
    for r in revs:
        t = _tag(r.get("change"))[0] or "?"
        tcounts[t] = tcounts.get(t, 0) + 1
    if c.final:
        out = [f"# Якісні записи {c.round} (останній раунд): огляд для автора", "",
               f"Згенеровано `scripts/delphi/qual.py digest`. Тексти учасників подано дослівно, без ідентифікаторів "
               f"учасників. Після останнього раунду змін пакета й тверджень немає (A-26).",
               "", "## Підсумок", "",
               "- Рішення щодо «Що змінити»: " + "; ".join(f"{k} – {v}" for k, v in sorted(counts.items())),
               "- Групи нових тверджень: " + "; ".join(f"{k} – {v}" for k, v in sorted(gcounts.items())), ""]
    else:
        out = [f"# Якісні записи {c.round} → {c.next}: огляд для автора", "",
               f"Згенеровано `scripts/delphi/qual.py digest`. Тексти учасників подано дослівно, без ідентифікаторів учасників.",
               "", "## Підсумок", "",
               "- Рішення щодо «Що змінити»: " + "; ".join(f"{k} – {v}" for k, v in sorted(counts.items())),
               "- Групи нових тверджень: " + "; ".join(f"{k} – {v}" for k, v in sorted(gcounts.items())),
               f"- Зміни ({c.revs_f.name}): {len(revs)}" + (" (" + "; ".join(f"{k} – {v}" for k, v in sorted(tcounts.items())) + ")" if revs else ""),
               f"- Нові версії тверджень: {len(edits['revised'])}; нові твердження: {len(edits['new'])}", ""]
    out += ["## Рішення щодо пропозицій змін", ""]
    props = sorted({r.get("proposal") for r in disp}, key=proposal_number)
    for p in props:
        if c.final:
            out += [f"### {p}", "", "| CHG | Текст | Рішення | Обґрунтування |", "|---|---|---|---|"]
        else:
            out += [f"### {p}", "", "| CHG | Текст | Рішення | Обґрунтування | Зміни |", "|---|---|---|---|---|"]
        for r in disp:
            if r.get("proposal") != p:
                continue
            e = c.entries.get(r["chg_id"], {})
            row = (f"| {r['chg_id']} | {_anon(e.get('text'))} | {_anon(r.get('disposition'))} | "
                   f"{_anon(r.get('rationale'))} |")
            out.append(row if c.final else row + f" {_anon(r.get('change_ids'))} |")
        out.append("")
    out += ["## Групи нових тверджень", "",
            "| Група | Записи | Пропозиція | Учасників | Рішення | Твердження | Причина |", "|---|---|---|---|---|---|---|"]
    for r in groups:
        texts = " / ".join(f"{i}: {c.entries.get(i, {}).get('text', '')}" for i in _split(r.get("new_ids")))
        out.append(f"| {r['group_id']} | {_anon(texts)} | {r.get('proposal')} | {r.get('distinct_panelists')} | "
                   f"{r.get('decision')} | {r.get('resulting_item_id')} | {_anon(r.get('reason'))} |")
    if c.final:
        return "\n".join(out).rstrip("\n") + "\n"
    out += ["", f"## Зміни ({c.revs_f.name})", "",
            "| ID | Твердження | Тригери | Зміна | Обґрунтування | Що змінено | Коміт |", "|---|---|---|---|---|---|---|"]
    for r in revs:
        out.append(f"| {r.get('change_id')} | {_anon(r.get('item'))} | {_anon(r.get('trigger_comment_ids'))} | "
                   f"{_anon(r.get('change'))} | {_anon(r.get('rationale'))} | {_anon(r.get('affected'))} | "
                   f"{_anon(r.get('commit'))} |")
    out += ["", "## Нові версії та нові твердження", "",
            "| ID | Попередня версія / пропозиція | Текст | Примітка про зміну |", "|---|---|---|---|"]
    for r in edits["revised"]:
        out.append(f"| {r.get('item_id')} | {r.get('parent_id')} | {_anon(r.get('text'))} | {_anon(r.get('change_note'))} |")
    for r in edits["new"]:
        out.append(f"| {r.get('item_id')} | {r.get('proposal_id')} | {_anon(r.get('text'))} | {NEW_ITEM_NOTE} |")
    return "\n".join(out).rstrip("\n") + "\n"


def cmd_digest(root, round_code, next_round=None, bank_path=None, key_path=None):
    check_next_round(round_code, next_round)
    c = _Ctx(root, round_code, next_round, bank_path, key_path)
    out = delphi_dir(root) / "reviews" / f"{round_code}-qual-review.md"
    dcommon.write_text_lf(out, render_digest(c))
    return f"written {out.relative_to(Path(root)).as_posix()}"


def cmd_mark_reviewed(root, round_code, by, date, target="dispositions"):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date or ""):
        raise QualError("дата має формат YYYY-MM-DD")
    if not (by or "").strip():
        raise QualError("--by порожній")
    if target == "dispositions":
        f, header = revisions_dir(root) / f"{round_code}-dispositions.csv", DISPOSITIONS_HEADER
    elif target == "codes":
        f, header = risk_paths(root, round_code)[0], RISK_CODES_HEADER
    else:
        raise QualError(f"невідома ціль {target!r}")
    rows = read_csv_dicts(f)
    for r in rows:
        r["reviewed_by"] = f"{by.strip()}, {date}"
    write_csv(f, header, rows)
    return f"reviewed_by set in {f.name}: {len(rows)} rows"


# ------------------------------------------------------------------ CLI

def build_parser():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(dcommon.REPO_ROOT))
    ap.add_argument("--bank", help="item bank of the round (default materials/delphi/bank/items.json)")
    ap.add_argument("--key", help="private sentinel key (default materials/delphi/bank/sentinels.private.json)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pool")
    p.add_argument("--round", required=True)
    p.add_argument("--check", action="store_true")
    p = sub.add_parser("worksheets")
    p.add_argument("--round", required=True)
    p = sub.add_parser("skeletons")
    p.add_argument("--round", required=True)
    p.add_argument("--next", help="the next round; omitted only for the final round (R3)")
    p = sub.add_parser("groups")
    p.add_argument("--round", required=True)
    p.add_argument("--finalize", action="store_true")
    p = sub.add_parser("codebook-lot")
    p.add_argument("--round", required=True)
    p = sub.add_parser("next-bank")
    p.add_argument("--round", required=True)
    p.add_argument("--next", required=True)
    p = sub.add_parser("check")
    p.add_argument("--round", required=True)
    p.add_argument("--next", help="the next round; omitted only for the final round (R3)")
    p.add_argument("--stage", required=True, choices=["records", "changes", "freeze"])
    p.add_argument("--proposal")
    p = sub.add_parser("digest")
    p.add_argument("--round", required=True)
    p.add_argument("--next", help="the next round; omitted only for the final round (R3)")
    p = sub.add_parser("mark-reviewed")
    p.add_argument("--round", required=True)
    p.add_argument("--by", required=True)
    p.add_argument("--date", required=True)
    p.add_argument("--target", default="dispositions", choices=["dispositions", "codes"])
    return ap


def dispatch(a):
    if a.cmd == "pool":
        return cmd_pool(a.root, a.round, a.check, a.bank)
    if a.cmd == "worksheets":
        return cmd_worksheets(a.root, a.round, a.bank, a.key)
    if a.cmd == "skeletons":
        return cmd_skeletons(a.root, a.round, a.next, a.bank)
    if a.cmd == "groups":
        return cmd_groups(a.root, a.round, a.finalize, a.bank)
    if a.cmd == "codebook-lot":
        return cmd_codebook_lot(a.root, a.round, a.bank)
    if a.cmd == "next-bank":
        return cmd_next_bank(a.root, a.round, a.next, a.bank, a.key)
    if a.cmd == "check":
        problems = check_problems(a.root, a.round, a.next, a.stage, a.proposal, a.bank, a.key)
        if problems:
            raise QualError(f"{len(problems)} problem(s):\n" + "\n".join(f"  - {x}" for x in problems))
        return "qual check: OK"
    if a.cmd == "digest":
        return cmd_digest(a.root, a.round, a.next, a.bank, a.key)
    if a.cmd == "mark-reviewed":
        return cmd_mark_reviewed(a.root, a.round, a.by, a.date, a.target)
    raise QualError(f"unknown command {a.cmd}")


def main(argv=None):
    a = build_parser().parse_args(argv)
    try:
        msg = dispatch(a)
    except (QualError, FileNotFoundError, ValueError) as e:
        sys.stdout.buffer.write((f"qual {a.cmd}: {e}\n").encode("utf-8"))
        return 1
    if msg:
        sys.stdout.buffer.write((msg + "\n").encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
