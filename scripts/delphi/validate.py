"""Validity of panelist responses (docs/specs/delphi-protocol.md 8.4, 10.8).

A response is VALID iff (1) it parses and conforms to response.schema.json, (2) it is complete against the
panelist's instrument (every instrument item rated exactly once, every proposal answered exactly once, no
unknown items or proposals) and (3) the instrument_id / round / panelist_id match the instrument.
Only these rules decide validity. A file with duplicate JSON keys is unparsable for this purpose and therefore
INVALID (the answer is ambiguous; decision D23 (3), amendment A1 §10; a retry follows 10.8). Other observations
(integral float ratings such as 4.0, a UTF-8 BOM, empty-string comments) are WARNINGS and never change validity.
Non-integral ratings (4.5) are invalid by the schema.

The L3 audit (checks a-d, 8.3) is separate: attempts it rejects can be passed to select_valid_attempts
as `audit_failed` (file names) and are then skipped.

CLI: python scripts/delphi/validate.py --round-dir materials/delphi/R1 [--panelists P01,P02] [--out report.json]
Exit code 0 if every listed panelist has a valid attempt, 1 otherwise.
"""
import argparse
import copy
import json
import re
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from jsonschema import Draft202012Validator  # noqa: E402

import dcommon  # noqa: E402
from dcommon import load_stats  # noqa: E402,F401  (re-exported for tests)

ATTEMPT_SUFFIXES = ("", ".try2", ".try3")


# ------------------------------------------------------------------ loading

class Result:
    def __init__(self, errors=None, warnings=None):
        self.errors = list(errors or [])
        self.warnings = list(warnings or [])

    @property
    def valid(self):
        return not self.errors


def load_json(path):
    """Parse a JSON file strictly. Returns (object, warnings); raises ValueError if unparsable.

    A BOM is tolerated with a warning; duplicate keys (at any level) and NaN/Infinity are rejected (D23 (3))."""
    raw = Path(path).read_bytes()
    warnings = []
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
        warnings.append("файл починається з BOM")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as e:
        raise ValueError(f"not valid UTF-8: {e}") from None
    dupes = []

    def hook(pairs):
        d = {}
        for k, v in pairs:
            if k in d:
                dupes.append(k)
            d[k] = v
        return d

    def bad_const(name):
        raise ValueError(f"non-standard JSON constant {name}")

    try:
        obj = json.loads(text, object_pairs_hook=hook, parse_constant=bad_const)
    except json.JSONDecodeError as e:
        raise ValueError(f"invalid JSON: {e}") from None
    if dupes:
        keys = ", ".join(sorted(set(dupes)))
        raise ValueError(f"повторюваний ключ JSON: {keys} (неоднозначна відповідь, відповідь недійсна)")
    return obj, warnings


@lru_cache(maxsize=None)
def _validator(name):
    schema = json.loads((dcommon.SCHEMA_DIR / name).read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def _schema_errors(validator, obj):
    out = []
    for e in sorted(validator.iter_errors(obj), key=lambda e: [str(p) for p in e.absolute_path]):
        loc = "/".join(str(p) for p in e.absolute_path) or "(root)"
        out.append(f"схема: {loc}: {e.message[:200]}")
    return out


def validate_instrument(instrument):
    return _schema_errors(_validator("instrument.schema.json"), instrument)


def normalize_response(resp):
    """Copy of the response in which an empty-string or null item comment is removed (means: no comment)."""
    out = copy.deepcopy(resp)
    for r in out.get("ratings", []) if isinstance(out, dict) else []:
        if isinstance(r, dict) and r.get("comment") in ("", None):
            r.pop("comment", None)
    return out


# ------------------------------------------------------------------ validation

def _instrument_ids(instruments):
    """Union of the item and proposal IDs over all parts; returns (items, proposals, errors)."""
    errors = []
    items, props = [], []
    if not instruments:
        return [], [], ["немає інструмента"]
    base = instruments[0]
    if len(instruments) > 1 or "part" in base:
        counts = {i.get("part", {}).get("count") for i in instruments}
        idx = sorted(i.get("part", {}).get("index", 0) for i in instruments)
        cnt = base.get("part", {}).get("count")
        if len(counts) != 1 or idx != list(range(1, (cnt or 0) + 1)):
            errors.append(f"інструмент розбито на частини (part) неповно або суперечливо: індекси {idx}, count {sorted(counts, key=str)}")
    for i in instruments:
        if i.get("instrument_id") != base.get("instrument_id"):
            errors.append("частини інструмента мають різні instrument_id")
        for p in i.get("proposals", []):
            props.append(p["proposal_id"])
            items.extend(it["item_id"] for it in p.get("items", []))
    return items, props, errors


def validate_response(resp, instruments):
    """Validate one response object against its instrument (a list: one element, or all parts)."""
    res = Result()
    res.errors += _schema_errors(_validator("response.schema.json"), resp)
    if not isinstance(resp, dict):
        return res
    base = instruments[0] if instruments else {}
    inst_items, inst_props, inst_errors = _instrument_ids(instruments)
    res.errors += inst_errors
    for field in ("instrument_id", "round", "panelist_id"):
        if resp.get(field) != base.get(field):
            res.errors.append(f"невідповідність {field}: відповідь {resp.get(field)!r}, інструмент {base.get(field)!r}")
    rated = [r.get("item_id") for r in resp.get("ratings", []) if isinstance(r, dict)]
    for d in sorted({x for x in rated if rated.count(x) > 1}, key=str):
        res.errors.append(f"твердження {d} оцінено двічі або більше (duplicate)")
    for x in sorted(set(inst_items) - set(rated)):
        res.errors.append(f"твердження {x} не оцінено")
    for x in sorted(set(rated) - set(inst_items), key=str):
        res.errors.append(f"невідоме твердження {x}")
    answered = [p.get("proposal_id") for p in resp.get("proposals", []) if isinstance(p, dict)]
    for d in sorted({x for x in answered if answered.count(x) > 1}, key=str):
        res.errors.append(f"пропозицію {d} опрацьовано двічі (duplicate)")
    for x in sorted(set(inst_props) - set(answered)):
        res.errors.append(f"немає відповіді щодо пропозиції {x}")
    for x in sorted(set(answered) - set(inst_props), key=str):
        res.errors.append(f"невідома пропозиція {x}")
    # warnings: never change validity
    for r in resp.get("ratings", []):
        if isinstance(r, dict):
            v = r.get("rating")
            if isinstance(v, float):
                res.warnings.append(f"оцінка {r.get('item_id')} записана як дробове число {v!r} (float)")
            if "comment" in r and r["comment"] in ("", None):
                res.warnings.append(f"порожній коментар до {r.get('item_id')} (тлумачиться як відсутній)")
    return res


# ------------------------------------------------------------------ attempts

def load_instruments(round_dir, panelist_id):
    d = Path(round_dir) / "instruments"
    single = d / f"{panelist_id}.json"
    if single.exists():
        files = [single]
    else:
        parts = []
        for f in d.glob(f"{panelist_id}.part*.json"):
            m = re.fullmatch(re.escape(panelist_id) + r"\.part([0-9]+)\.json", f.name)
            if m:
                parts.append((int(m.group(1)), f))
        files = [f for _, f in sorted(parts)]
    if not files:
        raise FileNotFoundError(f"немає інструмента {panelist_id} у {d}")
    return [load_json(f)[0] for f in files]


def select_valid_attempts(round_dir, panelist_ids, audit_failed=()):
    """For each panelist, the FIRST valid attempt (<ID>.json, <ID>.try2.json, <ID>.try3.json) counts (10.8).

    Returns {pid: {"status": valid|schema_invalid|audit_failed|missing, "attempt": n|None, "file": path|None,
                   "response": obj|None, "warnings": [...], "attempts": [{file, status, errors, warnings}]}}"""
    round_dir = Path(round_dir)
    skip = set(audit_failed)
    out = {}
    for pid in panelist_ids:
        entry = {"status": "missing", "attempt": None, "file": None, "response": None, "warnings": [], "attempts": []}
        try:
            instruments = load_instruments(round_dir, pid)
            inst_problem = [f"інструмент: {e}" for i in instruments for e in validate_instrument(i)]
        except (FileNotFoundError, ValueError) as e:
            instruments, inst_problem = [], [f"інструмент: {e}"]
        for n, suf in enumerate(ATTEMPT_SUFFIXES, start=1):
            f = round_dir / "responses" / f"{pid}{suf}.json"
            if not f.exists():
                continue
            rec = {"file": str(f), "status": None, "errors": [], "warnings": []}
            entry["attempts"].append(rec)
            if f.name in skip:
                rec["status"] = "audit_failed"
                continue
            try:
                obj, w = load_json(f)
            except ValueError as e:
                rec.update(status="schema_invalid", errors=[str(e)])
                continue
            if instruments and not inst_problem:
                r = validate_response(obj, instruments)
            else:
                r = Result(inst_problem or ["немає інструмента"])
            rec["errors"], rec["warnings"] = r.errors, w + r.warnings
            rec["status"] = "valid" if r.valid else "schema_invalid"
            if r.valid and entry["status"] != "valid":
                entry.update(status="valid", attempt=n, file=str(f), response=obj, warnings=rec["warnings"])
        if entry["status"] != "valid" and entry["attempts"]:
            statuses = {a["status"] for a in entry["attempts"]}
            entry["status"] = "schema_invalid" if "schema_invalid" in statuses else "audit_failed"
        out[pid] = entry
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--round-dir", required=True)
    ap.add_argument("--panelists", default="", help="comma-separated; default: every panelist that has an instrument")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    rd = Path(a.round_dir)
    if a.panelists:
        pids = [p.strip() for p in a.panelists.split(",") if p.strip()]
    else:
        pids = [p for p in dcommon.PANELISTS + dcommon.PILOTS
                if (rd / "instruments" / f"{p}.json").exists() or list((rd / "instruments").glob(f"{p}.part*.json"))]
    sel = select_valid_attempts(rd, pids)
    report = {p: {k: v for k, v in e.items() if k != "response"} for p, e in sel.items()}
    text = json.dumps(report, ensure_ascii=False, indent=1)
    if a.out:
        Path(a.out).write_text(text + "\n", encoding="utf-8")
    else:
        sys.stdout.buffer.write((text + "\n").encode("utf-8"))
    return 0 if all(e["status"] == "valid" for e in sel.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
