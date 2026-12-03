"""Тести робочого прикладу BKT (scripts/spec/bkt_worked_example.py): точні значення -- оракули для WP3."""
import importlib.util
from fractions import Fraction as F
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "spec" / "bkt_worked_example.py"
spec = importlib.util.spec_from_file_location("bkt_worked_example", SCRIPT)
bkt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bkt)
P = bkt.PARAMS


def test_posterior_and_update_hand_computed():
    # m = 1/5: правильно -> (1/5*9/10) / (1/5*9/10 + 4/5*1/5) = 9/17
    assert bkt.posterior(F(1, 5), True, P) == F(9, 17)
    # неправильно -> (1/5*1/10) / (1/5*1/10 + 4/5*4/5) = 1/33
    assert bkt.posterior(F(1, 5), False, P) == F(1, 33)
    # перехід: x + (1 - x) * 1/10
    assert bkt.update(F(1, 5), True, P) == F(9, 17) + (1 - F(9, 17)) * F(1, 10)


def test_estimate_is_after_transition():
    steps, _ = bkt.trace(bkt.EXAMPLE, P)
    for st in steps:
        assert st["after"] == bkt.transition(st["posterior"], P)
    assert steps[1]["prior"] == steps[0]["after"]  # наступний крок стартує з оцінки після переходу


def test_deltas_telescope_exactly():
    steps, _ = bkt.trace(bkt.EXAMPLE, P)
    total = sum((st["d_evidence"] + st["d_learning"] for st in steps), F(0))
    assert P["p_l0"] + total == steps[-1]["after"]


def test_observation_roles():
    _, roles = bkt.trace(bkt.EXAMPLE, P)
    assert dict(roles) == {
        1: "try", 2: "duplicate", 3: "obs_correct", 4: "after_resolved", 5: "obs_correct",
        6: "try", 7: "try", 8: "obs_incorrect", 9: "after_resolved", 10: "obs_correct", 11: "obs_correct",
    }


def test_k_from_prior_is_minimal():
    k = bkt.attempts_to_mastery(P["p_l0"], P)
    assert k == 3
    m = P["p_l0"]
    for _ in range(k - 1):
        m = bkt.update(m, True, P)
    assert m < bkt.THETA
    assert bkt.update(m, True, P) >= bkt.THETA


def test_almost_boundary_exact():
    m_star = bkt.almost_boundary(P)
    assert m_star == F(34, 43)
    assert bkt.update(m_star, True, P) == bkt.THETA


def test_wrong_answer_fixed_point():
    l_star = F(4, 35)
    assert abs(bkt.wrong_answer_fixed_point(P) - float(l_star)) < 1e-12
    assert bkt.update(l_star, False, P) == l_star
    assert P["p_l0"] > l_star  # тому неправильна відповідь ніколи не підвищує оцінку


def test_levels_follow_k():
    steps, _ = bkt.trace(bkt.EXAMPLE, P)
    levels = [bkt.level(st["after"], i + 1, P) for i, st in enumerate(steps)]
    assert levels == ["learning", "almost", "learning", "almost", "mastered"]
    assert bkt.level(P["p_l0"], 0, P) == "not_started"
