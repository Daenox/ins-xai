"""Tests for scripts/delphi/report_tables.py: the results objects of the simulated Delphi (protocol 15.1; reporting plan
2026-12-01 Task 4; A-31). Fixture study and records: scripts/tests/fixtures/delphi_report/ (hand-computed values in the
docstring of delphi_report_fixture.py)."""
import json
import re
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
FIX = ROOT / "scripts" / "tests" / "fixtures" / "delphi_report"
sys.path.insert(0, str(ROOT / "scripts" / "delphi"))
sys.path.insert(0, str(FIX))

import delphi_report_fixture as fx  # noqa: E402
import report_tables as rtab  # noqa: E402
import report_tex as rt  # noqa: E402
from gen_style_helpers import style_problems, thd_row  # noqa: E402

LABELS = {
    "td4-consensus": "tab:delphi-consensus",
    "td9-revisions": "tab:delphi-revisions",
    "fd2-distribution": "fig:delphi-distribution",
    "td3-r1": "tab:delphi-items-r1", "td3-r2": "tab:delphi-items-r2", "td3-r3": "tab:delphi-items-r3",
    "td5-w": "tab:delphi-w",
    "td6-stability": "tab:delphi-stability",
    "td7-retest": "tab:delphi-retest",
    "td8-sentinels": "tab:delphi-sentinels",
    "td10-tiers": "tab:delphi-tiers",
    "td9b-risk-codes": "tab:delphi-risk-codes",
    "td9c-statements": "tab:delphi-statements",
    "fd2-items": "fig:delphi-distribution-items",
    "fd3-conformity": "fig:delphi-conformity",
    "fd4-tiers": "fig:delphi-tiers",
}


@pytest.fixture(scope="module")
def three():
    return fx.result3()


@pytest.fixture(scope="module")
def records():
    return rt.load_records(fx.FIXTURE_ROOT)


@pytest.fixture(scope="module")
def objs(three, records):
    return rtab.render_all(three, fx.descriptives(), records, fx.tt_rows())


def row(tex, label):
    """Cells after `label` of the first table row that starts with it (row text up to «\\\\»)."""
    for line in tex.splitlines():
        s = line.strip()
        if s.startswith(label + " &"):
            return [c.strip() for c in s.split("\\\\")[0].split("&")][1:]
    raise AssertionError(f"no row {label!r}")


def _balanced(tex):
    body = re.sub(r"\\[{}]", "", tex)
    body = "\n".join(line.split("%")[0] if not line.lstrip().startswith("%") else "" for line in
                     re.sub(r"\\%", "", body).splitlines())
    depth = 0
    for ch in body:
        depth += {"{": 1, "}": -1}.get(ch, 0)
        if depth < 0:
            return False
    return depth == 0


# ------------------------------------------------------------------ form

def test_every_object_has_header_caption_label_and_balanced_braces(objs):
    assert set(objs) == set(LABELS)
    for name, tex in objs.items():
        lines = tex.splitlines()
        assert lines[0] == "% ЗГЕНЕРОВАНО — НЕ РЕДАГУВАТИ ВРУЧНУ.", name
        assert lines[1].startswith("% Команда: python scripts/delphi/report_tables.py"), name
        assert f"\\label{{{LABELS[name]}}}" in tex, name
        caps = re.findall(r"\\caption\{(.*?)\}\\label", tex.replace("\n", " "))
        assert caps and all("симульованої (на основі LLM)" in c for c in caps), name
        assert _balanced(tex), name
        for env in ("table", "longtable", "tabular", "figure", "tikzpicture"):
            assert tex.count(f"\\begin{{{env}}}") == tex.count(f"\\end{{{env}}}"), (name, env)
        assert "\r" not in tex and "\t" not in tex
        assert tex.endswith("\n")


def test_escape_special_characters(objs):
    assert rtab.esc(r"a_b & 50% #1 $x$ {y} ~z ^ \w") == \
        r"a\_b \& 50\% \#1 \$x\$ \{y\} \textasciitilde{}z \textasciicircum{} \textbackslash{}w"
    assert rtab.esc("«текст» – P1.2") == "«текст» – P1.2"
    assert r"Підробка результатів: 50\% \& \#1 у файлі student\_model.py" in objs["td9b-risk-codes"]
    assert r"95\% \& \_P(L)\_" in objs["td9c-statements"]


# ------------------------------------------------------------------ 3.3 objects

def test_td4_hand_computed_on_fixture(objs):
    t = objs["td4-consensus"]
    assert row(t, "Пунктів у R1") == ["3", "2", "5"]
    assert row(t, "Консенсус доцільності в R1") == ["1", "2", "3"]
    assert row(t, "Пунктів в останньому раунді") == ["3", "3", "6"]
    assert row(t, "Консенсус доцільності в останньому раунді") == ["2", "3", "5"]
    assert row(t, "Консенсус недоцільності в останньому раунді") == ["0", "0", "0"]
    assert row(t, "Без консенсусу в останньому раунді") == ["1", "0", "1"]
    assert row(t, "Підсумковий статус: консенсус доцільності") == ["2", "2", "4"]
    assert row(t, "Підсумковий статус: стабільно без консенсусу") == ["0", "0", "0"]
    assert row(t, "Підсумковий статус: нестабільно після трьох раундів") == ["1", "1", "2"]
    assert row(t, "Підсумковий статус: оцінено в одному раунді") == ["0", "0", "0"]
    assert row(t, "Консенсус після зворотного зв’язку") == ["1", "0", "1"]
    assert row(t, "Підтримана (додатковий аналіз)") == ["ні", "так", "1 з 2"]
    assert thd_row("P1", "P2", "Разом") in t
    assert "консенсус після зворотного зв’язку" in t.lower()
    assert "$p<0{,}001$" in t                           # W of R2 in the notes, from the p-text rule


def test_fd2_bars_sum_to_full_width(objs):
    for name in ("fd2-distribution", "fd2-items"):
        segs = re.findall(r"\(([-\d.]+),([-\d.]+)\) rectangle \(([-\d.]+),([-\d.]+)\); % seg (\S+) (\S+) ([1-5])",
                          objs[name])
        assert segs, name
        width = {}
        for x0, _, x1, _, bar, rnd, _ in segs:
            assert float(x1) >= float(x0)
            width[(bar, rnd)] = width.get((bar, rnd), 0.0) + float(x1) - float(x0)
        for key, w in width.items():
            assert w == pytest.approx(rtab.BAR_WIDTH, abs=2e-3), (name, key)
    keys = set(re.findall(r"% seg (\S+) (\S+) [1-5]", objs["fd2-distribution"]))
    assert keys == {("P1", "R1"), ("P1", "final"), ("P2", "R1"), ("P2", "final")}
    items = set(re.findall(r"% seg (\S+) (\S+) [1-5]", objs["fd2-items"]))
    assert ("P1.2", "R1") in items and ("P1.2v2", "final") in items and ("P2.N1", "final") in items
    assert ("P1.2", "final") not in items and ("P2.N1", "R1") not in items     # superseded; first rated in R2
    assert "black!" in objs["fd2-distribution"] and "usetikzlibrary" not in objs["fd2-distribution"]


def test_percent_sign_without_space(objs):
    """Style guide §3 «Per cent»: no space before the sign («95\\%»); main, Task 9 compile check."""
    for name, tex in objs.items():
        assert not re.search(r"\d(?:\\,|~|\\ | )\\%", tex), name
    assert re.search(r"\{\d+\\%\}", objs["fd2-distribution"])


def test_objects_have_the_d51_form(objs, three, records):
    """D51/D56/D57 (plan T6b): in-text longtables with \\thd heads repeated after «Продовж. табл.», notes after the
    table, no local \\tabcolsep; figures [htb] and centred."""
    for name, tex in objs.items():
        assert style_problems(tex) == [], name
    big = rtab.render_all(three, None, records, max_figure_height=3.0)["fd2-items"]
    assert style_problems(big) == []
    assert thd_row("Показник", "P1", "P2", "Разом") in objs["td4-consensus"]
    assert "\\multicolumn{5}{c|}{\\thd{R1→R2}}" in objs["td6-stability"]
    for name in ("td4-consensus", "td9-revisions", "td5-w", "td7-retest", "td8-sentinels", "td10-tiers"):
        tex = objs[name]
        assert "\\begin{longtable}" in tex and "\\begin{table}" not in tex, name
        assert "Примітк" in tex.split("\\end{longtable}")[1], name


def test_column_widths_assume_the_class_padding():
    """D57: \\tabcolsep is 2 pt in the class, so the width left for cells counts 2 × 2 pt per column."""
    assert rtab.PAD_CM == pytest.approx(2 * 2 / 72.27 * 2.54, abs=1e-3)
    cols = rtab._indicator_cols(2)
    widths = [float(w) for w in re.findall(r"p\{([\d.]+)cm\}", "".join(cols))]
    assert sum(widths) + len(widths) * rtab.PAD_CM == pytest.approx(16.6, abs=0.05)


def test_fd2_items_split_when_taller_than_a_page(three, records):
    big = rtab.render_all(three, None, records, max_figure_height=3.0)["fd2-items"]
    assert big.count("\\begin{figure}") >= 2
    assert "\\label{fig:delphi-distribution-items}\\label{fig:delphi-distribution-items-a}" in big
    assert "\\label{fig:delphi-distribution-items-b}" in big


def test_fd2_items_parts_fit_under_the_top_fraction():
    """T11 (layout audit, G error p. 223): a part of F-D2 per item, with its caption, axis and legend
    (FD2_OVERHEAD_CM, measured 5.34 cm in the 2026-12-03 build), must stay below \\topfraction of \\textheight;
    a taller [htb] float cannot be placed and waits for the \\clearpage at the end of the appendix."""
    sty = (Path(rtab.__file__).resolve().parents[2] / "my_thesis" / "kdpu-master.sty").read_text(encoding="utf-8")
    top = float(re.search(r"\\renewcommand\{\\topfraction\}\{([\d.]+)\}", sty).group(1))
    assert rtab.MAX_FIGURE_HEIGHT + rtab.FD2_OVERHEAD_CM <= top * rtab.TEXTHEIGHT_CM


def test_td9_revisions_from_records(objs):
    t = objs["td9-revisions"]
    assert row(t, "R1: прийнято") == ["1", "0", "1"]
    assert row(t, "R1: прийнято частково") == ["1", "0", "1"]
    assert row(t, "R1: не прийнято") == ["1", "1", "2"]
    assert row(t, "R1: поза межами пропозиції") == ["0", "1", "1"]
    assert row(t, "R2: прийнято частково") == ["1", "1", "2"]
    assert row(t, "Змінені пункти (нові версії)") == ["1", "0", "1"]
    assert row(t, "Нові пункти, внесені до R2") == ["0", "1", "1"]
    assert row(t, "Коди ризиків у R1") == ["2", "1", "3"]
    with pytest.raises(AssertionError):
        row(t, "R2: прийнято")                     # rows with a zero total are left out ...
    notes = t.split("\\end{longtable}")[1]
    assert re.search(r"R2: прийнято(?! частково)", notes)          # ... and named in the notes
    assert "після R1~– 3" in notes and "після R2~– 1" in notes      # change-log rows by round


# ------------------------------------------------------------------ appendix objects

def test_td3_rows_equal_stats(objs, three):
    for k, r in enumerate(three["rounds_order"], start=1):
        t = objs[f"td3-r{k}"]
        assert "\\begin{longtable}" in t and "\\endhead" in t and "\\tablecontinued" in t
        stats = three["rounds"][r]["items"]
        for iid, s in stats.items():
            cells = row(t, iid)
            assert cells[1] == rt.fmt(s["n"])
            assert cells[2] == rt.fmt(s["median"], 1) and cells[3] == rt.fmt(s["iqr"])
            assert cells[4:9] == [str(s["counts"][str(c)]) for c in range(1, 6)]
            assert cells[9] == rtab.pct(s["share_agree"]) and cells[10] == rtab.pct(s["share_disagree"])
            assert cells[11] == rtab.TD3_STATUS_UK[s["status"]]
        for sid in three["rounds"][r]["sentinels"]:
            assert f"{sid} &" not in t                  # sentinels only in td8
    assert row(objs["td3-r1"], "P1.3")[11] == "недоцільність"
    assert row(objs["td3-r2"], "P1.2v2")[0] == "2" and row(objs["td3-r2"], "P2.N1")[0] == "нове"
    assert row(objs["td3-r1"], "P1.1")[0] == "1"


def test_td6_td7_match_summary(objs, three):
    t6 = objs["td6-stability"]
    s = three["stability"]
    c = row(t6, "P1.3")                  # per pair: N, S, change rate, stable, ΔIQR (review M1); then the final status
    sec = three["secondary"]
    assert c[:5] == ["12", rt.fmt(s["R1->R2"]["P1.3"]["S"], 3), rt.fmt(s["R1->R2"]["P1.3"]["change_rate"]), "ні",
                     rtab.num(sec["conformity_first_to_second"]["iqr_change"]["P1.3"])]
    assert c[5:10] == ["12", rt.fmt(s["R2->R3"]["P1.3"]["S"], 3), rt.fmt(s["R2->R3"]["P1.3"]["change_rate"]), "ні",
                       rtab.num(sec["conformity_second_to_third"]["iqr_change"]["P1.3"])]
    assert c[10] == "нестабільно після трьох раундів"
    assert row(t6, "P1.2")[5:10] == ["–"] * 5 and row(t6, "P1.2")[10].startswith("замінено")
    assert row(t6, "P1.2v2")[:5] == ["–"] * 5 and "після зворотного зв’язку" in row(t6, "P1.2v2")[10]
    assert row(t6, "P1.1")[3] == "так"
    t7 = objs["td7-retest"]
    rtst = three["retest"]
    for pid, v in rtst["per_panelist"].items():
        assert row(t7, pid) == [str(v["n"]), rt.fmt(v["kappa_quadratic"]), rt.fmt(v["exact"]), rt.fmt(v["within_one"])]
    pooled = rtst["pooled"]
    assert row(t7, "Разом") == [str(pooled["n"]), rt.fmt(pooled["kappa_quadratic"]), rt.fmt(pooled["exact"]),
                                rt.fmt(pooled["within_one"])]
    t5 = objs["td5-w"]
    w1 = three["rounds"]["R1"]["w"]
    assert row(t5, "R1") == [rt.fmt(w1["W"]), rt.fmt(w1["chi2"]), str(w1["df"]), "0{,}005", str(w1["m"]), str(w1["n"])]
    assert row(t5, "R2")[3] == "$<0{,}001$"


def test_td8_has_no_sentinel_text_or_flaw_kind(objs, three):
    t = objs["td8-sentinels"]
    for sid in ("P1.4", "P2.3", "P2.4"):
        assert sid in t
    assert row(t, "P01")[:3] == ["5", "4", "1"] and row(t, "P01")[-1] == "так"
    assert row(t, "P02")[:3] == ["1", "2", "1"] and row(t, "P02")[-1] == "ні"
    assert row(t, "Медіана")[:3] == ["1{,}0", "2{,}0", "1{,}0"]
    low = t.lower()
    for word in ("flaw", "kind", "вада", "хиб", "текст пункту", "private"):
        assert word not in low
    assert "P01" in t and "P2.2" in t                     # S1: P01 excluded; P2.2 changes classification
    assert "S2" in t


def test_td10_needs_descriptives_and_says_additional_analysis(three, records, objs, capsys, tmp_path):
    none = rtab.render_all(three, None, records, None)
    assert "td10-tiers" not in none and "fd4-tiers" not in none and "td9c-statements" not in none
    t = objs["td10-tiers"]
    assert "додатковий аналіз; автоматичний підрахунок за шаблонами" in t
    assert row(t, "Haiku")[:2] == ["3{,}87", "66{,}7"]
    assert row(t, "практика")[0] == rt.fmt((4.0 + 4.2 + 3.8 + 4.6) / 4)
    assert "0{,}10" in t and "11" in t                    # position effect R1: median 0,10, defined for 11
    for name in ("fd3-conformity", "fd4-tiers"):
        assert "додатковий аналіз" in objs[name]
    f3 = objs["fd3-conformity"]
    assert "R1→RT" in f3 and "R2→R3" in f3 and "не передбачено протоколом заздалегідь" in f3
    f4 = objs["fd4-tiers"]
    assert f4.count("% dot ") == 12 and f4.count("% arm-mean ") == 4
    # the CLI says what it skipped (before R3: descriptives may still be missing)
    root = tmp_path / "root"
    shutil.copytree(fx.FIXTURE_ROOT, root)
    fx.write_analysis(root, fx.result2())
    assert rtab.main(["--root", str(root), "--out-dir", str(tmp_path / "out")]) == 0
    out = capsys.readouterr().out
    assert "td10-tiers" in out and "fd4-tiers" in out and "td9c-statements" in out
    assert not (tmp_path / "out" / "td10-tiers.tex").exists()


def test_check_fails_without_descriptives_after_track_a(tmp_path, three, capsys):
    """Review m13: after the third Track A round td10 and fd4 are required, so a missing descriptives file fails both
    the write and --check (stricter behaviour; nothing is written)."""
    root = _study_root(tmp_path, three, desc=False)
    out = tmp_path / "gen"
    assert rtab.main(["--root", str(root), "--out-dir", str(out)]) == 1
    assert "track-A-descriptives.json" in capsys.readouterr().out
    assert not out.exists() or not list(out.glob("*.tex"))
    fx.write_analysis(root, three, fx.descriptives())
    assert rtab.main(["--root", str(root), "--out-dir", str(out)]) == 0
    (root / "materials" / "delphi" / "analysis" / "track-A-descriptives.json").unlink()
    assert rtab.main(["--root", str(root), "--out-dir", str(out), "--check"]) == 1


def test_td6_reports_iqr_change_per_item(objs, three):
    """Review M1: protocol 11.7 (b) «the change in IQR per item» (R1 -> R2; R2 -> R3 per A-23)."""
    t = objs["td6-stability"]
    assert "ΔIQR" in t
    for pair, key, k in (("R1->R2", "conformity_first_to_second", 4), ("R2->R3", "conformity_second_to_third", 9)):
        for iid, d in three["secondary"][key]["iqr_change"].items():
            assert row(t, iid)[k] == rtab.num(d), (pair, iid)
    notes = t.split("\\end{longtable}")[1]
    assert "додатковий аналіз" in notes and "A-23" in notes


def test_straight_lining_reported(three, records):
    """Review M1: protocol 11.7 (e): panelists with >= 90 % identical ratings are reported, not excluded."""
    import copy
    res = copy.deepcopy(three)
    res["rounds"]["R2"]["straight_lining"] = ["P05"]
    o = rtab.render_all(res, None, records)
    n2 = o["td3-r2"].split("\\end{longtable}")[1]
    assert "P05" in n2 and "додатковий аналіз" in n2.lower() and "90" in n2
    n1 = o["td3-r1"].split("\\end{longtable}")[1]
    assert "учасників, які дали однакову оцінку щонайменше 90\\% змістових пунктів раунду, немає." in n1
    assert "дали таких учасників" not in n1


def test_td9b_note_says_agents_drafted_and_author_approved(objs):
    """Writer-app-delphi note: the risk codes were drafted by an AI agent and approved by the author with the supervisor (A-27)."""
    notes = objs["td9b-risk-codes"].split("\\end{longtable}")[1]
    assert "Коди присвоює автор" not in notes
    assert "агент" in notes and "перевірив і затвердив" in notes and "керівник" in notes


def test_td9c_note_names_fp2_1_and_draft_wording(objs):
    """Review m4: the CSV holds draft wording; F-P2-1 comes from the author's decision D36 (2)."""
    t = objs["td9c-statements"]
    assert "Твердження в тексті роботи" not in t
    assert "Твердження для тексту роботи (робоче формулювання)" in t
    notes = t.split("\\end{longtable}")[1]
    assert "F-P2-1" in notes and "D36" in notes and "робоч" in notes.lower()


def test_td9c_appendix_target_is_named_as_appendix():
    """Main, Task 9 compile check: TT-6/TT-20 also target appendices; a bare letter («2.1; Б») is ambiguous."""
    assert rtab._target("sec:2-1") == "2.1"
    assert rtab._target("app:curriculum") == "дод.~\\ref{app:curriculum}"


def test_td9_omitted_rows_note_reads_as_one_list():
    """Main, Task 9 compile check: row labels contain commas, so «;» separates them; a capitalised label is
    lower-cased inside the sentence («R1» stays)."""
    got = rtab._omitted_note(["R1: прийнято", "R2: поза межами пропозиції", "Нові пункти, внесені до R3"])
    assert got == (" Рядки без жодного випадку не наведено: R1: прийнято; R2: поза межами пропозиції; "
                   "нові пункти, внесені до R3.")
    assert rtab._omitted_note([]) == ""


def test_td4_note_and_td3_version_follow_the_data(records):
    """Review m9: «консенсус після зворотного зв’язку» as the code defines it (first round in which the item or its
    source version was rated); the version note derives the round from the data, not «after round 1»."""
    import copy
    import analyze as an
    meta = copy.deepcopy(fx.META)
    meta["P1.N9"] = {"proposal": "P1", "sentinel": False, "origin": "new", "parent_id": None}
    meta["P2.2v2"] = {"proposal": "P2", "sentinel": False, "origin": "revised", "parent_id": "P2.2"}
    r2 = dict(fx.R2_VEC, **{"P1.N9": [3, 3, 3, 3, 4, 4, 4, 4, 4, 4, 4, 5]})            # none in R2 (8 of 12 agree)
    r3 = dict(fx.R3_VEC, **{"P1.N9": [3, 3, 3, 4, 4, 4, 4, 4, 4, 4, 4, 5], "P2.2v2": [4] * 12})   # consensus, stable
    res = an.analyze_track({"R1": fx.make_round(fx.R1_VEC), "R2": fx.make_round(r2), "R3": fx.make_round(r3)}, meta,
                           "A", retest=fx.retest())
    res = json.loads(json.dumps(res))
    assert res["items_final"]["P1.N9"]["consensus_after_feedback"] is True
    o = rtab.render_all(res, None, records)
    n4 = o["td4-consensus"].split("\\end{longtable}")[1]
    assert "у першому раунді, в якому оцінювали пункт або його вихідну версію" in n4
    assert "P1.N9" in n4 and "P1.2v2" in n4
    n3 = o["td3-r3"].split("\\end{longtable}")[1]
    assert "змінене після раунду~1" not in n3 and "після раунду 1" not in n3
    assert "P2.2v2 (оцінюється з R3)" in n3 and "P1.2v2 (оцінюється з R2)" in n3
    assert "уперше" not in n3 and "вперше" not in n3          # FP-01 (novelty wording); main, Task 9


def test_td10_points_to_sentinel_ratings(objs):
    """Review m10: sentinel ratings are referenced, risk/change lengths shown, R2/R3 position effect descriptive."""
    t = objs["td10-tiers"]
    notes = t.split("\\end{longtable}")[1]
    assert "\\ref{tab:delphi-sentinels}" in notes
    assert "200" in notes and "150" in notes                 # risk_chars_mean, change_chars_mean of the fixture
    assert "описово" in notes and notes.index("R1") < notes.index("описово") < notes.index("R2~–")


def test_td10_fd4_render_from_analyze_descriptives(tmp_path, records):
    """Review m11: contract test: descriptives built by analyze.descriptives on a small study render in td10 and fd4."""
    import analyze as an
    sys.path.insert(0, str(ROOT / "scripts" / "tests"))
    import test_delphi_analyze as ta
    base = ta.write_study(tmp_path)
    ta.write_round(base, "R1", ta.make_round(ta.R1_VEC))
    ta.write_round(base, "R2", ta.make_round(ta.R2_VEC))
    desc = json.loads(json.dumps(an.descriptives(tmp_path)))
    res = json.loads(json.dumps(an.compute(tmp_path, "A")))
    o = rtab.render_all(res, desc, records)
    t, f4 = o["td10-tiers"], o["fd4-tiers"]
    for arm, uk in rtab.ARM_UK.items():
        a = desc["rounds"]["R1"]["by_arm"][arm]
        cells = row(t, uk)
        assert cells[0] == rt.fmt(a["mean_rating"]) and cells[1] == rtab.pct(a["share_45"])
        assert cells[2] == str(a["n_comments_sum"])
    for grp, uk in rtab.GROUP_UK.items():
        assert row(t, uk)[0] == rt.fmt(desc["rounds"]["R1"]["by_group"][grp]["mean_rating"])
    assert f4.count("% dot ") == 12 and f4.count("% arm-mean ") == 4


# ------------------------------------------------------------------ CLI

def _study_root(tmp_path, three, desc=True, tt=True):
    root = tmp_path / "root"
    shutil.copytree(fx.FIXTURE_ROOT, root)
    fx.write_analysis(root, three, fx.descriptives() if desc else None)
    if tt:
        (root / "docs" / "specs").mkdir(parents=True)
        shutil.copy(FIX / "statements.csv", root / "docs" / "specs" / "delphi-thesis-statements.csv")
    return root


def test_check_mode_detects_changed_missing_and_extra_files(tmp_path, three, capsys):
    root = _study_root(tmp_path, three)
    out = tmp_path / "gen"
    args = ["--root", str(root), "--out-dir", str(out)]
    assert rtab.main(args) == 0
    assert "written 16 files" in capsys.readouterr().out
    assert sorted(p.stem for p in out.glob("*.tex")) == sorted(LABELS)
    assert rtab.main(args + ["--check"]) == 0
    f = out / "td4-consensus.tex"
    keep = f.read_bytes()
    f.write_bytes(keep + b"% changed\n")
    assert rtab.main(args + ["--check"]) == 1
    f.unlink()
    assert rtab.main(args + ["--check"]) == 1
    f.write_bytes(keep)
    assert rtab.main(args + ["--check"]) == 0
    (out / "td99-old.tex").write_text("% old\n", encoding="utf-8")
    assert rtab.main(args + ["--check"]) == 1
    (out / "td99-old.tex").unlink()
    (out / "ta-items.tex").write_text("% report_app.py output\n", encoding="utf-8")   # not owned by this tool
    assert rtab.main(args + ["--check"]) == 0
    assert "\r\n" not in (out / "td3-r1.tex").read_bytes().decode("utf-8")
    assert rtab.main(["--root", str(tmp_path / "nothing"), "--out-dir", str(out)]) == 1


def test_track_b_absent_renders_no_b_objects(tmp_path, three, capsys):
    root = _study_root(tmp_path, three)
    out = tmp_path / "gen"
    assert rtab.main(["--root", str(root), "--out-dir", str(out), "--tracks", "A,B"]) == 0
    names = [p.name for p in out.glob("*.tex")]
    assert len(names) == len(LABELS) and not any("trackb" in n for n in names)
    assert "трек B" in capsys.readouterr().out
