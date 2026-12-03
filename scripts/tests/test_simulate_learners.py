"""Тести WP9: симуляція синтетичних учнів (scripts/sim/simulate_learners.py).

Усі запуски -- на фікстурі змісту Project/tests/fixtures/curriculum_test.json і з малою кількістю учнів.
Усе синтетичне: жодних тверджень про реальних учнів.
"""
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "sim"))

import simulate_learners as sim  # noqa: E402
import sim_metrics  # noqa: E402
import sim_generator  # noqa: E402
from gen_style_helpers import style_problems, thd_row  # noqa: E402

FIXTURE = ROOT / "Project" / "tests" / "fixtures" / "curriculum_test.json"
LEARNERS = 6
MACROS = ("SimLearners", "SimDecisions", "SimReplayEq", "SimCfAccuracy", "SimContrastiveOk",
          "SimLabelFlips", "SimTextViolations",
          # R1-009: причини виключення без визначеного збурення
          "SimReasonsSeen", "SimUnperturbedReasons", "SimUnperturbedExclusions", "SimExclusionsSeen",
          "SimUnperturbedPct",
          # R1-031: покриття пар «учень -- поняття» і величини порівняння порядків
          "SimPairsObserved", "SimPairsTotal", "SimPairsObservedPct", "SimPolicyLearners", "SimAdaptiveEndRThree",
          "SimAdaptiveEndRThreeFirst", "SimAdaptiveOneConcept", "SimAdaptiveMasteredShare", "SimFixedMasteredShare")


def run(tmp_path, seed=7, learners=LEARNERS, name="run", extra=()):
    out, tex = tmp_path / name / "data", tmp_path / name / "tex"
    code = sim.main(["--seed", str(seed), "--learners", str(learners), "--content", str(FIXTURE),
                     "--out", str(out), "--tex-out", str(tex), *extra])
    assert code == 0
    return out, tex, json.loads((out / "results.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def default_run(tmp_path_factory):
    return run(tmp_path_factory.mktemp("sim"))


def test_seeded_run_is_reproducible(tmp_path):
    out1, tex1, _ = run(tmp_path, seed=3, name="a")
    out2, tex2, _ = run(tmp_path, seed=3, name="b")
    for rel in ("results.json",):
        assert (out1 / rel).read_bytes() == (out2 / rel).read_bytes()
    for name in ("sim_macros.tex", "sim_tables.tex"):
        assert (tex1 / name).read_bytes() == (tex2 / name).read_bytes()
    _, _, other = run(tmp_path, seed=4, name="c")
    first = json.loads((out1 / "results.json").read_text(encoding="utf-8"))
    assert other["metrics"] != first["metrics"]            # інше зерно -- інші учні


def test_replay_equality_is_total(default_run):
    _, _, res = default_run
    rep = res["metrics"]["replay_equality"]
    assert rep["total"] > 0 and rep["equal"] == rep["total"]
    assert res["metrics"]["decisions"] == rep["total"]


def test_counterfactual_accuracy_is_total(default_run):
    _, _, res = default_run
    cf = res["metrics"]["e3_counterfactual"]
    assert cf["checked"] > 0 and cf["correct"] == cf["checked"]
    assert cf["failures"] == []
    assert cf["minimal"] == cf["checked_reachable"]          # k-1 ще не опановано, k -- опановано
    e1 = res["metrics"]["e1_largest_change"]
    assert e1["checked"] > 0 and e1["correct"] == e1["checked"]


def test_contrastive_perturbations_hold(default_run):
    _, _, res = default_run
    con = res["metrics"]["contrastive"]
    assert con["checked"] > 0 and con["holds"] == con["checked"] and con["failures"] == []
    assert con["by_reason"]["concept_locked"]["checked"] > 0
    part = res["metrics"]["partition"]                       # considered ∪ excluded = усі завдання, без перетину
    assert part["ok"] == part["total"] > 0


def test_no_student_text_violations(default_run):
    _, _, res = default_run
    txt = res["metrics"]["student_text"]
    assert txt["texts_checked"] > 0
    assert txt["violations"] == 0 and txt["examples"] == []


def test_macros_written(default_run):
    _, tex, res = default_run
    text = (tex / "sim_macros.tex").read_text(encoding="utf-8")
    assert "ЗГЕНЕРОВАНО" in text and "simulate_learners.py" in text
    for name in MACROS:
        m = re.search(r"\\newcommand\{\\" + name + r"\}\{([^}]*(?:\{,\}[^}]*)?)\}", text)
        assert m, name
    assert re.search(r"\\newcommand\{\\SimLearners\}\{%d\}" % LEARNERS, text)
    assert re.search(r"\\newcommand\{\\SimReplayEq\}\{100\{,\}0\}", text)       # десяткова кома
    assert "." not in "".join(re.findall(r"\\newcommand\{\\Sim\w+\}\{([^}]*)\}", text))
    tables = (tex / "sim_tables.tex").read_text(encoding="utf-8")
    assert "\\begin{longtable}" in tables and "\\caption" in tables and "синтетичн" in tables
    # стильовий посібник § 4 і перевірка C06: «95\%» без пробілу перед знаком відсотка
    assert "%" in tables and not re.search(r"(\\,|~|\s)\\%", tables + text)
    # тире в тексті таблиць~– «~–», не «—» (перевірка C06); рядки-коментарі не друкуються
    assert not [ln for ln in tables.splitlines() if "—" in ln and not ln.lstrip().startswith("%")]


def test_check_mode_detects_drift(tmp_path):
    out, tex, _ = run(tmp_path)
    args = ["--seed", "7", "--learners", str(LEARNERS), "--content", str(FIXTURE),
            "--out", str(out), "--tex-out", str(tex), "--check"]
    assert sim.main(args) == 0
    macros = tex / "sim_macros.tex"
    macros.write_text(macros.read_text(encoding="utf-8").replace("100{,}0", "99{,}9"), encoding="utf-8")
    assert sim.main(args) == 1
    run(tmp_path)                                            # відновити
    results = out / "results.json"
    results.write_text(results.read_text(encoding="utf-8").replace('"seed": 7', '"seed": 8'), encoding="utf-8")
    assert sim.main(args) == 1
    assert sim.main(args[:-1] + ["--check"]) == 1            # дрейф не «лікується» перевіркою


# --- додаткові тести: метрики здатні знайти порушення, а не лише звітувати про успіх -------------------------------------

def test_replay_check_detects_tampering():
    a = {"decision": {"task_id": 1, "x": [1, 2]}, "mastery": {"c": {"estimate": 0.5}}}
    b = json.loads(json.dumps(a))
    assert sim_metrics.records_equal(a, b)
    b["mastery"]["c"]["estimate"] = 0.5000001
    assert not sim_metrics.records_equal(a, b)


def test_hidden_parameters_are_misspecified_and_in_range():
    import random
    values = [sim_generator.draw_true_params(random.Random(i)) for i in range(50)]
    for p in values:
        for key, (lo, hi) in sim_generator.TRUE_RANGES.items():
            assert lo <= getattr(p, key) <= hi
        assert p.p_g + p.p_s < 1
    assert len({p.p_l0 for p in values}) > 40                # не константа й не A-BKT-1


def test_pct_never_rounds_up_to_100():
    assert sim_metrics.pct(1, 1) == "100{,}0"
    assert sim_metrics.pct(9999, 10000) == "99{,}9"
    assert sim_metrics.pct(0, 0) == "100{,}0"


def test_sensitivity_default_cell_matches_exact_values(tmp_path):
    from fractions import Fraction
    import student_model
    cell = sim_metrics.sensitivity_cell(student_model.DEFAULT_PARAMS)
    assert cell["k_prior"] == 3                              # xai-design §4.5
    assert abs(cell["almost_from"] - float(Fraction(34, 43))) < 1e-6   # xai-design §4.6


def test_glue_matches_app_compute_state(tmp_path):
    """Склейка WP9 -- дзеркало app.compute_state; перевіряємо збіг записів, якщо Flask доступний."""
    pytest.importorskip("flask")
    pytest.importorskip("dotenv")
    import os
    import sim_glue
    os.environ.setdefault("INS_DB_PATH", str(tmp_path / "x.db"))
    try:
        import app as project_app
    except Exception as exc:                                  # noqa: BLE001 -- середовище без залежностей застосунку
        pytest.skip(f"app не імпортується: {exc}")
    world = sim_glue.load_world(str(FIXTURE))
    learner = sim_generator.simulate_learner(world, 1, 11, policy="mixed")
    attempts = learner["attempts"]
    app_state = project_app.compute_state(attempts, world.concepts, world.tasks,
                                          config_hash_value=world.config_hash)
    mine = sim_glue.compute_state(world, attempts)
    assert json.dumps(app_state["records"], sort_keys=True, default=str) == \
        json.dumps(mine["records"], sort_keys=True, default=str)


# --- перевірки не порожні: багатший зміст і навмисно зламана система ------------------------------------------------

@pytest.fixture(scope="module")
def rich_content(tmp_path_factory):
    """Фікстура, в якій кожне поняття має 6 завдань (клони), щоб учні доходили до опанування й були зниження міток."""
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    tasks = list(data["tasks"])
    for c in data["concepts"]:
        own = [t for t in tasks if t["concept"] == c["id"]]
        for n in range(len(own), 6):
            clone = json.loads(json.dumps(own[0]))
            clone["id"] = f"{c['id']}-x{n + 1:02d}"
            clone["position"] = n + 1
            clone["title"] = f"{own[0]['title']} {n + 1}"
            tasks.append(clone)
    data["tasks"] = tasks
    path = tmp_path_factory.mktemp("rich") / "rich.json"
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return path


def test_rich_content_exercises_mastery_and_label_flips(rich_content, tmp_path):
    out, tex = tmp_path / "d", tmp_path / "t"
    assert sim.main(["--seed", "5", "--learners", "40", "--content", str(rich_content),
                     "--out", str(out), "--tex-out", str(tex)]) == 0
    m = json.loads((out / "results.json").read_text(encoding="utf-8"))["metrics"]
    assert m["e1_next_wrong"]["checked"] > 0                    # були опановані теми
    assert m["label_stability"]["downgrades"] > 0               # мітки не «липкі»
    for key in ("replay_equality", "e3_counterfactual", "e1_largest_change", "e1_next_wrong", "contrastive"):
        sect = m[key]
        assert sect.get("equal", sect.get("correct", sect.get("holds"))) == sect["total" if "total" in sect else "checked"]
    assert m["contrastive"]["by_reason"]["stuck_review"]["checked"] > 0
    assert m["student_text"]["violations"] == 0


def test_e3_check_detects_off_by_one_k(monkeypatch):
    import sim_glue
    import student_model
    world = sim_glue.load_world(str(FIXTURE))
    learner = sim_generator.simulate_learner(world, 0, 1)
    real = student_model.attempts_to_mastery
    monkeypatch.setattr(student_model, "attempts_to_mastery",
                        lambda m, *a, **kw: None if real(m, *a, **kw) is None else real(m, *a, **kw) + 1)
    tally = sim_metrics.analyze_learner(world, learner)
    assert tally.c["e3"]["correct"] < tally.c["e3"]["checked"]


def test_text_check_detects_violation(monkeypatch):
    import explain
    import sim_glue
    world = sim_glue.load_world(str(FIXTURE))
    learner = sim_generator.simulate_learner(world, 0, 1)
    monkeypatch.setattr(explain, "MAX_WORDS", 2)
    tally = sim_metrics.analyze_learner(world, learner)
    assert tally.c["student_text"]["violations"] > 0


def test_replay_check_detects_changed_online_state():
    import sim_glue
    world = sim_glue.load_world(str(FIXTURE))
    learner = sim_generator.simulate_learner(world, 0, 1)
    learner["digests"][2] = "0" * 64
    tally = sim_metrics.analyze_learner(world, learner)
    assert tally.c["replay"]["equal"] == tally.c["replay"]["total"] - 1


def test_contrastive_check_detects_broken_perturbation(monkeypatch):
    """Якщо збурення не змінює результату (відрізаємо селектор від оцінок), метрика F4 має це виявити."""
    import sim_glue
    import selector
    world = sim_glue.load_world(str(FIXTURE))
    learner = sim_generator.simulate_learner(world, 0, 1)
    monkeypatch.setattr(selector, "unlocked", lambda concept, estimates, threshold: tuple(concept.prereqs))
    tally = sim_metrics.analyze_learner(world, learner)
    con = tally.c["contrastive"]
    assert sum(v for k, v in con.items() if k.startswith("holds:")) < sum(v for k, v in con.items() if k.startswith("checked:"))


# --- причина завершення сеансу й опис порівняння порядків -----------------------------------------------------------

def test_simulate_learner_records_end_reason():
    """Адаптивний сеанс закінчується правилом останнього рішення без завдання (R-3 або R-END), фіксований -- своїми
    умовами; обмеження кількості відвідувань позначається окремо."""
    import sim_glue
    world = sim_glue.load_world(str(FIXTURE))
    for i in range(LEARNERS):
        for policy in ("adaptive", "mixed"):
            learner = sim_generator.simulate_learner(world, i, 7, policy=policy)
            final = sim_glue.compute_state(world, learner["attempts"])["records"]["decision"]
            if learner["end_reason"] == "max_visits":
                continue
            assert final["task_id"] is None
            assert learner["end_reason"] == final["rule_id"] and final["rule_id"] in ("R-3", "R-END")
        fixed = sim_generator.simulate_learner(world, i, 7, policy="fixed")
        assert fixed["end_reason"] in ("all_tasks", "all_mastered", "max_visits")
    capped = sim_generator.simulate_learner(world, 0, 7, policy="fixed", max_visits=1)
    assert capped["visits"] == 1 and capped["end_reason"] == "max_visits"
    capped = sim_generator.simulate_learner(world, 0, 7, policy="adaptive", max_visits=1)
    assert capped["end_reason"] == "max_visits"


def test_policy_summary_counts_end_reasons_and_single_concept():
    import sim_glue
    world = sim_glue.load_world(str(FIXTURE))
    learners = [sim_generator.simulate_learner(world, i, 7, policy="adaptive") for i in range(LEARNERS)]
    summary = sim_metrics.policy_summary(learners)
    expected = {}
    for learner in learners:
        expected[learner["end_reason"]] = expected.get(learner["end_reason"], 0) + 1
    assert summary["end_reasons"] == expected
    assert sum(summary["end_reasons"].values()) == LEARNERS
    one = sum(1 for l in learners if len({a["concept_id"] for a in l["attempts"]}) == 1)
    assert summary["learners_one_concept_only"] == one


def test_sim_tables_have_the_d51_form(default_run):
    """D51/D56/D57 (plan T6b): in-text longtables with \\thd heads repeated after «Продовж. табл.», no local
    \\tabcolsep."""
    _, tex, _ = default_run
    tables = (tex / "sim_tables.tex").read_text(encoding="utf-8")
    extra = (tex / "sim_tables_extra.tex").read_text(encoding="utf-8")
    for text in (tables, extra):
        assert style_problems(text) == []
        assert "\\begin{table}" not in text
    assert tables.count("\\begin{longtable}") == 2 and extra.count("\\begin{longtable}") == 2
    assert thd_row("Метрика", "Значення", "Ціль") in tables
    assert thd_row("Причина", "Збурення", "Перевірено", "Виконано") in tables
    assert thd_row("Параметр", "Значення", "$k(P(L_0))$", "Початок смуги (оцінка)") in extra
    assert thd_row("Показник", "Адаптивний", "Фіксований") in extra


def test_sensitivity_table_shows_invalid_grid_values(default_run):
    """R1-033: a grid value that breaks the model constraints is listed, marked as inadmissible, with a note after
    the table; k and the band start still come from the admissible values only."""
    _, tex, res = default_run
    extra = (tex / "sim_tables_extra.tex").read_text(encoding="utf-8")
    label = "\\label{tab:sim-sensitivity}"
    table = extra[extra.index(label):extra.index("\\end{longtable}", extra.index(label))]
    after = extra[extra.index("\\end{longtable}", extra.index(label)):extra.index("tab:sim-policies")]
    names = {"p_l0": "$P(L_0)$", "p_t": "$P(T)$", "p_g": "$P(G)$", "p_s": "$P(S)$"}
    invalid = 0
    for row in res["extras"]["sensitivity"]["one_at_a_time"]:
        line = next(ln for ln in table.splitlines() if ln.strip().startswith(names[row["parameter"]] + " &"))
        for c in row["cells"]:
            value = f"{c['value']:.2f}".replace(".", "{,}")
            assert value in line, (row["parameter"], value)
            if not c["valid"]:
                invalid += 1
                assert value + " (недопустиме" in line, (row["parameter"], value)
    assert invalid >= 1                                   # P(L0) = 0,10 breaks C-4 (P(L0) <= L*)
    p_l0 = next(ln for ln in table.splitlines() if ln.strip().startswith("$P(L_0)$ &"))
    assert "0{,}10 (недопустиме: $P(L_0) \\le L^{*}$)" in p_l0
    assert "& 3 &" in p_l0                                # k from the admissible values (0,20–0,40)
    assert "Примітка" in after and "недопустим" in after.lower() and "L^{*}" in after


def test_policy_table_reports_end_reasons_honestly(default_run):
    _, tex, res = default_run
    text = (tex / "sim_tables_extra.tex").read_text(encoding="utf-8")
    pol = res["extras"]["policy_comparison"]
    for name in ("adaptive", "fixed"):
        assert "end_reasons" in pol[name] and "learners_one_concept_only" in pol[name]
    label = "\\label{tab:sim-policies}"
    table = text[text.rindex("\\begin{longtable}", 0, text.index(label)):]
    caption = table[table.index("\\caption"):table.index(label)]
    assert "синтетичн" in caption and "описово" in caption and "не пропонує завдання" in caption
    assert "правилом R-3" in table and "правилом R-END" in table
    assert "лише одне поняття" in table
    assert "A-BKT" not in text                               # у тексті роботи позначення не визначено
    assert not [ln for ln in text.splitlines() if "—" in ln and not ln.lstrip().startswith("%")]


# --- R1-009: причини без збурення видно в примітці таблиці; R1-031: покриття й величини порівняння в макросах -------

def _macro(text, name):
    m = re.search(r"\\newcommand\{\\" + name + r"\}\{((?:[^{}]|\{,\}|\\,)*)\}", text)
    assert m, name
    return m.group(1)


def _synthetic_results(res, by_reason):
    out = json.loads(json.dumps(res))
    con = out["metrics"]["contrastive"]
    con["by_reason"] = by_reason
    con["checked"] = sum(v["checked"] for v in by_reason.values())
    con["holds"] = sum(v["holds"] for v in by_reason.values())
    return out


def test_contrastive_table_note_reports_unperturbed_reasons(default_run):
    import sim_output
    _, _, res = default_run
    by_reason = {"concept_locked": {"seen": 438437, "checked": 438437, "holds": 438437},
                 "later_in_concept": {"seen": 10665, "checked": 0, "holds": 0},
                 "another_in_progress": {"seen": 10134, "checked": 0, "holds": 0},
                 "later_concept": {"seen": 3227, "checked": 0, "holds": 0}}
    fake = _synthetic_results(res, by_reason)
    tables = sim_output.tables_tex(fake)
    label = "\\label{tab:sim-contrastive}"
    after = tables[tables.index("\\end{longtable}", tables.index(label)):]
    note = next(ln for ln in after.splitlines() if "Примітка" in ln)
    for reason in ("another\\_in\\_progress", "later\\_concept", "later\\_in\\_concept"):
        assert "\\texttt{" + reason + "}" in note
    assert "3 з 4" in note                                   # причин без збурення з усіх, що траплялися
    assert "24\\,026 з 462\\,463" in note                    # виключень без збурення з усіх виключень
    assert "5{,}2\\%" in note                                # частка прогалини округлена вгору, а не усічена
    assert "усунула саме цю причину" in note                 # що означає «Виконано» (R1-009, XD-01)
    macros = sim_output.macros_tex(fake)
    assert (_macro(macros, "SimReasonsSeen"), _macro(macros, "SimUnperturbedReasons")) == ("4", "3")
    assert _macro(macros, "SimUnperturbedExclusions") == "24\\,026"
    assert _macro(macros, "SimExclusionsSeen") == "462\\,463"
    assert _macro(macros, "SimUnperturbedPct") == "5{,}2"
    # усі причини мають збурення -> примітки про прогалину немає, макроси нульові
    full = _synthetic_results(res, {"concept_locked": {"seen": 5, "checked": 5, "holds": 5}})
    assert "без визначеного збурення" not in sim_output.tables_tex(full)
    assert _macro(sim_output.macros_tex(full), "SimUnperturbedReasons") == "0"
    assert _macro(sim_output.macros_tex(full), "SimUnperturbedPct") == "0{,}0"


def test_contrastive_note_in_real_run_matches_results(default_run):
    _, tex, res = default_run
    by_reason = res["metrics"]["contrastive"]["by_reason"]
    untested = sorted(r for r, i in by_reason.items() if not i["checked"])
    macros = (tex / "sim_macros.tex").read_text(encoding="utf-8")
    assert _macro(macros, "SimUnperturbedReasons") == str(len(untested))
    assert _macro(macros, "SimReasonsSeen") == str(len(by_reason))
    seen = sum(i["seen"] for i in by_reason.values())
    gap = sum(by_reason[r]["seen"] for r in untested)
    assert _macro(macros, "SimExclusionsSeen") == sim_metrics_num(seen)
    assert _macro(macros, "SimUnperturbedExclusions") == sim_metrics_num(gap)


def sim_metrics_num(n):
    import sim_output
    return sim_output.num(n)


def test_coverage_and_policy_macros_come_from_results(default_run):
    import sim_output
    _, tex, res = default_run
    macros = (tex / "sim_macros.tex").read_text(encoding="utf-8")
    lab = res["metrics"]["label_stability"]
    a, f = res["extras"]["policy_comparison"]["adaptive"], res["extras"]["policy_comparison"]["fixed"]
    assert _macro(macros, "SimPairsObserved") == sim_output.num(lab["learner_concepts_observed"])
    assert _macro(macros, "SimPairsTotal") == sim_output.num(lab["learner_concepts"])
    assert _macro(macros, "SimPairsObservedPct") == sim_metrics.pct(lab["learner_concepts_observed"],
                                                                     lab["learner_concepts"])
    assert _macro(macros, "SimPolicyLearners") == sim_output.num(a["learners"]) == sim_output.num(f["learners"])
    assert _macro(macros, "SimAdaptiveEndRThree") == sim_output.num(a["end_reasons"].get("R-3", 0))
    assert _macro(macros, "SimAdaptiveEndRThreeFirst") == sim_output.num(a["end_r3_first_concept"])
    assert _macro(macros, "SimAdaptiveOneConcept") == sim_output.num(a["learners_one_concept_only"])
    assert _macro(macros, "SimAdaptiveMasteredShare") == sim_output.dec(a["mean_share_mastered_by_estimate"])
    assert _macro(macros, "SimFixedMasteredShare") == sim_output.dec(f["mean_share_mastered_by_estimate"])
    # з реальних прогонів: R-3 у першій темі не більше, ніж усіх завершень R-3
    assert a["end_r3_first_concept"] <= a["end_reasons"].get("R-3", 0)
    names = re.findall(r"\\newcommand\{\\(\w+)\}", macros)
    assert all(re.fullmatch(r"Sim[A-Za-z]+", n) for n in names) and len(names) == len(set(names))


def test_learner_records_end_concept_and_summary_counts_r3_in_first_concept():
    """R1-031: адаптивний сеанс, що закінчився R-3, фіксує тему застрягання; summary рахує R-3 у першій темі програми
    (у ній немає передумов для повторення, тож селектор передає учня вчителеві)."""
    import sim_glue
    world = sim_glue.load_world(str(FIXTURE))
    first = world.concept_ids[0]
    learners = [sim_generator.simulate_learner(world, i, 7, policy="adaptive") for i in range(LEARNERS)]
    for learner in learners:
        final = sim_glue.compute_state(world, learner["attempts"])["records"]["decision"]
        if learner["end_reason"] == "R-3":
            r3 = next(c for c in final["rules_checked"] if c["rule_id"] == "R-3")
            assert learner["end_concept_id"] == r3["detail"]["concept_id"]
        else:
            assert learner["end_concept_id"] is None
    summary = sim_metrics.policy_summary(learners, first_concept_id=first)
    assert summary["end_r3_first_concept"] == sum(
        1 for l in learners if l["end_reason"] == "R-3" and l["end_concept_id"] == first)
    assert any(l["end_reason"] == "R-3" for l in learners)
