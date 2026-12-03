"""Item bank -> personal shuffled instruments (docs/specs/delphi-protocol.md 5, 5.8, 5.9, 10.3).

ITEM BANK FORMAT (defined by this tooling; the protocol only says what the bank holds - freeze it in A1):
{
 "bank_version": "A1", "master_seed": "<string, fixed in A1>",
 "scale": {...}, "limits": {...},                       # optional; default = protocol 5.2 / 5.3
 "proposals": [{
    "proposal_id": "P5", "title": "...", "packet_file": "P5.md", "track": "A" | "B" | "S",
    "items": [{
       "item_id": "P5.2", "text": "...", "origin": "initial" | "revised" | "new",
       "packet_refs": ["P5-§1.3"], "images": [], "change_note": null | "...",     # PUBLIC fields (copied)
       "sentinel": false, "flaw_kind": "S-B", "claims": [], "spec_ids": [], "parent_id": null   # INTERNAL (never copied)
    }]}]
}
Only the six public fields are ever copied into an instrument; the instrument schema additionally forbids
any other field at every level, and the generated instrument is validated against it.

Shuffle (5.8): seed = int(sha256(f"{master}|{round}|{panelist}")[:8], 16); rng = random.Random(seed);
rng.shuffle(proposal blocks), then rng.shuffle(items) inside each block in the resulting block order.
Sentinels are ordinary items of their host block. From R2 on, feedback blocks come from feedback.py
(per panelist) and are merged by item ID.

Files: pretty JSON (indent 1, UTF-8, LF). If an instrument exceeds MAX_CHARS characters or MAX_LINES lines it
is split at block boundaries into <ID>.part<k>.json (each part validates on its own, field `part`).
"""
import argparse
import json
import random
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import dcommon  # noqa: E402
from dcommon import seed_for  # noqa: E402,F401
import validate as V  # noqa: E402

MAX_CHARS = 50000
MAX_LINES = 1500
PUBLIC_ITEM_FIELDS = ("item_id", "text", "origin", "packet_refs", "images", "change_note")
ITEM_ID_RE = re.compile(r"^(P[1-8]\.N?[1-9][0-9]?(v[2-9])?|X1\.1)$")
FIRST_ROUNDS = ("S0", "R0", "R1", "R0-B", "R1-B")
FEEDBACK_ROUNDS = ("R2", "R3", "R2-B", "R3-B")
PILOT_ROUNDS = ("R0", "R0-B")
ROUND_TRACK = {"S0": "S", "R0": "A", "R1": "A", "R2": "A", "R3": "A",
               "R0-B": "B", "R1-B": "B", "R2-B": "B", "R3-B": "B"}

DEFAULT_SCALE = {
    "question": "Наскільки доцільним є описане рішення для інтелектуальної навчальної системи з інформатики для учнів 7–9 класів?",
    "points": [
        {"value": 1, "label": "Зовсім недоцільно", "description": "Рішення не варто застосовувати: його недоліки або ризики неприйнятні."},
        {"value": 2, "label": "Радше недоцільно", "description": "Недоліки рішення переважають його переваги."},
        {"value": 3, "label": "Ні доцільно, ні недоцільно", "description": "Переваги й недоліки рішення приблизно врівноважені."},
        {"value": 4, "label": "Радше доцільно", "description": "Переваги рішення переважають його недоліки."},
        {"value": 5, "label": "Цілком доцільно", "description": "Рішення варто застосовувати в запропонованому вигляді; суттєвих недоліків не виявлено."},
    ],
}
DEFAULT_LIMITS = {"comment_max": 600, "main_risk_min": 20, "main_risk_max": 600, "what_to_change_min": 20,
                  "what_to_change_max": 600, "new_items_max": 3, "new_item_text_min": 10, "new_item_text_max": 300,
                  "new_item_rationale_max": 300}


def check_bank(bank):
    """Problems of the item bank (list of strings; empty = fine)."""
    errors = []
    if not isinstance(bank, dict):
        return ["bank is not an object"]
    if not isinstance(bank.get("master_seed"), str) or not bank.get("master_seed"):
        errors.append("master_seed is missing (it is fixed in A1)")
    props = bank.get("proposals")
    if not isinstance(props, list) or not props:
        return errors + ["proposals missing or empty"]
    seen = set()
    for p in props:
        if not re.fullmatch(r"P[1-8]|X1", str(p.get("proposal_id"))):
            errors.append(f"bad proposal_id {p.get('proposal_id')!r}")
        for key in ("title", "packet_file"):
            if not p.get(key):
                errors.append(f"proposal {p.get('proposal_id')}: {key} missing")
        for it in p.get("items", []):
            iid = it.get("item_id")
            if not isinstance(iid, str) or not ITEM_ID_RE.match(iid):
                errors.append(f"bad item_id {iid!r}")
            if iid in seen:
                errors.append(f"duplicate item_id {iid}")
            seen.add(iid)
            if not isinstance(it.get("text"), str) or not 10 <= len(it["text"]) <= 300:
                errors.append(f"item {iid}: text must have 10-300 characters")
            if it.get("origin") not in ("initial", "revised", "new"):
                errors.append(f"item {iid}: bad origin {it.get('origin')!r}")
    return errors


def _public_item(it, position, fb_item):
    origin = it["origin"]
    out = {k: (list(it.get(k) or []) if k in ("packet_refs", "images") else it.get(k)) for k in PUBLIC_ITEM_FIELDS}
    out["position"] = position
    if origin == "new" or fb_item is None:
        out["feedback"], out["own_previous"] = None, None
    else:
        out["feedback"] = fb_item.get("feedback")
        out["own_previous"] = fb_item.get("own_previous")
    if origin == "initial":
        out["change_note"] = None
    return {k: out[k] for k in ("item_id", "position", "text", "origin", "packet_refs", "images", "change_note",
                                "feedback", "own_previous")}


def build_instrument(bank, round_code, panelist_id, feedback=None):
    """Return {"instrument", "seed", "warnings", "proposal_order", "item_order"}; raises ValueError on any problem."""
    if round_code not in ROUND_TRACK:
        raise ValueError(f"unknown round {round_code!r}")
    pilot = panelist_id.startswith("PL")
    if pilot != (round_code in PILOT_ROUNDS) or panelist_id not in dcommon.PANELISTS + dcommon.PILOTS:
        raise ValueError(f"panelist {panelist_id} does not belong to round {round_code}")
    problems = check_bank(bank)
    if problems:
        raise ValueError("bank: " + "; ".join(problems))
    first_round = round_code in FIRST_ROUNDS
    if first_round and feedback:
        raise ValueError("feedback is not allowed in a first-round instrument")
    track = ROUND_TRACK[round_code]
    seed = seed_for(bank["master_seed"], round_code, panelist_id)
    rng = random.Random(seed)
    blocks = [p for p in bank["proposals"] if p.get("track", track) == track and p.get("items")]
    blocks = list(blocks)
    rng.shuffle(blocks)
    warnings = []
    fb_props = (feedback or {}).get("proposals", {})
    proposals, item_order = [], []
    for bpos, p in enumerate(blocks, start=1):
        items = list(p["items"])
        rng.shuffle(items)
        fbp = fb_props.get(p["proposal_id"], {}) if not first_round else {}
        out_items = []
        for ipos, it in enumerate(items, start=1):
            if first_round and it["origin"] != "initial":
                raise ValueError(f"item {it['item_id']}: origin {it['origin']!r} is not allowed in a first round")
            if it["origin"] == "initial" and not it.get("packet_refs"):
                warnings.append(f"N7/I6: initial item {it['item_id']} has empty packet_refs and so differs from anchored items")
            out_items.append(_public_item(it, ipos, (fbp.get("items") or {}).get(it["item_id"])))
            item_order.append(it["item_id"])
        proposals.append({
            "proposal_id": p["proposal_id"], "position": bpos, "title": p["title"], "packet_file": p["packet_file"],
            "items": out_items,
            "own_previous": None if first_round else fbp.get("own_previous"),
            "panel_risks": None if first_round else fbp.get("panel_risks"),
        })
    reading = ["00-instructions.md", "01-context.md"] + (["changes.md"] if round_code in FEEDBACK_ROUNDS else [])
    reading += [p["packet_file"] for p in proposals]
    instrument = {
        "schema_version": "1.0", "instrument_id": f"{round_code}-{panelist_id}", "round": round_code, "track": track,
        "panelist_id": panelist_id, "language": "uk", "scale": bank.get("scale") or DEFAULT_SCALE,
        "limits": bank.get("limits") or DEFAULT_LIMITS, "reading_order": reading, "proposals": proposals,
    }
    errs = V.validate_instrument(instrument)
    if errs:
        raise ValueError("instrument does not satisfy the schema: " + "; ".join(errs[:5]))
    return {"instrument": instrument, "seed": seed, "warnings": sorted(set(warnings)),
            "proposal_order": [p["proposal_id"] for p in proposals], "item_order": item_order}


# ------------------------------------------------------------------ writing

def _fits(text):
    return len(text) <= MAX_CHARS and text.count("\n") <= MAX_LINES


def split_instrument(instrument):
    """[instrument] if it fits the Read limits, else parts split at block boundaries (each with field `part`)."""
    whole = dcommon.dump_json(instrument)
    if _fits(whole):
        return [instrument]

    def with_blocks(blocks, index=99, count=99):
        d = {k: v for k, v in instrument.items() if k != "proposals"}
        d["part"] = {"index": index, "count": count}
        d["proposals"] = blocks
        return d

    groups, cur = [], []
    for block in instrument["proposals"]:
        if not _fits(dcommon.dump_json(with_blocks([block]))):
            raise ValueError(f"block {block['proposal_id']} alone exceeds the {MAX_CHARS}-character / {MAX_LINES}-line limit")
        if cur and not _fits(dcommon.dump_json(with_blocks(cur + [block]))):
            groups.append(cur)
            cur = []
        cur.append(block)
    groups.append(cur)
    if len(groups) < 2:
        raise ValueError("instrument is only just over the limit and cannot be split into two parts")
    return [with_blocks(g, k, len(groups)) for k, g in enumerate(groups, start=1)]


def write_instrument(out_dir, instrument, overwrite=False):
    out_dir = Path(out_dir)
    pid = instrument["panelist_id"]
    parts = split_instrument(instrument)
    if len(parts) == 1:
        targets = [(out_dir / f"{pid}.json", parts[0])]
    else:
        targets = [(out_dir / f"{pid}.part{k}.json", part) for k, part in enumerate(parts, start=1)]
    other = [out_dir / f"{pid}.json"] if len(parts) > 1 else list(out_dir.glob(f"{pid}.part*.json"))
    for o in other:
        if o.exists():
            if not overwrite:
                raise FileExistsError(f"{o} exists in another form (single/parts)")
            o.unlink()
    written = []
    for path, content in targets:
        data = dcommon.dump_json(content).encode("utf-8")
        if path.exists() and path.read_bytes() != data and not overwrite:
            raise FileExistsError(f"{path} exists with different content (instruments are immutable once frozen)")
        out_dir.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        written.append(path)
    return written


def build_round(bank, round_code, out_dir, panelists=None, feedback_by_panelist=None, overwrite=False):
    """Build and write the instruments of one round; the seed log goes to <out_dir>/../seeds.json."""
    if panelists is None:
        panelists = dcommon.PILOTS if round_code in PILOT_ROUNDS else dcommon.PANELISTS
    out_dir = Path(out_dir)
    log = {}
    for pid in panelists:
        fb = (feedback_by_panelist or {}).get(pid)
        r = build_instrument(bank, round_code, pid, fb)
        files = write_instrument(out_dir, r["instrument"], overwrite=overwrite)
        log[pid] = {"seed": r["seed"], "files": [f.name for f in files],
                    "sha256": {f.name: dcommon.sha256_file(f) for f in files},
                    "proposal_order": r["proposal_order"], "item_order": r["item_order"], "warnings": r["warnings"]}
    (out_dir.parent).mkdir(parents=True, exist_ok=True)
    dcommon.write_text_lf(out_dir.parent / "seeds.json", dcommon.dump_json(log))
    return log


def copy_retest(src_dir, dst_dir, panelists):
    """The retest copies the R1 instruments byte for byte (instrument_id stays R1-<ID>)."""
    src, dst = Path(src_dir), Path(dst_dir)
    dst.mkdir(parents=True, exist_ok=True)
    copied = []
    for pid in panelists:
        files = [src / f"{pid}.json"] if (src / f"{pid}.json").exists() else sorted(src.glob(f"{pid}.part*.json"))
        if not files:
            raise FileNotFoundError(f"no R1 instrument for {pid} in {src}")
        for f in files:
            shutil.copyfile(f, dst / f.name)
            copied.append(dst / f.name)
    return copied


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bank", required=True)
    ap.add_argument("--round", required=True)
    ap.add_argument("--out", required=True, help="the instruments directory, e.g. materials/delphi/R1/instruments")
    ap.add_argument("--panelists", default="")
    ap.add_argument("--feedback", help="JSON {panelist: feedback} from feedback.py (R2+)")
    ap.add_argument("--overwrite", action="store_true")
    a = ap.parse_args(argv)
    bank = json.loads(Path(a.bank).read_text(encoding="utf-8"))
    pids = [p.strip() for p in a.panelists.split(",") if p.strip()] or None
    fb = json.loads(Path(a.feedback).read_text(encoding="utf-8")) if a.feedback else None
    log = build_round(bank, a.round, a.out, pids, fb, a.overwrite)
    for pid, r in log.items():
        print(pid, r["seed"], ",".join(r["files"]), *(["WARN"] if r["warnings"] else []))
    return 0


if __name__ == "__main__":
    sys.exit(main())
