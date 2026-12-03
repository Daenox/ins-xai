"""Checks of the round-3 deliverables of Track A (plan docs/plans/2026-12-01-delphi-r3.md, Task 3; A-15...A-21).

Every test reads the real files under materials/delphi/ and is SKIPPED until the files it needs exist (they are built
in Tasks 8 and 10). Once R3 inputs are frozen, every test here must pass. The guard test is synthetic and always runs.
qual.build_next_bank (R3 mode, plan Task 1) is imported and called only inside a test that is skipped until the R3
bank exists, so this module never fails at import or collection.
"""
import csv
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "delphi"))

import analyze as AN  # noqa: E402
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
R2 = DEL / "R2"
R3 = DEL / "R3"
BANK2 = R2 / "items-R2.json"
BANK3 = R3 / "items-R3.json"
VIEWS = DEL / "analysis" / "R3-feedback-views.json"
POOL = DEL / "analysis" / "R2-comment-pool.json"
STATS2 = DEL / "analysis" / "R2-stats.json"
REVS = DEL / "revisions" / "R2-to-R3.csv"
MAP3 = R3 / "packet-map-R3.csv"
BUDGET = 90000
PANEL = dcommon.PANELISTS
# §0.1 of the plan / run log: the 13 items open after R2 (author decision D31: run R3)
D31_OPEN = frozenset({"P1.N1", "P1.N2", "P2.N1", "P3.N1", "P3.N2", "P4.N1", "P5.N1", "P7.N1",
                      "P4.6v2", "P5.7v2", "P6.3v2", "P2.6", "P6.4"})
PANELIST_ID_RE = re.compile(r"(?<![A-Za-z0-9.])(?:[PР](?:0[1-9]|1[0-2])|PL[12])(?![0-9])")
STATUS_WORDS = ("consensus", "консенсус", "rejection", "status", "share_agree", "stable", "persona", "tier",
                "haiku", "sonnet", "opus")
MAP_RE = re.compile(r"^\s*(P[1-7]\.[A-Za-z0-9.]+)\s*->\s*(P[1-7]\.[A-Za-z0-9.]+)\s*$")


def need(*paths):
    missing = [str(Path(p).relative_to(ROOT)) for p in paths if not Path(p).exists()]
    if missing:
        pytest.skip("R3 deliverable not built yet: " + ", ".join(missing))


def _j(p):
    return json.loads(Path(p).read_bytes().decode("utf-8"))


def _items(bank):
    return {it["item_id"]: it for p in bank["proposals"] for it in p.get("items", [])}


def _sentinels():
    return {s["item_id"] for s in _j(KEY)["sentinels"]}


def _rows(csv_path):
    with open(csv_path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def _version_map():
    """{parent: version} from the item column of revisions/R2-to-R3.csv (A-17: fidelity rows only)."""
    out = {}
    for r in _rows(REVS):
        for part in (r.get("item") or "").split(";"):
            m = MAP_RE.match(part)
            if m:
                out[m.group(1)] = m.group(2)
    return out


def _instrument_files(pid):
    return _j(R3 / "seeds.json")[pid]["files"]


def _prev():
    return FB.load_previous_responses(R2, PANEL)


# ------------------------------------------------------------------ bank

def test_r3_bank_holds_the_r2_open_items_and_the_sentinels_only():
    need(BANK3, BANK2, KEY, REVS, R2 / "responses")
    import qual
    assert set(AN.open_after(ROOT, "R2")) == D31_OPEN
    b2, b3 = _j(BANK2), _j(BANK3)
    versions = _version_map()
    expected = {versions.get(i, i) for i in D31_OPEN} | _sentinels()
    assert set(_items(b3)) == expected and len(expected) == 16
    assert BI.check_bank(b3) == []
    assert b3["bank_version"] == "R3" and b3["master_seed"] == b2["master_seed"]
    assert all(p.get("track", "A") == "A" for p in b3["proposals"])
    for p3 in b3["proposals"]:                                       # A-15: R2 bank order
        p2 = next(p for p in b2["proposals"] if p["proposal_id"] == p3["proposal_id"])
        kept = [versions.get(it["item_id"], it["item_id"]) for it in p2["items"]
                if versions.get(it["item_id"], it["item_id"]) in expected]
        assert [it["item_id"] for it in p3["items"]] == kept, p3["proposal_id"]
    rebuilt = qual.build_next_bank(b2, qual.load_edits(ROOT, "R2", "R3"), "R3",
                                   carried=AN.open_after(ROOT, "R2"), sentinels=_sentinels())
    assert dcommon.dump_json(rebuilt) == dcommon.dump_json(b3)


def test_r3_items_equal_r2_items_except_origin_and_change_note():
    need(BANK3, BANK2, REVS)
    old, new = _items(_j(BANK2)), _items(_j(BANK3))
    versions = _version_map()
    children = {v: p for p, v in versions.items()}
    for iid, it in new.items():
        if iid in children:                                           # A-17: a fidelity row versions the item
            parent = children[iid]
            assert parent in D31_OPEN and parent not in new and iid not in old
            assert it["origin"] == "revised" and it["parent_id"] == parent and it["change_note"], iid
            continue
        assert iid in old, f"{iid}: not an R2 item and not mapped in {REVS.name}"
        assert it == dict(old[iid], origin="initial", change_note=None), iid
    assert not [iid for iid, it in new.items() if it["origin"] == "new"]   # A-10: no new items in R3


# ------------------------------------------------------------------ feedback views and instruments

def test_r3_key_cannot_change_any_r3_instrument():
    need(BANK3, KEY, VIEWS, R2 / "responses")
    bank = _j(BANK3)
    merged = B.merge_key(bank, _j(KEY))
    prev = _prev()
    pub_fb = FB.build_feedback(prev, bank, "R2", "R3", bank["master_seed"], PANEL, BUDGET)["panelists"]
    mer_fb = FB.build_feedback(prev, merged, "R2", "R3", bank["master_seed"], PANEL, BUDGET)["panelists"]
    assert dcommon.dump_json(pub_fb) == dcommon.dump_json(mer_fb)
    views = _j(VIEWS)
    for pid in PANEL:
        a = dcommon.dump_json(BI.build_instrument(bank, "R3", pid, views[pid])["instrument"])
        b = dcommon.dump_json(BI.build_instrument(merged, "R3", pid, views[pid])["instrument"])
        assert a == b, pid
        assert '"sentinel"' not in a and '"flaw_kind"' not in a


def test_r3_instruments_rebuild_byte_identically(tmp_path):
    need(BANK3, VIEWS, R3 / "instruments", R3 / "seeds.json")
    out = tmp_path / "R3" / "instruments"
    BI.build_round(_j(BANK3), "R3", out, PANEL, _j(VIEWS))
    built = sorted(f.name for f in out.iterdir())
    frozen = sorted(f.name for f in (R3 / "instruments").iterdir() if f.is_file())
    assert built == frozen
    for name in built:
        assert (out / name).read_bytes() == (R3 / "instruments" / name).read_bytes(), name
    assert (tmp_path / "R3" / "seeds.json").read_bytes() == (R3 / "seeds.json").read_bytes()


def test_r3_feedback_views_rebuild_from_r2_responses():
    need(BANK3, VIEWS, POOL, R2 / "responses")
    bank = _j(BANK3)
    res = FB.build_feedback(_prev(), bank, "R2", "R3", bank["master_seed"], PANEL, BUDGET)
    assert dcommon.dump_json(res["panelists"]).encode("utf-8") == VIEWS.read_bytes()
    assert dcommon.dump_json(res["pool"]).encode("utf-8") == POOL.read_bytes()


def test_r3_feedback_uses_each_items_own_r2_ratings():
    """Review focus 2: an N or vN item carried as "initial" shows its own R2 statistics, never its parent's or nothing."""
    need(BANK3, VIEWS, STATS2)
    stats2 = _j(STATS2)
    views = _j(VIEWS)
    for p in _j(BANK3)["proposals"]:
        for it in p["items"]:
            iid = it["item_id"]
            source = it["parent_id"] if it["origin"] == "revised" else iid      # a fidelity version shows its parent
            ref = stats2["items"].get(source) or stats2["sentinels"].get(source)
            assert ref is not None, f"{iid}: {source} has no R2 statistics"
            for pid in PANEL:
                v = views[pid]["proposals"][p["proposal_id"]]["items"][iid]
                assert v["feedback"] is not None and v["own_previous"] is not None, (pid, iid)
                assert v["feedback"]["stats"]["counts"] == ref["counts"], (pid, iid)
                assert v["feedback"]["stats"]["n"] == ref["n"], (pid, iid)


def _keys(obj):
    """Every dictionary key of a JSON value (status labels would be keys or fixed values, not participant text)."""
    if isinstance(obj, dict):
        return [k for k in obj] + [x for v in obj.values() for x in _keys(v)]
    if isinstance(obj, list):
        return [x for v in obj for x in _keys(v)]
    return []


def test_r3_budget_respected_and_no_status_labels():
    need(BANK3, VIEWS, R2 / "responses")
    bank = _j(BANK3)
    res = FB.build_feedback(_prev(), bank, "R2", "R3", bank["master_seed"], PANEL, BUDGET)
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
    for inst in (R3 / "instruments").glob("*.json") if (R3 / "instruments").exists() else []:
        text = inst.read_text(encoding="utf-8").casefold()
        assert '"status"' not in text and '"consensus"' not in text and "share_agree" not in text, inst.name


# ------------------------------------------------------------------ packet

def test_r3_packet_matches_recorded_hashes():
    need(R3 / "packet", R3 / "packet-hashes.json")
    rec = _j(R3 / "packet-hashes.json")
    files, digest = RR.hash_packet(R3 / "packet")
    assert rec["round"] == "R3" and files == rec["files"] and digest == rec["packet_sha256"]


def test_r3_packet_lints_clean_and_diff_maps_every_hunk():
    """Review focus 4 / A-21: with the key only the two by-construction sentinel codes are accepted."""
    need(R3 / "packet", BANK3, KEY, REVS, R2 / "packet")
    bank = _j(BANK3)
    findings, total = L.lint_packet_dir(R3 / "packet", bank, "A")
    assert [f for f in findings if f.level == "error"] == []
    keyed, _ = L.lint_packet_dir(R3 / "packet", bank, "A", key=_j(KEY))
    assert {f.code for f in keyed if f.level == "error"} <= {"sentinel-position", "sentinel-length"}
    assert total <= L.CAP_TRACK_A
    d = B.diff_packets(R2 / "packet", R3 / "packet", REVS, bank)
    assert d["unmapped"] == []
    assert d["changes_md_missing"] == [] and d["changes_md_unknown"] == []
    assert (R3 / "packet" / "changes.md").exists()


def _files_named(affected):
    """Packet file names a revisions row names in its `affected` cell: a file name, or an anchor of a file
    (`P3-§1.2`, `P4-table`, `01-context.md#2`)."""
    out = set()
    for tok in (t.strip() for t in (affected or "").split(";")):
        m = re.match(r"^(P[1-7])-", tok)
        if m:
            out.add(f"{m.group(1)}.md")
        elif re.match(r"^[0-9A-Za-z-]+\.md(#.*)?$", tok):
            out.add(tok.split("#")[0])
    return out


def _excused_files(rows):
    """Packet files a revisions table allows to differ between the R2 and R3 packets: only files named by [fidelity]
    rows (A-17; review RV-05). CH-R2-01 [implementation] changes 00-instructions.md, which is not checked here."""
    fidelity = [r for r in rows if (r.get("change") or "").lstrip().startswith("[fidelity]")]
    return set().union(*[_files_named(r.get("affected")) for r in fidelity] or [set()])


def test_only_fidelity_rows_excuse_a_change_to_proposal_or_context_files():
    """RV-05 (synthetic, always runs): under A-17 only a [fidelity] row may change P*.md or 01-context.md."""
    rows = [{"change_id": "CH-R2-01", "change": "[implementation] 00-instructions.md: …", "affected": "00-instructions.md"},
            {"change_id": "CH-R2-02", "change": "[implementation] P3: …", "affected": "P3-§1.2"},
            {"change_id": "CH-R2-03", "change": "[design] P4: …", "affected": "P4.md; P4-table"},
            {"change_id": "CH-R2-04", "change": "[wording] 01-context.md: …", "affected": "01-context.md#2"},
            {"change_id": "CH-R2-05", "change": "[fidelity] P5: …", "affected": "docs/specs/xai-design.md#5.7; P5-§2"},
            {"change_id": "CH-R2-06", "change": " [fidelity] context: …", "affected": "01-context.md#1"}]
    guarded = {f"P{k}.md" for k in range(1, 8)} | {"01-context.md"}
    assert _excused_files(rows) & guarded == {"P5.md", "01-context.md"}
    assert _excused_files(rows[:4]) & guarded == set()                  # implementation, design, wording excuse nothing


def test_r3_proposal_files_and_context_are_unchanged_except_mapped_changes():
    need(R2 / "packet", R3 / "packet", REVS)
    named = _excused_files(_rows(REVS))
    for name in [f"P{k}.md" for k in range(1, 8)] + ["01-context.md"]:
        a, b = R2 / "packet" / name, R3 / "packet" / name
        assert b.exists(), name
        if name not in named:
            assert a.read_bytes() == b.read_bytes(), f"{name} changed without a row in {REVS.name}"


def _fenced_json(text):
    return [m.group(1) for m in re.finditer(r"```json\n(.*?)```", text, re.S)]


def test_r3_instruction_sample_validates_against_an_r3_instrument():
    """Review focus 3: a panelist who copies the sample gets R3 IDs that validate against a real R3 instrument."""
    need(R3 / "packet" / "00-instructions.md", R3 / "instruments", BANK3, BANK2, A1_BANK)
    text = (R3 / "packet" / "00-instructions.md").read_text(encoding="utf-8")
    sample = json.loads(_fenced_json(text)[0])
    assert sample["round"] == "R3" and sample["instrument_id"] == "R3-P05"
    real = set(_items(_j(BANK3))) | set(_items(_j(BANK2))) | set(_items(_j(A1_BANK)))
    assert not {r["item_id"] for r in sample["ratings"]} & real
    for ph in L.REQUIRED_PHRASES:
        assert ph in text
    assert "після раунду 1, позначено" in text                         # A-19 (1)
    parts = V.load_instruments(R3, "P05")
    assert all(V.validate_instrument(p) == [] for p in parts)
    rating, prop = sample["ratings"][0], sample["proposals"][0]
    resp = {"schema_version": sample["schema_version"], "instrument_id": parts[0]["instrument_id"],
            "round": parts[0]["round"], "panelist_id": parts[0]["panelist_id"],
            "ratings": [dict(rating, item_id=it["item_id"]) for p in parts for pr in p["proposals"]
                        for it in pr["items"]],
            "proposals": [dict(prop, proposal_id=pr["proposal_id"]) for p in parts for pr in p["proposals"]]}
    res = V.validate_response(resp, parts)
    assert res.errors == [] and res.warnings == []


def test_r3_packet_map_covers_every_section1_anchor():
    need(MAP3, R3 / "packet")
    rows = _rows(MAP3)
    assert rows and all(r["spec_commit"] and r["spec_file"] and r["spec_section"] for r in rows)
    mapped = {r["anchor"] for r in rows}
    for f in sorted((R3 / "packet").glob("P[1-7].md")):
        for a in L.proposal_anchors(f.read_text(encoding="utf-8")):
            assert a in mapped, a


# ------------------------------------------------------------------ guard and prompts

def test_guard_denies_panelists_r3_bank_views_and_analysis(tmp_path):
    """Synthetic project with ACTIVE_ROUND = R3: the panelist allowlist excludes the R3 bank, seeds, hashes, map,
    prompts, feedback views, the R2 pool, statistics, worksheets and revision records, the key, earlier responses and
    other panelists' parts, and still allows the R3 packet and the panelist's own instrument part."""
    root = tmp_path / "proj"
    d = root / "materials" / "delphi"
    allowed = ["R3/packet/changes.md", "R3/packet/00-instructions.md", "R3/instruments/P03.part1.json"]
    denied = ["R3/items-R3.json", "R3/seeds.json", "R3/packet-hashes.json", "R3/packet-map-R3.csv", "R3/prompts/P03.txt",
              "analysis/R3-feedback-views.json", "analysis/R2-comment-pool.json", "analysis/R2-stats.json",
              "analysis/R2-worksheets/P3.md", "revisions/R2-to-R3.csv", "revisions/R2-dispositions.csv",
              "reviews/R2-qual-review.md", "bank/sentinels.private.json", "R2/responses/P03.json",
              "R3/instruments/P04.part1.json"]
    for rel in allowed + denied:
        dcommon.write_text_lf(d / rel, "x")
    (d / "ACTIVE_ROUND").write_text("R3", encoding="utf-8")
    for rel in denied:
        allow, reason, _ = G.check_access("Read", str(d / rel), root, "R3", "P03")
        assert not allow, (rel, reason)
    for rel in allowed:
        allow, reason, _ = G.check_access("Read", str(d / rel), root, "R3", "P03")
        assert allow, (rel, reason)


def test_r3_prompts_list_every_instrument_part_with_absolute_paths():
    need(R3 / "prompts", R3 / "seeds.json")
    root = BP._norm_root(dcommon.REPO_ROOT)
    assert Path(root).is_absolute()
    for pid in PANEL:
        f = R3 / "prompts" / f"{pid}.txt"
        need(f)
        text = f.read_bytes().decode("utf-8")
        assert text.startswith(f"Ідентифікатор учасника: {pid}. Раунд: 3."), pid
        parts = _instrument_files(pid)
        for name in parts:
            assert f"{root}/materials/delphi/R3/instruments/{name}" in text, (pid, name)
        assert f"{root}/materials/delphi/R3/packet/00-instructions.md" in text
        assert f"{root}/materials/delphi/R3/responses/{pid}.json" in text
        assert "./materials" not in text
        persona = (DEL / "personas" / f"{pid}.md").read_bytes().decode("utf-8-sig")
        assert text == BP.render_prompt(pid, "R3", persona, root, parts), pid
