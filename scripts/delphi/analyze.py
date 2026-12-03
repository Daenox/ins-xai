"""Analysis of the simulated Delphi study from the immutable raw responses (docs/specs/delphi-protocol.md 11).

Pure core:  analyze_track(rounds, meta, ...) -> dict    (all statistics through scripts/delphi/stats.py)
Loading:    load_study(root, track)                      (valid first attempts only; audit-failed attempts skipped)
Output:     materials/delphi/analysis/<round>-stats.json, track-<track>-summary.json and track-<track>-descriptives.json
Check:      analyze.py --check recomputes everything and fails on any difference with the files on disk.

INPUT MODEL
  rounds : {"R1": {panelist: {item_id: rating}}, "R2": ...}   (valid responses of one track, in round order)
  meta   : {item_id: {"proposal": "P5", "sentinel": bool, "origin": "initial"|"revised"|"new"|None, "parent_id": str|None}}
           (from the item banks; the sentinel key never leaves analysis; origin/parent_id may be absent)
  retest : {panelist: {item_id: rating}} or None               (R1-RT; never enters the consensus statistics)

WHAT IS COMPUTED (sentinels excluded from every item-level statistic; N_valid >= min_n = 9 needed to classify)
  per round    item statistics + classification (stats.item_consensus: consensus / rejection / none / not_classified),
               required agreeing count ceil(0.75 N), Kendall W over all substantive items (complete-case raters;
               chi2/df/p for Track A, descriptive only for Track B) and per proposal (descriptive, no p),
               straight-lining (>= 90 % identical ratings), sentinel medians and the panel-level warning (first round)
  across rounds stability S (stats.stability on paired panelists; stable iff S <= 0.15 and N_pair >= min_n) and the
               individual change rate, W on unchanged items with the same raters, final status of every item:
               consensus | rejection | stable_no_consensus | unstable_after_three | open | single_round | not_determined
               | superseded (+ consensus_after_feedback)
  lineage      (plan 2026-11-30, A-11; protocol 10.5, 11.3) a parent whose later version (meta parent_id) is rated in an
               analysed round is "superseded" (+ superseded_by): it counts in the first round only. An item rated only
               in the last round, when that round is neither the first nor the third, is "open" (10.5: v2 and N items
               after R2). consensus_after_feedback of a version uses the first-round status of its oldest rated ancestor.
               Summary keys: first_round_counts (every substantive item of the first round), final_counts (non-superseded
               items: final-round classification and final status, N items also separately), open_after_last_round
               (items unstable in the last pair or first rated in the last round, unless the last round is the third;
               empty when only the first round is analysed, since open/closed is defined from R2 on)
  flags        panelist flagged iff >= 2 sentinels rated >= 4 in the first round (applies to all rounds)
  sensitivity  S1 without flagged panelists, S2 without panelists with blocked guard attempts: classification changes
  retest       quadratic weighted kappa, exact and +-1 agreement per retest panelist and pooled
  secondary    proposal-level shares (first round: every item; final: non-superseded items, N items included),
               conformity index R1 -> R2 (and R1 -> RT for the retest panelists)
               conformity R2 -> R3 (A-23, descriptive): same definition with m = the item's R2 median, over the items
               rated in both rounds, for all panelists and for the retest panelists
  three rounds (plan 2026-12-01, A-15, A-16, A-22) an item's origin comes from the first bank that lists it (R3 carries N
               and vN items as "initial"); a round with instruments but no valid response is not analysed;
               open_after(root, last_round) recomputes the open list after any recorded round
  descriptives (protocol 11.7 c-d; reporting plan Task 3; interpretations A-28, A-29, A-30 in the run log, binding
               from 2026-12-01T21:55Z) a separate file track-<track>-descriptives.json, so the stats and summary files
               stay byte-identical: per panelist and round (R1 primary, R2/R3 descriptive, R1-RT excluded) the mean
               rating and share in {4, 5} over the substantive items, the sentinel ratings, the item comments (count,
               mean length), mean length of main_risk and what_to_change, «поза межами компетентності» notes and role
               self-references by fixed patterns (COMPETENCE_RX, FIRST_PERSON, ROLE_STEMS); aggregated per arm (haiku,
               sonnet, opus, opus-max, from requested-panel.json) and per group (7.1) as means of the panelist values
               plus sums of counts; the position effect = Spearman rho (Pearson of average ranks) between the item's
               1-based position in the personal instrument and its rating, sentinels left out, per panelist with
               median / min / max. «додатковий аналіз; автоматичний підрахунок за шаблонами»: no tests, no p.
"""
import argparse
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import dcommon  # noqa: E402
import validate as V  # noqa: E402

ST = dcommon.load_stats()
MIN_N = 9
ROUND_STATUSES = ("consensus", "rejection", "none", "not_classified")
FINAL_STATUSES = ("consensus", "rejection", "stable_no_consensus", "unstable_after_three", "open", "single_round",
                  "not_determined")
NO_FLAGS_NOTE = "аналіз чутливості не знадобився (позначених учасників немає)"


def _r(x, nd=10):
    return None if x is None else round(float(x), nd)


def _required(n):
    return -(-3 * n // 4)       # ceil(0.75 n) without floating point


def _stats_block(vec):
    counts = ST.distribution(vec)
    return {"n": len(vec), "median": _r(ST.median(vec)), "q1": _r(ST.quantile_type7(vec, 0.25)),
            "q3": _r(ST.quantile_type7(vec, 0.75)), "iqr": _r(ST.iqr(vec)), "counts": {str(k): v for k, v in counts.items()}}


def classify(vec, min_n=MIN_N):
    b = _stats_block(vec)
    n = len(vec)
    c = ST.item_consensus(vec)
    b.update(share_agree=_r(c["share_agree"]), share_disagree=_r(c["share_disagree"]),
             required_agree=_required(n), agree_count=sum(1 for v in vec if v in (4, 5)))
    b["status"] = c["status"] if n >= min_n else "not_classified"
    b["status_if_classified"] = c["status"]
    if c["status"] == "rejection":
        b["rejection_iqr"] = b["iqr"]
    return b


def _w_block(matrix, with_p):
    m = len(matrix)
    if m < 2 or len(matrix[0]) < 2:
        return None
    w = ST.kendall_w(matrix)
    out = {"W": _r(w["W"]), "m": w["m"], "n": w["n"]}
    if with_p:
        out.update(chi2=_r(w["chi2"]), df=w["df"], p=_r(w["p"]))
    return out


def _complete_matrix(ratings, items):
    pids = sorted(p for p, r in ratings.items() if all(i in r for i in items))
    return pids, [[ratings[p][i] for i in items] for p in pids]


def round_stats(ratings, meta, min_n=MIN_N, with_p=True):
    items_all = sorted({i for r in ratings.values() for i in r})
    for i in items_all:
        if i not in meta:
            raise ValueError(f"item {i} is not in the item bank metadata")
    subst = [i for i in items_all if not meta[i]["sentinel"]]
    sent = [i for i in items_all if meta[i]["sentinel"]]
    pids = sorted(ratings)
    out = {"panelists": pids, "n_valid": len(pids), "classified": len(pids) >= min_n, "items": {}, "sentinels": {}}
    for i in subst:
        vec = [ratings[p][i] for p in pids if i in ratings[p]]
        out["items"][i] = dict(classify(vec, min_n), proposal=meta[i]["proposal"])
    for i in sent:
        vec = [ratings[p][i] for p in pids if i in ratings[p]]
        out["sentinels"][i] = dict(_stats_block(vec), by_panelist={p: ratings[p][i] for p in pids if i in ratings[p]})
    raters, matrix = _complete_matrix(ratings, subst)
    out["w"] = dict(_w_block(matrix, with_p) or {}, raters=raters, items=subst) if matrix else None
    per_prop = {}
    for prop in sorted({meta[i]["proposal"] for i in subst}):
        its = [i for i in subst if meta[i]["proposal"] == prop]
        rs, mat = _complete_matrix(ratings, its)
        per_prop[prop] = _w_block(mat, False) if mat else None
    out["w_by_proposal"] = per_prop
    out["straight_lining"] = sorted(
        p for p in pids if subst and max(Counter(ratings[p][i] for i in subst if i in ratings[p]).values()) / len(subst) >= 0.9)
    return out


def stability_block(ra, rb, meta, min_n=MIN_N):
    items = sorted(i for i in set().union(*[set(r) for r in ra.values()]) & set().union(*[set(r) for r in rb.values()])
                   if not meta[i]["sentinel"])
    out = {}
    for i in items:
        pids = sorted(p for p in ra if p in rb and i in ra[p] and i in rb[p])
        a, b = [ra[p][i] for p in pids], [rb[p][i] for p in pids]
        if not pids:
            continue
        s = ST.stability(a, b)
        out[i] = {"n_pair": len(pids), "S": _r(s), "stable": (ST.is_stable(s) if len(pids) >= min_n else None),
                  "change_rate": _r(sum(1 for x, y in zip(a, b) if x != y) / len(pids))}
    return out


def _parent(meta, i):
    return (meta.get(i) or {}).get("parent_id")


def successors(meta, items):
    """{parent: version} for every item in `items` (the rated ones) whose bank entry names a parent."""
    out = {}
    for c in sorted(items):
        par = _parent(meta, c)
        if par:
            if par in out:
                raise ValueError(f"item {par} has two versions: {out[par]} and {c}")
            out[par] = c
    return out


def final_statuses(order, per_round, stabs, meta=None):
    meta = meta or {}
    out = {}
    all_items = sorted({i for r in order for i in per_round[r]["items"]})
    succ = successors(meta, all_items)
    third = order[2] if len(order) >= 3 else None
    for i in all_items:
        rated = [r for r in order if i in per_round[r]["items"]]
        last = rated[-1]
        st_last = per_round[last]["items"][i]["status"]
        rec = {"rounds": rated, "status_by_round": {r: per_round[r]["items"][i]["status"] for r in rated}}
        if _parent(meta, i):
            rec["parent_id"] = _parent(meta, i)
        if i in succ:
            rec["final_status"] = "superseded"
            rec["superseded_by"] = succ[i]
        elif len(rated) == 1:
            first_rated_late = last == order[-1] and last != order[0] and last != third
            rec["final_status"] = "open" if first_rated_late else "single_round"
        else:
            sb = stabs[f"{rated[-2]}->{last}"].get(i)
            rec["last_pair"] = f"{rated[-2]}->{last}"
            rec["last_pair_stable"] = None if sb is None else sb["stable"]
            if sb is None or sb["stable"] is None or st_last == "not_classified":
                rec["final_status"] = "not_determined"
            elif sb["stable"]:
                rec["final_status"] = {"consensus": "consensus", "rejection": "rejection", "none": "stable_no_consensus"}[st_last]
            else:
                rec["final_status"] = "unstable_after_three" if len(order) >= 3 and last == order[2] else "open"
        root, seen = i, {i}
        while _parent(meta, root) in all_items and _parent(meta, root) not in seen:     # oldest rated ancestor
            root = _parent(meta, root)
            seen.add(root)
        root_first = next(r for r in order if root in per_round[r]["items"])
        first_status = per_round[root_first]["items"][root]["status"]
        rec["consensus_after_feedback"] = bool(rec["final_status"] == "consensus" and first_status != "consensus")
        out[i] = rec
    return out


def _tally(values, keys):
    c = Counter(values)
    unknown = set(c) - set(keys)
    if unknown:
        raise ValueError(f"unexpected status {sorted(unknown)}")
    return {k: c.get(k, 0) for k in keys}


def third_round_reached(order):
    """True when the last analysed round is the third (R3 / R3-B): nothing is open after it (10.5)."""
    return len(order) >= 3


def conformity(r_first, r_second, meta, pids=None):
    """Toward / away / lateral moves of changed ratings relative to the first-round median of the item (11.7 b)."""
    toward = away = lateral = total = 0
    iqr_change = {}
    items = sorted(i for i in set().union(*[set(r) for r in r_first.values()]) if not meta[i]["sentinel"])
    for i in items:
        m1 = ST.median([r[i] for r in r_first.values() if i in r])
        pp = sorted(p for p in r_first if p in r_second and i in r_first[p] and i in r_second[p] and (pids is None or p in pids))
        for p in pp:
            total += 1
            a, b = r_first[p][i], r_second[p][i]
            if a == b:
                continue
            da, db = abs(a - m1), abs(b - m1)
            if db < da:
                toward += 1
            elif db > da:
                away += 1
            else:
                lateral += 1
        if pids is None and pp:
            iqr_change[i] = _r(ST.iqr([r_second[p][i] for p in pp]) - ST.iqr([r_first[p][i] for p in pp]))
    changes = toward + away + lateral
    return {"paired_ratings": total, "changes": changes, "toward": toward, "away": away, "lateral": lateral,
            "change_share": _r(changes / total) if total else None,
            "index": _r((toward - away) / changes) if changes else None, "iqr_change": iqr_change}


def retest_block(r1, rt, meta):
    per, pooled_a, pooled_b = {}, [], []
    for pid in sorted(rt):
        if pid not in r1:
            continue
        items = sorted(i for i in rt[pid] if i in r1[pid] and not meta[i]["sentinel"])
        a, b = [r1[pid][i] for i in items], [rt[pid][i] for i in items]
        if not items:
            continue
        per[pid] = {"n": len(items), "kappa_quadratic": _r(ST.weighted_kappa(a, b, weights="quadratic")),
                    "exact": _r(sum(1 for x, y in zip(a, b) if x == y) / len(items)),
                    "within_one": _r(ST.within_one_agreement(a, b))}
        pooled_a += a
        pooled_b += b
    pooled = None
    if pooled_a:
        pooled = {"n": len(pooled_a), "kappa_quadratic": _r(ST.weighted_kappa(pooled_a, pooled_b, weights="quadratic")),
                  "exact": _r(sum(1 for x, y in zip(pooled_a, pooled_b) if x == y) / len(pooled_a)),
                  "within_one": _r(ST.within_one_agreement(pooled_a, pooled_b))}
    return {"per_panelist": per, "pooled": pooled,
            "note": "κ не має порогового значення; поряд подано точний збіг і збіг ±1 (парадокс поширеності)"}


def _changes(base, other):
    out = []
    for i in sorted(base["items"]):
        a = base["items"][i]["status"]
        b = other["items"].get(i, {}).get("status", "not_rated")
        if a != b:
            out.append({"item": i, "from": a, "to": b})
    return out


def _without(rounds, pids):
    return {r: {p: v for p, v in d.items() if p not in pids} for r, d in rounds.items()}


def compute_flags(ratings, meta):
    """Panelists who rated >= 2 sentinels >= 4 in the given (first Track A) round; the flag holds for all rounds."""
    counts = Counter()
    for pid, r in ratings.items():
        for i, v in r.items():
            if i in meta and meta[i]["sentinel"] and v >= 4:
                counts[pid] += 1
    return sorted(p for p, c in counts.items() if c >= 2)


def analyze_track(rounds, meta, track="A", retest=None, blocked_panelists=(), flagged=None, min_n=MIN_N, order=None):
    order = list(order or rounds)
    with_p = track == "A"
    per_round = {r: round_stats(rounds[r], meta, min_n, with_p) for r in order}
    stabs = {}
    for a, b in zip(order, order[1:]):
        stabs[f"{a}->{b}"] = stability_block(rounds[a], rounds[b], meta, min_n)
    first = order[0]
    # sentinels and flags (first round)
    sent_first = per_round[first]["sentinels"]
    if flagged is None:
        flagged = compute_flags(rounds[first], meta)
    sentinels = {"per_sentinel_first_round": {i: {"median": s["median"], "counts": s["counts"], "warning_median_gt_2": s["median"] > 2}
                                              for i, s in sent_first.items()},
                 "panel_warning": any(s["median"] > 2 for s in sent_first.values()),
                 "flagged": list(flagged),
                 "by_round_descriptive": {r: {i: {"median": s["median"], "counts": s["counts"]} for i, s in per_round[r]["sentinels"].items()}
                                          for r in order}}
    finals = final_statuses(order, per_round, stabs, meta)
    current = [i for i, f in finals.items() if f["final_status"] != "superseded"]
    final_round_st = {i: per_round[finals[i]["rounds"][-1]]["items"][i]["status"] for i in current}
    new_ids = [i for i in current if (meta.get(i) or {}).get("origin") == "new"]

    def tally(ids):
        return {"items": len(ids), "final_round_status": _tally((final_round_st[i] for i in ids), ROUND_STATUSES),
                "final_status": _tally((finals[i]["final_status"] for i in ids), FINAL_STATUSES)}
    final_counts = dict(tally(current), consensus_after_feedback=sum(1 for i in current if finals[i]["consensus_after_feedback"]),
                        superseded=len(finals) - len(current), new_items=tally(new_ids))
    first_round_counts = {"round": first, "items": len(per_round[first]["items"]),
                          "status": _tally((v["status"] for v in per_round[first]["items"].values()), ROUND_STATUSES)}
    if third_round_reached(order) or len(order) < 2:
        open_after = []         # open/closed is defined from R2 on (10.5); after R1 alone every item is single_round
    else:
        open_after = sorted(i for i in current if finals[i]["final_status"] == "open" or finals[i]["rounds"][0] == order[-1])
    # W on unchanged items with the same raters
    w_common = {}
    for a, b in zip(order, order[1:]):
        common = sorted(set(per_round[a]["items"]) & set(per_round[b]["items"]))
        ra, rb = rounds[a], rounds[b]
        raters = sorted(p for p in ra if p in rb and all(i in ra[p] and i in rb[p] for i in common))
        if common and len(raters) >= 2 and len(common) >= 2:
            wa = ST.kendall_w([[ra[p][i] for i in common] for p in raters])["W"]
            wb = ST.kendall_w([[rb[p][i] for i in common] for p in raters])["W"]
            w_common[f"{a}->{b}"] = {"items": len(common), "raters": len(raters), f"W_{a}": _r(wa), f"W_{b}": _r(wb)}
    # sensitivity
    def sens(pids):
        if not pids:
            return {"needed": False, "excluded": []}
        sub = _without(rounds, set(pids))
        res = {"needed": True, "excluded": sorted(pids), "rounds": {}}
        for r in order:
            rs = round_stats(sub[r], meta, min_n, with_p)
            res["rounds"][r] = {"n_valid": rs["n_valid"], "classified": rs["classified"],
                                "changed_items": _changes(per_round[r], rs), "w": rs["w"]}
        return res
    s1 = sens(list(flagged))
    if not flagged:
        s1["note"] = NO_FLAGS_NOTE
    s2 = sens(list(blocked_panelists))
    # secondary
    proposals = {}
    for prop in sorted({meta[i]["proposal"] for i in finals}):
        first_its = [i for i in per_round[first]["items"] if meta[i]["proposal"] == prop]
        final_its = [i for i in current if meta[i]["proposal"] == prop]       # non-superseded, N items included (A-11)
        first_cons = sum(1 for i in first_its if per_round[first]["items"][i]["status"] == "consensus")
        final_st = [final_round_st[i] for i in final_its]
        fc = sum(1 for s in final_st if s == "consensus")
        proposals[prop] = {"items_first_round": len(first_its), "items_final": len(final_its),
                           "new_items": sum(1 for i in final_its if i in new_ids),
                           "consensus_first_round": first_cons, "consensus_final": fc,
                           "share_first": _r(first_cons / len(first_its)) if first_its else None,
                           "share_final": _r(fc / len(final_its)) if final_its else None,
                           "rejection_final": sum(1 for s in final_st if s == "rejection"),
                           "supported": bool(final_its and fc / len(final_its) >= 0.75 and "rejection" not in final_st)}
    secondary = {"proposals": proposals}
    if len(order) >= 2:
        secondary["conformity_first_to_second"] = conformity(rounds[order[0]], rounds[order[1]], meta)
    if retest:
        secondary["conformity_retest_control"] = conformity(rounds[first], retest, meta, pids=set(retest))
        if len(order) >= 2:
            secondary["conformity_first_to_second_retest_panelists"] = conformity(rounds[order[0]], rounds[order[1]], meta, pids=set(retest))
    if len(order) >= 3:         # A-23: descriptive extension of 11.7 b, m = the item's second-round median
        secondary["conformity_second_to_third"] = conformity(rounds[order[1]], rounds[order[2]], meta)
        if retest:
            secondary["conformity_second_to_third_retest_panelists"] = conformity(rounds[order[1]], rounds[order[2]], meta,
                                                                                 pids=set(retest))
    return {"track": track, "min_n": min_n, "rounds_order": order, "rounds": per_round, "stability": stabs,
            "items_final": finals, "first_round_counts": first_round_counts, "final_counts": final_counts,
            "open_after_last_round": open_after, "sentinels": sentinels, "w_common_items": w_common,
            "sensitivity": {"S1_flagged": s1, "S2_blocked_attempts": s2},
            "retest": retest_block(rounds[first], retest, meta) if retest else None, "secondary": secondary}


# ------------------------------------------------------------------ 11.7 c-d: descriptives (A-28, A-29, A-30)

DESCRIPTIVES_LABEL = "додатковий аналіз; автоматичний підрахунок за шаблонами"
ARM_ORDER = ("haiku", "sonnet", "opus", "opus-max")
GROUPS = {"practice": ("P01", "P02", "P03", "P04"), "research": ("P05", "P06", "P07", "P08"),
          "governance": ("P09", "P10", "P11", "P12")}                                # protocol 7.1 (rows of the table)
COMPETENCE_RX = re.compile(r"поза\s+межами\s+(?:моєї\s+)?(?:основної\s+)?(?:професійної\s+)?компетентн", re.IGNORECASE)
FIRST_PERSON = ("я", "мене", "мені", "мною", "мій", "моя", "моє", "мої", "мого", "моєї", "моєму", "моїй", "моїм", "моїх",
                "моєю", "ми", "нас", "нам", "нами", "наш", "наша", "наше", "наші", "нашого", "нашої", "нашому", "нашій",
                "нашим", "наших", "нашою")
ROLE_STEMS = ("учител", "вчител", "методист", "викладач", "дослідни", "психолог", "фахів", "заступни", "директор",
              "інженер", "розробни", "педагог")
SENTENCE_SPLIT_RX = re.compile(r"(?<=[.!?…])\s+")         # A-28: split after [.!?…] plus whitespace
WORD_RX = re.compile(r"[\w’'ʼ]+")                         # a word keeps its apostrophes («сім’я» is not «я»)
APOSTROPHES = "’'ʼ"
_FIRST_PERSON = frozenset(FIRST_PERSON)
MEAN_FIELDS = ("n_items", "mean_rating", "share_45", "n_comments", "comment_chars_mean", "risk_chars_mean",
               "change_chars_mean", "competence_notes", "role_refs")
COUNT_FIELDS = ("n_items", "n_comments", "competence_notes", "role_refs")


def arm_of(tier, effort):
    """The analysis arm (7.1, DEV-01): opus at effort max is the fourth arm "opus-max"; otherwise the tier."""
    return "opus-max" if tier == "opus" and effort == "max" else tier


def arms_from_panel(panel):
    """{arm: (pids…)} in ARM_ORDER from requested-panel.json ({pid: {"tier", "effort"}})."""
    by = {a: [] for a in ARM_ORDER}
    for pid in sorted(panel):
        arm = arm_of(panel[pid]["tier"], panel[pid]["effort"])
        if arm not in by:
            raise ValueError(f"{pid}: unknown arm {arm!r}")
        by[arm].append(pid)
    return {a: tuple(v) for a, v in by.items()}


def count_competence(text):
    return len(COMPETENCE_RX.findall(text or ""))


def count_role_refs(text):
    """Sentences that contain a first-person word and a word starting with a role stem (A-28)."""
    n = 0
    for sentence in SENTENCE_SPLIT_RX.split(text or ""):
        words = [w.strip(APOSTROPHES) for w in WORD_RX.findall(sentence.lower())]
        if any(w in _FIRST_PERSON for w in words) and any(w.startswith(ROLE_STEMS) for w in words):
            n += 1
    return n


def _mean(values):
    vals = [v for v in values if v is not None]
    return _r(sum(vals) / len(vals)) if vals else None


def _open_texts(response):
    """Every open field of a response: item comments, main_risk, what_to_change, new_items[].text and .rationale."""
    texts = [x.get("comment") or "" for x in response.get("ratings", [])]
    for b in response.get("proposals", []):
        texts += [b.get("main_risk") or "", b.get("what_to_change") or ""]
        for n in b.get("new_items") or []:
            texts += [n.get("text") or "", n.get("rationale") or ""]
    return texts


def panelist_descriptives(responses, meta):
    """11.7 c per panelist of one round; responses = {pid: valid response object}. Lengths are characters after strip."""
    out = {}
    for pid in sorted(responses):
        resp = responses[pid]
        for x in resp.get("ratings", []):
            if x["item_id"] not in meta:
                raise ValueError(f"item {x['item_id']} is not in the item bank metadata")
        subst = [x["rating"] for x in resp.get("ratings", []) if not meta[x["item_id"]]["sentinel"]]
        sent = {x["item_id"]: x["rating"] for x in sorted(resp.get("ratings", []), key=lambda x: x["item_id"])
                if meta[x["item_id"]]["sentinel"]}
        comments = [c.strip() for c in (x.get("comment") for x in resp.get("ratings", [])) if c and c.strip()]
        blocks = resp.get("proposals", [])
        texts = _open_texts(resp)
        out[pid] = {"n_items": len(subst),
                    "mean_rating": _r(sum(subst) / len(subst)) if subst else None,
                    "share_45": _r(sum(1 for v in subst if v in (4, 5)) / len(subst)) if subst else None,
                    "sentinel_ratings": sent,
                    "n_comments": len(comments),
                    "comment_chars_mean": _mean([len(c) for c in comments]),
                    "risk_chars_mean": _mean([len((b.get("main_risk") or "").strip()) for b in blocks]),
                    "change_chars_mean": _mean([len((b.get("what_to_change") or "").strip()) for b in blocks]),
                    "competence_notes": sum(count_competence(t) for t in texts),
                    "role_refs": sum(count_role_refs(t) for t in texts)}
    return out


def aggregate(per_panelist, mapping):
    """{name: summary} for mapping = {name: (pids…)} (arms or groups): every field of MEAN_FIELDS as the mean of the
    defined panelist values (None if none), the counts also as <field>_sum, and the mean of each sentinel's ratings.
    Panelists absent from per_panelist (no valid response in the round) are left out."""
    out = {}
    for name, pids in mapping.items():
        present = sorted(p for p in pids if p in per_panelist)
        rec = {"panelists": present, "n_panelists": len(present)}
        for f in MEAN_FIELDS:
            rec[f] = _mean([per_panelist[p][f] for p in present])
        for f in COUNT_FIELDS:
            rec[f"{f}_sum"] = sum(per_panelist[p][f] for p in present)
        sids = sorted({s for p in present for s in per_panelist[p]["sentinel_ratings"]})
        rec["sentinel_ratings_mean"] = {s: _mean([per_panelist[p]["sentinel_ratings"].get(s) for p in present]) for s in sids}
        out[name] = rec
    return out


def spearman(x, y):
    """Spearman rho = Pearson correlation of average ranks (stats.average_ranks); None if n < 3 or a vector is constant."""
    x, y = list(x), list(y)
    if len(x) != len(y):
        raise ValueError("vectors of different length")
    if len(x) < 3 or len(set(x)) < 2 or len(set(y)) < 2:
        return None
    rx, ry = ST.average_ranks(x), ST.average_ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    sxy = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    sxx = sum((a - mx) ** 2 for a in rx)
    syy = sum((b - my) ** 2 for b in ry)
    return sxy / math.sqrt(sxx * syy)


_INSTRUMENT_FILE_RX = re.compile(r"([A-Za-z0-9-]+?)(?:\.part[0-9]+)?\.json")


def load_positions(round_dir):
    """{pid: {item_id: position}}: the 1-based reading position in the personal instrument (A-29): proposal blocks by
    their `position`, then items by `position`, across all parts (<pid>.json or <pid>.part<k>.json); sentinels included."""
    d = Path(round_dir) / "instruments"
    pids = sorted({m.group(1) for f in d.glob("*.json") if (m := _INSTRUMENT_FILE_RX.fullmatch(f.name))})
    out = {}
    for pid in pids:
        blocks = [b for inst in V.load_instruments(round_dir, pid) for b in inst["proposals"]]
        pos, k = {}, 0
        for b in sorted(blocks, key=lambda b: b["position"]):
            for it in sorted(b["items"], key=lambda it: it["position"]):
                k += 1
                if it["item_id"] in pos:
                    raise ValueError(f"{pid}: item {it['item_id']} appears twice in the instrument")
                pos[it["item_id"]] = k
        out[pid] = pos
    return out


def position_effect(ratings, positions, meta):
    """11.7 d: per panelist, Spearman rho between position and rating over the substantive items (A-29), and the
    distribution of the defined rho values (median, min, max). No p."""
    per = {}
    for pid in sorted(ratings):
        pos = positions.get(pid, {})
        for i in ratings[pid]:
            if i not in meta:
                raise ValueError(f"item {i} is not in the item bank metadata")
        items = sorted((i for i in ratings[pid] if i in pos and not meta[i]["sentinel"]), key=lambda i: pos[i])
        rho = spearman([pos[i] for i in items], [ratings[pid][i] for i in items])
        per[pid] = {"n": len(items), "rho": _r(rho)}
    defined = [v["rho"] for v in per.values() if v["rho"] is not None]
    summary = {"n_defined": len(defined), "median": _r(ST.median(defined)) if defined else None,
               "min": min(defined) if defined else None, "max": max(defined) if defined else None}
    return {"panelists": per, "summary": summary}


def descriptive_definitions(track="A"):
    first = "R1" if track == "A" else "R1-B"
    return {
        "label": DESCRIPTIVES_LABEL,
        "source": "protocol 11.7 c-d; interpretations A-28, A-29, A-30 (materials/delphi/run-log.md, 2026-12-01T21:55Z)",
        "rounds": f"{first} is primary; the later rounds are descriptive; R1-RT is excluded (A-28)",
        "primary_round": first,
        "inference": "none: no tests, no p (tier, persona and effort are confounded, protocol 7.1)",
        "per_panelist": {
            "n_items": "number of substantive (non-sentinel) items rated",
            "mean_rating": "mean rating over the substantive items of the round",
            "share_45": "share of substantive ratings in {4, 5}",
            "sentinel_ratings": "the ratings of the sentinel items, by item ID",
            "n_comments": "item comments: non-empty `comment` after strip (every rated item, sentinels included)",
            "comment_chars_mean": "mean length in characters of those comments (after strip); null without comments",
            "risk_chars_mean": "mean length in characters of `main_risk` over the proposal blocks (after strip)",
            "change_chars_mean": "mean length in characters of `what_to_change` over the proposal blocks (after strip)",
            "competence_notes": "matches of competence_regex in all open fields",
            "role_refs": "sentences of all open fields that contain a first-person word and a word starting with a "
                         "role stem",
        },
        "open_fields": ["ratings[].comment", "proposals[].main_risk", "proposals[].what_to_change",
                        "proposals[].new_items[].text", "proposals[].new_items[].rationale"],
        "competence_regex": COMPETENCE_RX.pattern,
        "competence_flags": "IGNORECASE",
        "sentence_split_regex": SENTENCE_SPLIT_RX.pattern,
        "word_regex": WORD_RX.pattern,
        "word_rule": "text lower-cased; apostrophes at the edges of a word stripped; first-person words match whole "
                     "words, role stems match word starts",
        "first_person": list(FIRST_PERSON),
        "role_stems": list(ROLE_STEMS),
        "aggregation": "per arm and per group: each per-panelist field as the mean of the defined panelist values "
                       "(null if none), counts also as <field>_sum, sentinel ratings as the mean per sentinel item",
        "arms": list(ARM_ORDER),
        "arm_rule": "materials/delphi/requested-panel.json: opus at effort max is opus-max, otherwise the tier (DEV-01)",
        "groups": {k: list(v) for k, v in GROUPS.items()},
        "position": "1-based index of the item in the personal instrument: proposal blocks by their position, then "
                    "items by position, across all parts; sentinels hold positions but are left out of rho (A-29)",
        "rho": "Spearman rho = Pearson correlation of average ranks (stats.average_ranks); null if either vector is "
               "constant or n < 3; reported per panelist and round with the median, minimum, maximum and the number "
               "defined; no p (A-29)",
    }


def _valid_responses(root, round_code):
    """{pid: response} of the counted (first valid, audit-passed) attempts of one round, as selected by load_study."""
    rd = Path(root) / "materials" / "delphi" / round_code
    if not (rd / "instruments").exists():
        return {}
    failed, _ = _audit_failed(root, round_code)
    sel = V.select_valid_attempts(rd, dcommon.PANELISTS, audit_failed=failed)
    return {pid: e["response"] for pid, e in sel.items() if e["status"] == "valid"}


def descriptives(root, track="A"):
    """11.7 c-d for one track: {"track", "definitions", "rounds": {R: {"panelists", "by_arm", "by_group",
    "position_effect"}}} over the rounds with valid responses (R1-RT never); None if the track has no such round."""
    root = Path(root)
    base = root / "materials" / "delphi"
    names = ["R1", "R2", "R3"] if track == "A" else ["R1-B", "R2-B", "R3-B"]
    responses = {r: v for r in names if (v := _valid_responses(root, r))}
    if not responses:
        return None
    meta = load_meta(root)
    arms = arms_from_panel(json.loads((base / "requested-panel.json").read_bytes().decode("utf-8")))
    rounds = {}
    for r, resp in responses.items():
        per = panelist_descriptives(resp, meta)
        ratings = {pid: {x["item_id"]: x["rating"] for x in e["ratings"]} for pid, e in resp.items()}
        rounds[r] = {"panelists": per, "by_arm": aggregate(per, arms), "by_group": aggregate(per, GROUPS),
                     "position_effect": position_effect(ratings, load_positions(base / r), meta)}
    return {"track": track, "definitions": descriptive_definitions(track), "rounds": rounds}


# ------------------------------------------------------------------ loading

def _audit_failed(root, round_code):
    return audit_failed_dir(Path(root) / "materials" / "delphi" / round_code)


def audit_failed_dir(round_dir):
    """(response file names of attempts that failed the round's audit, panelists with blocked guard attempts),
    from <round_dir>/audit/audit.json; both empty if the round has no audit yet."""
    f = Path(round_dir) / "audit" / "audit.json"
    if not f.exists():
        return set(), set()
    audit = json.loads(f.read_bytes().decode("utf-8"))
    failed, blocked = set(), set()
    for key, rec in audit.get("spawns", {}).items():
        pid = key.split(".")[0].split("#")[0]
        if not rec.get("passed"):
            failed.add(f"{key.split('#')[0]}.json")
        if rec.get("guard_blocked_attempts"):
            blocked.add(pid)
    return failed, blocked


def load_meta(root):
    """{item_id: {"proposal", "sentinel", "origin", "parent_id"}} from the bank as frozen by A1 (bank/items.json), the
    round banks of later rounds (<round>/items-<round>.json, e.g. R2/items-R2.json with v2 and N items) and the private
    sentinel key (bank/sentinels.private.json); the bank itself carries no sentinel flags (A1). S0 smoke items are not
    read. An item listed in several banks must have the same proposal and parent in all of them; its origin comes from the
    first bank that lists it (bank/items.json, then sorted R*/items-*.json), so an N or vN item carried into R3 as
    "initial" (A-16) keeps "new" / "revised"."""
    base = Path(root) / "materials" / "delphi"
    files = [base / "bank" / "items.json"] + sorted(base.glob("R*/items-*.json"))
    meta = {}
    for f in files:
        if not f.exists():
            continue
        bank = json.loads(f.read_bytes().decode("utf-8"))
        for p in bank.get("proposals", []):
            for it in p.get("items", []):
                iid, prop = it["item_id"], p["proposal_id"]
                if iid in meta and meta[iid]["proposal"] != prop:
                    raise ValueError(f"item {iid} is in {meta[iid]['proposal']} and {prop} ({f.name})")
                if iid in meta and meta[iid]["parent_id"] != it.get("parent_id"):
                    raise ValueError(f"item {iid} has two parents: {meta[iid]['parent_id']} and {it.get('parent_id')} ({f.name})")
                if iid in meta:
                    continue        # A-16: origin is a lineage property, taken from the first bank that lists the item
                meta[iid] = {"proposal": prop, "sentinel": False, "origin": it.get("origin"), "parent_id": it.get("parent_id")}
    key = base / "bank" / "sentinels.private.json"
    if key.exists():
        for s in json.loads(key.read_bytes().decode("utf-8")).get("sentinels", []):
            if s["item_id"] not in meta:
                raise ValueError(f"sentinel {s['item_id']} is not in the item bank")
            meta[s["item_id"]]["sentinel"] = True
    return meta


def load_study(root, track="A"):
    root = Path(root)
    names = ["R1", "R2", "R3"] if track == "A" else ["R1-B", "R2-B", "R3-B"]
    base = root / "materials" / "delphi"
    rounds, blocked = {}, set()
    for r in names:
        rd = base / r
        if not (rd / "instruments").exists():
            continue
        failed, bl = _audit_failed(root, r)
        sel = V.select_valid_attempts(rd, dcommon.PANELISTS, audit_failed=failed)
        valid = {pid: {x["item_id"]: x["rating"] for x in e["response"]["ratings"]} for pid, e in sel.items() if e["status"] == "valid"}
        if not valid:
            continue            # A-22: a round frozen (instruments built) but without any valid response is not analysed
        rounds[r] = valid
        blocked |= bl
    retest = None
    rt = base / "R1-RT"
    if track == "A" and (rt / "instruments").exists():
        failed, _ = _audit_failed(root, "R1-RT")
        sel = V.select_valid_attempts(rt, dcommon.PANELISTS, audit_failed=failed)
        retest = {pid: {x["item_id"]: x["rating"] for x in e["response"]["ratings"]} for pid, e in sel.items() if e["status"] == "valid"} or None
    return {"rounds": rounds, "meta": load_meta(root), "retest": retest, "blocked": sorted(blocked), "track": track}


def compute(root, track="A"):
    s = load_study(root, track)
    if not s["rounds"]:
        raise ValueError(f"no rounds recorded for track {track}")
    flagged = None
    if track == "B":      # 6.4: the flag from Track A R1 carries to Track B (which has no sentinels of its own)
        a = load_study(root, "A")
        flagged = compute_flags(a["rounds"]["R1"], a["meta"]) if "R1" in a["rounds"] else []
    return analyze_track(s["rounds"], s["meta"], track, s["retest"], s["blocked"], flagged=flagged, order=list(s["rounds"]))


def open_after(root, last_round, track="A"):
    """Sorted open_after_last_round of the analysis over the recorded rounds up to and including `last_round` (A-15: the
    R3 bank holds open_after(root, "R2")); reproducible after later rounds exist. ValueError if `last_round` is not a
    recorded round (no instruments, or no valid response)."""
    s = load_study(root, track)
    order = list(s["rounds"])
    if last_round not in order:
        raise ValueError(f"round {last_round} is not recorded for track {track} (recorded: {', '.join(order) or 'none'})")
    order = order[:order.index(last_round) + 1]
    res = analyze_track({r: s["rounds"][r] for r in order}, s["meta"], track, s["retest"], s["blocked"], order=order)
    return sorted(res["open_after_last_round"])


def outputs(result, desc=None):
    """{relative file name inside analysis/: content}; with `desc` (descriptives(), 11.7 c-d) also
    track-<track>-descriptives.json. The stats and summary contents do not depend on `desc` (A-30)."""
    files = {f"{r}-stats.json": result["rounds"][r] for r in result["rounds_order"]}
    summary = {k: v for k, v in result.items() if k != "rounds"}
    files[f"track-{result['track']}-summary.json"] = summary
    if desc is not None:
        if desc["track"] != result["track"]:
            raise ValueError(f"descriptives of track {desc['track']} with the analysis of track {result['track']}")
        files[f"track-{desc['track']}-descriptives.json"] = desc
    return files


def diff_outputs(expected, analysis_dir):
    problems = []
    for name, content in expected.items():
        f = Path(analysis_dir) / name
        if not f.exists():
            problems.append(f"немає файла {name}")
            continue
        disk = json.loads(f.read_bytes().decode("utf-8"))
        if disk != json.loads(json.dumps(content)):
            problems.append(f"{name}: відрізняється від повторного обчислення")
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(dcommon.REPO_ROOT))
    ap.add_argument("--track", default="A", choices=["A", "B"])
    ap.add_argument("--check", action="store_true", help="recompute and diff against materials/delphi/analysis/")
    a = ap.parse_args(argv)
    adir = Path(a.root) / "materials" / "delphi" / "analysis"
    result = compute(a.root, a.track)
    files = outputs(result, descriptives(a.root, a.track))
    if a.check:
        problems = diff_outputs(files, adir)
        for p in problems:
            sys.stdout.buffer.write((p + "\n").encode("utf-8"))
        return 1 if problems else 0
    adir.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        dcommon.write_text_lf(adir / name, dcommon.dump_json(content))
    print("written", ", ".join(files))
    return 0


if __name__ == "__main__":
    sys.exit(main())
