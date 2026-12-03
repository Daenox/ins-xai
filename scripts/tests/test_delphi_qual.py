"""Tests for scripts/delphi/qual.py: comment pool, worksheets, record skeletons (plan 2026-11-30 Task 3) and the
qualitative records, cap and lot, next bank and mechanical checks (Task 4, deliverable 1).

Everything runs on a synthetic project tree under tmp_path: the public test bank (scripts/tests/fixtures/delphi/
bank_fixture.json without its inline sentinel flags) with a separate synthetic sentinel key, R1 instruments built by
build_instrument.py, synthetic valid responses, an audit.json and a hand-made R1-stats.json."""
import copy
import csv
import io
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "delphi"))

import build_instrument as bi  # noqa: E402
import dcommon  # noqa: E402
import feedback as fb  # noqa: E402
import qual  # noqa: E402

FIXTURE_BANK = json.loads((ROOT / "scripts" / "tests" / "fixtures" / "delphi" / "bank_fixture.json")
                          .read_text(encoding="utf-8"))
PANEL = [f"P{i:02d}" for i in range(1, 13)]
SENTINELS = [it["item_id"] for p in FIXTURE_BANK["proposals"] for it in p["items"] if it.get("sentinel")]
PANELIST_ID_RE = re.compile(r"(?<![A-Za-z0-9.])(?:[PР](?:0[1-9]|1[0-2])|PL[12])(?![0-9])")


def public_bank():
    b = copy.deepcopy(FIXTURE_BANK)
    for p in b["proposals"]:
        for it in p["items"]:
            it.pop("sentinel", None)
            it.pop("flaw_kind", None)
            it.setdefault("parent_id", None)
    return b


def all_items(bank):
    return [it["item_id"] for p in bank["proposals"] for it in p["items"]]


def rating_for(pid, item_id):
    return 1 + (int(pid[1:]) * 7 + sum(map(ord, item_id))) % 5


def make_response(pid, bank, comments=None, new_items=None, chg=None, risk=None, round_code="R1"):
    """A response that validates against the R1 instrument of `pid`."""
    ratings = []
    for it in all_items(bank):
        r = {"item_id": it, "rating": rating_for(pid, it)}
        c = (comments or {}).get(pid, {}).get(it)
        if c is not None:
            r["comment"] = c
        ratings.append(r)
    props = []
    for p in bank["proposals"]:
        k = p["proposal_id"]
        props.append({
            "proposal_id": k,
            "main_risk": (risk or {}).get(pid, {}).get(k, f"Ризик пропозиції {k}, автор номер {pid[1:]}, довгий текст."),
            "what_to_change": (chg or {}).get(pid, {}).get(k, f"Змінити в {k}, автор номер {pid[1:]}, довгий текст."),
            "new_items": (new_items or {}).get(pid, {}).get(k, [])})
    return {"schema_version": "1.0", "instrument_id": f"{round_code}-{pid}", "round": round_code, "panelist_id": pid,
            "ratings": ratings, "proposals": props}


def item_status_stats(bank, statuses):
    """A minimal R1-stats.json: every non-sentinel item with median, iqr, share_agree and status."""
    items = {}
    for p in bank["proposals"]:
        for it in p["items"]:
            if it["item_id"] in SENTINELS:
                continue
            items[it["item_id"]] = {"n": 12, "median": 4.0, "q1": 3.0, "q3": 5.0, "iqr": 2.0, "share_agree": 0.75,
                                    "status": statuses.get(it["item_id"], "consensus"), "proposal": p["proposal_id"]}
    sent = {s: {"n": 12, "median": 1.0} for s in SENTINELS}
    return {"panelists": PANEL, "n_valid": 12, "classified": True, "items": items, "sentinels": sent}


def make_project(tmp_path, comments=None, new_items=None, chg=None, risk=None, statuses=None, failed=(),
                 extra_files=None):
    """Synthetic project root with bank, key, R1 instruments, responses, audit and R1-stats.json."""
    root = tmp_path / "proj"
    d = root / "materials" / "delphi"
    bank = public_bank()
    dcommon.write_text_lf(d / "bank" / "items.json", dcommon.dump_json(bank))
    dcommon.write_text_lf(d / "bank" / "sentinels.private.json",
                          dcommon.dump_json({"sentinels": [{"item_id": s, "flaw_kind": "S-A"} for s in SENTINELS]}))
    rd = d / "R1"
    bi.build_round(bank, "R1", rd / "instruments", panelists=PANEL)
    spawns = {}
    for pid in PANEL:
        resp = make_response(pid, bank, comments, new_items, chg, risk)
        dcommon.write_text_lf(rd / "responses" / f"{pid}.json", json.dumps(resp, ensure_ascii=False))
        spawns[pid] = {"panelist": pid, "attempt": 1, "passed": pid not in failed}
    dcommon.write_text_lf(rd / "audit" / "audit.json", json.dumps({"round": "R1", "spawns": spawns}))
    dcommon.write_text_lf(d / "analysis" / "R1-stats.json",
                          dcommon.dump_json(item_status_stats(bank, statuses or {})))
    for rel, text in (extra_files or {}).items():
        dcommon.write_text_lf(root / rel, text)
    return root


def run(root, *args):
    return qual.main(["--root", str(root), *args])


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.reader(f))


def pool_of(root):
    return json.loads((root / "materials/delphi/analysis/R1-comment-pool.json").read_text(encoding="utf-8"))


# ================================================================== Task 3: part A

def test_lot_formula_a09():
    import hashlib
    expected = int(hashlib.sha256("SEED|R1|new-item-lot|NEW-R1-P3-01+NEW-R1-P3-02".encode()).hexdigest()[:8], 16)
    assert qual.lot("SEED", "R1", "new-item-lot", "NEW-R1-P3-01+NEW-R1-P3-02") == expected


def test_load_round_responses_skips_audit_failed_attempts(tmp_path):
    root = make_project(tmp_path, failed=("P02",))
    resp = qual.load_round_responses(root, "R1")
    assert "P02" not in resp and len(resp) == 11 and resp["P01"]["panelist_id"] == "P01"


def test_pool_file_equals_feedback_pool_output(tmp_path):
    com = {"P01": {"P5.2": "Коментар до другого твердження."}, "P02": {"P5.2": "коментар до другого твердження"}}
    root = make_project(tmp_path, comments=com,
                        new_items={"P03": {"P5": [{"text": "Учень бачить рівень підказки.", "rationale": "Бо так."}]}})
    assert run(root, "pool", "--round", "R1") == 0
    ours = (root / "materials/delphi/analysis/R1-comment-pool.json").read_bytes()
    theirs = tmp_path / "fb-pool.json"
    d = root / "materials" / "delphi"
    assert fb.main(["--prev-round-dir", str(d / "R1"), "--prev-round", "R1", "--round", "R2",
                    "--bank", str(d / "bank" / "items.json"), "--out", str(tmp_path / "views.json"),
                    "--pool-out", str(theirs)]) == 0
    assert ours == theirs.read_bytes()
    assert b"\r\n" not in ours and not ours.startswith(b"\xef\xbb\xbf")


def test_pool_check_mode_detects_a_changed_file(tmp_path):
    root = make_project(tmp_path)
    assert run(root, "pool", "--round", "R1", "--check") == 1           # no file yet
    assert run(root, "pool", "--round", "R1") == 0
    assert run(root, "pool", "--round", "R1", "--check") == 0
    f = root / "materials/delphi/analysis/R1-comment-pool.json"
    f.write_bytes(f.read_bytes().replace(b"\n", b"\n ", 1))
    assert run(root, "pool", "--round", "R1", "--check") == 1


def worksheet(root, k):
    return (root / f"materials/delphi/analysis/R1-worksheets/P{k}.md").read_text(encoding="utf-8")


def test_worksheets_have_no_panelist_ids(tmp_path):
    com = {"P01": {"P5.2": "P04 вважає інакше, ніж Р07, і я з ним згоден."}}
    new = {"P03": {"P5": [{"text": "Як пропонував P08, учень бачить рівень підказки.",
                           "rationale": "Про це писав і PL1, і P11."}]}}
    chg = {"P05": {"P5": "P06 правий: треба уточнити опис моделі учня в цій пропозиції."}}
    root = make_project(tmp_path, comments=com, new_items=new, chg=chg, statuses={"P5.2": "none"})
    assert run(root, "pool", "--round", "R1") == 0
    assert run(root, "worksheets", "--round", "R1") == 0
    files = sorted((root / "materials/delphi/analysis/R1-worksheets").glob("*.md"))
    assert [f.name for f in files] == ["P3.md", "P5.md", "P7.md"]
    for f in files:
        text = f.read_text(encoding="utf-8")
        assert not PANELIST_ID_RE.search(text), (f.name, PANELIST_ID_RE.search(text).group(0))
        assert f.read_bytes().count(b"\r\n") == 0
    p5 = worksheet(root, 5)
    assert "вважає інакше" in p5 and "учень бачить рівень підказки" in p5 and "уточнити опис моделі" in p5


def test_worksheets_show_item_comments_only_for_items_without_consensus(tmp_path):
    com = {"P01": {"P5.2": "Коментар до спірного твердження.", "P5.1": "Коментар до узгодженого твердження."},
           "P02": {"P3.1": "Коментар до відхиленого твердження."}}
    root = make_project(tmp_path, comments=com, statuses={"P5.2": "none", "P3.1": "rejection"})
    assert run(root, "worksheets", "--round", "R1") == 0
    p5, p3 = worksheet(root, 5), worksheet(root, 3)
    assert "Коментар до спірного твердження" in p5
    assert "Коментар до узгодженого твердження" not in p5
    assert "Коментар до відхиленого твердження" in p3
    # the item table lists every non-sentinel item with its statistics and status
    for iid in ("P5.1", "P5.2", "P5.3"):
        assert f"| {iid} |" in p5
    assert "| none |" in p5 and "| consensus |" in p5


def test_worksheets_omit_sentinel_items_and_their_comments(tmp_path):
    sent = [s for s in SENTINELS if s.startswith("P5.")][0]
    com = {"P01": {sent: "Коментар до контрольного твердження."}}
    root = make_project(tmp_path, comments=com, statuses={sent: "none"})
    assert run(root, "worksheets", "--round", "R1") == 0
    p5 = worksheet(root, 5)
    text = public_bank()
    sent_text = [it["text"] for p in text["proposals"] for it in p["items"] if it["item_id"] == sent][0]
    assert sent not in p5 and sent_text not in p5 and "контрольного твердження" not in p5


def test_worksheets_attach_rationale_to_new_suggestions(tmp_path):
    new = {"P03": {"P7": [{"text": "Учитель бачить історію рішень системи.", "rationale": "Потрібно для звітів."}]},
           "P09": {"P7": [{"text": "учитель бачить історію рішень системи", "rationale": "Інше обґрунтування."},
                          {"text": "Система показує прогрес за тиждень.", "rationale": None}]}}
    root = make_project(tmp_path, new_items=new)
    assert run(root, "worksheets", "--round", "R1") == 0
    p7 = worksheet(root, 7)
    pool = qual.build_round_pool(root, "R1")
    new_entries = [e for e in pool["entries"] if e["kind"] == "NEW" and e["key"] == "P7"]
    assert len(new_entries) == 2
    for e in new_entries:
        assert e["id"] in p7
    # rationale from the response of the entry's first panelist (P03 for the deduplicated group)
    assert "Потрібно для звітів." in p7 and "Інше обґрунтування." not in p7
    assert "учасників: 2" in p7


def test_skeletons_have_protocol_headers_one_row_per_entry_and_never_overwrite(tmp_path):
    new = {"P03": {"P5": [{"text": "Учень бачить рівень підказки.", "rationale": None}]}}
    root = make_project(tmp_path, new_items=new)
    assert run(root, "skeletons", "--round", "R1", "--next", "R2") == 0
    d = root / "materials" / "delphi"
    pool = qual.build_round_pool(root, "R1")
    by_kind = {k: [e for e in pool["entries"] if e["kind"] == k] for k in ("CHG", "NEW", "RISK")}
    disp = read_csv(d / "revisions/R1-dispositions.csv")
    assert disp[0] == ["chg_id", "proposal", "disposition", "rationale", "change_ids", "reviewed_by"]
    assert [r[:2] for r in disp[1:]] == [[e["id"], e["proposal"]] for e in by_kind["CHG"]]
    assert all(r[2:] == ["", "", "", ""] for r in disp[1:])
    assign = read_csv(d / "revisions/R1-new-item-assignments.csv")
    assert assign[0] == ["new_id", "proposal", "group_id"]
    assert [r[:2] for r in assign[1:]] == [[e["id"], e["proposal"]] for e in by_kind["NEW"]] and len(assign) == 2
    assert read_csv(d / "revisions/R1-to-R2.csv") == [
        ["change_id", "item", "trigger_comment_ids", "change", "rationale", "affected", "commit"]]
    codes = read_csv(d / "analysis/R1-risk-codes.csv")
    assert codes[0] == ["risk_id", "proposal", "codes", "reviewed_by"] and len(codes) == len(by_kind["RISK"]) + 1
    assert read_csv(d / "analysis/R1-risk-codebook.csv") == [["code", "definition", "example_id"]]
    for f in ("revisions/R1-dispositions.csv", "revisions/R1-to-R2.csv", "analysis/R1-risk-codes.csv"):
        raw = (d / f).read_bytes()
        assert b"\r\n" not in raw and not raw.startswith(b"\xef\xbb\xbf")
    # never overwrite: a second run fails and leaves the edited file alone
    (d / "revisions/R1-dispositions.csv").write_bytes(b"edited\n")
    assert run(root, "skeletons", "--round", "R1", "--next", "R2") != 0
    assert (d / "revisions/R1-dispositions.csv").read_bytes() == b"edited\n"


# ================================================================== Task 4, deliverable 1: part B

MASTER = FIXTURE_BANK["master_seed"]


def pool_entry(kind, key, n, panelists, text=None, round_code="R1"):
    text = text or f"Текст {kind} {key} номер {n}."
    return {"id": f"{kind}-{round_code}-{key}-{n:02d}", "kind": kind, "key": key, "item": key if kind == "C" else None,
            "proposal": key.split(".")[0] if kind == "C" else key, "text": text, "norm": fb.normalize_text(text),
            "panelists": sorted(panelists)}


BASE_POOL = [
    pool_entry("C", "P3.1", 1, ["P07"]),
    pool_entry("C", "P3.2", 1, ["P01"]), pool_entry("C", "P3.2", 2, ["P02", "P03"]),
    pool_entry("C", "P3.4", 1, ["P06", "P08"]),
    pool_entry("CHG", "P3", 1, ["P01", "P02"]), pool_entry("CHG", "P3", 2, ["P03"]),
    pool_entry("CHG", "P5", 1, ["P04"]), pool_entry("CHG", "P7", 1, ["P05"]),
    pool_entry("NEW", "P3", 1, ["P01"]), pool_entry("NEW", "P3", 2, ["P02"]),
    pool_entry("NEW", "P3", 3, ["P03", "P04"]), pool_entry("NEW", "P3", 4, ["P05"]), pool_entry("NEW", "P3", 5, ["P05"]),
    pool_entry("NEW", "P5", 1, ["P06"]),
    pool_entry("RISK", "P3", 1, ["P01"]), pool_entry("RISK", "P3", 2, ["P02"]), pool_entry("RISK", "P3", 3, ["P03"]),
    pool_entry("RISK", "P5", 1, ["P04"]),
]


def make_records(tmp_path, pool=None, statuses=None, bank=None):
    """Synthetic root for part B: bank, key, recorded pool, R1-stats.json (no responses needed)."""
    root = tmp_path / "proj"
    d = root / "materials" / "delphi"
    bank = bank or public_bank()
    dcommon.write_text_lf(d / "bank" / "items.json", dcommon.dump_json(bank))
    dcommon.write_text_lf(d / "bank" / "sentinels.private.json",
                          dcommon.dump_json({"sentinels": [{"item_id": s, "flaw_kind": "S-A"} for s in SENTINELS]}))
    dcommon.write_text_lf(d / "analysis" / "R1-comment-pool.json",
                          dcommon.dump_json({"round": "R1", "entries": pool or BASE_POOL}))
    dcommon.write_text_lf(d / "analysis" / "R1-stats.json",
                          dcommon.dump_json(item_status_stats(public_bank(), statuses or {"P3.2": "none"})))
    return root


def write_rows(path, header, rows):
    dcommon.write_text_lf(path, qual.csv_text([header] + rows))


def rev(root, name):
    return root / "materials" / "delphi" / "revisions" / name


def write_assignments(root, mapping, pool=None):
    """mapping: {new_id: group_id}; every NEW of the pool gets a row."""
    rows = [[e["id"], e["proposal"], mapping.get(e["id"], "")] for e in (pool or BASE_POOL) if e["kind"] == "NEW"]
    write_rows(rev(root, "R1-new-item-assignments.csv"), qual.ASSIGNMENTS_HEADER, rows)


BASE_GROUPS = {"NEW-R1-P3-01": "G-P3-01", "NEW-R1-P3-02": "G-P3-01", "NEW-R1-P3-03": "G-P3-02",
               "NEW-R1-P3-04": "G-P3-03", "NEW-R1-P3-05": "G-P3-03", "NEW-R1-P5-01": "G-P5-01"}


def groups_rows(root, round_code="R1"):
    return {r["group_id"]: r for r in qual.read_csv_dicts(rev(root, f"{round_code}-new-item-groups.csv"))}


def set_group(root, gid, round_code="R1", **fields):
    rows = qual.read_csv_dicts(rev(root, f"{round_code}-new-item-groups.csv"))
    for r in rows:
        if r["group_id"] == gid:
            r.update(fields)
    qual.write_csv(rev(root, f"{round_code}-new-item-groups.csv"), qual.GROUPS_HEADER, rows)


def test_groups_count_distinct_panelists_from_the_pool_map(tmp_path):
    root = make_records(tmp_path)
    write_assignments(root, BASE_GROUPS)
    assert run(root, "groups", "--round", "R1") == 0
    g = groups_rows(root)
    assert list(qual.read_csv_dicts(rev(root, "R1-new-item-groups.csv"))[0]) == qual.GROUPS_HEADER
    assert g["G-P3-01"]["new_ids"] == "NEW-R1-P3-01;NEW-R1-P3-02" and g["G-P3-01"]["distinct_panelists"] == "2"
    assert g["G-P3-02"]["distinct_panelists"] == "2"           # one entry written by two panelists
    assert g["G-P3-03"]["distinct_panelists"] == "1"           # two entries by the same panelist
    assert g["G-P3-01"]["proposal"] == "P3" and g["G-P5-01"]["proposal"] == "P5"


def test_groups_single_panelist_groups_are_not_candidates(tmp_path):
    root = make_records(tmp_path)
    write_assignments(root, BASE_GROUPS)
    assert run(root, "groups", "--round", "R1") == 0
    g = groups_rows(root)
    assert g["G-P3-01"]["decision"] == "candidate" and g["G-P3-02"]["decision"] == "candidate"
    assert g["G-P3-03"]["decision"] == "not_candidate_single" and g["G-P5-01"]["decision"] == "not_candidate_single"
    assert run(root, "groups", "--round", "R1", "--finalize") == 0
    g = groups_rows(root)
    assert g["G-P3-03"]["decision"] == "not_candidate_single" and g["G-P3-03"]["resulting_item_id"] == ""
    # an unassigned NEW entry is an error
    write_assignments(root, {k: v for k, v in BASE_GROUPS.items() if k != "NEW-R1-P5-01"})
    assert run(root, "groups", "--round", "R1") == 1


def many_groups_pool(spec):
    """spec: {proposal: [distinct panelists per group]} -> (pool, assignments)."""
    pool, mapping = [], {}
    for prop, sizes in spec.items():
        for g, size in enumerate(sizes, start=1):
            e = pool_entry("NEW", prop, g, PANEL[:size])
            pool.append(e)
            mapping[e["id"]] = f"G-{prop}-{g:02d}"
    return pool, mapping


def test_groups_cap_two_per_proposal_and_eight_per_round(tmp_path):
    pool, mapping = many_groups_pool({f"P{k}": [2, 2, 2] for k in range(1, 8)})
    root = make_records(tmp_path, pool=pool)
    write_assignments(root, mapping, pool)
    assert run(root, "groups", "--round", "R1") == 0
    assert run(root, "groups", "--round", "R1", "--finalize") == 0
    rows = list(groups_rows(root).values())
    inc = [r for r in rows if r["decision"] == "included"]
    assert len(inc) == 8
    per = {}
    for r in inc:
        per[r["proposal"]] = per.get(r["proposal"], 0) + 1
    assert max(per.values()) == 2 and set(per) == {"P1", "P2", "P3", "P4"}
    assert all(r["decision"] == "not_selected_cap" and r["resulting_item_id"] == "" and r["reason"]
               for r in rows if r not in inc)


def test_groups_order_by_distinct_then_proposal_then_seeded_lot(tmp_path):
    pool, mapping = many_groups_pool({"P1": [2, 2], "P2": [2, 2], "P3": [2, 2], "P4": [2, 2], "P7": [3]})
    root = make_records(tmp_path, pool=pool)
    write_assignments(root, mapping, pool)
    assert run(root, "groups", "--round", "R1") == 0
    assert run(root, "groups", "--round", "R1", "--finalize") == 0
    g = groups_rows(root)
    assert g["G-P7-01"]["decision"] == "included" and g["G-P7-01"]["resulting_item_id"] == "P7.N1"
    for k in (1, 2, 3):
        assert g[f"G-P{k}-01"]["decision"] == g[f"G-P{k}-02"]["decision"] == "included"
    # P4 gets the 8th slot only for the group that wins the seeded lot
    lots = {gid: qual.lot(MASTER, "R1", "new-item-lot", g[gid]["new_ids"].replace(";", "+"))
            for gid in ("G-P4-01", "G-P4-02")}
    winner, loser = sorted(lots, key=lots.get)
    assert g[winner]["decision"] == "included" and g[winner]["resulting_item_id"] == "P4.N1"
    assert g[loser]["decision"] == "not_selected_cap"
    # within P1 the lot also decides N1 / N2
    l1 = {gid: qual.lot(MASTER, "R1", "new-item-lot", g[gid]["new_ids"].replace(";", "+"))
          for gid in ("G-P1-01", "G-P1-02")}
    first = min(l1, key=l1.get)
    assert g[first]["resulting_item_id"] == "P1.N1"


def test_groups_lot_ignores_group_labels(tmp_path):
    pool, mapping = many_groups_pool({"P3": [2, 2, 2, 2]})
    root_a = make_records(tmp_path / "a", pool=pool)
    write_assignments(root_a, mapping, pool)
    relabel = {nid: {"G-P3-01": "G-P3-04", "G-P3-02": "G-P3-03", "G-P3-03": "G-P3-02", "G-P3-04": "G-P3-01"}[gid]
               for nid, gid in mapping.items()}
    root_b = make_records(tmp_path / "b", pool=pool)
    write_assignments(root_b, relabel, pool)
    picks = []
    for root in (root_a, root_b):
        assert run(root, "groups", "--round", "R1") == 0
        assert run(root, "groups", "--round", "R1", "--finalize") == 0
        picks.append({r["new_ids"]: (r["decision"], r["resulting_item_id"]) for r in groups_rows(root).values()})
    assert picks[0] == picks[1]
    assert sum(1 for d, _ in picks[0].values() if d == "included") == 2


def test_declines_happen_before_the_cap_and_need_a_reason(tmp_path):
    pool, mapping = many_groups_pool({"P3": [2, 2, 2, 1]})
    root = make_records(tmp_path, pool=pool)
    write_assignments(root, mapping, pool)
    assert run(root, "groups", "--round", "R1") == 0
    g = groups_rows(root)
    lots = {gid: qual.lot(MASTER, "R1", "new-item-lot", g[gid]["new_ids"].replace(";", "+"))
            for gid in ("G-P3-01", "G-P3-02", "G-P3-03")}
    order = sorted(lots, key=lots.get)
    # decline without a reason -> refused
    set_group(root, order[0], decision="declined_duplicate", reason="")
    assert run(root, "groups", "--round", "R1", "--finalize") == 1
    # a decline of a non-candidate -> refused
    set_group(root, order[0], decision="candidate", reason="")
    set_group(root, "G-P3-04", decision="declined_out_of_scope", reason="поза межами")
    assert run(root, "groups", "--round", "R1", "--finalize") == 1
    set_group(root, "G-P3-04", decision="not_candidate_single", reason="")
    # a reasoned decline of the lot's first pick: the next two candidates fill the cap
    set_group(root, order[0], decision="declined_duplicate", reason="дублює P3.1")
    assert run(root, "groups", "--round", "R1") == 0               # re-running keeps the decline
    assert groups_rows(root)[order[0]]["decision"] == "declined_duplicate"
    assert run(root, "groups", "--round", "R1", "--finalize") == 0
    g = groups_rows(root)
    assert g[order[0]]["decision"] == "declined_duplicate" and g[order[0]]["reason"] == "дублює P3.1"
    assert g[order[1]]["resulting_item_id"] == "P3.N1" and g[order[2]]["resulting_item_id"] == "P3.N2"


def test_groups_assign_pk_nj_in_selection_order(tmp_path):
    pool, mapping = many_groups_pool({"P3": [2, 4, 3], "P5": [2]})
    root = make_records(tmp_path, pool=pool)
    write_assignments(root, mapping, pool)
    assert run(root, "groups", "--round", "R1") == 0
    assert run(root, "groups", "--round", "R1", "--finalize") == 0
    g = groups_rows(root)
    assert g["G-P3-02"]["resulting_item_id"] == "P3.N1"           # 4 panelists
    assert g["G-P3-03"]["resulting_item_id"] == "P3.N2"           # 3 panelists
    assert g["G-P3-01"]["decision"] == "not_selected_cap"
    assert g["G-P5-01"]["resulting_item_id"] == "P5.N1"
    # finalize is idempotent
    before = rev(root, "R1-new-item-groups.csv").read_bytes()
    assert run(root, "groups", "--round", "R1", "--finalize") == 0
    assert rev(root, "R1-new-item-groups.csv").read_bytes() == before


def analysis(root, name):
    return root / "materials" / "delphi" / "analysis" / name


def test_codebook_example_drawn_by_seeded_lot(tmp_path):
    root = make_records(tmp_path)
    write_rows(analysis(root, "R1-risk-codes.csv"), qual.RISK_CODES_HEADER,
               [["RISK-R1-P3-01", "P3", "P3-K01", ""], ["RISK-R1-P3-02", "P3", "P3-K02", ""],
                ["RISK-R1-P3-03", "P3", "P3-K01;P3-K02", ""], ["RISK-R1-P5-01", "P5", "P5-K01", ""]])
    write_rows(analysis(root, "R1-risk-codebook.csv"), qual.CODEBOOK_HEADER,
               [["P3-K01", "Довіра: опис", ""], ["P3-K02", "Навантаження: опис", ""], ["P5-K01", "Інше: опис", ""]])
    assert run(root, "codebook-lot", "--round", "R1") == 0
    book = {r["code"]: r for r in qual.read_csv_dicts(analysis(root, "R1-risk-codebook.csv"))}
    for code, members in (("P3-K01", ["RISK-R1-P3-01", "RISK-R1-P3-03"]), ("P3-K02", ["RISK-R1-P3-02", "RISK-R1-P3-03"]),
                          ("P5-K01", ["RISK-R1-P5-01"])):
        idx = qual.lot(MASTER, "R1", "risk-example", "+".join(sorted(members))) % len(members)
        assert book[code]["example_id"] == sorted(members)[idx]
        assert book[code]["definition"]
    # a code used in the codes file but missing from the codebook is an error
    write_rows(analysis(root, "R1-risk-codes.csv"), qual.RISK_CODES_HEADER, [["RISK-R1-P3-01", "P3", "P3-K09", ""]])
    assert run(root, "codebook-lot", "--round", "R1") == 1


def bank_with_track_b():
    b = public_bank()
    b["proposals"].append({"proposal_id": "P8", "title": "Сценарії", "packet_file": "P8.md", "track": "B",
                           "items": [{"item_id": "P8.1", "text": "Сценарій показує пояснення вчителю.", "origin": "initial",
                                      "packet_refs": [], "images": [], "change_note": None, "claims": [],
                                      "spec_ids": [], "parent_id": None}]})
    return b


EDITS = {"revised": [{"parent_id": "P3.2", "item_id": "P3.2v2", "text": "Пояснення рішення формується з тих самих записів, що й рішення.",
                      "change_note": "Уточнено, з яких записів формується пояснення."}],
         "new": [{"item_id": "P3.N1", "proposal_id": "P3", "text": "Учень бачить, які записи використано в поясненні.",
                  "packet_refs": ["P3-§1.2"], "claims": ["C2"], "spec_ids": ["RQ-04"]}]}


def write_edits(root, edits=EDITS):
    dcommon.write_text_lf(rev(root, "R1-to-R2-items.json"), dcommon.dump_json(edits))


def test_next_bank_replaces_parents_appends_new_items_track_a_only(tmp_path):
    root = make_records(tmp_path, bank=bank_with_track_b())
    write_edits(root)
    assert run(root, "next-bank", "--round", "R1", "--next", "R2") == 0
    out = root / "materials" / "delphi" / "R2" / "items-R2.json"
    raw = out.read_bytes()
    nb = json.loads(raw.decode("utf-8"))
    assert raw == dcommon.dump_json(nb).encode("utf-8")
    assert nb["bank_version"] == "R2" and nb["master_seed"] == MASTER
    assert [p["proposal_id"] for p in nb["proposals"]] == ["P3", "P5", "P7"]
    p3 = nb["proposals"][0]["items"]
    assert [i["item_id"] for i in p3] == ["P3.1", "P3.2v2", "P3.3", "P3.4", "P3.N1"]
    old = {i["item_id"]: i for p in public_bank()["proposals"] for i in p["items"]}
    v2 = p3[1]
    assert v2["origin"] == "revised" and v2["parent_id"] == "P3.2" and v2["text"] == EDITS["revised"][0]["text"]
    assert v2["change_note"] == EDITS["revised"][0]["change_note"]
    assert v2["packet_refs"] == old["P3.2"]["packet_refs"] and v2["claims"] == old["P3.2"]["claims"]
    assert v2["spec_ids"] == old["P3.2"]["spec_ids"]
    n1 = p3[4]
    assert n1["origin"] == "new" and n1["parent_id"] is None and n1["packet_refs"] == ["P3-§1.2"]
    assert n1["change_note"] == "Нове твердження, запропоноване кількома учасниками."
    for it in p3 + nb["proposals"][1]["items"]:
        if it["origin"] == "initial":
            assert it == old[it["item_id"]]
    assert bi.check_bank(nb) == []


def write_dispositions(root, rows):
    write_rows(rev(root, "R1-dispositions.csv"), qual.DISPOSITIONS_HEADER, rows)


GOOD_DISP = [["CHG-R1-P3-01", "P3", "прийнято", "Уточнено опис у пропозиції.", "CH-R1-02", ""],
             ["CHG-R1-P3-02", "P3", "не прийнято", "Потребує нових функцій; майбутня робота.", "", ""],
             ["CHG-R1-P5-01", "P5", "прийнято частково", "Текст роботи: розділ 2.5, обмеження.", "", ""],
             ["CHG-R1-P7-01", "P7", "поза межами пропозиції", "Стосується процедури опитування.", "", ""]]
GOOD_REVS = [["CH-R1-01", "", "", "[implementation] 00-instructions.md: розділ для раунду 2", "Протокол §10.3.",
              "00-instructions.md", "inputs-freeze"],
             ["CH-R1-02", "P3.2 -> P3.2v2", "CHG-R1-P3-01", "[design] уточнено джерело пояснень у P3-§1.2",
              "Відповідь на зауваження.", "docs/specs/xai-design.md#E; P3-§1.2", "abc1234"]]


def records_ready(tmp_path, statuses=None):
    """Records complete up to the changes stage (dispositions, assignments, finalized groups, CSV, edits)."""
    pool = BASE_POOL + [pool_entry("NEW", "P3", 6, ["P06", "P07"])]
    root = make_records(tmp_path, pool=pool, statuses=statuses)
    write_dispositions(root, [list(r) for r in GOOD_DISP])
    mapping = dict(BASE_GROUPS, **{"NEW-R1-P3-06": "G-P3-04"})
    write_assignments(root, mapping, pool)
    assert run(root, "groups", "--round", "R1") == 0
    set_group(root, "G-P3-02", decision="declined_duplicate", reason="дублює P3.1")
    set_group(root, "G-P3-04", decision="declined_out_of_scope", reason="стосується іншої пропозиції")
    assert run(root, "groups", "--round", "R1", "--finalize") == 0
    assert groups_rows(root)["G-P3-01"]["resulting_item_id"] == "P3.N1"
    write_rows(rev(root, "R1-to-R2.csv"), qual.REVISIONS_HEADER, [list(r) for r in GOOD_REVS])
    write_edits(root)
    return root


def check(root, stage, *extra):
    return run(root, "check", "--round", "R1", "--next", "R2", "--stage", stage, *extra)


def problems(root, stage, proposal=None):
    return qual.check_problems(root, "R1", "R2", stage, proposal=proposal)


def test_check_dispositions_values_rationale_and_change_ids(tmp_path):
    root = records_ready(tmp_path)
    assert problems(root, "records") == []
    assert problems(root, "changes") == []
    assert check(root, "records") == 0 and check(root, "records", "--proposal", "P3") == 0
    bad = [list(r) for r in GOOD_DISP]
    bad[1][2] = "відхилено"                                  # not a protocol value
    bad[3][3] = "x" * 301                                    # rationale too long
    write_dispositions(root, bad)
    ps = problems(root, "records")
    assert any("CHG-R1-P3-02" in p for p in ps) and any("CHG-R1-P7-01" in p for p in ps)
    assert problems(root, "records", proposal="P5") == []
    bad = [list(r) for r in GOOD_DISP]
    bad[2][3] = "рядок один\nрядок два"                     # not one line
    write_dispositions(root, bad[:3])                        # and CHG-R1-P7-01 missing
    ps = problems(root, "records")
    assert any("CHG-R1-P5-01" in p for p in ps) and any("CHG-R1-P7-01" in p for p in ps)
    bad = [list(r) for r in GOOD_DISP]
    bad[0][4] = ""                                           # «прийнято» without change IDs
    bad[1][4] = "CH-R1-02"                                   # «не прийнято» with a change ID
    write_dispositions(root, bad)
    ps = problems(root, "changes")
    assert any("CHG-R1-P3-01" in p for p in ps) and any("CHG-R1-P3-02" in p for p in ps)
    bad = [list(r) for r in GOOD_DISP]
    bad[0][4] = "CH-R1-07"                                   # unknown change ID
    bad[2][3] = "Частково."                                  # partial, no change IDs, not thesis-only (A-08)
    write_dispositions(root, bad)
    ps = problems(root, "changes")
    assert any("CH-R1-07" in p for p in ps) and any("CHG-R1-P5-01" in p for p in ps)


def test_check_revisions_tags_lengths_triggers_commit(tmp_path):
    root = records_ready(tmp_path)

    def with_revs(rows):
        write_rows(rev(root, "R1-to-R2.csv"), qual.REVISIONS_HEADER, rows)
        return problems(root, "changes")

    good = [list(r) for r in GOOD_REVS]
    assert with_revs(good) == []
    r = [list(x) for x in good]
    r[1][0] = "CH-R1-03"                                     # not sequential
    assert any("CH-R1-03" in p for p in with_revs(r))
    r = [list(x) for x in good]
    r[1][3] = "[improvement] щось"                           # unknown tag
    assert any("CH-R1-02" in p for p in with_revs(r))
    r = [list(x) for x in good]
    r[1][3] = "[design] " + "x" * 301                         # too long after the tag
    assert any("CH-R1-02" in p for p in with_revs(r))
    r = [list(x) for x in good]
    r[1][4] = "y" * 301                                      # rationale too long
    assert any("CH-R1-02" in p for p in with_revs(r))
    r = [list(x) for x in good]
    r[0][2] = "CHG-R1-P3-02"                                 # [implementation] with triggers
    assert any("CH-R1-01" in p for p in with_revs(r))
    r = [list(x) for x in good]
    r[1][2] = ""                                             # [design] without triggers
    assert any("CH-R1-02" in p for p in with_revs(r))
    r = [list(x) for x in good]
    r[1][2] = "CHG-R1-P3-09"                                 # trigger not in the pool
    assert any("CHG-R1-P3-09" in p for p in with_revs(r))
    # commit column (freeze stage only): filled, hex SHA, inputs-freeze only for packet-only rows
    assert qual.revision_commit_problems([dict(zip(qual.REVISIONS_HEADER, x)) for x in good]) == []
    r = [list(x) for x in good]
    r[1][6] = ""
    assert qual.revision_commit_problems([dict(zip(qual.REVISIONS_HEADER, x)) for x in r])
    r[1][6] = "inputs-freeze"                                # affected names a spec file
    assert qual.revision_commit_problems([dict(zip(qual.REVISIONS_HEADER, x)) for x in r])
    r[1][6] = "not-a-sha"
    assert qual.revision_commit_problems([dict(zip(qual.REVISIONS_HEADER, x)) for x in r])


def test_check_wording_change_needs_no_consensus_and_two_panelists(tmp_path):
    root = records_ready(tmp_path, statuses={"P3.2": "none"})
    wording = [list(GOOD_REVS[0]),
               ["CH-R1-02", "P3.2 -> P3.2v2", "C-R1-P3.2-01", "[wording] уточнено формулювання твердження",
                "Неоднозначне формулювання.", "P3-§1.2", "abc1234"]]
    write_rows(rev(root, "R1-to-R2.csv"), qual.REVISIONS_HEADER, wording)
    ps = problems(root, "changes")
    assert any("CH-R1-02" in p and "2" in p for p in ps)       # one distinct panelist only
    wording[1][2] = "C-R1-P3.2-01;C-R1-P3.2-02"                 # P01 + P02, P03: three distinct
    write_rows(rev(root, "R1-to-R2.csv"), qual.REVISIONS_HEADER, wording)
    assert problems(root, "changes") == []
    # the same wording revision of an item that reached consensus is refused (rule a)
    root2 = records_ready(tmp_path / "b", statuses={"P3.2": "consensus"})
    write_rows(rev(root2, "R1-to-R2.csv"), qual.REVISIONS_HEADER, wording)
    assert any("CH-R1-02" in p for p in problems(root2, "changes"))
    # sentinels are never revised, and their comments never trigger a revision
    sent = [s for s in SENTINELS if s.startswith("P3.")][0]
    w2 = [list(x) for x in wording]
    w2[1][1] = f"{sent} -> {sent}v2"
    w2[1][2] = f"C-R1-{sent}-01;C-R1-P3.2-02"
    write_rows(rev(root, "R1-to-R2.csv"), qual.REVISIONS_HEADER, w2)
    write_edits(root, {"revised": [{"parent_id": sent, "item_id": f"{sent}v2", "text": "Будь-який новий текст твердження.",
                                    "change_note": "Уточнено."}], "new": EDITS["new"]})
    assert any(sent in p for p in problems(root, "changes"))


@pytest.mark.parametrize("status", ["rejection", "not_classified", None])
def test_check_wording_change_refused_unless_status_none(tmp_path, status):
    """Rule (a) needs «no consensus»: R1 status exactly "none". Rejection is a consensus type (§10.5); an item that
    was not classified or is missing from R1-stats.json does not qualify either."""
    root = records_ready(tmp_path, statuses={"P3.2": status or "none"})
    if status is None:
        f = analysis(root, "R1-stats.json")
        st = json.loads(f.read_text(encoding="utf-8"))
        del st["items"]["P3.2"]
        dcommon.write_text_lf(f, dcommon.dump_json(st))
    wording = [list(GOOD_REVS[0]),
               ["CH-R1-02", "P3.2 -> P3.2v2", "C-R1-P3.2-01;C-R1-P3.2-02", "[wording] уточнено формулювання",
                "Неоднозначне формулювання.", "P3-§1.2", "abc1234"]]
    write_rows(rev(root, "R1-to-R2.csv"), qual.REVISIONS_HEADER, wording)
    assert any("CH-R1-02" in p and "P3.2" in p for p in problems(root, "changes"))


def test_check_wording_counts_only_triggers_about_the_parent(tmp_path):
    """Rule (a): ≥ 2 distinct panelists among comments on the parent item or «що змінити»/«ризик» of its proposal;
    triggers about other items or proposals do not count."""
    root = records_ready(tmp_path, statuses={"P3.2": "none"})
    row = ["CH-R1-02", "P3.2 -> P3.2v2", "", "[wording] уточнено формулювання", "Неоднозначне формулювання.",
           "P3-§1.2", "abc1234"]

    def with_triggers(t):
        r = list(row)
        r[2] = t
        write_rows(rev(root, "R1-to-R2.csv"), qual.REVISIONS_HEADER, [list(GOOD_REVS[0]), r])
        return [p for p in problems(root, "changes") if "CH-R1-02" in p]

    assert with_triggers("C-R1-P3.2-01;C-R1-P3.1-01")             # P01 + P07 on another item: 1 counted
    assert with_triggers("C-R1-P3.2-01;CHG-R1-P5-01")             # P04 on another proposal: 1 counted
    assert with_triggers("C-R1-P3.2-01;CHG-R1-P3-02") == []       # P03 on the parent's proposal: 2 counted
    assert with_triggers("C-R1-P3.2-01;RISK-R1-P3-02") == []      # P02 risk of the parent's proposal: 2 counted


# ------------------------------------------------------------------ freeze fixture: R1 and R2 packets

def packet_files(lines_p3=None):
    p3 = lines_p3 or ["# P3. Модель пояснень", "", "## 1. Що пропонується", "",
                      "- [P3-§1.1] Система має шість типів пояснень.",
                      "- [P3-§1.2] Пояснення формуються з записів рішення.",
                      "- [P3-§1.3] Пояснення тьютора не вважається вірним.", "", "## 2. Проблема", "", "Текст."]
    return {"00-instructions.md": "# Інструкція\n\n1. Прочитайте файли.\n",
            "01-context.md": "# Контекст\n\nОпис системи.\n",
            "P3.md": "\n".join(p3) + "\n",
            "P5.md": "# P5\n\n## 1. Що пропонується\n\n- [P5-§1.1] Перше.\n- [P5-§1.3] Друге.\n- [P5-§1.4] Третє.\n",
            "P7.md": "# P7\n\n## 1. Що пропонується\n\n- [P7-§1.1] Перше.\n- [P7-§1.2] Друге.\n- [P7-§1.3] Третє.\n"}


CHANGES_MD = ("# Зміни після раунду 1\n\nУ цьому файлі перелічено всі зміни.\n\n"
              "- CH-R1-01 – 00-instructions.md, розділ 2: додано пункт про відомості з попереднього раунду.\n"
              "- CH-R1-02 – P3.md, [P3-§1.2]: уточнено, з яких записів формується пояснення.\n")


def freeze_ready(tmp_path, revs=None, edits=EDITS, p3_r2=None, changes_md=CHANGES_MD, r2_files=None):
    root = records_ready(tmp_path)
    d = root / "materials" / "delphi"
    for name, text in packet_files().items():
        dcommon.write_text_lf(d / "R1" / "packet" / name, text)
    r2 = packet_files(p3_r2 or ["# P3. Модель пояснень", "", "## 1. Що пропонується", "",
                                "- [P3-§1.1] Система має шість типів пояснень.",
                                "- [P3-§1.2] Пояснення формуються з тих самих записів, що й рішення. [змінено після раунду 1]",
                                "- [P3-§1.3] Пояснення тьютора не вважається вірним.", "", "## 2. Проблема", "", "Текст."])
    r2["00-instructions.md"] = "# Інструкція\n\n1. Прочитайте файли та changes.md.\n"
    r2["changes.md"] = changes_md
    r2.update(r2_files or {})
    for name, text in r2.items():
        dcommon.write_text_lf(d / "R2" / "packet" / name, text)
    rows = [list(r) for r in (revs or GOOD_REVS)]
    write_rows(rev(root, "R1-to-R2.csv"), qual.REVISIONS_HEADER, rows)
    write_edits(root, edits)
    disp = [list(r) for r in GOOD_DISP]
    for r in disp:
        r[5] = "Автор, 2026-12-01"
    write_dispositions(root, disp)
    write_rows(analysis(root, "R1-risk-codes.csv"), qual.RISK_CODES_HEADER,
               [[e["id"], e["proposal"], f"{e['proposal']}-K01", "Автор, 2026-12-02"]
                for e in BASE_POOL if e["kind"] == "RISK"])
    write_rows(analysis(root, "R1-risk-codebook.csv"), qual.CODEBOOK_HEADER,
               [["P3-K01", "Довіра: опис", ""], ["P5-K01", "Інше: опис", ""]])
    assert run(root, "codebook-lot", "--round", "R1") == 0
    assert run(root, "next-bank", "--round", "R1", "--next", "R2") == 0
    return root


def test_check_freeze_passes_on_a_consistent_round(tmp_path):
    root = freeze_ready(tmp_path)
    assert problems(root, "freeze") == []
    assert check(root, "freeze") == 0


def test_check_changes_md_entries_at_most_80_words(tmp_path):
    assert qual.changes_md_problems(CHANGES_MD) == []
    long_entry = "- CH-R1-02 – P3.md, [P3-§1.2]: " + " ".join(["слово"] * 81) + "\n"
    assert any("CH-R1-02" in p for p in qual.changes_md_problems(CHANGES_MD.split("- CH-R1-02")[0] + long_entry))
    exactly = "- CH-R1-02 – " + " ".join(["слово"] * 78) + "\n"      # 2 words in the ID + 78 = 80
    assert qual.changes_md_problems(exactly) == []
    root = freeze_ready(tmp_path, changes_md=CHANGES_MD.split("- CH-R1-02")[0] + long_entry)
    assert any("80" in p for p in problems(root, "freeze"))


def test_check_versions_material_hunk_forces_new_version(tmp_path):
    # the [design] change touches P3-§1.2, which P3.2 cites: P3.2 must be versioned
    no_version = {"revised": [], "new": EDITS["new"]}
    revs = [list(GOOD_REVS[0]), list(GOOD_REVS[1])]
    revs[1][1] = ""
    root = freeze_ready(tmp_path, revs=revs, edits=no_version)
    ps = problems(root, "freeze")
    assert any("P3.2" in p and "P3-§1.2" in p for p in ps)
    # an unmapped hunk is reported as well
    revs[1][5] = "docs/specs/xai-design.md#E"
    root2 = freeze_ready(tmp_path / "b", revs=revs, edits=no_version)
    assert any("unmapped" in p or "не зіставлено" in p for p in problems(root2, "freeze"))


def test_check_versions_editorial_hunk_never_versions(tmp_path):
    p3_editorial = ["# P3. Модель пояснень", "", "## 1. Що пропонується", "",
                    "- [P3-§1.1] Система має шість типів пояснень.",
                    "- [P3-§1.2] Пояснення формуються із записів рішення.",
                    "- [P3-§1.3] Пояснення тьютора не вважається вірним.", "", "## 2. Проблема", "", "Текст."]
    revs = [list(GOOD_REVS[0]),
            ["CH-R1-02", "", "", "[editorial] орфографія в P3-§1.2", "Виправлення.", "P3-§1.2", "inputs-freeze"]]
    disp_ok = {"revised": [], "new": EDITS["new"]}
    root = freeze_ready(tmp_path, revs=revs, edits=disp_ok, p3_r2=p3_editorial)
    # «прийнято» for CHG-R1-P3-01 points at CH-R1-02, which still exists; no version needed for an editorial hunk
    assert problems(root, "freeze") == []
    # a version justified only by an editorial hunk is refused
    revs2 = [list(x) for x in revs]
    revs2[1][1] = "P3.2 -> P3.2v2"
    root2 = freeze_ready(tmp_path / "b", revs=revs2, edits=EDITS, p3_r2=p3_editorial)
    assert any("P3.2v2" in p for p in problems(root2, "freeze"))


def test_check_carried_items_identical_and_sentinels_unchanged(tmp_path):
    root = freeze_ready(tmp_path)
    out = root / "materials" / "delphi" / "R2" / "items-R2.json"
    nb = json.loads(out.read_text(encoding="utf-8"))
    nb["proposals"][1]["items"][0]["text"] = "Змінений текст перенесеного твердження."
    dcommon.write_text_lf(out, dcommon.dump_json(nb))
    ps = problems(root, "freeze")
    assert any("P5.1" in p for p in ps)
    sent = [s for s in SENTINELS if s.startswith("P7.")][0]
    nb = json.loads(dcommon.dump_json(json.loads(out.read_text(encoding="utf-8"))))
    assert run(root, "next-bank", "--round", "R1", "--next", "R2") == 0
    nb = json.loads(out.read_text(encoding="utf-8"))
    for p in nb["proposals"]:
        for it in p["items"]:
            if it["item_id"] == sent:
                it["packet_refs"] = []
    dcommon.write_text_lf(out, dcommon.dump_json(nb))
    assert any(sent in p for p in problems(root, "freeze"))
    # reviewed_by must be filled at freeze
    root2 = freeze_ready(tmp_path / "b")
    disp = [list(r) for r in GOOD_DISP]
    write_dispositions(root2, disp)
    assert any("reviewed_by" in p for p in problems(root2, "freeze"))


def test_digest_has_no_panelist_ids(tmp_path):
    pool = [dict(e) for e in BASE_POOL]
    for e in pool:
        if e["id"] == "CHG-R1-P3-01":
            e["text"] = "Уточнити P3-§1.2, як і писав інший учасник."
    root = freeze_ready(tmp_path)
    dcommon.write_text_lf(root / "materials/delphi/analysis/R1-comment-pool.json",
                          dcommon.dump_json({"round": "R1", "entries": pool + [pool_entry("NEW", "P3", 6, ["P06", "P07"])]}))
    disp = [list(r) for r in GOOD_DISP]
    disp[1][3] = "Як зазначив P04, це потребує нових функцій."
    write_dispositions(root, disp)
    assert run(root, "digest", "--round", "R1", "--next", "R2") == 0
    text = (root / "materials/delphi/reviews/R1-qual-review.md").read_text(encoding="utf-8")
    assert not PANELIST_ID_RE.search(text)
    for needle in ("CHG-R1-P3-01", "прийнято", "G-P3-01", "P3.N1", "CH-R1-02", "P3.2v2", "Уточнити P3-§1.2"):
        assert needle in text
    assert b"\r\n" not in (root / "materials/delphi/reviews/R1-qual-review.md").read_bytes()


def test_mark_reviewed_fills_reviewed_by(tmp_path):
    root = records_ready(tmp_path)
    write_rows(analysis(root, "R1-risk-codes.csv"), qual.RISK_CODES_HEADER,
               [["RISK-R1-P3-01", "P3", "P3-K01", ""]])
    assert run(root, "mark-reviewed", "--round", "R1", "--by", "Харченко О.", "--date", "2026-12-01") == 0
    rows = qual.read_csv_dicts(rev(root, "R1-dispositions.csv"))
    assert rows and all(r["reviewed_by"] == "Харченко О., 2026-12-01" for r in rows)
    assert [r["chg_id"] for r in rows] == [r[0] for r in GOOD_DISP]
    assert qual.read_csv_dicts(analysis(root, "R1-risk-codes.csv"))[0]["reviewed_by"] == ""
    assert run(root, "mark-reviewed", "--round", "R1", "--by", "Харченко О.", "--date", "2026-12-02",
               "--target", "codes") == 0
    assert qual.read_csv_dicts(analysis(root, "R1-risk-codes.csv"))[0]["reviewed_by"] == "Харченко О., 2026-12-02"
    assert run(root, "mark-reviewed", "--round", "R1", "--by", "X", "--date", "1 грудня") == 1


# ------------------------------------------------------------------ review fixes (2026-12-01)

def _drop_new_items_and_rebuild(root):
    write_edits(root, {"revised": EDITS["revised"], "new": []})
    assert run(root, "next-bank", "--round", "R1", "--next", "R2") == 0


def test_check_rejects_unfinalized_groups(tmp_path):
    """Finding 1, scenario A: groups re-run without --finalize puts the included group back to «candidate»."""
    root = freeze_ready(tmp_path)
    assert run(root, "groups", "--round", "R1") == 0
    assert groups_rows(root)["G-P3-01"]["decision"] == "candidate"
    _drop_new_items_and_rebuild(root)
    for stage in ("changes", "freeze"):
        assert any("G-P3-01" in p for p in problems(root, stage)), stage
    assert check(root, "freeze") == 1


def test_check_rejects_group_decisions_that_differ_from_the_cap_and_lot(tmp_path):
    """Finding 1, scenario B: an included group set to not_selected_cap by hand while the cap is not reached."""
    root = freeze_ready(tmp_path)
    set_group(root, "G-P3-01", decision="not_selected_cap", resulting_item_id="", reason="ліміт")
    _drop_new_items_and_rebuild(root)
    for stage in ("changes", "freeze"):
        assert any("G-P3-01" in p for p in problems(root, stage)), stage
    # a swapped item number is caught too
    root2 = freeze_ready(tmp_path / "b")
    set_group(root2, "G-P3-01", resulting_item_id="P3.N2")
    assert any("G-P3-01" in p for p in problems(root2, "changes"))


BODY81 = " ".join(["слово"] * 81)


@pytest.mark.parametrize("entry", [
    f"- **CH-R1-02** – P3.md: {BODY81}\n",
    f"## CH-R1-02\n\n{BODY81}\n",
    f"| CH-R1-02 | P3.md | {BODY81} |\n",
    f"1. CH-R1-02 – {BODY81}\n",
    f"- CH-R1-02:\n{BODY81}\n",
    f"- CH-R1-02:\n\n{BODY81}\n",
])
def test_changes_md_word_cap_applies_to_any_entry_format(entry):
    """Finding 2: the 80-word cap cannot be dodged by the entry's markup."""
    text = "# Зміни після раунду 1\n\nВступ.\n\n- CH-R1-01 – 00-instructions.md: додано пункт.\n" + entry
    assert any("CH-R1-02" in p for p in qual.changes_md_problems(text, ["CH-R1-01", "CH-R1-02"]))
    short = entry.replace(BODY81, "коротко")
    assert qual.changes_md_problems(text.replace(entry, short), ["CH-R1-01", "CH-R1-02"]) == []


def test_changes_md_needs_an_entry_for_every_change_id():
    text = "# Зміни після раунду 1\n\n- CH-R1-01 – 00-instructions.md: додано пункт.\n"
    assert any("CH-R1-02" in p for p in qual.changes_md_problems(text, ["CH-R1-01", "CH-R1-02"]))
    exactly = "- CH-R1-02 – " + " ".join(["слово"] * 79) + "\n"        # the ID counts as one word: 80
    assert qual.changes_md_problems(exactly, ["CH-R1-02"]) == []
    assert qual.changes_md_problems(exactly.replace("– ", "– слово "), ["CH-R1-02"])   # 81


def test_check_editorial_row_must_name_anchors_not_whole_proposal_files(tmp_path):
    """Finding 4: an [editorial] row naming the whole P3.md would cover a meaning-changing rewrite of P3-§1.2."""
    rewrite = ["# P3. Модель пояснень", "", "## 1. Що пропонується", "",
               "- [P3-§1.1] Система має шість типів пояснень.",
               "- [P3-§1.2] Пояснення складає мовна модель після рішення.",
               "- [P3-§1.3] Пояснення тьютора не вважається вірним.", "", "## 2. Проблема", "", "Текст."]
    revs = [list(GOOD_REVS[0]),
            ["CH-R1-02", "", "", "[editorial] типографіка", "Виправлення.", "P3.md", "inputs-freeze"]]
    root = freeze_ready(tmp_path, revs=revs, edits={"revised": [], "new": EDITS["new"]}, p3_r2=rewrite)
    ps = problems(root, "freeze")
    assert any("CH-R1-02" in p and "P3.md" in p for p in ps)
    assert any("CH-R1-02" in p and "P3.md" in p for p in problems(root, "changes"))


def test_groups_refuse_when_a_declined_groups_membership_changes(tmp_path):
    """Finding 5: a recorded decline is never dropped silently."""
    root = make_records(tmp_path)
    write_assignments(root, BASE_GROUPS)
    assert run(root, "groups", "--round", "R1") == 0
    set_group(root, "G-P3-02", decision="declined_duplicate", reason="дублює P3.1")
    before = rev(root, "R1-new-item-groups.csv").read_bytes()
    write_assignments(root, dict(BASE_GROUPS, **{"NEW-R1-P3-05": "G-P3-02"}))     # membership changed
    assert run(root, "groups", "--round", "R1") == 1
    assert run(root, "groups", "--round", "R1", "--finalize") == 1
    assert rev(root, "R1-new-item-groups.csv").read_bytes() == before
    write_assignments(root, dict(BASE_GROUPS, **{"NEW-R1-P3-03": "G-P3-01"}))     # declined group vanished
    assert run(root, "groups", "--round", "R1") == 1
    assert any("G-P3-02" in p for p in problems(root, "records"))


def test_next_bank_only_builds_r2(tmp_path):
    """Finding 8: only the pairs R1 -> R2 and R2 -> R3 are built; R1 -> R3 is refused and writes nothing."""
    root = make_records(tmp_path)
    write_edits(root)
    assert run(root, "next-bank", "--round", "R1", "--next", "R3") == 1
    assert not (root / "materials" / "delphi" / "R3").exists()


# ------------------------------------------------------------------ change kind [fidelity] (decisions.md D29 (2))

FIDELITY_ROW = ["CH-R1-03", "P5.1 -> P5.1v2", "", "[fidelity] опис у P5-§1.1 узгоджено з тим, як працює система",
                "Пасаж суперечить коду Project/ai_tutor.py і специфікації xai-design §7.10.",
                "Project/ai_tutor.py; docs/specs/xai-design.md §7.10; P5-§1.1", "abc1234"]
FIDELITY_EDITS = {"revised": EDITS["revised"] + [{"parent_id": "P5.1", "item_id": "P5.1v2",
                                                  "text": "Мовна модель отримує лише пакет доказів системи.",
                                                  "change_note": "Уточнено, які дані отримує мовна модель."}],
                  "new": EDITS["new"]}
FIDELITY_MD = CHANGES_MD + "- CH-R1-03 – P5.md, [P5-§1.1]: опис узгоджено з тим, як працює система.\n"
P5_R2 = ("# P5\n\n## 1. Що пропонується\n\n- [P5-§1.1] Інше, точне формулювання. [змінено після раунду 1]\n"
         "- [P5-§1.3] Друге.\n- [P5-§1.4] Третє.\n")


def fidelity_root(tmp_path, row=None, statuses=None):
    root = freeze_ready(tmp_path, revs=[list(GOOD_REVS[0]), list(GOOD_REVS[1]), list(row or FIDELITY_ROW)],
                        edits=FIDELITY_EDITS, changes_md=FIDELITY_MD, r2_files={"P5.md": P5_R2})
    return root


def fidelity_problems(root, stage="changes"):
    return [p for p in problems(root, stage) if "CH-R1-03" in p]


def test_fidelity_row_versions_an_item_and_passes_changes_and_freeze(tmp_path):
    root = fidelity_root(tmp_path)                 # P5.1 has status «consensus»: rule (a) does not apply
    assert problems(root, "changes") == []
    assert problems(root, "freeze") == []
    nb = json.loads((root / "materials/delphi/R2/items-R2.json").read_text(encoding="utf-8"))
    assert "P5.1v2" in {it["item_id"] for p in nb["proposals"] for it in p["items"]}
    # its hunk is material: without the version the stimulus rule fails
    revs = [list(GOOD_REVS[0]), list(GOOD_REVS[1]), list(FIDELITY_ROW)]
    revs[2][1] = ""
    root2 = freeze_ready(tmp_path / "b", revs=revs, edits=EDITS, changes_md=FIDELITY_MD, r2_files={"P5.md": P5_R2})
    assert any("P5.1" in p and "P5-§1.1" in p for p in problems(root2, "freeze"))
    # the digest lists it under the changes with its kind
    assert run(root, "digest", "--round", "R1", "--next", "R2") == 0
    digest = (root / "materials/delphi/reviews/R1-qual-review.md").read_text(encoding="utf-8")
    assert "fidelity – 1" in digest and "| CH-R1-03 |" in digest


@pytest.mark.parametrize("affected", ["P5-§1.1", "docs/specs/xai-design.md; P5-§1.1", "README.md; P5-§1.1"])
def test_fidelity_row_needs_code_or_spec_evidence(tmp_path, affected):
    row = list(FIDELITY_ROW)
    row[5] = affected
    assert any("[fidelity]" in p for p in fidelity_problems(fidelity_root(tmp_path, row)))


@pytest.mark.parametrize("affected", ["Project/ai_tutor.py; docs/specs/xai-design.md §7.10",
                                      "Project/ai_tutor.py; P5.md"])
def test_fidelity_row_needs_a_packet_anchor(tmp_path, affected):
    row = list(FIDELITY_ROW)
    row[5] = affected
    assert any("[fidelity]" in p for p in fidelity_problems(fidelity_root(tmp_path, row)))


@pytest.mark.parametrize("rationale", ["", "Опис був неточним."])
def test_fidelity_row_needs_a_rationale_naming_the_evidence(tmp_path, rationale):
    row = list(FIDELITY_ROW)
    row[4] = rationale
    assert any("[fidelity]" in p for p in fidelity_problems(fidelity_root(tmp_path, row)))


def test_fidelity_row_triggers_optional_but_validated(tmp_path):
    row = list(FIDELITY_ROW)
    row[2] = "CHG-R1-P5-01"
    assert fidelity_problems(fidelity_root(tmp_path, row)) == []
    row[2] = "CHG-R1-P5-77"
    assert any("CHG-R1-P5-77" in p for p in fidelity_problems(fidelity_root(tmp_path / "b", row)))


def test_fidelity_row_ignores_rule_a_while_wording_still_needs_it(tmp_path):
    root = fidelity_root(tmp_path)                 # P5.1 «consensus», no triggers
    assert fidelity_problems(root) == []
    row = list(FIDELITY_ROW)
    row[3] = row[3].replace("[fidelity]", "[wording]")
    ps = fidelity_problems(fidelity_root(tmp_path / "b", row))
    assert any("правило a" in p for p in ps) and any("тригер" in p for p in ps)


# ================================================================== R2 -> R3 and the final round
# (plan docs/plans/2026-12-01-delphi-r3.md Task 1; run log A-15...A-27)

import analyze as analyze_module  # noqa: E402


def _item(iid, text, ref):
    return {"item_id": iid, "text": text, "origin": "initial", "packet_refs": [ref], "images": [], "change_note": None,
            "claims": ["C1"], "spec_ids": ["RQ-01"], "parent_id": None}


def ext_bank():
    """The public test bank plus track-A proposals P1, P2 and P4 without sentinels (order P1, P2, P3, P4, P5, P7)."""
    b = public_bank()
    by = {p["proposal_id"]: p for p in b["proposals"]}
    p1 = {"proposal_id": "P1", "title": "Модель учня", "packet_file": "P1.md", "track": "A",
          "items": [_item("P1.1", "Модель учня оновлюється після кожної спроби розв'язання.", "P1-§1.1"),
                    _item("P1.2", "Учень бачить, як змінилося його опанування поняття.", "P1-§1.2")]}
    p2 = {"proposal_id": "P2", "title": "Вибір завдань", "packet_file": "P2.md", "track": "A",
          "items": [_item("P2.1", "Наступне завдання обирають прозорі правила вибору.", "P2-§1.1")]}
    p4 = {"proposal_id": "P4", "title": "Діагностика помилок", "packet_file": "P4.md", "track": "A",
          "items": [_item("P4.1", "Діагноз помилки спирається на детерміновані детектори.", "P4-§1.1")]}
    b["proposals"] = [p1, p2, by["P3"], p4, by["P5"], by["P7"]]
    return b


R2_EDITS = {"revised": [{"parent_id": "P1.2", "item_id": "P1.2v2",
                         "text": "Учень бачить, як і чому змінилося його опанування поняття.",
                         "change_note": "Додано, що учень бачить причину зміни."}],
            "new": [{"item_id": "P2.N1", "proposal_id": "P2", "text": "Учитель бачить, чому система обрала це завдання.",
                     "packet_refs": ["P2-§1.1"], "claims": ["C2"], "spec_ids": ["RQ-02"]}]}
R2_OPEN = ["P1.2v2", "P2.N1", "P3.2", "P5.1"]
R2_CLOSED = ["P1.1", "P2.1", "P3.1", "P3.3", "P4.1", "P5.2", "P5.3", "P7.1", "P7.2", "P7.3"]
NO_EDITS = {"revised": [], "new": []}


def r2_bank():
    return qual.build_next_bank(ext_bank(), R2_EDITS, "R2")


def r3_bank(edits=NO_EDITS, carried=R2_OPEN):
    return qual.build_next_bank(r2_bank(), edits, "R3", carried=carried, sentinels=SENTINELS)


def ids_by_proposal(bank):
    return [(p["proposal_id"], [it["item_id"] for it in p["items"]]) for p in bank["proposals"]]


def items_of(bank):
    return {it["item_id"]: it for p in bank["proposals"] for it in p["items"]}


def pe(kind, key, n, panelists, round_code="R2"):
    return pool_entry(kind, key, n, panelists, round_code=round_code)


R2_POOL = [pe("C", "P1.2v2", 1, ["P01"]), pe("C", "P3.2", 1, ["P02", "P03"]), pe("C", "P3.1", 1, ["P04"]),
           pe("CHG", "P1", 1, ["P01", "P02"]), pe("CHG", "P3", 1, ["P03"]),
           pe("NEW", "P2", 1, ["P01"]), pe("NEW", "P2", 2, ["P02"]), pe("NEW", "P3", 1, ["P03", "P04"]),
           pe("NEW", "P3", 2, ["P05"]), pe("NEW", "P5", 1, ["P06", "P07"]),
           pe("RISK", "P1", 1, ["P01"]), pe("RISK", "P3", 1, ["P02"])]
R2_GROUPS = {"NEW-R2-P2-01": "G-P2-01", "NEW-R2-P2-02": "G-P2-01", "NEW-R2-P3-01": "G-P3-01",
             "NEW-R2-P3-02": "G-P3-02", "NEW-R2-P5-01": "G-P5-01"}


def make_r2_records(tmp_path, pool=True):
    """Synthetic root after R2: A1 bank, key, R2/items-R2.json (P1.2v2 revised from P1.2, P2.N1 new), the recorded
    R2 pool (unless pool=False) and R2-stats.json (every R2 item at consensus)."""
    root = tmp_path / "proj"
    d = root / "materials" / "delphi"
    dcommon.write_text_lf(d / "bank" / "items.json", dcommon.dump_json(ext_bank()))
    dcommon.write_text_lf(d / "bank" / "sentinels.private.json",
                          dcommon.dump_json({"sentinels": [{"item_id": s, "flaw_kind": "S-A"} for s in SENTINELS]}))
    dcommon.write_text_lf(d / "R2" / "items-R2.json", dcommon.dump_json(r2_bank()))
    if pool:
        dcommon.write_text_lf(d / "analysis" / "R2-comment-pool.json",
                              dcommon.dump_json({"round": "R2", "entries": R2_POOL}))
    dcommon.write_text_lf(d / "analysis" / "R2-stats.json", dcommon.dump_json(item_status_stats(r2_bank(), {})))
    return root


@pytest.fixture
def open_after(monkeypatch):
    """A fake analyze.open_after (the real one comes with plan Task 2): records its calls and returns R2_OPEN."""
    calls = []

    def fake(root, last_round, track="A"):
        calls.append((Path(root), last_round, track))
        return list(R2_OPEN)

    monkeypatch.setattr(analyze_module, "open_after", fake, raising=False)
    return calls


def write_r2_groups(root, finalize=True):
    write_rows(rev(root, "R2-new-item-assignments.csv"), qual.ASSIGNMENTS_HEADER,
               [[e["id"], e["proposal"], R2_GROUPS[e["id"]]] for e in R2_POOL if e["kind"] == "NEW"])
    assert run(root, "groups", "--round", "R2") == 0
    set_group(root, "G-P5-01", round_code="R2", decision="declined_duplicate", reason="дублює P5.1")
    if finalize:
        assert run(root, "groups", "--round", "R2", "--finalize") == 0


def test_groups_finalize_after_r2_records_candidates_as_not_fielded(tmp_path):
    root = make_r2_records(tmp_path)
    write_r2_groups(root, finalize=False)
    assert groups_rows(root, "R2")["G-P2-01"]["decision"] == "candidate"
    assert run(root, "groups", "--round", "R2", "--finalize") == 0
    g = groups_rows(root, "R2")
    for gid in ("G-P2-01", "G-P3-01"):
        assert g[gid]["decision"] == "not_fielded" and g[gid]["resulting_item_id"] == ""
        assert "A-10" in g[gid]["reason"] and g[gid]["reason"] == qual.NOT_FIELDED_REASON["R2"]
    assert g["G-P5-01"]["decision"] == "declined_duplicate" and g["G-P5-01"]["reason"] == "дублює P5.1"
    assert g["G-P3-02"]["decision"] == "not_candidate_single" and g["G-P3-02"]["resulting_item_id"] == ""
    assert not any(r["resulting_item_id"] for r in g.values())        # no P<k>.N<j> reissued (P2.N1 exists)
    before = rev(root, "R2-new-item-groups.csv").read_bytes()
    assert run(root, "groups", "--round", "R2", "--finalize") == 0     # idempotent
    assert rev(root, "R2-new-item-groups.csv").read_bytes() == before
    # the same rows: after R3 the reason names the missing next round; after R1 the cap still applies
    rows = list(g.values())
    r3 = {r["group_id"]: r for r in qual.finalize_groups([dict(r) for r in rows], MASTER, "R3")}
    assert r3["G-P2-01"]["decision"] == "not_fielded" and r3["G-P2-01"]["reason"] == qual.NOT_FIELDED_REASON["R3"]
    assert qual.NOT_FIELDED_REASON["R2-B"] == qual.NOT_FIELDED_REASON["R2"]
    assert qual.NOT_FIELDED_REASON["R3-B"] == qual.NOT_FIELDED_REASON["R3"]
    r1 = {r["group_id"]: r for r in qual.finalize_groups([dict(r) for r in rows], MASTER, "R1")}
    assert r1["G-P2-01"]["decision"] == "included" and r1["G-P5-01"]["decision"] == "declined_duplicate"
    # a decline still needs a reason after R2
    set_group(root, "G-P5-01", round_code="R2", reason="")
    assert run(root, "groups", "--round", "R2", "--finalize") == 1


def test_check_records_r2_rejects_an_included_group(tmp_path):
    root = make_r2_records(tmp_path)
    write_r2_groups(root)
    assert not any("G-P3-01" in p for p in qual.check_problems(root, "R2", "R3", "records"))
    set_group(root, "G-P3-01", round_code="R2", decision="included", resulting_item_id="P3.N3", reason="")
    ps = qual.check_problems(root, "R2", "R3", "records")
    assert any("G-P3-01" in p and "A-10" in p for p in ps)


def test_next_bank_r3_keeps_open_items_and_sentinels_in_r2_order():
    r2 = r2_bank()
    nb = r3_bank()
    keep = set(R2_OPEN) | set(SENTINELS)
    expected = [(k, [i for i in ids if i in keep]) for k, ids in ids_by_proposal(r2)]
    assert ids_by_proposal(nb) == [(k, ids) for k, ids in expected if ids]
    assert ids_by_proposal(nb) == [("P1", ["P1.2v2"]), ("P2", ["P2.N1"]), ("P3", ["P3.2", "P3.4"]),
                                   ("P5", ["P5.1", "P5.4"]), ("P7", ["P7.4"])]       # P4: nothing open, dropped
    old_props = {p["proposal_id"]: p for p in r2["proposals"]}
    for p in nb["proposals"]:
        assert {k: v for k, v in p.items() if k != "items"} == {k: v for k, v in old_props[p["proposal_id"]].items()
                                                                if k != "items"}
    assert nb["bank_version"] == "R3" and nb["master_seed"] == r2["master_seed"] == MASTER
    assert list(nb) == ["bank_version", "master_seed", "proposals"]
    assert bi.check_bank(nb) == []
    assert ids_by_proposal(r3_bank(carried=["P1.2v2", "P3.2"]))[:2] == [("P1", ["P1.2v2"]), ("P3", ["P3.2", "P3.4"])]
    # R3 needs the carried list; unknown carried or sentinel IDs are refused (P1.2 was superseded in R2)
    with pytest.raises(ValueError):
        qual.build_next_bank(r2, NO_EDITS, "R3")
    with pytest.raises(ValueError, match="P1.2"):
        qual.build_next_bank(r2, NO_EDITS, "R3", carried=R2_OPEN + ["P1.2"], sentinels=SENTINELS)
    with pytest.raises(ValueError, match="P6.4"):
        qual.build_next_bank(r2, NO_EDITS, "R3", carried=R2_OPEN, sentinels=SENTINELS + ["P6.4"])


def test_next_bank_r3_marks_carried_items_initial_without_change_note_and_keeps_parent_id():
    r2_items = items_of(r2_bank())
    assert r2_items["P1.2v2"]["origin"] == "revised" and r2_items["P2.N1"]["origin"] == "new"
    items = items_of(r3_bank())
    v2, n1 = items["P1.2v2"], items["P2.N1"]
    assert v2["origin"] == "initial" and v2["change_note"] is None and v2["parent_id"] == "P1.2"
    assert n1["origin"] == "initial" and n1["change_note"] is None and n1["parent_id"] is None
    for iid, it in items.items():
        old = r2_items[iid]
        assert list(it) == list(old)
        assert it["origin"] == "initial" and it["change_note"] is None
        assert {k: v for k, v in it.items() if k not in ("origin", "change_note")} == \
               {k: v for k, v in old.items() if k not in ("origin", "change_note")}
    r2 = r2_bank()
    qual.build_next_bank(r2, NO_EDITS, "R3", carried=R2_OPEN, sentinels=SENTINELS)
    assert r2 == r2_bank()                                         # deep copies: the R2 bank is untouched


def test_next_bank_r3_versions_only_carried_items_and_refuses_new_items():
    def revised(parent, child):
        return {"revised": [{"parent_id": parent, "item_id": child, "text": "Будь-який новий текст цього твердження.",
                             "change_note": "Уточнено опис після виправлення пасажу."}], "new": []}

    with pytest.raises(ValueError, match="P3.1"):
        r3_bank(edits=revised("P3.1", "P3.1v2"))                    # closed: not carried into R3
    with pytest.raises(ValueError, match="P5.4"):
        r3_bank(edits=revised("P5.4", "P5.4v2"))                    # sentinel
    with pytest.raises(ValueError, match="A-10"):
        r3_bank(edits={"revised": [], "new": [dict(R2_EDITS["new"][0], item_id="P2.N2")]})
    edits = revised("P1.2v2", "P1.2v3")
    nb = r3_bank(edits=edits)
    assert ids_by_proposal(nb)[0] == ("P1", ["P1.2v3"])
    child = items_of(nb)["P1.2v3"]
    assert child["origin"] == "revised" and child["parent_id"] == "P1.2v2"
    assert child["change_note"] == edits["revised"][0]["change_note"] and child["text"] == edits["revised"][0]["text"]
    assert child["packet_refs"] == ["P1-§1.2"]
    assert bi.check_bank(nb) == []


def test_cli_next_bank_r2_to_r3_uses_the_r2_open_list(tmp_path, open_after):
    root = make_r2_records(tmp_path)
    assert run(root, "next-bank", "--round", "R2", "--next", "R3") == 0
    assert [c[:2] for c in open_after] == [(root, "R2")]
    out = root / "materials" / "delphi" / "R3" / "items-R3.json"
    nb = json.loads(out.read_text(encoding="utf-8"))
    assert sorted(items_of(nb)) == sorted(R2_OPEN + SENTINELS)
    assert out.read_bytes() == dcommon.dump_json(r3_bank()).encode("utf-8")
    assert run(root, "next-bank", "--round", "R1", "--next", "R3") == 1
    assert run(root, "next-bank", "--round", "R3", "--next", "R4") == 1
    # without the sentinel key the R3 bank is refused (it must hold the three sentinels, §10.5)
    (root / "materials" / "delphi" / "bank" / "sentinels.private.json").unlink()
    out.unlink()
    assert run(root, "next-bank", "--round", "R2", "--next", "R3") == 1
    assert not out.exists()


R2_DISP = [["CHG-R2-P1-01", "P1", "прийнято частково", "Текст роботи: розділ 3.3, обмеження.", "", ""],
           ["CHG-R2-P3-01", "P3", "не прийнято", "Суперечить узгодженому опису; майбутня робота.", "", ""]]
CH_R2_01 = ["CH-R2-01", "", "", "[implementation] 00-instructions.md: крок 5 і зразок відповіді для раунду 3",
            "Інструкція до раунду 3 (A-19).", "00-instructions.md", ""]


def write_r2_edits(root, edits):
    dcommon.write_text_lf(rev(root, "R2-to-R3-items.json"), dcommon.dump_json(edits))


def r2_changes_ready(tmp_path):
    root = make_r2_records(tmp_path)
    write_rows(rev(root, "R2-dispositions.csv"), qual.DISPOSITIONS_HEADER, [list(r) for r in R2_DISP])
    write_r2_groups(root)
    write_rows(rev(root, "R2-to-R3.csv"), qual.REVISIONS_HEADER, [list(CH_R2_01)])
    return root


def r2_problems(root, stage):
    return qual.check_problems(root, "R2", "R3", stage)


def test_check_changes_r2_to_r3_accepts_only_implementation_and_fidelity_rows(tmp_path, open_after):
    root = r2_changes_ready(tmp_path)
    assert r2_problems(root, "changes") == []
    assert run(root, "check", "--round", "R2", "--next", "R3", "--stage", "changes") == 0
    rows = {"design": ["CH-R2-02", "", "CHG-R2-P3-01", "[design] уточнено опис у P3-§1.2", "Відповідь на зауваження.",
                       "P3-§1.2", ""],
            "wording": ["CH-R2-02", "", "C-R2-P3.2-01", "[wording] уточнено формулювання", "Неоднозначно.",
                        "P3-§1.2", ""],
            "editorial": ["CH-R2-02", "", "", "[editorial] орфографія в P3-§1.2", "Виправлення.", "P3-§1.2", ""]}
    for tag, row in rows.items():
        write_rows(rev(root, "R2-to-R3.csv"), qual.REVISIONS_HEADER, [list(CH_R2_01), list(row)])
        ps = [p for p in r2_problems(root, "changes") if "CH-R2-02" in p]
        assert any("A-12" in p and "A-17" in p for p in ps), (tag, ps)
    # a [fidelity] row (code evidence) may version a carried item
    fid = ["CH-R2-02", "P3.2 -> P3.2v2", "", "[fidelity] опис у P3-§1.2 узгоджено з тим, як працює система",
           "Пасаж суперечить коду Project/explain.py.", "Project/explain.py; P3-§1.2", ""]
    fid_edits = {"revised": [{"parent_id": "P3.2", "item_id": "P3.2v2",
                              "text": "Пояснення рішення формується з тих самих записів, що й рішення.",
                              "change_note": "Уточнено опис після виправлення пасажу."}], "new": []}
    write_rows(rev(root, "R2-to-R3.csv"), qual.REVISIONS_HEADER, [list(CH_R2_01), list(fid)])
    write_r2_edits(root, fid_edits)
    assert r2_problems(root, "changes") == []
    # ... but never an item closed after R2
    closed = list(fid)
    closed[1] = "P3.1 -> P3.1v2"
    write_rows(rev(root, "R2-to-R3.csv"), qual.REVISIONS_HEADER, [list(CH_R2_01), closed])
    write_r2_edits(root, {"revised": [dict(fid_edits["revised"][0], parent_id="P3.1", item_id="P3.1v2")], "new": []})
    assert any("P3.1" in p and "A-17" in p for p in r2_problems(root, "changes"))
    # no new items in R3
    write_rows(rev(root, "R2-to-R3.csv"), qual.REVISIONS_HEADER, [list(CH_R2_01)])
    write_r2_edits(root, {"revised": [], "new": [dict(R2_EDITS["new"][0], item_id="P2.N2")]})
    assert any("P2.N2" in p and "A-10" in p for p in r2_problems(root, "changes"))


def r2_packet():
    files = {"00-instructions.md": "# Інструкція\n\n5. Пункти пакета, змінені після попереднього раунду, позначено.\n\n"
                                   "Зразок: {\"instrument_id\": \"R2-P05\", \"round\": \"R2\"}\n",
             "01-context.md": "# Контекст\n\nОпис системи.\n",
             "changes.md": "# Зміни після раунду 1\n\n- CH-R1-01 – 00-instructions.md: додано пункт.\n"}
    for k in ("P1", "P2", "P3", "P4", "P5", "P7"):
        files[f"{k}.md"] = (f"# {k}\n\n## 1. Що пропонується\n\n"
                            + "".join(f"- [{k}-§1.{j}] Пасаж {j} пропозиції {k}.\n" for j in range(1, 5)))
    return files


R3_CHANGES_MD = ("# Зміни після раунду 2\n\nУ цьому файлі перелічено всі зміни.\n\n"
                 "- CH-R2-01 – 00-instructions.md, крок 5 і зразок відповіді: номер раунду.\n")


def r3_packet(replace=()):
    files = r2_packet()
    files["00-instructions.md"] = ("# Інструкція\n\n5. Пункти пакета, змінені після раунду 1, позначено.\n\n"
                                   "Зразок: {\"instrument_id\": \"R3-P05\", \"round\": \"R3\"}\n")
    files["changes.md"] = R3_CHANGES_MD
    for name, old, new in replace:
        assert old in files[name]
        files[name] = files[name].replace(old, new)
    return files


def r2_freeze_ready(tmp_path, replace=()):
    """R2 records complete for the R3 freeze; needs the open_after fixture (next-bank --next R3)."""
    root = r2_changes_ready(tmp_path)
    d = root / "materials" / "delphi"
    for name, text in r2_packet().items():
        dcommon.write_text_lf(d / "R2" / "packet" / name, text)
    for name, text in r3_packet(replace).items():
        dcommon.write_text_lf(d / "R3" / "packet" / name, text)
    write_rows(rev(root, "R2-to-R3.csv"), qual.REVISIONS_HEADER, [CH_R2_01[:6] + ["inputs-freeze"]])
    write_rows(rev(root, "R2-dispositions.csv"), qual.DISPOSITIONS_HEADER,
               [r[:5] + ["Автор, 2026-12-01"] for r in R2_DISP])
    write_rows(analysis(root, "R2-risk-codes.csv"), qual.RISK_CODES_HEADER,
               [[e["id"], e["proposal"], f"{e['proposal']}-K01", "Автор, 2026-12-01"]
                for e in R2_POOL if e["kind"] == "RISK"])
    write_rows(analysis(root, "R2-risk-codebook.csv"), qual.CODEBOOK_HEADER,
               [["P1-K01", "Довіра: опис", ""], ["P3-K01", "Навантаження: опис", ""]])
    assert run(root, "codebook-lot", "--round", "R2") == 0
    assert run(root, "next-bank", "--round", "R2", "--next", "R3") == 0
    return root


def test_check_freeze_r2_to_r3_stimulus_rule_and_carried_items_cover_r3_items_only(tmp_path, open_after):
    root = r2_freeze_ready(tmp_path)
    assert r2_problems(root, "freeze") == []                        # closed items absent from R3: no problem
    assert run(root, "check", "--round", "R2", "--next", "R3", "--stage", "freeze") == 0
    # a material (unmapped) hunk in a passage cited only by a closed item: no new version is needed
    root2 = r2_freeze_ready(tmp_path / "b", replace=[("P3.md", "Пасаж 3 пропозиції P3.", "Інший зміст пасажу.")])
    ps = r2_problems(root2, "freeze")
    assert any("unmapped" in p and "P3-§1.3" in p for p in ps)
    assert not any("потрібна нова версія" in p for p in ps) and not any(p.startswith("P3.3") for p in ps)
    # the same in a passage cited by a carried item without a version
    root3 = r2_freeze_ready(tmp_path / "c", replace=[("P5.md", "Пасаж 1 пропозиції P5.", "Інший зміст пасажу.")])
    assert any(p.startswith("P5.1:") and "потрібна нова версія" in p for p in r2_problems(root3, "freeze"))
    # an R3 item whose text differs from R2
    out = root / "materials" / "delphi" / "R3" / "items-R3.json"
    nb = json.loads(out.read_text(encoding="utf-8"))
    nb["proposals"][2]["items"][0]["text"] = "Змінений текст перенесеного твердження."
    dcommon.write_text_lf(out, dcommon.dump_json(nb))
    ps = r2_problems(root, "freeze")
    assert any(p.startswith("P3.2:") and "відрізняється" in p for p in ps)
    assert not any(p.startswith(f"{c}:") for c in R2_CLOSED for p in ps)


def test_check_freeze_r2_to_r3_bank_equals_fresh_rebuild(tmp_path, open_after):
    root = r2_freeze_ready(tmp_path)
    out = root / "materials" / "delphi" / "R3" / "items-R3.json"
    nb = json.loads(out.read_text(encoding="utf-8"))
    nb["proposals"] = [p for p in nb["proposals"] if p["proposal_id"] != "P7"]       # the sentinel's block dropped
    dcommon.write_text_lf(out, dcommon.dump_json(nb))
    ps = r2_problems(root, "freeze")
    assert any("не збігається з повторною побудовою" in p for p in ps)
    assert any(p.startswith("P7.4:") for p in ps)
    # an item reordered by hand is caught by the rebuild as well
    assert run(root, "next-bank", "--round", "R2", "--next", "R3") == 0
    nb = json.loads(out.read_text(encoding="utf-8"))
    nb["proposals"][2]["items"].reverse()
    dcommon.write_text_lf(out, dcommon.dump_json(nb))
    assert any("не збігається з повторною побудовою" in p for p in r2_problems(root, "freeze"))


def test_skeletons_for_the_final_round_write_no_revision_csv(tmp_path, open_after):
    root = make_r2_records(tmp_path)
    d = root / "materials" / "delphi"
    assert run(root, "next-bank", "--round", "R2", "--next", "R3") == 0
    assert run(root, "skeletons", "--round", "R3", "--next", "R4") == 1
    assert run(root, "skeletons", "--round", "R2") == 1
    assert not list(d.rglob("*.csv"))
    assert run(root, "skeletons", "--round", "R3") == 0
    assert sorted(p.relative_to(d).as_posix() for p in d.rglob("*.csv")) == [
        "analysis/R3-risk-codebook.csv", "analysis/R3-risk-codes.csv",
        "revisions/R3-dispositions.csv", "revisions/R3-new-item-assignments.csv"]
    assert not list(d.rglob("R3-to-*"))
    assert read_csv(d / "revisions/R3-dispositions.csv")[0] == qual.DISPOSITIONS_HEADER


R3_POOL = [pe("C", "P1.2v2", 1, ["P01"], "R3"), pe("CHG", "P1", 1, ["P01", "P02"], "R3"),
           pe("CHG", "P3", 1, ["P03"], "R3"), pe("NEW", "P2", 1, ["P01", "P02"], "R3"),
           pe("NEW", "P3", 1, ["P04"], "R3"), pe("RISK", "P1", 1, ["P01"], "R3")]
R3_DISP = [["CHG-R3-P1-01", "P1", "прийнято частково", "Текст роботи: розділ 3.3, майбутня робота.", "", ""],
           ["CHG-R3-P3-01", "P3", "не прийнято", "Суперечить узгодженому опису.", "", ""]]


def make_r3_records(tmp_path):
    """Synthetic root after R3: the R2 fixture, R3/items-R3.json, the recorded R3 pool, R3-stats.json, dispositions
    and finalized new-item groups."""
    root = make_r2_records(tmp_path)
    d = root / "materials" / "delphi"
    dcommon.write_text_lf(d / "R3" / "items-R3.json", dcommon.dump_json(r3_bank()))
    dcommon.write_text_lf(d / "analysis" / "R3-comment-pool.json", dcommon.dump_json({"round": "R3", "entries": R3_POOL}))
    dcommon.write_text_lf(d / "analysis" / "R3-stats.json", dcommon.dump_json(item_status_stats(r3_bank(), {})))
    write_rows(rev(root, "R3-dispositions.csv"), qual.DISPOSITIONS_HEADER, [list(r) for r in R3_DISP])
    write_rows(rev(root, "R3-new-item-assignments.csv"), qual.ASSIGNMENTS_HEADER,
               [["NEW-R3-P2-01", "P2", "G-P2-01"], ["NEW-R3-P3-01", "P3", "G-P3-01"]])
    assert run(root, "groups", "--round", "R3") == 0
    assert run(root, "groups", "--round", "R3", "--finalize") == 0
    write_rows(analysis(root, "R3-risk-codes.csv"), qual.RISK_CODES_HEADER,
               [[e["id"], e["proposal"], f"{e['proposal']}-K01", ""] for e in R3_POOL if e["kind"] == "RISK"])
    write_rows(analysis(root, "R3-risk-codebook.csv"), qual.CODEBOOK_HEADER, [["P1-K01", "Довіра: опис", ""]])
    assert run(root, "codebook-lot", "--round", "R3") == 0
    return root


def test_check_and_digest_records_for_the_final_round_need_no_next_round(tmp_path, capsys):
    root = make_r3_records(tmp_path)
    g = groups_rows(root, "R3")
    assert g["G-P2-01"]["decision"] == "not_fielded" and g["G-P2-01"]["reason"] == qual.NOT_FIELDED_REASON["R3"]
    capsys.readouterr()
    assert run(root, "check", "--round", "R3", "--stage", "records") == 0
    assert "qual check: OK" in capsys.readouterr().out
    assert qual.check_problems(root, "R3", stage="records") == []
    for args in (("--stage", "changes"), ("--stage", "freeze"), ("--next", "R4", "--stage", "records")):
        assert run(root, "check", "--round", "R3", *args) == 1, args
    assert run(root, "check", "--round", "R2", "--stage", "records") == 1     # R2 is not final: --next needed
    # A-26: no change rows after the final round; adoptions are thesis-only
    bad = [list(r) for r in R3_DISP]
    bad[0][2], bad[0][4] = "прийнято", "CH-R3-01"
    write_rows(rev(root, "R3-dispositions.csv"), qual.DISPOSITIONS_HEADER, bad)
    assert any("CHG-R3-P1-01" in p and "A-26" in p for p in qual.check_problems(root, "R3", stage="records"))
    bad[0][2], bad[0][4], bad[0][3] = "прийнято частково", "", "Частково."
    write_rows(rev(root, "R3-dispositions.csv"), qual.DISPOSITIONS_HEADER, bad)
    assert any("CHG-R3-P1-01" in p and "A-26" in p for p in qual.check_problems(root, "R3", stage="records"))
    write_rows(rev(root, "R3-dispositions.csv"), qual.DISPOSITIONS_HEADER, [list(r) for r in R3_DISP])
    # the groups must be finalized: there is no later stage
    assert run(root, "groups", "--round", "R3") == 0
    assert any("G-P2-01" in p for p in qual.check_problems(root, "R3", stage="records"))
    assert run(root, "groups", "--round", "R3", "--finalize") == 0
    # digest: no change sections
    assert run(root, "digest", "--round", "R3", "--next", "R4") == 1
    assert run(root, "digest", "--round", "R3") == 0
    f = root / "materials" / "delphi" / "reviews" / "R3-qual-review.md"
    text = f.read_text(encoding="utf-8")
    assert "## Зміни" not in text and "Нові версії" not in text and "R3-to-" not in text
    for needle in ("CHG-R3-P1-01", "прийнято частково", "G-P2-01", "not_fielded"):
        assert needle in text
    assert not PANELIST_ID_RE.search(text)
    assert b"\r\n" not in f.read_bytes()


def test_worksheets_default_to_the_round_bank(tmp_path):
    root = make_r2_records(tmp_path, pool=False)
    assert run(root, "worksheets", "--round", "R2") == 0
    ws = root / "materials" / "delphi" / "analysis" / "R2-worksheets"
    assert sorted(f.name for f in ws.glob("*.md")) == ["P1.md", "P2.md", "P3.md", "P4.md", "P5.md", "P7.md"]
    p1, p2 = (ws / "P1.md").read_text(encoding="utf-8"), (ws / "P2.md").read_text(encoding="utf-8")
    assert "| P1.2v2 |" in p1 and "| P1.2 |" not in p1 and "| P2.N1 |" in p2
    # an explicit --bank still wins
    assert run(root, "--bank", "materials/delphi/bank/items.json", "worksheets", "--round", "R2") == 0
    assert "| P1.2 |" in (ws / "P1.md").read_text(encoding="utf-8")


# ------------------------------------------------------------------ review fixes (docs/state/review-delphi-r3-tooling.md)

FID_R2_ROW = ["CH-R2-02", "P3.2 -> P3.2v2", "", "[fidelity] опис у P3-§1.2 узгоджено з тим, як працює система",
              "Пасаж суперечить коду Project/explain.py.", "Project/explain.py; P3-§1.2", ""]
FID_R2_EDITS = {"revised": [{"parent_id": "P3.2", "item_id": "P3.2v2",
                             "text": "Пояснення рішення формується з тих самих записів, що й рішення.",
                             "change_note": "Уточнено опис після виправлення пасажу."}], "new": []}
IMPL_P4_ROW = ["CH-R2-02", "", "", "[implementation] переписано пасаж P4-§1.1", "Будь-що.", "P4-§1.1", ""]


def test_check_changes_r2_to_r3_implementation_row_only_for_instructions(tmp_path, open_after):
    """RV-01 (A-17; R3 change policy rule 1): the only [implementation] row is CH-R2-01 on 00-instructions.md."""
    root = r2_changes_ready(tmp_path)
    assert r2_problems(root, "changes") == []
    write_rows(rev(root, "R2-to-R3.csv"), qual.REVISIONS_HEADER, [list(CH_R2_01), list(IMPL_P4_ROW)])
    assert any("CH-R2-02" in p and "A-17" in p for p in r2_problems(root, "changes"))
    wide = list(CH_R2_01)
    wide[5] = "00-instructions.md; P3-§1.2"                     # CH-R2-01 may touch only the instructions file
    write_rows(rev(root, "R2-to-R3.csv"), qual.REVISIONS_HEADER, [wide])
    assert any("CH-R2-01" in p and "A-17" in p for p in r2_problems(root, "changes"))
    # ... and at the freeze stage
    root2 = r2_freeze_ready(tmp_path / "b", replace=[("P4.md", "Пасаж 1 пропозиції P4.", "Інший зміст пасажу.")])
    write_rows(rev(root2, "R2-to-R3.csv"), qual.REVISIONS_HEADER,
               [CH_R2_01[:6] + ["inputs-freeze"], IMPL_P4_ROW[:6] + ["inputs-freeze"]])
    dcommon.write_text_lf(root2 / "materials/delphi/R3/packet/changes.md",
                          R3_CHANGES_MD + "- CH-R2-02 – P4.md, [P4-§1.1]: переписано пасаж.\n")
    assert any("CH-R2-02" in p and "A-17" in p for p in r2_problems(root2, "freeze"))


def test_check_changes_r2_to_r3_disposition_cannot_cite_the_implementation_row(tmp_path, open_after):
    """RV-07 (A-17; R3 change policy rule 3): no «прийнято» after R2; change_ids may cite [fidelity] rows only."""
    root = r2_changes_ready(tmp_path)

    def disp_problems(disposition, change_ids, rationale="Уточнено опис у пропозиції."):
        rows = [list(r) for r in R2_DISP]
        rows[0][2:5] = [disposition, rationale, change_ids]
        write_rows(rev(root, "R2-dispositions.csv"), qual.DISPOSITIONS_HEADER, rows)
        return [p for p in r2_problems(root, "changes") if "CHG-R2-P1-01" in p]

    assert any("A-17" in p for p in disp_problems("прийнято", "CH-R2-01"))
    assert any("A-17" in p for p in disp_problems("прийнято частково", "CH-R2-01"))
    write_rows(rev(root, "R2-to-R3.csv"), qual.REVISIONS_HEADER, [list(CH_R2_01), list(FID_R2_ROW)])
    write_r2_edits(root, FID_R2_EDITS)
    assert disp_problems("прийнято частково", "CH-R2-02") == []
    assert any("A-17" in p for p in disp_problems("прийнято", "CH-R2-02"))
    assert disp_problems("прийнято частково", "", "Текст роботи: розділ 3.3, обмеження.") == []


def test_final_round_records_require_risk_codes_and_codebook_examples(tmp_path):
    """RV-06 (A-25): the final round's only stage checks what the freeze stage checks for R1 and R2."""
    root = make_r3_records(tmp_path)
    assert qual.check_problems(root, "R3", stage="records") == []
    codes_f, book_f = analysis(root, "R3-risk-codes.csv"), analysis(root, "R3-risk-codebook.csv")
    write_rows(codes_f, qual.RISK_CODES_HEADER, [["RISK-R3-P1-01", "P1", "", ""]])
    assert any("RISK-R3-P1-01" in p for p in qual.check_problems(root, "R3", stage="records"))
    write_rows(codes_f, qual.RISK_CODES_HEADER, [["RISK-R3-P1-01", "P1", "P1-K01", ""]])
    write_rows(book_f, qual.CODEBOOK_HEADER, [["P1-K01", "Довіра: опис", ""]])
    assert any("P1-K01" in p and "example_id" in p for p in qual.check_problems(root, "R3", stage="records"))
    book_f.unlink()
    assert any(book_f.name in p for p in qual.check_problems(root, "R3", stage="records"))
    codes_f.unlink()
    assert any(codes_f.name in p for p in qual.check_problems(root, "R3", stage="records"))


def test_final_round_disposition_with_change_ids_reported_once(tmp_path):
    """RV-03: «не прийнято» with change IDs in the final round gives one problem (the A-26 one)."""
    root = make_r3_records(tmp_path)
    rows = [list(r) for r in R3_DISP]
    rows[1][4] = "CH-R3-01"
    write_rows(rev(root, "R3-dispositions.csv"), qual.DISPOSITIONS_HEADER, rows)
    ps = [p for p in qual.check_problems(root, "R3", stage="records") if "CHG-R3-P3-01" in p]
    assert len(ps) == 1 and "A-26" in ps[0], ps
