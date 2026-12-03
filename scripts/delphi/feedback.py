"""Controlled feedback for R2/R3 (docs/specs/delphi-protocol.md 10.2-10.4, 12.1).

Input : the previous round's VALID responses (first valid attempt per panelist that passed the round's audit; the retest
        never goes in) and the item bank of the round being built (origin initial = carried, revised = new version with
        `parent_id`, new); only proposals of the round's track (build_instrument.ROUND_TRACK) are used.
Output: for every panelist a "feedback view" (merged into the personal instrument by build_instrument.py):
  per item   - feedback {stats: n, median, q1, q3, iqr, counts{"1".."5"} (scripts/delphi/stats.py), comments {total, sampled, shown}}
               and the panelist's own previous rating and comment; a revised item shows its PARENT's statistics,
               comments and own answer; a new item shows nothing; sentinels are treated exactly like other items
  per proposal - the panelist's own previous main_risk / what_to_change and the panel's main risks
and the comment pool (analysis file: ID -> text, kind, panelists).
Never shown: consensus labels, other panelists' ratings, tier or persona.

Pool rules: anonymise (remove panelist IDs, also with a Cyrillic Р) -> exact deduplication on the normalised text
(NFC, casefold, collapsed whitespace, end punctuation stripped) -> IDs C-/RISK-/CHG-/NEW-<round>-<key>-<nn> where nn is
assigned AFTER a seeded shuffle of the list (seed = int(sha256(f"{master}|{round}|pool|{kind}|{key}")[:8], 16)), so an ID
carries no panelist information. The text shown for a deduplicated group is the anonymised text of its first member.

Per-panelist order and budget (10.4): every list is shuffled per panelist with the seed
int(sha256(f"{panelist_seed}|{list_id}")[:8], 16), where panelist_seed is the 5.8 seed of (master, round being built,
panelist) and list_id is "C:<item id in the new instrument>" or "RISK:<proposal>". If the verbatim text (item comments
plus panel risks; the panelist's own previous answers do not count) exceeds B characters, the largest integer k is found
such that showing at most the first k entries of every shuffled list keeps the total <= B; lists longer than k are
marked sampled and show k of their total.
"""
import argparse
import hashlib
import json
import random
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import analyze  # noqa: E402
import build_instrument  # noqa: E402
import dcommon  # noqa: E402
import validate as V  # noqa: E402

ST = dcommon.load_stats()
DEFAULT_BUDGET = 90000
_ID_RE = re.compile(r"(?<![A-Za-z0-9.])(?:[PР](?:0[1-9]|1[0-2])|[PР][L](?:[12]))(?![A-Za-z0-9])")
_PUNCT = " \t\n\r.,;:!?«»“”„\"'’()[]{}…–—-"


def normalize_text(s):
    s = unicodedata.normalize("NFC", s).casefold()
    s = re.sub(r"\s+", " ", s)
    return s.strip(_PUNCT)


def anonymize(text):
    """Remove panelist IDs; nothing else is edited except that runs of blanks left behind are collapsed."""
    out = _ID_RE.sub("", text)
    return re.sub(r"[ \t]{2,}", " ", out).strip()


def item_stats(ratings):
    r = list(ratings)
    counts = ST.distribution(r)
    return {"n": len(r), "median": ST.median(r), "q1": ST.quantile_type7(r, 0.25), "q3": ST.quantile_type7(r, 0.75),
            "iqr": ST.iqr(r), "counts": {str(k): v for k, v in counts.items()}}


def _hash_seed(text):
    return int(hashlib.sha256(text.encode("utf-8")).hexdigest()[:8], 16)


# ------------------------------------------------------------------ pool

def build_pool(responses, round_code, master_seed):
    """Comment pool of one round: {"entries": [{id, kind, key, item, proposal, text, norm, panelists}]}."""
    raw = {}
    for pid in sorted(responses):
        resp = responses[pid]
        for r in resp.get("ratings", []):
            c = r.get("comment")
            if isinstance(c, str) and c.strip():
                raw.setdefault(("C", r["item_id"]), []).append((pid, c))
        for p in resp.get("proposals", []):
            raw.setdefault(("RISK", p["proposal_id"]), []).append((pid, p["main_risk"]))
            raw.setdefault(("CHG", p["proposal_id"]), []).append((pid, p["what_to_change"]))
            for n in p.get("new_items", []):
                if isinstance(n.get("text"), str) and n["text"].strip():
                    raw.setdefault(("NEW", p["proposal_id"]), []).append((pid, n["text"]))
    entries = []
    for (kind, key) in sorted(raw):
        groups = {}
        for pid, text in raw[(kind, key)]:
            t = anonymize(text)
            if not t:
                continue
            g = groups.setdefault(normalize_text(t), {"text": t, "panelists": []})
            if pid not in g["panelists"]:
                g["panelists"].append(pid)
        ordered = sorted(groups.items(), key=lambda kv: (kv[1]["panelists"][0], kv[0]))
        random.Random(_hash_seed(f"{master_seed}|{round_code}|pool|{kind}|{key}")).shuffle(ordered)
        for n, (norm, g) in enumerate(ordered, start=1):
            entries.append({"id": f"{kind}-{round_code}-{key}-{n:02d}", "kind": kind, "key": key,
                            "item": key if kind == "C" else None, "proposal": key.split(".")[0] if kind == "C" else key,
                            "text": g["text"], "norm": norm, "panelists": sorted(g["panelists"])})
    return {"round": round_code, "entries": entries}


# ------------------------------------------------------------------ budget

def chars_with_cap(lists, k):
    """Total characters shown when every (already shuffled) list is cut to its first k entries."""
    return sum(len(t) for texts in lists.values() for t in texts[:k])


def find_k(lists, budget):
    """None if everything fits; else the largest k (0 allowed) keeping the total <= budget."""
    longest = max((len(t) for t in lists.values()), default=0)
    if chars_with_cap(lists, longest) <= budget:
        return None
    k = longest
    while k > 0 and chars_with_cap(lists, k) > budget:
        k -= 1
    return k


# ------------------------------------------------------------------ views

def build_feedback(prev_responses, bank, prev_round, round_code, master_seed, panelists, budget=DEFAULT_BUDGET):
    """Feedback views for the round `round_code`; proposals of another track (build_instrument.ROUND_TRACK) are skipped,
    exactly as build_instrument.py skips them."""
    if round_code not in build_instrument.ROUND_TRACK:
        raise ValueError(f"unknown round {round_code!r}")
    track = build_instrument.ROUND_TRACK[round_code]
    pool = build_pool(prev_responses, prev_round, master_seed)
    by_list = {}
    for e in pool["entries"]:
        by_list.setdefault((e["kind"], e["key"]), []).append(e)
    out = {"panelists": {}, "meta": {}, "lists": {}, "pool": pool}
    for pid in panelists:
        base_seed = dcommon.seed_for(master_seed, round_code, pid)
        prev = prev_responses.get(pid)
        prev_ratings = {r["item_id"]: r for r in prev.get("ratings", [])} if prev else {}
        prev_props = {p["proposal_id"]: p for p in prev.get("proposals", [])} if prev else {}
        lists, plan = {}, []     # plan: (list_id, entries) in the order the instrument needs them

        def shuffled(list_id, entries):
            es = sorted(entries, key=lambda e: e["id"])
            random.Random(_hash_seed(f"{base_seed}|{list_id}")).shuffle(es)
            return es

        views = {}
        for p in bank["proposals"]:
            if not p.get("items") or p.get("track", track) != track:
                continue
            pv = {"items": {}, "own_previous": None, "panel_risks": None}
            pp = prev_props.get(p["proposal_id"])
            if pp:
                pv["own_previous"] = {"main_risk": pp["main_risk"], "what_to_change": pp["what_to_change"]}
            rid = f"RISK:{p['proposal_id']}"
            lists[rid] = shuffled(rid, by_list.get(("RISK", p["proposal_id"]), []))
            views[p["proposal_id"]] = pv
            for it in p["items"]:
                if it["origin"] == "new":
                    pv["items"][it["item_id"]] = {"feedback": None, "own_previous": None}
                    continue
                source = it.get("parent_id") if it["origin"] == "revised" else it["item_id"]
                vec = [r["rating"] for resp in prev_responses.values() for r in resp.get("ratings", []) if r["item_id"] == source]
                if not vec:
                    raise ValueError(f"no previous ratings for item {source} (needed by {it['item_id']})")
                lid = f"C:{it['item_id']}"
                lists[lid] = shuffled(lid, by_list.get(("C", source), []))
                own = prev_ratings.get(source)
                pv["items"][it["item_id"]] = {
                    "feedback": {"stats": item_stats(vec), "comments": None},
                    "own_previous": ({"rating": own["rating"], "comment": own.get("comment") or None} if own else None)}
        text_lists = {lid: [e["text"] for e in es] for lid, es in lists.items()}
        k = find_k(text_lists, budget)
        out["meta"][pid] = {"k": k, "total_chars": chars_with_cap(text_lists, k if k is not None else 10 ** 9)}

        def view(es):
            shown = es if k is None else es[:k]
            return {"total": len(es), "sampled": len(shown) < len(es), "shown": [{"id": e["id"], "text": e["text"]} for e in shown]}

        for prop_id, pv in views.items():
            pv["panel_risks"] = view(lists[f"RISK:{prop_id}"])
            for iid, iv in pv["items"].items():
                if iv["feedback"] is not None:
                    iv["feedback"]["comments"] = view(lists[f"C:{iid}"])
        out["panelists"][pid] = {"proposals": views}
        out["lists"][pid] = text_lists
    return out


def load_previous_responses(round_dir, panelists):
    """First valid attempt per panelist (validate.select_valid_attempts), empty comments normalised away; attempts that
    failed the round's audit (<round_dir>/audit/audit.json) are skipped, as in analyze.load_study."""
    failed, _ = analyze.audit_failed_dir(round_dir)
    sel = V.select_valid_attempts(round_dir, panelists, audit_failed=failed)
    return {pid: V.normalize_response(e["response"]) for pid, e in sel.items() if e["status"] == "valid"}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--prev-round-dir", required=True, help="e.g. materials/delphi/R1")
    ap.add_argument("--prev-round", required=True)
    ap.add_argument("--round", required=True)
    ap.add_argument("--bank", required=True, help="item bank of the new round")
    ap.add_argument("--out", required=True, help="feedback JSON {panelist: view} for build_instrument.py --feedback")
    ap.add_argument("--pool-out", help="comment pool JSON (analysis file)")
    ap.add_argument("--panelists", default="")
    ap.add_argument("--budget", type=int, default=DEFAULT_BUDGET)
    a = ap.parse_args(argv)
    bank = json.loads(Path(a.bank).read_text(encoding="utf-8"))
    pids = [p.strip() for p in a.panelists.split(",") if p.strip()] or dcommon.PANELISTS
    prev = load_previous_responses(a.prev_round_dir, pids)
    res = build_feedback(prev, bank, a.prev_round, a.round, bank["master_seed"], pids, a.budget)
    dcommon.write_text_lf(a.out, dcommon.dump_json(res["panelists"]))
    if a.pool_out:
        dcommon.write_text_lf(a.pool_out, dcommon.dump_json(res["pool"]))
    sys.stdout.buffer.write((json.dumps(res["meta"], ensure_ascii=False) + "\n").encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
