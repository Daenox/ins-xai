"""Tests for scripts/delphi/report_tex.py (stub): TeX macros from the analysis JSON (protocol 15)."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "delphi"))
sys.path.insert(0, str(ROOT / "scripts" / "tests"))

import analyze as an  # noqa: E402
import report_tex as rt  # noqa: E402
import test_delphi_analyze as ta  # noqa: E402


@pytest.fixture(scope="module")
def result():
    return an.analyze_track({"R1": ta.make_round(ta.R1_VEC), "R2": ta.make_round(ta.R2_VEC)}, ta.META, "A")


def test_decimal_comma_and_escaping():
    assert rt.fmt(0.5) == "0{,}50" and rt.fmt(12) == "12" and rt.fmt(None) == "н/д" and rt.fmt(1 / 12, 3) == "0{,}083"


def test_macros_for_the_fixture_study(result):
    tex = rt.render(result)
    assert tex.startswith("% ЗГЕНЕРОВАНО")
    assert r"\newcommand{\delphiAnalysisATrackRoundOneNValid}{12}" in tex
    assert r"\newcommand{\delphiAnalysisATrackRoundOneConsensus}{3}" in tex        # P1.1, P2.1, P2.2
    assert r"\newcommand{\delphiAnalysisATrackRoundOneRejection}{1}" in tex        # P1.3
    assert r"\newcommand{\delphiAnalysisATrackRoundOneNone}{1}" in tex             # P1.2
    assert r"\newcommand{\delphiAnalysisATrackRoundTwoConsensus}{4}" in tex
    assert r"\newcommand{\delphiAnalysisATrackFlaggedCount}{1}" in tex
    assert r"\newcommand{\delphiAnalysisATrackFinalConsensus}{4}" in tex
    assert r"\newcommand{\delphiAnalysisATrackFinalOpen}{1}" in tex
    assert "\r" not in tex


def test_macro_names_contain_only_letters(result):
    import re
    for name in re.findall(r"\\newcommand\{\\(\w+)\}", rt.render(result)):
        assert re.fullmatch(r"[A-Za-z]+", name), name


def test_cli_writes_the_generated_file(tmp_path, result):
    summary = {k: v for k, v in result.items() if k != "rounds"}
    adir = tmp_path / "materials" / "delphi" / "analysis"
    adir.mkdir(parents=True)
    (adir / "track-A-summary.json").write_text(json.dumps(summary), encoding="utf-8")
    for r in result["rounds_order"]:
        (adir / f"{r}-stats.json").write_text(json.dumps(result["rounds"][r]), encoding="utf-8")
    out = tmp_path / "my_thesis" / "generated" / "delphi_macros.tex"
    assert rt.main(["--root", str(tmp_path), "--out", str(out)]) == 0
    assert "delphiAnalysisATrackRoundOneNValid" in out.read_text(encoding="utf-8")
    assert rt.main(["--root", str(tmp_path / "none"), "--out", str(out)]) == 1


def test_report_tex_handles_superseded():
    lin = an.analyze_track({"R1": ta.make_round(ta.R1_VEC), "R2": ta.make_round(ta.L2_VEC)}, ta.LMETA, "A")
    tex = rt.render(lin)
    assert rt.FINAL_NAMES["superseded"] == "Superseded"
    assert r"\newcommand{\delphiAnalysisATrackFinalSuperseded}{1}" in tex          # P1.2 -> P1.2v2
    assert r"\newcommand{\delphiAnalysisATrackFinalOpen}{3}" in tex                # P1.3 unstable, P1.2v2 and P2.N1 first rated in R2
    assert r"\newcommand{\delphiAnalysisATrackFinalConsensus}{3}" in tex
    assert r"\newcommand{\delphiAnalysisATrackFinalSuperseded}{0}" in rt.render(an.analyze_track(
        {"R1": ta.make_round(ta.R1_VEC)}, ta.META, "A"))


def test_report_tex_three_round_macros():
    three = an.analyze_track({"R1": ta.make_round(ta.R1_VEC), "R2": ta.make_round(ta.L2_VEC),
                              "R3": ta.make_round(ta.L3_VEC)}, ta.LMETA, "A")
    tex = rt.render(three)
    pre = r"\newcommand{\delphiAnalysisATrack"
    for frag in ("RoundThreeNValid}{12}",
                 "StabilityOneTwoStable}{3}", "StabilityOneTwoUnstable}{1}", "StabilityOneTwoNotDetermined}{0}",
                 "StabilityTwoThreeStable}{2}", "StabilityTwoThreeUnstable}{1}", "StabilityTwoThreeNotDetermined}{0}",
                 "ConformitySecondToThirdIndex}{-1{,}00}", "ConformitySecondToThirdChanges}{7}",
                 "FinalUnstableAfterThree}{1}",
                 "FinalNewItems}{1}", "FinalNewItemsConsensus}{1}",
                 "ProposalCount}{2}", "SupportedProposals}{1}"):
        assert pre + frag in tex, frag
    assert tex.index("ConformityChanges}") < tex.index("StabilityOneTwoStable}")     # new macros follow the old ones
    two = rt.render(an.analyze_track({"R1": ta.make_round(ta.R1_VEC), "R2": ta.make_round(ta.L2_VEC)}, ta.LMETA, "A"))
    assert pre + "StabilityOneTwoStable}{3}" in two
    assert "StabilityTwoThree" not in two and "ConformitySecondToThird" not in two
    import re
    for name in re.findall(r"\\newcommand\{\\(\w+)\}", tex):
        assert re.fullmatch(r"[A-Za-z]+", name), name


# ------------------------------------------------------------------ reporting plan 2026-12-01 Task 4 (new macros)
# Fixture study: scripts/tests/fixtures/delphi_report/ (three rounds, a version, a new item, the retest, records CSVs).

import re  # noqa: E402

FIX = ROOT / "scripts" / "tests" / "fixtures" / "delphi_report"
sys.path.insert(0, str(FIX))
import delphi_report_fixture as fx  # noqa: E402

NEWCOMMAND = re.compile(r"^\\newcommand\{\\(\w+)\}\{(.*)\}$")


def _macros(tex):
    """[(name, value)] of every \\newcommand line, in order."""
    return [NEWCOMMAND.match(line).groups() for line in tex.splitlines() if line.startswith("\\newcommand")]


@pytest.fixture(scope="module")
def three():
    return fx.result3()


@pytest.fixture(scope="module")
def records():
    return rt.load_records(fx.FIXTURE_ROOT)


def test_existing_macros_unchanged_and_new_appended(three, records):
    for res, golden in ((three, "old_macros_three_rounds.tex"), (fx.result2(), "old_macros_two_rounds.tex")):
        old = [line for line in (FIX / golden).read_text(encoding="utf-8").splitlines() if line.startswith("\\newcommand")]
        for recs in (None, records):
            new = [line for line in rt.render(res, recs).splitlines() if line.startswith("\\newcommand")]
            assert new[:len(old)] == old, golden          # byte-identical and in the same order
            assert len(new) > len(old)
    tex = rt.render(three, records)
    names = [n for n, _ in _macros(tex)]
    first_record = next(k for k, n in enumerate(names) if n.startswith("delphiRecords"))
    assert all(n.startswith("delphiRecords") for n in names[first_record:])      # records macros come last
    assert len(names) == len(set(names))
    assert rt.render(three) == rt.render(three, None)
    assert not any(n.startswith("delphiRecords") for n in names[:first_record])


def test_final_round_and_final_status_macros(three):
    m = dict(_macros(rt.render(three)))
    p = "delphiAnalysisATrack"
    assert m[p + "FinalItems"] == "6"                       # non-superseded: P1.1 P1.2v2 P1.3 P2.1 P2.2 P2.N1
    assert (m[p + "FinalRoundConsensus"], m[p + "FinalRoundRejection"], m[p + "FinalRoundNone"]) == ("5", "0", "1")
    # RV-02: P2.N1 has consensus in its final round (R3) but its final status is unstable (as P4.N1 in the real study)
    assert m[p + "FinalNewItems"] == "1"
    assert m[p + "FinalNewItemsConsensus"] == "0"                     # final STATUS consensus
    assert m[p + "FinalNewItemsFinalRoundConsensus"] == "1"           # consensus IN THE FINAL ROUND
    assert "FinalNewItemsConsensus" in rt.__doc__ and "FinalNewItemsFinalRoundConsensus" in rt.__doc__
    assert "RV-02" in rt.__doc__


def test_p_value_text_macro(three):
    assert rt.p_text(0.0004) == "$p<0{,}001$"
    assert rt.p_text(0.00099) == "$p<0{,}001$"
    assert rt.p_text(0.001) == "$p=0{,}001$"
    assert rt.p_text(0.0123) == "$p=0{,}012$"
    assert rt.p_text(None) == "н/д"
    m = dict(_macros(rt.render(three)))
    p = "delphiAnalysisATrack"
    assert m[p + "RoundOneWPText"] == "$p=0{,}005$"
    assert m[p + "RoundTwoWPText"] == "$p<0{,}001$"
    assert m[p + "RoundThreeWPText"] == "$p=0{,}052$"
    # the other new analysis macros of the pre-specification
    assert m[p + "RetestPanelists"] == "2"
    assert (m[p + "RetestKappaMin"], m[p + "RetestKappaMax"]) == ("0{,}91", "1{,}00")
    assert m[p + "ConformityPairs"] == "48"
    assert (m[p + "ConformityControlIndex"], m[p + "ConformityControlChanges"], m[p + "ConformityControlPairs"]) == \
        ("-1{,}00", "1", "10")
    assert m[p + "ConformityRetestIndex"] == "н/д"                  # no change among the retest panelists R1 -> R2
    # the index of the retest panelists is quoted with its counts (R1-008), as the other conformity indices
    rtp = three["secondary"]["conformity_first_to_second_retest_panelists"]
    assert m[p + "ConformityRetestChanges"] == rt.fmt(rtp["changes"]) == "0"
    assert m[p + "ConformityRetestPairs"] == rt.fmt(rtp["paired_ratings"])
    assert m[p + "ConformityRetestPairs"] not in ("", "0", "н/д")
    assert "ConformityRetest{Index,Changes,Pairs}" in rt.__doc__
    assert m[p + "ConformitySecondToThirdPairs"] == "36"
    w = three["w_common_items"]
    assert m[p + "WCommonOneTwoFirst"] == rt.fmt(w["R1->R2"]["W_R1"]) == "0{,}31"
    assert m[p + "WCommonOneTwoSecond"] == rt.fmt(w["R1->R2"]["W_R2"])
    assert m[p + "WCommonTwoThreeFirst"] == "0{,}65"
    assert m[p + "WCommonTwoThreeSecond"] == rt.fmt(w["R2->R3"]["W_R3"])
    assert m[p + "SentinelCount"] == "3"
    two = dict(_macros(rt.render(fx.result2())))
    assert p + "RoundThreeWPText" not in two and p + "WCommonTwoThreeFirst" not in two
    assert p + "ConformitySecondToThirdPairs" not in two


def test_proposal_macros_letters_only_and_values(three):
    tex = rt.render(three)
    for name, _ in _macros(tex):
        assert re.fullmatch(r"[A-Za-z]+", name), name
    m = dict(_macros(tex))
    p = "delphiAnalysisATrackProposal"
    assert [m[p + "One" + k] for k in ("ItemsFirst", "ConsensusFirst", "ItemsFinal", "ConsensusFinal", "Supported")] == \
        ["3", "1", "3", "2", "ні"]
    assert [m[p + "Two" + k] for k in ("ItemsFirst", "ConsensusFirst", "ItemsFinal", "ConsensusFinal", "Supported")] == \
        ["2", "2", "3", "3", "так"]
    assert not any(n.startswith(p + "Three") for n in m)


def test_records_macros_from_fixture_csvs(three, records, tmp_path):
    m = dict(_macros(rt.render(three, records)))
    p = "delphiRecords"
    expected = {
        "DispositionsRoundOneAdopted": "1", "DispositionsRoundOnePartial": "1", "DispositionsRoundOneNotAdopted": "2",
        "DispositionsRoundOneOutOfScope": "1",
        "DispositionsRoundTwoAdopted": "0", "DispositionsRoundTwoPartial": "2", "DispositionsRoundTwoNotAdopted": "1",
        "DispositionsRoundTwoOutOfScope": "0",
        "DispositionsRoundThreeAdopted": "0", "DispositionsRoundThreePartial": "1",
        "DispositionsRoundThreeNotAdopted": "0", "DispositionsRoundThreeOutOfScope": "0",
        "ChangeRowsOneTwo": "3", "ChangeRowsTwoThree": "1", "RevisedItems": "1", "NewItemsFielded": "1",
        "NewItemGroupsRoundOne": "3", "NewItemGroupsRoundTwo": "2", "NewItemGroupsRoundThree": "1",
        "RiskCodesRoundOne": "3", "RiskCodesRoundTwo": "2", "RiskCodesRoundThree": "1",
        "RiskEntriesRoundOne": "4", "RiskEntriesRoundTwo": "2", "RiskEntriesRoundThree": "1",
        "Retries": "3",            # R2 P05 attempt 2; R3 P07 attempts 2 and 3 (S0 and R0 are not counted)
        "Missing": "1",            # R3 P07: no valid attempt
        "PanelSize": "12", "Deviations": "2",
    }
    for k, v in expected.items():
        assert m[p + k] == v, k
    # an unknown disposition is an error, not a silent zero
    bad = tmp_path / "root"
    import shutil
    shutil.copytree(fx.FIXTURE_ROOT, bad)
    f = bad / "materials" / "delphi" / "revisions" / "R3-dispositions.csv"
    f.write_text(f.read_text(encoding="utf-8").replace("прийнято частково", "можливо"), encoding="utf-8")
    with pytest.raises(ValueError):
        rt.load_records(bad)
    # the CLI reads the records next to the analysis files
    good = tmp_path / "good"
    shutil.copytree(fx.FIXTURE_ROOT, good)
    fx.write_analysis(good, three)
    out = tmp_path / "macros.tex"
    assert rt.main(["--root", str(good), "--out", str(out)]) == 0
    text = out.read_text(encoding="utf-8")
    assert r"\newcommand{\delphiRecordsPanelSize}{12}" in text and "\r" not in text
    assert r"\newcommand{\delphiAnalysisATrackFinalNewItemsFinalRoundConsensus}{1}" in text


def test_straight_lining_macros(three, records):
    """Review M1: 11.7 (e) straight-lining is reported (count of panelists per round), appended after the others."""
    import copy
    res = copy.deepcopy(three)
    res["rounds"]["R2"]["straight_lining"] = ["P05", "P09"]
    tex = rt.render(res, records)
    m = dict(_macros(tex))
    p = "delphiAnalysisATrack"
    assert (m[p + "RoundOneStraightLining"], m[p + "RoundTwoStraightLining"], m[p + "RoundThreeStraightLining"]) == \
        ("0", "2", "0")
    names = [n for n, _ in _macros(tex)]
    assert names.index(p + "RoundOneStraightLining") > names.index(p + "SentinelCount")
    assert names.index(p + "RoundThreeStraightLining") < next(k for k, n in enumerate(names) if n.startswith("delphiRecords"))
    old = [line for line in (FIX / "old_macros_three_rounds.tex").read_text(encoding="utf-8").splitlines()
           if line.startswith("\\newcommand")]
    assert [line for line in rt.render(three).splitlines() if line.startswith("\\newcommand")][:len(old)] == old
