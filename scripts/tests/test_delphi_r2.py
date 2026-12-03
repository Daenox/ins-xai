"""Checks of the round-2 deliverables of Track A (plan docs/plans/2026-11-30-delphi-r2.md, Task 4 deliverable 4).

Every test reads the real files under materials/delphi/ and is SKIPPED until the files it needs exist (they are built
in Tasks 10 and 12). Once R2 inputs are frozen, every test here must pass. The guard test is synthetic and always runs.
"""
import csv
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "delphi"))

import build_instrument as BI  # noqa: E402
import build_packet as B  # noqa: E402
import build_prompts as BP  # noqa: E402
import dcommon  # noqa: E402
import feedback as FB  # noqa: E402
import lint_packet as L  # noqa: E402
import panelist_guard as G  # noqa: E402
import record_round as RR  # noqa: E402
import validate as V  # noqa: E402

DEL = ROOT / "materials" / "delphi"
A1_BANK = DEL / "bank" / "items.json"
KEY = DEL / "bank" / "sentinels.private.json"
R1 = DEL / "R1"
R2 = DEL / "R2"
BANK2 = R2 / "items-R2.json"
VIEWS = DEL / "analysis" / "R2-feedback-views.json"
POOL = DEL / "analysis" / "R1-comment-pool.json"
REVS = DEL / "revisions" / "R1-to-R2.csv"
MAP2 = R2 / "packet-map-R2.csv"
BUDGET = 90000
PANEL = dcommon.PANELISTS
PANELIST_ID_RE = re.compile(r"(?<![A-Za-z0-9.])(?:[PР](?:0[1-9]|1[0-2])|PL[12])(?![0-9])")
STATUS_WORDS = ("consensus", "консенсус", "rejection", "status", "share_agree", "stable", "persona", "tier",
                "haiku", "sonnet", "opus")


def need(*paths):
    missing = [str(Path(p).relative_to(ROOT)) for p in paths if not Path(p).exists()]
    if missing:
        pytest.skip("R2 deliverable not built yet: " + ", ".join(missing))


def _j(p):
    return json.loads(Path(p).read_bytes().decode("utf-8"))


def _items(bank):
    return {it["item_id"]: it for p in bank["proposals"] for it in p.get("items", [])}


def _sentinels():
    return {s["item_id"] for s in _j(KEY)["sentinels"]}


def _instrument_files(pid):
    seeds = _j(R2 / "seeds.json")
    return seeds[pid]["files"]


# ------------------------------------------------------------------ bank

def test_r2_bank_valid_track_a_only_sentinels_and_carried_items_unchanged():
    need(BANK2, A1_BANK, KEY)
    a1, b2 = _j(A1_BANK), _j(BANK2)
    assert BI.check_bank(b2) == []
    assert b2["bank_version"] == "R2" and b2["master_seed"] == a1["master_seed"]
    assert all(p.get("track", "A") == "A" for p in b2["proposals"])
    assert {p["proposal_id"] for p in b2["proposals"]} == {p["proposal_id"] for p in a1["proposals"]
                                                          if p.get("track") == "A"}
    old, new = _items({"proposals": [p for p in a1["proposals"] if p.get("track") == "A"]}), _items(b2)
    children = {it["parent_id"]: it for it in new.values() if it["origin"] == "revised"}
    for iid, it in old.items():
        if iid in children:
            assert iid not in new, f"{iid}: parent and its new version both fielded"
            child = children[iid]
            assert re.fullmatch(re.escape(iid) + r"v2", child["item_id"]) and child["change_note"]
        else:
            assert new.get(iid) == it, f"{iid}: carried item differs from A1"
    for s in _sentinels():
        assert new.get(s) == old[s], f"{s}: sentinel changed"
        assert s not in children
    for it in new.values():
        if it["origin"] == "new":
            assert re.fullmatch(r"P[1-7]\.N[1-9]", it["item_id"]) and it["parent_id"] is None
            assert it["packet_refs"]
    assert sum(1 for it in new.values() if it["origin"] == "new") <= 8


def test_r2_items_have_claims_and_spec_ids():
    need(BANK2)
    for iid, it in _items(_j(BANK2)).items():
        assert isinstance(it.get("claims"), list) and isinstance(it.get("spec_ids"), list), iid
        if it["origin"] in ("revised", "new"):
            assert it["claims"] and it["spec_ids"], iid


# ------------------------------------------------------------------ feedback views and instruments

def _prev():
    return FB.load_previous_responses(R1, PANEL)


def test_r2_key_cannot_change_any_r2_instrument():
    need(BANK2, KEY, VIEWS, R1 / "responses")
    bank = _j(BANK2)
    merged = B.merge_key(bank, _j(KEY))
    prev = _prev()
    pub_fb = FB.build_feedback(prev, bank, "R1", "R2", bank["master_seed"], PANEL, BUDGET)["panelists"]
    mer_fb = FB.build_feedback(prev, merged, "R1", "R2", bank["master_seed"], PANEL, BUDGET)["panelists"]
    assert dcommon.dump_json(pub_fb) == dcommon.dump_json(mer_fb)
    views = _j(VIEWS)
    for pid in PANEL:
        a = dcommon.dump_json(BI.build_instrument(bank, "R2", pid, views[pid])["instrument"])
        b = dcommon.dump_json(BI.build_instrument(merged, "R2", pid, views[pid])["instrument"])
        assert a == b, pid
        assert '"sentinel"' not in a and '"flaw_kind"' not in a


def test_r2_instruments_rebuild_byte_identically(tmp_path):
    need(BANK2, VIEWS, R2 / "instruments", R2 / "seeds.json")
    out = tmp_path / "R2" / "instruments"
    BI.build_round(_j(BANK2), "R2", out, PANEL, _j(VIEWS))
    built = sorted(f.name for f in out.iterdir())
    frozen = sorted(f.name for f in (R2 / "instruments").iterdir() if f.is_file())
    assert built == frozen
    for name in built:
        assert (out / name).read_bytes() == (R2 / "instruments" / name).read_bytes(), name
    assert (tmp_path / "R2" / "seeds.json").read_bytes() == (R2 / "seeds.json").read_bytes()


def test_r2_feedback_views_rebuild_from_r1_responses():
    need(BANK2, VIEWS, POOL, R1 / "responses")
    bank = _j(BANK2)
    res = FB.build_feedback(_prev(), bank, "R1", "R2", bank["master_seed"], PANEL, BUDGET)
    assert dcommon.dump_json(res["panelists"]).encode("utf-8") == VIEWS.read_bytes()
    assert dcommon.dump_json(res["pool"]).encode("utf-8") == POOL.read_bytes()


def test_r2_budget_respected_and_no_status_labels():
    need(BANK2, VIEWS, R1 / "responses")
    bank = _j(BANK2)
    res = FB.build_feedback(_prev(), bank, "R1", "R2", bank["master_seed"], PANEL, BUDGET)
    for pid, meta in res["meta"].items():
        assert meta["total_chars"] <= BUDGET, (pid, meta)
    views = _j(VIEWS)
    for pid, v in views.items():
        for prop in v["proposals"].values():
            shown = list((prop.get("panel_risks") or {}).get("shown") or [])
            for it in prop["items"].values():
                fbk = it.get("feedback")
                if fbk:
                    assert set(fbk) == {"stats", "comments"}
                    assert set(fbk["stats"]) == {"n", "median", "q1", "q3", "iqr", "counts"}
                    shown += fbk["comments"]["shown"]
            for c in shown:
                assert not PANELIST_ID_RE.search(c["text"]), (pid, c["id"])
        keys_text = json.dumps(_keys(v), ensure_ascii=False).casefold()
        for w in STATUS_WORDS:
            assert w not in keys_text, (pid, w)
    for inst in (R2 / "instruments").glob("*.json") if (R2 / "instruments").exists() else []:
        text = inst.read_text(encoding="utf-8").casefold()
        assert '"status"' not in text and '"consensus"' not in text and "share_agree" not in text, inst.name


def _keys(obj):
    """Every dictionary key of a JSON value (status labels would be keys or fixed values, not participant text)."""
    if isinstance(obj, dict):
        return [k for k in obj] + [x for v in obj.values() for x in _keys(v)]
    if isinstance(obj, list):
        return [x for v in obj for x in _keys(v)]
    return []


# ------------------------------------------------------------------ packet

def test_r2_packet_matches_recorded_hashes():
    need(R2 / "packet", R2 / "packet-hashes.json")
    rec = _j(R2 / "packet-hashes.json")
    files, digest = RR.hash_packet(R2 / "packet")
    assert rec["round"] == "R2" and files == rec["files"] and digest == rec["packet_sha256"]


def test_r2_packet_lints_clean_and_diff_maps_every_hunk():
    need(R2 / "packet", BANK2, KEY, REVS, R1 / "packet")
    bank = _j(BANK2)
    findings, total = L.lint_packet_dir(R2 / "packet", bank, "A", key=_j(KEY))
    assert [f for f in findings if f.level == "error"] == []
    assert total <= L.CAP_TRACK_A
    d = B.diff_packets(R1 / "packet", R2 / "packet", REVS, bank)
    assert d["unmapped"] == []
    assert d["changes_md_missing"] == [] and d["changes_md_unknown"] == []
    assert (R2 / "packet" / "changes.md").exists()


def _fenced_json(text):
    return [m.group(1) for m in re.finditer(r"```json\n(.*?)```", text, re.S)]


def test_r2_instruction_sample_validates_against_an_r2_instrument():
    need(R2 / "packet" / "00-instructions.md", R2 / "instruments", BANK2)
    text = (R2 / "packet" / "00-instructions.md").read_text(encoding="utf-8")
    sample = json.loads(_fenced_json(text)[0])
    assert sample["round"] == "R2" and sample["instrument_id"] == "R2-P05"
    real = set(_items(_j(BANK2)))
    assert not {r["item_id"] for r in sample["ratings"]} & real
    for ph in L.REQUIRED_PHRASES:
        assert ph in text
    parts = V.load_instruments(R2, "P05")
    assert all(V.validate_instrument(p) == [] for p in parts)
    rating, prop = sample["ratings"][0], sample["proposals"][0]
    resp = {"schema_version": sample["schema_version"], "instrument_id": parts[0]["instrument_id"],
            "round": parts[0]["round"], "panelist_id": parts[0]["panelist_id"],
            "ratings": [dict(rating, item_id=it["item_id"]) for p in parts for pr in p["proposals"]
                        for it in pr["items"]],
            "proposals": [dict(prop, proposal_id=pr["proposal_id"]) for p in parts for pr in p["proposals"]]}
    res = V.validate_response(resp, parts)
    assert res.errors == [] and res.warnings == []


def test_r2_packet_map_covers_every_section1_anchor():
    need(MAP2, R2 / "packet")
    with open(MAP2, encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    assert rows and all(r["spec_commit"] and r["spec_file"] and r["spec_section"] for r in rows)
    mapped = {r["anchor"] for r in rows}
    for f in sorted((R2 / "packet").glob("P[1-7].md")):
        for a in L.proposal_anchors(f.read_text(encoding="utf-8")):
            assert a in mapped, a


# ------------------------------------------------------------------ guard and prompts

def test_guard_denies_panelists_r2_bank_views_and_analysis(tmp_path):
    """Synthetic project with ACTIVE_ROUND = R2: the panelist allowlist excludes the R2 bank, seeds, hashes,
    feedback views, the pool and the revision records, and still allows the R2 packet and own instrument parts."""
    root = tmp_path / "proj"
    d = root / "materials" / "delphi"
    files = ["R2/items-R2.json", "R2/seeds.json", "R2/packet-hashes.json", "R2/packet-map-R2.csv",
             "R2/packet/changes.md", "R2/packet/00-instructions.md", "R2/instruments/P03.part1.json",
             "R2/instruments/P04.part1.json", "R2/prompts/P03.txt", "analysis/R2-feedback-views.json",
             "analysis/R1-comment-pool.json", "analysis/R1-stats.json", "analysis/R1-worksheets/P3.md",
             "revisions/R1-to-R2.csv", "revisions/R1-to-R2-items.json", "revisions/R1-dispositions.csv",
             "reviews/R1-qual-review.md", "bank/sentinels.private.json", "R1/responses/P03.json"]
    for rel in files:
        dcommon.write_text_lf(d / rel, "x")
    (d / "ACTIVE_ROUND").write_text("R2", encoding="utf-8")
    deny = [f for f in files if f not in ("R2/packet/changes.md", "R2/packet/00-instructions.md",
                                          "R2/instruments/P03.part1.json")]
    for rel in deny:
        allow, reason, _ = G.check_access("Read", str(d / rel), root, "R2", "P03")
        assert not allow, (rel, reason)
    for rel in ("R2/packet/changes.md", "R2/packet/00-instructions.md", "R2/instruments/P03.part1.json"):
        allow, reason, _ = G.check_access("Read", str(d / rel), root, "R2", "P03")
        assert allow, (rel, reason)


def test_r2_prompts_list_every_instrument_part_with_absolute_paths():
    need(R2 / "prompts", R2 / "seeds.json")
    root = BP._norm_root(dcommon.REPO_ROOT)
    assert Path(root).is_absolute()
    for pid in PANEL:
        f = R2 / "prompts" / f"{pid}.txt"
        need(f)
        text = f.read_bytes().decode("utf-8")
        parts = _instrument_files(pid)
        for name in parts:
            assert f"{root}/materials/delphi/R2/instruments/{name}" in text, (pid, name)
        assert f"{root}/materials/delphi/R2/packet/00-instructions.md" in text
        assert f"{root}/materials/delphi/R2/responses/{pid}.json" in text
        assert "./materials" not in text
        persona = (DEL / "personas" / f"{pid}.md").read_bytes().decode("utf-8-sig")
        assert text == BP.render_prompt(pid, "R2", persona, root, parts), pid
