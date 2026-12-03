"""Tests for scripts/delphi/stats.py: statistics of a simulated Delphi study.

Expected values are computed by hand (arithmetic shown in comments) and, where
an independent implementation exists, cross-checked against numpy / scipy.
"""
import importlib.util
import math
import random
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy import stats as sps

ROOT = Path(__file__).resolve().parents[2]
# load by path under a unique name: a bare "stats" could clash with other modules on sys.path
_spec = importlib.util.spec_from_file_location("delphi_stats", ROOT / "scripts" / "delphi" / "stats.py")
ds = importlib.util.module_from_spec(_spec)
sys.modules["delphi_stats"] = ds
_spec.loader.exec_module(ds)


# ---------------------------------------------------------------- median / quantile / IQR

def test_median_odd_even():
    assert ds.median([3, 1, 2]) == 2
    assert ds.median([4, 1, 3, 2]) == 2.5  # (2 + 3) / 2


def test_median_matches_numpy_random():
    rng = random.Random(1)
    for n in range(1, 30):
        v = [rng.randint(1, 5) for _ in range(n)]
        assert ds.median(v) == pytest.approx(float(np.median(v)))


def test_median_empty_raises():
    with pytest.raises(ValueError):
        ds.median([])


def test_quantile_type7_hand_values():
    x = list(range(1, 11))  # 1..10, n = 10
    # q=0.25: h = (n-1)q = 2.25 -> x[2] + 0.25 (x[3]-x[2]) = 3 + 0.25 = 3.25
    assert ds.quantile_type7(x, 0.25) == pytest.approx(3.25)
    # q=0.75: h = 6.75 -> x[6] + 0.75 (x[7]-x[6]) = 7 + 0.75 = 7.75
    assert ds.quantile_type7(x, 0.75) == pytest.approx(7.75)
    assert ds.quantile_type7(x, 0.0) == 1
    assert ds.quantile_type7(x, 1.0) == 10
    assert ds.quantile_type7([7], 0.3) == 7


def test_quantile_type7_unsorted_input():
    assert ds.quantile_type7([4, 1, 3, 2], 0.25) == pytest.approx(1.75)  # h=0.75 -> 1+0.75


def test_quantile_type7_bad_q_raises():
    with pytest.raises(ValueError):
        ds.quantile_type7([1, 2, 3], 1.5)
    with pytest.raises(ValueError):
        ds.quantile_type7([], 0.5)


def test_quantile_and_iqr_match_numpy_percentile():
    rng = random.Random(2)
    for _ in range(50):
        n = rng.randint(1, 40)
        v = [rng.randint(1, 5) for _ in range(n)]
        for q in (0.0, 0.1, 0.25, 0.5, 0.75, 0.9, 1.0):
            assert ds.quantile_type7(v, q) == pytest.approx(float(np.percentile(v, 100 * q)))
        q1, q3 = np.percentile(v, [25, 75])
        assert ds.iqr(v) == pytest.approx(float(q3 - q1))


def test_iqr_hand_values():
    # [1,2,3,4]: Q1 h=0.75 -> 1.75 ; Q3 h=2.25 -> 3.25 ; IQR = 1.5
    assert ds.iqr([1, 2, 3, 4]) == pytest.approx(1.5)
    # 1..10: 7.75 - 3.25 = 4.5
    assert ds.iqr(range(1, 11)) == pytest.approx(4.5)
    assert ds.iqr([4] * 12) == 0


# ---------------------------------------------------------------- distribution

def test_distribution_counts():
    d = ds.distribution([1, 5, 5, 3, 3, 3])
    assert d == {1: 1, 2: 0, 3: 3, 4: 0, 5: 2}


def test_distribution_custom_categories_and_invalid():
    assert ds.distribution([1, 2, 2], categories=(1, 2, 3)) == {1: 1, 2: 2, 3: 0}
    with pytest.raises(ValueError):
        ds.distribution([1, 6])


# ---------------------------------------------------------------- item_consensus

def test_consensus_exactly_75_percent_agree_counts():
    # nine 4s + three 3s: share_agree = 9/12 = 0.75 (boundary, meets); sorted 3,3,3,4,...
    # Q1: h=2.75 -> 3 + 0.75 = 3.75 ; Q3 = 4 ; IQR = 0.25 <= 1
    r = [4] * 9 + [3] * 3
    res = ds.item_consensus(r)
    assert res["share_agree"] == 0.75
    assert res["iqr"] == pytest.approx(0.25)
    assert res["median"] == 4
    assert res["share_disagree"] == 0
    assert res["status"] == "consensus"


def test_consensus_just_below_75_percent_is_none():
    r = [4] * 8 + [3] * 4  # 8/12 = 0.667
    assert ds.item_consensus(r)["status"] == "none"


def test_consensus_iqr_exactly_one_meets():
    # six 4s + six 5s: Q1 (h=2.75) = 4, Q3 (h=8.25) = 5, IQR = 1 exactly; agree = 1.0
    r = [4] * 6 + [5] * 6
    res = ds.item_consensus(r)
    assert res["iqr"] == pytest.approx(1.0)
    assert res["status"] == "consensus"
    # a threshold just under 1 must fail
    assert ds.item_consensus(r, iqr_max=0.99)["status"] == "none"


def test_consensus_blocked_by_wide_iqr():
    # 5,5,5,5,4,4,4,4,4,3,3,3: agree = 9/12 = 0.75 but Q1 = 3.75, Q3 = 5 -> IQR = 1.25 > 1
    r = [5] * 4 + [4] * 5 + [3] * 3
    res = ds.item_consensus(r)
    assert res["share_agree"] == 0.75
    assert res["iqr"] == pytest.approx(1.25)
    assert res["status"] == "none"
    assert ds.item_consensus(r, iqr_max=1.25)["status"] == "consensus"


def test_rejection_boundary_75_percent():
    r = [1] * 6 + [2] * 3 + [3] * 3  # disagree = 9/12 = 0.75
    res = ds.item_consensus(r)
    assert res["share_disagree"] == 0.75
    assert res["share_agree"] == 0
    assert res["status"] == "rejection"
    # 8/12 disagree -> no status
    assert ds.item_consensus([1] * 5 + [2] * 3 + [3] * 4)["status"] == "none"


def test_consensus_median_and_shares_mixed():
    r = [1, 2, 3, 4, 5, 5, 5, 4]  # n=8
    res = ds.item_consensus(r)
    assert res["share_agree"] == pytest.approx(5 / 8)  # 4,5,5,5,4
    assert res["share_disagree"] == pytest.approx(2 / 8)
    assert res["median"] == 4  # sorted 1,2,3,4,4,5,5,5 -> (4+4)/2
    assert res["status"] == "none"


def test_consensus_empty_raises():
    with pytest.raises(ValueError):
        ds.item_consensus([])


# ---------------------------------------------------------------- stability

def test_stability_hand_value():
    r1 = [5, 5, 4, 4, 3, 3]
    r2 = [5, 4, 4, 4, 4, 3]
    # counts r1: 3:2, 4:2, 5:2 ; r2: 3:1, 4:4, 5:1 -> sum|diff| = 1+2+1 = 4 ; /(2*6) = 1/3
    assert ds.stability(r1, r2) == pytest.approx(1 / 3)


def test_stability_identical_zero_and_extreme_one():
    assert ds.stability([2, 3, 4], [4, 2, 3]) == 0  # same distribution, permuted
    # all 1 vs all 5: |N-0| + |0-N| = 2N ; /2N = 1
    assert ds.stability([1] * 12, [5] * 12) == pytest.approx(1.0)


def test_stability_boundary_015_is_stable():
    # N=20, three panelists move 4 -> 5: counts differ by 3 in two categories: 6/40 = 0.15
    r1 = [4] * 20
    r2 = [4] * 17 + [5] * 3
    v = ds.stability(r1, r2)
    assert v == pytest.approx(0.15)
    assert ds.is_stable(v)
    assert not ds.is_stable(0.151)


def test_stability_length_mismatch_raises():
    with pytest.raises(ValueError):
        ds.stability([1, 2, 3], [1, 2])
    with pytest.raises(ValueError):
        ds.stability([], [])


# ---------------------------------------------------------------- average_ranks

def test_average_ranks_hand():
    assert ds.average_ranks([10, 20, 20, 30]) == [1, 2.5, 2.5, 4]
    # 1 gets rank 1; three 3s share ranks 2,3,4 -> (2+3+4)/3 = 3
    assert ds.average_ranks([3, 1, 3, 3]) == [3, 1, 3, 3]
    assert ds.average_ranks([5]) == [1]


def test_average_ranks_matches_scipy():
    rng = random.Random(3)
    for _ in range(50):
        v = [rng.randint(1, 5) for _ in range(rng.randint(1, 25))]
        assert ds.average_ranks(v) == pytest.approx(list(sps.rankdata(v)))


# ---------------------------------------------------------------- Kendall's W

def test_kendall_identical_rankings_w_is_one():
    # three raters, same ordering (different score scales) -> W = 1
    m = [[1, 2, 3, 4], [10, 20, 30, 40], [5, 6, 8, 9]]
    res = ds.kendall_w(m)
    assert res["W"] == pytest.approx(1.0)
    assert res["m"] == 3 and res["n"] == 4 and res["df"] == 3
    # chi2 = m (n-1) W = 3*3*1 = 9 ; p = chi2.sf(9, 3)
    assert res["chi2"] == pytest.approx(9.0)
    assert res["p"] == pytest.approx(float(sps.chi2.sf(9.0, 3)))


def test_kendall_reversed_rankings_w_is_zero():
    # ranks [1,2,3] and [3,2,1] -> R = (4,4,4), S = 0 -> W = 0
    res = ds.kendall_w([[1, 2, 3], [3, 2, 1]])
    assert res["W"] == pytest.approx(0.0)
    assert res["chi2"] == pytest.approx(0.0)
    assert res["p"] == pytest.approx(1.0)


def test_kendall_hand_no_ties():
    # ranks: r1 [1,2,3], r2 [1,3,2], r3 [2,1,3] -> R = (4,6,8), mean 6
    # S = 4 + 0 + 4 = 8 ; W = 12*8 / (m^2 (n^3-n)) = 96 / (9*24) = 4/9
    res = ds.kendall_w([[1, 2, 3], [1, 3, 2], [2, 1, 3]])
    assert res["W"] == pytest.approx(4 / 9)
    assert res["chi2"] == pytest.approx(3 * 2 * 4 / 9)  # 8/3
    assert res["df"] == 2


def test_kendall_hand_with_ties():
    # rater1 [1,2,3] -> ranks [1,2,3] ; rater2 [1,1,2] -> ranks [1.5,1.5,3]
    # R = (2.5, 3.5, 6), mean = 4 -> S = 2.25 + 0.25 + 4 = 6.5
    # T1 = 0 ; T2 = 2^3 - 2 = 6 ; denominator = m^2 (n^3-n) - m*sum T = 4*24 - 2*6 = 84
    # W = 12 * 6.5 / 84 = 78/84 = 13/14
    res = ds.kendall_w([[1, 2, 3], [1, 1, 2]])
    assert res["W"] == pytest.approx(13 / 14)
    chi2 = 2 * 2 * 13 / 14  # = 26/7
    assert res["chi2"] == pytest.approx(chi2)
    # df = 2: survival function is exp(-chi2/2)
    assert res["p"] == pytest.approx(math.exp(-chi2 / 2))


def test_kendall_identity_w_equals_chi2_over_m_n_minus_1():
    rng = random.Random(4)
    for _ in range(30):
        m, n = rng.randint(2, 12), rng.randint(2, 10)
        mat = [[rng.randint(1, 5) for _ in range(n)] for _ in range(m)]
        res = ds.kendall_w(mat)
        if res["chi2"] > 0:
            assert res["W"] == pytest.approx(res["chi2"] / (m * (n - 1)))
        assert 0 <= res["W"] <= 1 + 1e-12
        assert res["p"] == pytest.approx(float(sps.chi2.sf(res["chi2"], n - 1)))


def test_kendall_one_constant_rater_formula_still_applies():
    # rater1 constant -> ranks (2,2,2), T1 = 24 ; rater2 [1,2,3]
    # R = (3,4,5), S = 2 ; denominator = 4*24 - 2*24 = 48 ; W = 24/48 = 0.5
    res = ds.kendall_w([[3, 3, 3], [1, 2, 3]])
    assert res["W"] == pytest.approx(0.5)


def test_kendall_all_constant_degenerate_no_division_by_zero():
    # every rater gives all objects the same score: denominator = 0.
    # Defined behaviour: W = 0, chi2 = 0, p = 1 (no evidence of concordance).
    res = ds.kendall_w([[4, 4, 4, 4], [2, 2, 2, 2], [5, 5, 5, 5]])
    assert res["W"] == 0.0 and res["chi2"] == 0.0 and res["p"] == 1.0
    assert res["m"] == 3 and res["n"] == 4 and res["df"] == 3


def test_kendall_keys_and_input_validation():
    res = ds.kendall_w([[1, 2], [1, 2]])
    assert set(res) == {"W", "chi2", "df", "p", "m", "n"}
    with pytest.raises(ValueError):
        ds.kendall_w([[1, 2, 3], [1, 2]])  # ragged
    with pytest.raises(ValueError):
        ds.kendall_w([[1], [2]])  # fewer than 2 objects
    with pytest.raises(ValueError):
        ds.kendall_w([])


# ---------------------------------------------------------------- weighted kappa

def test_wkappa_identical_is_one():
    a = [1, 3, 5, 2, 4, 4]
    assert ds.weighted_kappa(a, a) == pytest.approx(1.0)
    assert ds.weighted_kappa(a, a, weights="linear") == pytest.approx(1.0)


def test_wkappa_hand_quadratic_and_linear():
    cats = (1, 2, 3)
    a = [1, 2, 3, 3]
    b = [1, 3, 3, 2]
    # pairs (1,1),(2,3),(3,3),(3,2); marginals both p = (.25, .25, .5)
    # quadratic weights w = (d/2)^2: observed = (0 + 1/4 + 0 + 1/4)/4 = 0.125
    # expected = 0.25 * (p1p2 + p2p1 + p2p3 + p3p2) + 1 * (p1p3 + p3p1)
    #          = 0.25 * (.0625+.0625+.125+.125) + .25 = 0.09375 + 0.25 = 0.34375 = 11/32
    # kappa = 1 - (1/8) / (11/32) = 1 - 4/11 = 7/11
    assert ds.weighted_kappa(a, b, categories=cats) == pytest.approx(7 / 11)
    # linear weights w = d/2: observed = (0.5 + 0.5)/4 = 0.25 ; expected = 0.5*.375 + 1*.25 = 0.4375
    # kappa = 1 - 0.25/0.4375 = 1 - 4/7 = 3/7
    assert ds.weighted_kappa(a, b, categories=cats, weights="linear") == pytest.approx(3 / 7)


def test_wkappa_symmetry():
    rng = random.Random(5)
    for _ in range(30):
        n = rng.randint(3, 40)
        a = [rng.randint(1, 5) for _ in range(n)]
        b = [rng.randint(1, 5) for _ in range(n)]
        for w in ("quadratic", "linear"):
            assert ds.weighted_kappa(a, b, weights=w) == pytest.approx(ds.weighted_kappa(b, a, weights=w))


def test_wkappa_constant_rater_gives_zero():
    # a all 3; b = [1,3,3,5], categories 1..5, w = (d/4)^2
    # observed = (0.25 + 0 + 0 + 0.25)/4 = 0.125 ; expected = .25*.25 + .25*.25 = 0.125 -> kappa = 0
    assert ds.weighted_kappa([3, 3, 3, 3], [1, 3, 3, 5]) == pytest.approx(0.0)


def test_wkappa_zero_expected_disagreement_documented_as_one():
    # both raters constant on the same category: expected disagreement = 0, observed = 0
    # (0/0). Defined: kappa = 1.0 (the raters agree perfectly, consistent with identical -> 1).
    assert ds.weighted_kappa([4, 4, 4], [4, 4, 4]) == 1.0


def test_wkappa_unweighted_limit_matches_cohen_formula():
    # with weights="linear" and two categories, linear = quadratic = unweighted Cohen kappa
    a = [1, 1, 2, 2, 2, 1, 2, 1]
    b = [1, 2, 2, 2, 1, 1, 2, 1]
    # po = 6/8 ; marginals a: 1:4, 2:4 ; b: 1:4, 2:4 -> pe = .25 + .25 = .5 ; kappa = (.75-.5)/.5 = .5
    assert ds.weighted_kappa(a, b, categories=(1, 2)) == pytest.approx(0.5)
    assert ds.weighted_kappa(a, b, categories=(1, 2), weights="linear") == pytest.approx(0.5)


def test_wkappa_validation():
    with pytest.raises(ValueError):
        ds.weighted_kappa([1, 2], [1])
    with pytest.raises(ValueError):
        ds.weighted_kappa([], [])
    with pytest.raises(ValueError):
        ds.weighted_kappa([1, 6], [1, 2])
    with pytest.raises(ValueError):
        ds.weighted_kappa([1, 2], [1, 2], weights="cubic")


# ---------------------------------------------------------------- within_one_agreement

def test_within_one_agreement():
    a = [1, 2, 3, 4, 5]
    b = [2, 4, 3, 5, 1]
    # |diff| = 1, 2, 0, 1, 4 -> three of five within one -> 0.6
    assert ds.within_one_agreement(a, b) == pytest.approx(0.6)
    assert ds.within_one_agreement(a, a) == 1.0
    assert ds.within_one_agreement([1, 1], [5, 5]) == 0.0
    with pytest.raises(ValueError):
        ds.within_one_agreement([1], [1, 2])
    with pytest.raises(ValueError):
        ds.within_one_agreement([], [])
