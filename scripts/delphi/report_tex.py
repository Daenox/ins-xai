"""Reporting step, part 1 (docs/specs/delphi-protocol.md 15.2): TeX macros from the analysis JSON and the records.

Reads materials/delphi/analysis/track-<T>-summary.json and <round>-stats.json (written by analyze.py) and the qualitative
records (load_records: revisions/*-dispositions.csv, *-to-*.csv, *-new-item-groups.csv, analysis/*-risk-codebook.csv,
*-risk-codes.csv, manifest.json, deviations.md) and writes my_thesis/generated/delphi_macros.tex: one \\newcommand per
key number (letters only in macro names), decimal comma. The tables and figures of 15.1 are written by report_tables.py
(results) and report_app.py (method).

Macro order (reporting plan 2026-12-01 Task 4; run-log entry «Reporting pre-specification»): the macros of the first
version come first, unchanged and in the same order; the new \\delphiAnalysis<T>Track macros are appended after them,
and the \\delphiRecords macros come last (Track A only).

RV-02 (two different counts of the new (N) items; never interchange them):
  FinalNewItemsConsensus            N items whose FINAL STATUS is consensus (stable consensus after their last pair of
                                    rounds); meaningful only after R3.
  FinalNewItemsFinalRoundConsensus  N items classified consensus IN THEIR FINAL ROUND (the co-primary final-round
                                    classification of 11.8), whatever their stability.
  Example: an N item with consensus in R2 and R3 but unstable between them counts in the second and not in the first.

Other new macros: FinalItems and FinalRound{Consensus,Rejection,None} (the co-primary final-round classification of the
non-superseded items); Retest{Panelists,KappaMin,KappaMax}; ConformityPairs, ConformityControl{Index,Changes,Pairs} (R1 ->
RT, no feedback), ConformityRetest{Index,Changes,Pairs} (R1 -> R2 of the retest panelists; counts added for R1-008, A-39),
ConformitySecondToThirdPairs (A-23);
WCommon{OneTwo,TwoThree}{First,Second} (W on the common items with the same raters, 11.4); Round<k>WPText ($p<0{,}001$
below 0,001, otherwise $p=0{,}xxx$); SentinelCount; Proposal<k>{ItemsFirst,ConsensusFirst,ItemsFinal,ConsensusFinal,
Supported} (11.7 a; P1 = One ...); Round<k>StraightLining (11.7 e: panelists with >= 90 % identical ratings in the
round; reported, not excluded; review M1).

Records macros (\\delphiRecords...): DispositionsRound<k>{Adopted,Partial,NotAdopted,OutOfScope}; ChangeRows{OneTwo,
TwoThree} (rows of R1-to-R2.csv, R2-to-R3.csv); RevisedItems («A -> B» mappings in their item column); NewItemsFielded
(groups with decision «included»); NewItemGroupsRound<k>, RiskCodesRound<k> (codebook rows), RiskEntriesRound<k> (rows of
<round>-risk-codes.csv); Retries (distinct round/panelist/attempt >= 2 in the Track A rounds R1, R1-RT, R2, R3);
Missing (per round, expected panelists without a valid spawn: R1-R3 the R1 panel, R1-RT its spawned panelists);
PanelSize (distinct panelists spawned in R1); Deviations (distinct «| DEV-nn |» rows of deviations.md).

CLI: python scripts/delphi/report_tex.py [--root DIR] [--out FILE] [--tracks A,B]
Exit code 1 if no analysis files exist.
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

WORDS = {1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six", 7: "Seven", 8: "Eight", 9: "Nine"}
FINAL_NAMES = {"consensus": "Consensus", "rejection": "Rejection", "stable_no_consensus": "StableNoConsensus",
               "unstable_after_three": "UnstableAfterThree", "open": "Open", "single_round": "SingleRound",
               "not_determined": "NotDetermined", "superseded": "Superseded"}
STATUS_NAMES = {"consensus": "Consensus", "rejection": "Rejection", "none": "None", "not_classified": "NotClassified"}
DISPOSITIONS = {"прийнято": "adopted", "прийнято частково": "partial", "не прийнято": "not_adopted",
                "поза межами пропозиції": "out_of_scope"}
DISPOSITION_NAMES = {"adopted": "Adopted", "partial": "Partial", "not_adopted": "NotAdopted",
                     "out_of_scope": "OutOfScope"}
RECORD_ROUNDS = ("R1", "R2", "R3")
TRACK_A_SPAWN_ROUNDS = ("R1", "R1-RT", "R2", "R3")
HEADER = ("% ЗГЕНЕРОВАНО — НЕ РЕДАГУВАТИ ВРУЧНУ.\n"
          "% Файл записує scripts/delphi/report_tex.py з materials/delphi/analysis/*.json і записів materials/delphi/"
          " (ключові числа; таблиці й рисунки~— report_tables.py, report_app.py).\n")


def fmt(x, nd=2):
    if x is None:
        return "н/д"
    if isinstance(x, bool):
        return "так" if x else "ні"
    if isinstance(x, int):
        return str(x)
    return f"{x:.{nd}f}".replace(".", "{,}")


def p_text(p):
    """The p-value as text: «$p<0{,}001$» below 0,001, otherwise «$p=0{,}xxx$»; «н/д» without a value."""
    if p is None:
        return "н/д"
    return "$p<0{,}001$" if p < 0.001 else f"$p={fmt(p, 3)}$"


def _word(k):
    return WORDS.get(k, str(k))


def render(result, records=None):
    track = result["track"]
    p = f"delphiAnalysis{track}Track"
    lines = [HEADER.rstrip("\n")]

    def mac(name, value):
        lines.append(f"\\newcommand{{\\{p}{name}}}{{{value}}}")

    # ---- first version (unchanged, same order)
    for k, r in enumerate(result["rounds_order"], start=1):
        rs = result["rounds"][r]
        w = f"Round{WORDS.get(k, str(k))}"
        mac(f"{w}NValid", fmt(rs["n_valid"]))
        counts = Counter(i["status"] for i in rs["items"].values())
        for st, nm in STATUS_NAMES.items():
            mac(f"{w}{nm}", fmt(counts.get(st, 0)))
        mac(f"{w}ItemCount", fmt(len(rs["items"])))
        if rs.get("w"):
            mac(f"{w}W", fmt(rs["w"].get("W")))
            if "p" in rs["w"]:
                mac(f"{w}WChiSquare", fmt(rs["w"]["chi2"]))
                mac(f"{w}WDf", fmt(rs["w"]["df"]))
                mac(f"{w}WPValue", fmt(rs["w"]["p"], 3))
    finals = Counter(v["final_status"] for v in result["items_final"].values())
    for st, nm in FINAL_NAMES.items():
        mac(f"Final{nm}", fmt(finals.get(st, 0)))
    mac("FinalAfterFeedback", fmt(sum(1 for v in result["items_final"].values() if v["consensus_after_feedback"])))
    mac("FlaggedCount", fmt(len(result["sentinels"]["flagged"])))
    mac("SentinelPanelWarning", fmt(result["sentinels"]["panel_warning"]))
    rt = result.get("retest")
    if rt and rt.get("pooled"):
        mac("RetestPooledKappa", fmt(rt["pooled"]["kappa_quadratic"]))
        mac("RetestPooledExact", fmt(rt["pooled"]["exact"]))
        mac("RetestPooledWithinOne", fmt(rt["pooled"]["within_one"]))
    conf = result.get("secondary", {}).get("conformity_first_to_second")
    if conf:
        mac("ConformityIndex", fmt(conf["index"]))
        mac("ConformityChanges", fmt(conf["changes"]))
    # three rounds (plan 2026-12-01 Task 2): stability per consecutive pair, conformity R2 -> R3 (A-23), final N items,
    # proposals
    order = result["rounds_order"]
    for k, (a, b) in enumerate(zip(order, order[1:]), start=1):
        st = result.get("stability", {}).get(f"{a}->{b}", {})
        pair = f"Stability{WORDS.get(k, str(k))}{WORDS.get(k + 1, str(k + 1))}"
        mac(f"{pair}Stable", fmt(sum(1 for v in st.values() if v["stable"] is True)))
        mac(f"{pair}Unstable", fmt(sum(1 for v in st.values() if v["stable"] is False)))
        mac(f"{pair}NotDetermined", fmt(sum(1 for v in st.values() if v["stable"] is None)))
    conf3 = result.get("secondary", {}).get("conformity_second_to_third")
    if conf3:
        mac("ConformitySecondToThirdIndex", fmt(conf3["index"]))
        mac("ConformitySecondToThirdChanges", fmt(conf3["changes"]))
    new = (result.get("final_counts") or {}).get("new_items")
    if new:
        mac("FinalNewItems", fmt(new["items"]))
        mac("FinalNewItemsConsensus", fmt(new["final_status"]["consensus"]))
    props = result.get("secondary", {}).get("proposals")
    if props is not None:
        mac("ProposalCount", fmt(len(props)))
        mac("SupportedProposals", fmt(sum(1 for v in props.values() if v["supported"])))

    # ---- appended (reporting plan 2026-12-01 Task 4; run-log «Reporting pre-specification»)
    fc = result.get("final_counts")
    if fc:
        mac("FinalItems", fmt(fc["items"]))
        frs = fc["final_round_status"]
        mac("FinalRoundConsensus", fmt(frs["consensus"]))
        mac("FinalRoundRejection", fmt(frs["rejection"]))
        mac("FinalRoundNone", fmt(frs["none"]))
        if fc.get("new_items"):
            mac("FinalNewItemsFinalRoundConsensus", fmt(fc["new_items"]["final_round_status"]["consensus"]))
    if rt and rt.get("per_panelist"):
        kappas = [v["kappa_quadratic"] for v in rt["per_panelist"].values()]
        mac("RetestPanelists", fmt(len(kappas)))
        mac("RetestKappaMin", fmt(min(kappas)))
        mac("RetestKappaMax", fmt(max(kappas)))
    sec = result.get("secondary", {})
    if conf:
        mac("ConformityPairs", fmt(conf["paired_ratings"]))
    ctrl = sec.get("conformity_retest_control")
    if ctrl:
        mac("ConformityControlIndex", fmt(ctrl["index"]))
        mac("ConformityControlChanges", fmt(ctrl["changes"]))
        mac("ConformityControlPairs", fmt(ctrl["paired_ratings"]))
    rtp = sec.get("conformity_first_to_second_retest_panelists")
    if rtp:
        mac("ConformityRetestIndex", fmt(rtp["index"]))
        mac("ConformityRetestChanges", fmt(rtp["changes"]))
        mac("ConformityRetestPairs", fmt(rtp["paired_ratings"]))
    if conf3:
        mac("ConformitySecondToThirdPairs", fmt(conf3["paired_ratings"]))
    for k, (a, b) in enumerate(zip(order, order[1:]), start=1):
        wc = result.get("w_common_items", {}).get(f"{a}->{b}")
        if wc:
            pair = f"WCommon{_word(k)}{_word(k + 1)}"
            mac(f"{pair}First", fmt(wc.get(f"W_{a}")))
            mac(f"{pair}Second", fmt(wc.get(f"W_{b}")))
    for k, r in enumerate(order, start=1):
        w = result["rounds"][r].get("w")
        if w and "p" in w:
            mac(f"Round{_word(k)}WPText", p_text(w["p"]))
    mac("SentinelCount", fmt(len(result["sentinels"].get("per_sentinel_first_round", {}))))
    for prop, v in sorted((props or {}).items(), key=lambda kv: _prop_num(kv[0])):
        n = _prop_num(prop)
        if n is None:
            continue
        nm = f"Proposal{_word(n)}"
        mac(f"{nm}ItemsFirst", fmt(v["items_first_round"]))
        mac(f"{nm}ConsensusFirst", fmt(v["consensus_first_round"]))
        mac(f"{nm}ItemsFinal", fmt(v["items_final"]))
        mac(f"{nm}ConsensusFinal", fmt(v["consensus_final"]))
        mac(f"{nm}Supported", fmt(bool(v["supported"])))
    for k, r in enumerate(order, start=1):            # 11.7 (e), review M1: panelists reported, not excluded
        if "straight_lining" in result["rounds"][r]:
            mac(f"Round{_word(k)}StraightLining", fmt(len(result["rounds"][r]["straight_lining"])))
    if records:
        lines.extend(render_records(records))
    return "\n".join(lines) + "\n"


def _prop_num(prop):
    m = re.fullmatch(r"P(\d+)", prop)
    return int(m.group(1)) if m else None


def render_records(records):
    out = []

    def mac(name, value):
        out.append(f"\\newcommand{{\\delphiRecords{name}}}{{{value}}}")

    for k, r in enumerate(RECORD_ROUNDS, start=1):
        d = records["dispositions"].get(r)
        if d is None:
            continue
        for key, nm in DISPOSITION_NAMES.items():
            mac(f"DispositionsRound{_word(k)}{nm}", fmt(d["counts"][key]))
    for (a, b), rows in records["change_rows"].items():
        mac(f"ChangeRows{_word(int(a[1:]))}{_word(int(b[1:]))}", fmt(len(rows)))
    mac("RevisedItems", fmt(len(records["revised_items"])))
    mac("NewItemsFielded", fmt(len(records["new_items_fielded"])))
    for k, r in enumerate(RECORD_ROUNDS, start=1):
        if r in records["new_item_groups"]:
            mac(f"NewItemGroupsRound{_word(k)}", fmt(records["new_item_groups"][r]["groups"]))
    for k, r in enumerate(RECORD_ROUNDS, start=1):
        if r in records["risk"]:
            mac(f"RiskCodesRound{_word(k)}", fmt(len(records["risk"][r]["codebook"])))
    for k, r in enumerate(RECORD_ROUNDS, start=1):
        if r in records["risk"]:
            mac(f"RiskEntriesRound{_word(k)}", fmt(records["risk"][r]["entries"]))
    for key, nm in (("retries", "Retries"), ("missing", "Missing"), ("panel_size", "PanelSize"),
                    ("deviations", "Deviations")):
        if records.get(key) is not None:
            mac(nm, fmt(records[key]))
    return out


# ------------------------------------------------------------------ records

def _read_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


CHANGE_TYPE_RX = re.compile(r"^\s*\[(\w+)\]")
REVISION_RX = re.compile(r"(P\d+\.[\w.]+)\s*->\s*(P\d+\.[\w.]+)")
DEV_ROW_RX = re.compile(r"^\|\s*(DEV-\d+)\s*\|", re.MULTILINE)


def load_records(root):
    """The qualitative and procedural records of Track A under <root>/materials/delphi (missing files are skipped):
    {"dispositions": {R: {"counts": {adopted, partial, not_adopted, out_of_scope}, "by_proposal": {P: counts}}},
     "change_rows": {(R1, R2): [{"change_id", "type", "item", "proposals"}]},
     "revised_items": [(parent, version, change_id)], "new_items_fielded": [(item_id, proposal, round)],
     "new_item_groups": {R: {"groups", "by_decision"}},
     "risk": {R: {"codebook": {code: definition}, "entries", "by_code": {code: n}}},
     "retries", "missing", "panel_size", "deviations", "panel": {pid: {"tier", "effort", "arm"}}}.
    ValueError on an unknown disposition value."""
    base = Path(root) / "materials" / "delphi"
    rev, ana = base / "revisions", base / "analysis"
    rec = {"dispositions": {}, "change_rows": {}, "revised_items": [], "new_items_fielded": [], "new_item_groups": {},
           "risk": {}, "retries": None, "missing": None, "panel_size": None, "deviations": None, "panel": {}}
    for r in RECORD_ROUNDS:
        f = rev / f"{r}-dispositions.csv"
        if f.exists():
            counts = dict.fromkeys(DISPOSITION_NAMES, 0)
            by_prop = {}
            for row in _read_csv(f):
                d = DISPOSITIONS.get(row["disposition"].strip())
                if d is None:
                    raise ValueError(f"{f.name}: невідоме рішення «{row['disposition']}» ({row['chg_id']})")
                counts[d] += 1
                by_prop.setdefault(row["proposal"], dict.fromkeys(DISPOSITION_NAMES, 0))[d] += 1
            rec["dispositions"][r] = {"counts": counts, "by_proposal": by_prop}
    for a, b in zip(RECORD_ROUNDS, RECORD_ROUNDS[1:]):
        f = rev / f"{a}-to-{b}.csv"
        if not f.exists():
            continue
        rows = []
        for row in _read_csv(f):
            m = CHANGE_TYPE_RX.match(row.get("change") or "")
            item = (row.get("item") or "").strip()
            revs = REVISION_RX.findall(item)
            for par, ver in revs:
                rec["revised_items"].append((par, ver, row["change_id"]))
            props = sorted({x.split(".")[0] for pair in revs for x in pair} |
                           set(re.findall(r"\b(P\d+)-§", row.get("affected") or "")), key=_sort_key)
            rows.append({"change_id": row["change_id"], "type": m.group(1) if m else "", "item": item,
                         "proposals": props})
        rec["change_rows"][(a, b)] = rows
    for r in RECORD_ROUNDS:
        f = rev / f"{r}-new-item-groups.csv"
        if f.exists():
            rows = _read_csv(f)
            rec["new_item_groups"][r] = {"groups": len(rows), "by_decision": dict(Counter(x["decision"] for x in rows))}
            for x in rows:
                if x["decision"] == "included" and (x.get("resulting_item_id") or "").strip():
                    rec["new_items_fielded"].append((x["resulting_item_id"].strip(), x["proposal"], r))
    for r in RECORD_ROUNDS:
        cb, codes = ana / f"{r}-risk-codebook.csv", ana / f"{r}-risk-codes.csv"
        if not (cb.exists() or codes.exists()):
            continue
        book = {x["code"]: x["definition"] for x in _read_csv(cb)} if cb.exists() else {}
        entries, by_code = 0, Counter()
        if codes.exists():
            for x in _read_csv(codes):
                entries += 1
                for c in (x.get("codes") or "").split(";"):
                    if c.strip():
                        by_code[c.strip()] += 1
        rec["risk"][r] = {"codebook": book, "entries": entries, "by_code": dict(by_code)}
    man = base / "manifest.json"
    if man.exists():
        spawns = json.loads(man.read_bytes().decode("utf-8")).get("spawns", [])
        a_spawns = [s for s in spawns if s.get("round") in TRACK_A_SPAWN_ROUNDS]
        retries = set()
        for s in a_spawns:
            if (s.get("attempt") or 1) >= 2:
                retries.add((s["round"], s["panelist_id"], s["attempt"]))
            for x in s.get("retries") or []:
                if (x.get("attempt") or 1) >= 2:
                    retries.add((s["round"], s["panelist_id"], x["attempt"]))
        panel = sorted({s["panelist_id"] for s in a_spawns if s["round"] == "R1"})
        missing = 0
        for r in TRACK_A_SPAWN_ROUNDS:
            rs = [s for s in a_spawns if s["round"] == r]
            if not rs:
                continue
            expected = {s["panelist_id"] for s in rs} if r == "R1-RT" else set(panel)
            valid = {s["panelist_id"] for s in rs if s.get("status") == "valid"}
            missing += len(expected - valid)
        rec["retries"], rec["missing"], rec["panel_size"] = len(retries), missing, len(panel)
        for s in a_spawns:
            if s["round"] == "R1" and s["panelist_id"] not in rec["panel"]:
                tier, effort = s.get("tier_requested"), s.get("effort_requested")
                rec["panel"][s["panelist_id"]] = {"tier": tier, "effort": effort,
                                                  "arm": "opus-max" if tier == "opus" and effort == "max" else tier}
    dev = base / "deviations.md"
    if dev.exists():
        rec["deviations"] = len(set(DEV_ROW_RX.findall(dev.read_bytes().decode("utf-8"))))
    return rec


def _sort_key(s):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", s)]


def load_result(root, track):
    adir = Path(root) / "materials" / "delphi" / "analysis"
    f = adir / f"track-{track}-summary.json"
    if not f.exists():
        return None
    res = json.loads(f.read_bytes().decode("utf-8"))
    res["rounds"] = {r: json.loads((adir / f"{r}-stats.json").read_bytes().decode("utf-8")) for r in res["rounds_order"]}
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(dcommon.REPO_ROOT))
    ap.add_argument("--out")
    ap.add_argument("--tracks", default="A,B")
    a = ap.parse_args(argv)
    chunks = []
    for t in [x.strip() for x in a.tracks.split(",") if x.strip()]:
        res = load_result(a.root, t)
        if res:
            chunks.append(render(res, load_records(a.root) if t == "A" else None))
    if not chunks:
        return 1
    out = Path(a.out) if a.out else Path(a.root) / "my_thesis" / "generated" / "delphi_macros.tex"
    text = chunks[0] + "".join("\n" + c.split("\n", 2)[2] for c in chunks[1:])
    dcommon.write_text_lf(out, text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
