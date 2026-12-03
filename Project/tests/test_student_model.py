"""Тести WP3: student_model.py (BKT зі спостереженнями «одне завдання — одне спостереження»).

Оракул -- точні дроби з робочого прикладу xai-design §4.7 (scripts/spec/bkt_worked_example.py); константи скопійовано
сюди, щоб Project/ лишався самодостатнім. Функції моделі арифметично-узагальнені: з параметрами Fraction вони дають
точні значення, з float -- значення в межах 1e-12.
"""
import json
import math
import random
from fractions import Fraction as F

import pytest

import student_model as sm
from student_model import AttemptIn, BKTParams, DEFAULT_PARAMS, Step, Trace

# Ті самі припущення A-BKT-1..5, але точними дробами
EXACT = BKTParams(p_l0=F(1, 5), p_t=F(1, 10), p_g=F(1, 5), p_s=F(1, 10))
THETA_EXACT = F(19, 20)


def att(aid, task, passed, code_hash, concept="c", origin="check"):
    return AttemptIn(id=aid, task_id=task, concept_id=concept, passed=passed, code_sha256=code_hash, origin=origin)


# Робочий приклад xai-design §4.7: завдання t1..t5 -> id 1..5, одне поняття «c»
WORKED = [
    att(1, 1, False, "h1"),
    att(2, 1, False, "h1"),
    att(3, 1, True, "h2"),
    att(4, 1, True, "h2"),
    att(5, 2, True, "h3"),
    att(6, 3, False, "h4"),
    att(7, 3, False, "h5"),
    att(8, 3, False, "h6"),
    att(9, 3, True, "h7"),
    att(10, 4, True, "h8"),
    att(11, 5, True, "h9"),
]
WORKED_ROLES = {
    1: "try", 2: "duplicate", 3: "obs_correct", 4: "after_resolved", 5: "obs_correct",
    6: "try", 7: "try", 8: "obs_incorrect", 9: "after_resolved", 10: "obs_correct", 11: "obs_correct",
}
# (attempt_id, task_id, correct, prior, posterior, after) -- точні значення оракула
WORKED_STEPS = [
    (3, 1, True, F(1, 5), F(9, 17), F(49, 85)),
    (5, 2, True, F(49, 85), F(49, 57), F(83, 95)),
    (8, 3, False, F(83, 95), F(83, 179), F(463, 895)),
    (10, 4, True, F(463, 895), F(463, 559), F(2363, 2795)),
    (11, 5, True, F(2363, 2795), F(2363, 2459), F(11863, 12295)),
]
WORKED_FINAL = F(11863, 12295)
WORKED_LEVELS = ["learning", "almost", "learning", "almost", "mastered"]
WORKED_K = [2, 1, 2, 1, 0]


def prefix(attempt_id):
    """Спроби робочого прикладу до attempt_id включно."""
    return [a for a in WORKED if a.id <= attempt_id]


def iterate_correct(m, k, params):
    for _ in range(k):
        m = sm.update(m, True, params)
    return m


# --- рівняння (B1)-(B3) -------------------------------------------------------------------------------------------

def test_posterior_correct_hand_computed():
    # (1/5 * 9/10) / (1/5 * 9/10 + 4/5 * 1/5) = 9/17
    assert sm.posterior(F(1, 5), True, EXACT) == F(9, 17)
    assert abs(sm.posterior(0.2, True, DEFAULT_PARAMS) - 9 / 17) <= 1e-12


def test_posterior_incorrect_hand_computed():
    # (1/5 * 1/10) / (1/5 * 1/10 + 4/5 * 4/5) = 1/33
    assert sm.posterior(F(1, 5), False, EXACT) == F(1, 33)
    assert abs(sm.posterior(0.2, False, DEFAULT_PARAMS) - 1 / 33) <= 1e-12


def test_transition_hand_computed():
    # 9/17 + (1 - 9/17) * 1/10 = 49/85
    assert sm.transition(F(9, 17), EXACT) == F(49, 85)
    assert sm.update(F(1, 5), True, EXACT) == F(49, 85)
    assert abs(sm.transition(9 / 17, DEFAULT_PARAMS) - 49 / 85) <= 1e-12
    # (B4) прогноз правильної відповіді: m(1 - S) + (1 - m)G
    assert sm.p_correct(F(1, 5), EXACT) == F(1, 5) * F(9, 10) + F(4, 5) * F(1, 5)


def test_estimate_is_after_transition():
    tr = sm.trace("c", WORKED, EXACT, THETA_EXACT)
    for st in tr.steps:
        assert st.after == sm.transition(st.posterior, EXACT)
        assert st.posterior == sm.posterior(st.prior, st.correct, EXACT)
    for prev, nxt in zip(tr.steps, tr.steps[1:]):
        assert nxt.prior == prev.after
    assert tr.estimate == tr.steps[-1].after
    # рівень і k читають оцінку після переходу, а не апостеріорну
    rec = tr.to_record(remaining_tasks=0)
    assert rec["estimate"] == tr.steps[-1].after
    assert rec["k"] == sm.attempts_to_mastery(tr.steps[-1].after, EXACT, THETA_EXACT)


# --- траса ----------------------------------------------------------------------------------------------------------

def test_trace_no_attempts_equals_prior():
    tr = sm.trace("c", [])
    assert tr.steps == ()
    assert tr.roles == ()
    assert tr.estimate == 0.2
    assert sm.level(tr) == "not_started"
    # спроби іншого поняття не впливають
    tr_other = sm.trace("c", [att(1, 1, True, "x", concept="d")])
    assert tr_other.estimate == 0.2 and tr_other.steps == ()


def test_trace_matches_worked_example():
    exact = sm.trace("c", WORKED, EXACT, THETA_EXACT)
    got = [(s.attempt_id, s.task_id, s.correct, s.prior, s.posterior, s.after) for s in exact.steps]
    assert got == WORKED_STEPS
    assert exact.estimate == WORKED_FINAL

    flt = sm.trace("c", WORKED)
    assert [(s.attempt_id, s.task_id, s.correct) for s in flt.steps] == [w[:3] for w in WORKED_STEPS]
    for s, w in zip(flt.steps, WORKED_STEPS):
        assert abs(s.prior - float(w[3])) <= 1e-12
        assert abs(s.posterior - float(w[4])) <= 1e-12
        assert abs(s.after - float(w[5])) <= 1e-12
    assert abs(flt.estimate - float(WORKED_FINAL)) <= 1e-12

    obs_ids = [w[0] for w in WORKED_STEPS]
    assert [sm.level(sm.trace("c", prefix(i))) for i in obs_ids] == WORKED_LEVELS
    assert [sm.level(sm.trace("c", prefix(i), EXACT, THETA_EXACT)) for i in obs_ids] == WORKED_LEVELS
    assert [sm.trace("c", prefix(i)).to_record(0)["k"] for i in obs_ids] == WORKED_K


def test_trace_deltas_sum_to_estimate():
    exact = sm.trace("c", WORKED, EXACT, THETA_EXACT)
    for s in exact.steps:
        assert s.d_evidence == s.posterior - s.prior
        assert s.d_learning == s.after - s.posterior
        assert s.delta == s.after - s.prior
        assert s.d_evidence + s.d_learning == s.delta
    # (B5) точна телескопічна тотожність
    assert EXACT.p_l0 + sum((s.delta for s in exact.steps), F(0)) == exact.estimate
    assert sum((s.delta for s in exact.steps), F(0)) == F(9404, 12295)

    flt = sm.trace("c", WORKED)
    assert abs(DEFAULT_PARAMS.p_l0 + sum(s.delta for s in flt.steps) - flt.estimate) <= 1e-9
    assert abs(DEFAULT_PARAMS.p_l0 + sum(s.d_evidence + s.d_learning for s in flt.steps) - flt.estimate) <= 1e-9
    # те саме у записі, який рендерить explain.py
    rec = flt.to_record(0)
    assert abs(rec["params"]["p_l0"] + sum(s["delta"] for s in rec["steps"]) - rec["estimate"]) <= 1e-9


def test_trace_deltas_sum_to_estimate_random_sequences():
    """Властивість (B5) і C-4 на випадкових (детермінованих) послідовностях спроб."""
    rng = random.Random(20261127)
    for _ in range(200):
        attempts = []
        for aid in range(1, rng.randint(0, 40) + 1):
            attempts.append(att(aid, rng.randint(1, 6), rng.random() < 0.55, f"h{rng.randint(1, 5)}"))
        exact = sm.trace("c", attempts, EXACT, THETA_EXACT)
        assert EXACT.p_l0 + sum((s.delta for s in exact.steps), F(0)) == exact.estimate
        for s in exact.steps:
            assert (s.delta > 0) if s.correct else (s.delta < 0)
        flt = sm.trace("c", attempts)
        assert abs(0.2 + sum(s.delta for s in flt.steps) - flt.estimate) <= 1e-9


def test_trace_replay_identical():
    """F3: повторне обчислення з тих самих спроб дає ідентичну трасу й запис."""
    a = sm.trace("c", WORKED)
    b = sm.trace("c", list(WORKED))
    assert a == b
    assert a.to_record(2) == b.to_record(2)
    assert json.dumps(a.to_record(2), sort_keys=True) == json.dumps(b.to_record(2), sort_keys=True)


def test_traces_independent_per_concept():
    mixed = [att(100 + a.id, a.task_id + 10, a.passed, a.code_sha256, concept="d") for a in WORKED]
    allatt = sorted(WORKED + mixed, key=lambda a: a.id)
    res = sm.traces(["c", "d", "e"], allatt)
    assert list(res) == ["c", "d", "e"]
    assert res["c"] == sm.trace("c", WORKED)
    assert [s.after for s in res["d"].steps] == [s.after for s in res["c"].steps]
    assert res["e"].steps == () and res["e"].estimate == 0.2


# --- ролі спроб (A-OBS-1) -------------------------------------------------------------------------------------------

def test_observation_roles_worked_example():
    counted, roles = sm.observations(WORKED)
    assert {r.attempt_id: r.role for r in roles} == WORKED_ROLES
    assert [r.attempt_id for r in roles] == [a.id for a in WORKED]
    assert all(r.task_id == a.task_id for r, a in zip(roles, WORKED))
    assert counted == [(w[0], w[1], w[2]) for w in WORKED_STEPS]
    assert all(r.role in sm.ROLES for r in roles)
    tr = sm.trace("c", WORKED)
    assert tr.roles == tuple(roles)


def test_duplicate_code_not_counted():
    # той самий код, що й попередня спроба цього завдання, не рахується до K_TRIES
    attempts = [att(1, 1, False, "a"), att(2, 1, False, "a"), att(3, 1, False, "a"), att(4, 1, False, "b")]
    counted, roles = sm.observations(attempts)
    assert [r.role for r in roles] == ["try", "duplicate", "duplicate", "try"]
    assert counted == []
    # дублікат -- лише щодо попередньої спроби ТОГО САМОГО завдання
    attempts = [att(1, 1, False, "a"), att(2, 2, False, "a"), att(3, 1, False, "b"), att(4, 1, False, "a")]
    counted, roles = sm.observations(attempts)
    assert [r.role for r in roles] == ["try", "try", "try", "obs_incorrect"]
    assert counted == [(4, 1, False)]


def test_after_resolved_not_counted():
    base = [att(1, 1, True, "a")]
    more = base + [att(2, 1, True, "b"), att(3, 1, False, "c"), att(4, 1, False, "d"), att(5, 1, False, "e")]
    counted, roles = sm.observations(more)
    assert [r.role for r in roles] == ["obs_correct"] + ["after_resolved"] * 4
    assert counted == [(1, 1, True)]
    # повторне надсилання розв'язаного завдання не змінює оцінку (anti-gaming)
    assert sm.trace("c", more).estimate == sm.trace("c", base).estimate


def test_k_tries_failures_give_one_incorrect_observation():
    attempts = [att(i, 1, False, f"h{i}") for i in range(1, 6)]
    counted, roles = sm.observations(attempts)
    assert [r.role for r in roles] == ["try", "try", "obs_incorrect", "after_resolved", "after_resolved"]
    assert counted == [(3, 1, False)]
    tr = sm.trace("c", attempts, EXACT, THETA_EXACT)
    assert len(tr.steps) == 1 and tr.steps[0].after == sm.update(F(1, 5), False, EXACT)
    # K_TRIES -- параметр
    counted2, roles2 = sm.observations(attempts, k_tries=2)
    assert [r.role for r in roles2][:2] == ["try", "obs_incorrect"]
    assert counted2 == [(2, 1, False)]
    # розв'язано на K_TRIES-й різній спробі -> «правильно»
    ok_third = [att(1, 1, False, "a"), att(2, 1, False, "b"), att(3, 1, True, "c")]
    assert sm.observations(ok_third)[0] == [(3, 1, True)]


def test_legacy_and_no_concept_roles_ignored():
    attempts = [
        att(1, 1, True, "", origin="legacy"),        # перенесено з task_done
        att(2, 7, True, "x", concept=None),          # завдання без поняття (додав учитель)
        att(3, 1, False, ""),                        # той самий хеш, що й legacy, але legacy не впливає на дублікати
        att(4, 1, True, "y"),
    ]
    counted, roles = sm.observations(attempts)
    assert [r.role for r in roles] == ["legacy", "no_concept", "try", "obs_correct"]
    assert counted == [(4, 1, True)]
    tr = sm.trace("c", attempts)
    assert [r.role for r in tr.roles] == ["legacy", "try", "obs_correct"]   # no_concept не належить поняттю c
    assert len(tr.steps) == 1
    only_legacy = sm.trace("c", [att(1, 1, True, "", origin="legacy")])
    assert only_legacy.steps == () and only_legacy.estimate == 0.2
    assert sm.level(only_legacy) == "not_started"


# --- пряма симуляція E3 (k) -------------------------------------------------------------------------------------------

def test_attempts_to_mastery_minimal():
    assert sm.attempts_to_mastery(0.2) == 3
    # межа «майже»: m* = 34/43 (точно)
    assert sm.attempts_to_mastery(F(34, 43), EXACT, THETA_EXACT) == 1
    assert sm.attempts_to_mastery(F(34, 43) - F(1, 10 ** 12), EXACT, THETA_EXACT) == 2
    assert sm.attempts_to_mastery(34 / 43) == 1
    assert sm.attempts_to_mastery(34 / 43 - 1e-9) == 2
    # мінімальність на сітці: f^k(m) >= theta, f^(k-1)(m) < theta
    for i in range(1, 100):
        m = F(i, 100)
        k = sm.attempts_to_mastery(m, EXACT, THETA_EXACT)
        assert k is not None
        assert iterate_correct(m, k, EXACT) >= THETA_EXACT
        if k > 0:
            assert iterate_correct(m, k - 1, EXACT) < THETA_EXACT


def test_attempts_to_mastery_zero_when_mastered():
    assert sm.attempts_to_mastery(0.95) == 0
    assert sm.attempts_to_mastery(0.99) == 0
    assert sm.attempts_to_mastery(THETA_EXACT, EXACT, THETA_EXACT) == 0
    assert sm.attempts_to_mastery(float(WORKED_FINAL)) == 0


def test_attempts_to_mastery_bound_T0_closed_form():
    theta = 0.95
    r = (1 - DEFAULT_PARAMS.p_s) / DEFAULT_PARAMS.p_g
    odds = lambda x: x / (1 - x)  # noqa: E731
    t0 = BKTParams(p_l0=0.2, p_t=0.0, p_g=0.2, p_s=0.1)
    for i in range(1, 95):
        m = (i + 0.37) / 100
        if m >= theta:
            continue
        k0 = math.ceil(math.log(odds(theta) / odds(m)) / math.log(r))
        assert sm.attempts_to_mastery(m, t0, theta) == k0            # T = 0: замкнена формула
        assert sm.attempts_to_mastery(m, DEFAULT_PARAMS, theta) <= k0  # T > 0: не більше


def test_attempts_to_mastery_none_beyond_cap():
    assert sm.attempts_to_mastery(0.2, cap=2) is None
    assert sm.attempts_to_mastery(0.2, cap=3) == 3
    t0 = BKTParams(p_l0=0.2, p_t=0.0, p_g=0.2, p_s=0.1)
    assert sm.attempts_to_mastery(1e-40, t0) is None   # понад K_CAP = 50
    assert sm.K_CAP == 50


# --- рівні (A-LVL-1) ------------------------------------------------------------------------------------------------

def make_trace(m, params=EXACT, threshold=THETA_EXACT, n_steps=1):
    steps = tuple(Step(attempt_id=i, task_id=i, correct=True, prior=m, posterior=m, after=m) for i in range(1, n_steps + 1))
    return Trace(concept_id="c", params=params, threshold=threshold, steps=steps, roles=())


def test_level_follows_k():
    for i in range(1, 100):
        m = F(i, 100)
        tr = make_trace(m)
        k = sm.attempts_to_mastery(m, EXACT, THETA_EXACT)
        expected = "mastered" if k == 0 else ("almost" if k is not None and k <= sm.ALMOST_K else "learning")
        assert sm.level(tr) == expected
        expected2 = "mastered" if k == 0 else ("almost" if k is not None and k <= 2 else "learning")
        assert sm.level(tr, almost_k=2) == expected2
    assert sm.level(make_trace(F(1, 2), n_steps=0)) == "not_started"
    assert set(sm.LEVELS) == {"not_started", "learning", "almost", "mastered"}


def test_almost_boundary_exact():
    m_star = F(34, 43)
    assert sm.update(m_star, True, EXACT) == THETA_EXACT
    assert sm.level(make_trace(m_star)) == "almost"
    assert sm.level(make_trace(m_star - F(1, 10 ** 12))) == "learning"
    assert sm.level(make_trace(THETA_EXACT - F(1, 10 ** 12))) == "almost"
    assert sm.level(make_trace(THETA_EXACT)) == "mastered"


# --- обмеження параметрів C-1..C-4 ------------------------------------------------------------------------------------

def test_params_validate_rejects_degenerate():
    DEFAULT_PARAMS.validate()
    EXACT.validate()
    with pytest.raises(ValueError, match="C-2"):
        BKTParams(p_l0=0.5, p_t=0.1, p_g=0.6, p_s=0.4).validate()
    with pytest.raises(ValueError, match="C-2"):
        BKTParams(p_l0=0.5, p_t=0.1, p_g=0.5, p_s=0.5).validate()
    for bad in (BKTParams(0.0, 0.1, 0.2, 0.1), BKTParams(0.2, 1.0, 0.2, 0.1),
                BKTParams(0.2, 0.1, -0.1, 0.1), BKTParams(0.2, 0.1, 0.2, 0.0)):
        with pytest.raises(ValueError, match="C-1"):
            bad.validate()


def test_params_validate_rejects_prior_below_fixed_point():
    l_star = sm.wrong_answer_fixed_point(DEFAULT_PARAMS)
    assert abs(l_star - 4 / 35) <= 1e-12
    assert sm.update(F(4, 35), False, EXACT) == F(4, 35)   # нерухома точка неправильної відповіді
    with pytest.raises(ValueError, match="C-4"):
        BKTParams(p_l0=0.11, p_t=0.1, p_g=0.2, p_s=0.1).validate()
    BKTParams(p_l0=0.12, p_t=0.1, p_g=0.2, p_s=0.1).validate()


def test_params_validate_rejects_plan_bounds():
    with pytest.raises(ValueError, match="C-3"):
        BKTParams(p_l0=0.2, p_t=0.1, p_g=0.3, p_s=0.1).validate()
    with pytest.raises(ValueError, match="C-3"):
        BKTParams(p_l0=0.2, p_t=0.1, p_g=0.2, p_s=0.2).validate()
    assert (sm.MASTERY_THRESHOLD, sm.K_TRIES, sm.ALMOST_K) == (0.95, 3, 1)
    assert DEFAULT_PARAMS == BKTParams(p_l0=0.2, p_t=0.1, p_g=0.2, p_s=0.1)


def test_correct_never_decreases_wrong_never_increases():
    l_star = F(4, 35)
    for i in range(1, 200):
        m = l_star + (1 - l_star) * F(i, 200)
        assert sm.update(m, True, EXACT) > m
        assert sm.update(m, False, EXACT) < m
    for i in range(12, 100):
        m = i / 100
        assert sm.update(m, True, DEFAULT_PARAMS) > m
        assert sm.update(m, False, DEFAULT_PARAMS) < m


# --- статус завдань і хвіст невдач --------------------------------------------------------------------------------------

def test_task_status_values():
    assert sm.task_status(WORKED) == {1: "solved", 2: "solved", 3: "failed_out", 4: "solved", 5: "solved"}
    st = sm.task_status([
        att(1, 1, False, "a"),                       # одна невдача -> in_progress
        att(2, 2, False, "a"), att(3, 2, False, "a"),  # лише дублікати після першої -> in_progress
        att(4, 3, True, "", origin="legacy"),        # перенесене виконання -> solved
        att(5, 4, True, "x", concept=None),          # завдання без поняття теж має статус
        att(6, 5, False, "a", concept=None), att(7, 5, False, "b", concept=None), att(8, 5, False, "c", concept=None),
    ])
    assert st == {1: "in_progress", 2: "in_progress", 3: "solved", 4: "solved", 5: "failed_out"}
    assert set(st.values()) <= set(sm.TASK_STATUSES)
    assert sm.task_status([]) == {}
    # спостереження з перевірки важить більше за legacy
    assert sm.task_status([att(1, 1, True, "", origin="legacy"), att(2, 1, False, "a"), att(3, 1, False, "b"),
                           att(4, 1, False, "c")]) == {1: "failed_out"}
    assert sm.task_status([att(i, 1, False, f"h{i}") for i in range(1, 4)], k_tries=4) == {1: "in_progress"}


def test_trailing_failures():
    assert sm.trailing_failures(sm.trace("c", [])) == 0
    assert sm.trailing_failures(sm.trace("c", prefix(2))) == 1    # try + duplicate
    assert sm.trailing_failures(sm.trace("c", prefix(3))) == 0    # obs_correct скидає
    assert sm.trailing_failures(sm.trace("c", prefix(8))) == 3    # try, try, obs_incorrect
    assert sm.trailing_failures(sm.trace("c", prefix(9))) == 3    # after_resolved не скидає
    assert sm.trailing_failures(sm.trace("c", WORKED)) == 0
    many = [att(i, (i - 1) // 3 + 1, False, f"h{i}") for i in range(1, 8)]
    assert sm.trailing_failures(sm.trace("c", many)) == 7


def test_trace_record_fields():
    keys = {"concept_id", "estimate", "threshold", "level", "k", "level_if_next_wrong", "largest_change",
            "n_solved", "n_failed", "remaining_tasks", "pool_short", "params", "steps", "roles"}
    tr = sm.trace("c", WORKED)
    rec = tr.to_record(remaining_tasks=0)
    assert set(rec) == keys
    assert rec["concept_id"] == "c"
    assert rec["estimate"] == tr.estimate
    assert rec["threshold"] == 0.95
    assert rec["level"] == "mastered" and rec["k"] == 0
    m_wrong = sm.update(tr.estimate, False, DEFAULT_PARAMS)
    assert rec["level_if_next_wrong"] == sm.level(make_trace(m_wrong, DEFAULT_PARAMS, 0.95))
    assert rec["largest_change"] == {"attempt_id": 3, "task_id": 1, "direction": "up"}
    assert (rec["n_solved"], rec["n_failed"]) == (4, 1)
    assert rec["remaining_tasks"] == 0 and rec["pool_short"] is False
    assert rec["params"] == {"p_l0": 0.2, "p_t": 0.1, "p_g": 0.2, "p_s": 0.1}
    step_keys = {"attempt_id", "task_id", "correct", "prior", "posterior", "after", "d_evidence", "d_learning", "delta"}
    assert all(set(s) == step_keys for s in rec["steps"])
    assert [s["attempt_id"] for s in rec["steps"]] == [3, 5, 8, 10, 11]
    assert rec["roles"][0] == {"attempt_id": 1, "task_id": 1, "role": "try"}
    assert len(rec["roles"]) == 11
    json.dumps(rec)  # звичайний JSON-сумісний dict

    # не опановано: level_if_next_wrong = null; pool_short, коли k > залишку завдань
    rec8 = sm.trace("c", prefix(8)).to_record(remaining_tasks=1)
    assert rec8["level"] == "learning" and rec8["k"] == 2
    assert rec8["level_if_next_wrong"] is None
    assert rec8["pool_short"] is True
    assert sm.trace("c", prefix(8)).to_record(remaining_tasks=2)["pool_short"] is False

    # жодних спроб
    rec0 = sm.trace("c", []).to_record(remaining_tasks=5)
    assert rec0["level"] == "not_started" and rec0["k"] == 3
    assert rec0["largest_change"] is None and rec0["steps"] == [] and rec0["roles"] == []
    assert (rec0["n_solved"], rec0["n_failed"], rec0["pool_short"]) == (0, 0, False)


def test_largest_change_is_argmax_abs_delta_latest_on_tie():
    """F4 для E1: «найбільша зміна» = argmax |Δ|; за рівності -- найпізніша спроба."""
    rng = random.Random(7)
    for _ in range(100):
        attempts = [att(a, rng.randint(1, 5), rng.random() < 0.6, f"h{rng.randint(1, 4)}") for a in range(1, 30)]
        tr = sm.trace("c", attempts)
        if not tr.steps:
            continue
        best = max(abs(s.delta) for s in tr.steps)
        latest = [s for s in tr.steps if abs(s.delta) == best][-1]
        lc = tr.to_record(0)["largest_change"]
        assert lc == {"attempt_id": latest.attempt_id, "task_id": latest.task_id,
                      "direction": "up" if latest.delta > 0 else "down"}
    tie = Trace(concept_id="c", params=EXACT, threshold=THETA_EXACT, roles=(), steps=(
        Step(1, 1, True, F(1, 5), F(1, 2), F(1, 2)),
        Step(2, 2, False, F(1, 2), F(1, 5), F(1, 5)),
    ))
    assert tie.to_record(0)["largest_change"] == {"attempt_id": 2, "task_id": 2, "direction": "down"}


# --- константи читаються під час виклику (D27; xai-design §8.3 (c)) ------------------------------------------------
# Підміна константи має змінювати не лише /about-ai і хеш, а й саме обчислення (жодних значень за замовчуванням,
# прив’язаних під час імпорту).

def test_k_tries_read_at_call_time(monkeypatch):
    attempts = [att(1, 7, False, "h1"), att(2, 7, False, "h2")]
    monkeypatch.setattr(sm, "K_TRIES", 2)
    _, roles = sm.observations(attempts)
    assert [r.role for r in roles] == ["try", "obs_incorrect"]
    assert sm.task_status(attempts) == {7: "failed_out"}
    assert [st.correct for st in sm.trace("c", attempts).steps] == [False]


def test_threshold_read_at_call_time(monkeypatch):
    monkeypatch.setattr(sm, "MASTERY_THRESHOLD", 0.5)
    tr = sm.trace("c", [att(1, 7, True, "h1")])
    assert tr.threshold == 0.5
    assert sm.traces(["c"], [])["c"].threshold == 0.5
    assert sm.attempts_to_mastery(0.6) == 0


def test_almost_k_read_at_call_time(monkeypatch):
    tr = sm.trace("c", [att(1, 7, True, "h1")])        # k = 2 при A-BKT -> learning
    assert sm.level(tr) == "learning"
    monkeypatch.setattr(sm, "ALMOST_K", 2)
    assert sm.level(tr) == "almost"
    assert tr.to_record(remaining_tasks=4)["level"] == "almost"


def test_k_cap_read_at_call_time(monkeypatch):
    assert sm.attempts_to_mastery(0.2) == 3
    monkeypatch.setattr(sm, "K_CAP", 2)
    assert sm.attempts_to_mastery(0.2) is None


def test_default_params_read_at_call_time(monkeypatch):
    other = BKTParams(p_l0=0.3, p_t=0.1, p_g=0.2, p_s=0.1)
    monkeypatch.setattr(sm, "DEFAULT_PARAMS", other)
    assert sm.trace("c", []).estimate == 0.3
    assert sm.traces(["c"], [])["c"].params == other
