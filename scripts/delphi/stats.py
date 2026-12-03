"""Статистика симульованого дослідження за методом Дельфі (Delphi statistics).

Pure functions (stdlib + numpy/scipy). Ratings are Likert scores 1..5, one per
panelist. Formulas are given in each docstring.
"""
from __future__ import annotations

import math
from collections import Counter

import numpy as np
from scipy import stats as _sps

CATEGORIES = (1, 2, 3, 4, 5)
STABILITY_THRESHOLD = 0.15
_EPS = 1e-9  # tolerance for "meets the criterion" boundary comparisons


# ---------------------------------------------------------------- median / quantiles

def median(values) -> float:
    """Median: middle element of the sorted sample, mean of the two middle ones if n is even."""
    x = sorted(values)
    n = len(x)
    if n == 0:
        raise ValueError("median of an empty sample")
    mid = n // 2
    return x[mid] if n % 2 else (x[mid - 1] + x[mid]) / 2


def quantile_type7(values, q: float) -> float:
    """Hyndman-Fan type 7 quantile (numpy default, method="linear").

    x sorted, n = len(x), h = (n - 1) * q, lo = floor(h):
        Q(q) = x[lo] + (h - lo) * (x[lo + 1] - x[lo])   (x[lo + 1] omitted when lo = n - 1)
    """
    if not 0 <= q <= 1:
        raise ValueError("q must be in [0, 1]")
    x = sorted(values)
    n = len(x)
    if n == 0:
        raise ValueError("quantile of an empty sample")
    h = (n - 1) * q
    lo = math.floor(h)
    if lo >= n - 1:
        return x[-1]
    return x[lo] + (h - lo) * (x[lo + 1] - x[lo])


def iqr(values) -> float:
    """Interquartile range: Q3 - Q1, both by quantile_type7."""
    return quantile_type7(values, 0.75) - quantile_type7(values, 0.25)


# ---------------------------------------------------------------- distribution / consensus

def distribution(ratings, categories=CATEGORIES) -> dict:
    """Counts per category: {category: number of ratings equal to it}.

    A rating outside `categories` raises ValueError.
    """
    c = Counter(ratings)
    extra = set(c) - set(categories)
    if extra:
        raise ValueError(f"ratings outside categories: {sorted(extra)}")
    return {k: c.get(k, 0) for k in categories}


def item_consensus(ratings, iqr_max: float = 1.0, share: float = 0.75) -> dict:
    """Consensus status of one item.

    share_agree    = #(rating in {4, 5}) / N
    share_disagree = #(rating in {1, 2}) / N
    status = "consensus" if IQR <= iqr_max and share_agree >= share
             "rejection" if share_disagree >= share
             "none"      otherwise
    Boundaries are inclusive (exactly 75 % or IQR exactly 1 meets the criterion).
    """
    r = list(ratings)
    n = len(r)
    if n == 0:
        raise ValueError("no ratings")
    agree = sum(1 for v in r if v in (4, 5)) / n
    disagree = sum(1 for v in r if v in (1, 2)) / n
    spread = iqr(r)
    if spread <= iqr_max + _EPS and agree >= share - _EPS:
        status = "consensus"
    elif disagree >= share - _EPS:
        status = "rejection"
    else:
        status = "none"
    return {"median": median(r), "iqr": spread, "share_agree": agree,
            "share_disagree": disagree, "status": status}


# ---------------------------------------------------------------- stability between rounds

def stability(ratings_r1, ratings_r2, categories=CATEGORIES) -> float:
    """Between-round stability (total variation distance of the two distributions).

        stability = sum_k |f1_k - f2_k| / (2 N)

    f_k are counts of category k, N is the number of panelists (equal in both
    rounds, else ValueError). 0 = identical distributions, 1 = disjoint.
    """
    r1, r2 = list(ratings_r1), list(ratings_r2)
    if len(r1) != len(r2):
        raise ValueError("rounds must have the same number of panelists")
    n = len(r1)
    if n == 0:
        raise ValueError("no ratings")
    f1 = distribution(r1, categories)
    f2 = distribution(r2, categories)
    return sum(abs(f1[k] - f2[k]) for k in categories) / (2 * n)


def is_stable(value: float, threshold: float = STABILITY_THRESHOLD) -> bool:
    """Stable when stability <= 0.15 (inclusive)."""
    return value <= threshold + _EPS


# ---------------------------------------------------------------- ranks

def average_ranks(values) -> list:
    """Ranks 1..n in ascending order of value; a tie group gets the mean of its ranks."""
    v = list(values)
    order = sorted(range(len(v)), key=lambda i: v[i])
    ranks = [0.0] * len(v)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        avg = (i + j) / 2 + 1  # ranks i+1 .. j+1
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


# ---------------------------------------------------------------- Kendall's W

def kendall_w(matrix) -> dict:
    """Kendall's coefficient of concordance W with tie correction.

    matrix: m raters x n objects of scores (higher score = higher rank).
    Within each rater objects get average ranks; R_i is the rank sum of object i
    over raters, R_mean = m (n + 1) / 2:
        S  = sum_i (R_i - R_mean)^2
        T_j = sum over tie groups of rater j of (t^3 - t)
        W  = 12 S / (m^2 (n^3 - n) - m * sum_j T_j)
        chi2 = m (n - 1) W,  df = n - 1,  p = chi2.sf(chi2, df)
    Returns {"W", "chi2", "df", "p", "m", "n"}.

    Degenerate case: if every rater gives all objects the same score then every
    T_j = n^3 - n and the denominator is 0. Defined result: W = 0, chi2 = 0,
    p = 1 (no evidence of concordance); no division by zero occurs.
    Raises ValueError for an empty or ragged matrix or n < 2.
    """
    rows = [list(r) for r in matrix]
    m = len(rows)
    if m == 0:
        raise ValueError("empty matrix")
    n = len(rows[0])
    if n < 2:
        raise ValueError("need at least 2 objects")
    if any(len(r) != n for r in rows):
        raise ValueError("ragged matrix: all raters must score the same objects")
    rank_sums = [0.0] * n
    tie_term = 0
    for r in rows:
        for i, rk in enumerate(average_ranks(r)):
            rank_sums[i] += rk
        tie_term += sum(t ** 3 - t for t in Counter(r).values())
    mean = m * (n + 1) / 2
    s = sum((x - mean) ** 2 for x in rank_sums)
    denom = m ** 2 * (n ** 3 - n) - m * tie_term
    df = n - 1
    if denom == 0:
        w, chi2, p = 0.0, 0.0, 1.0
    else:
        w = 12 * s / denom
        chi2 = m * df * w
        p = float(_sps.chi2.sf(chi2, df))
    return {"W": w, "chi2": chi2, "df": df, "p": p, "m": m, "n": n}


# ---------------------------------------------------------------- agreement between two raters

def weighted_kappa(a, b, categories=CATEGORIES, weights: str = "quadratic") -> float:
    """Cohen's weighted kappa for two rating vectors.

        kappa = 1 - sum_ij w_ij O_ij / sum_ij w_ij E_ij
    O_ij = observed proportion of pairs (a=i, b=j); E_ij = p_i q_j from the
    marginals of a and b; disagreement weights with K categories (indices 0..K-1):
        quadratic: w_ij = ((i - j) / (K - 1))^2 ;  linear: w_ij = |i - j| / (K - 1).
    Degenerate case: expected disagreement 0 happens only when both vectors are
    the same single category (hence identical); kappa is defined as 1.0 then.
    Raises ValueError on length mismatch, empty input, ratings outside
    categories, unknown weights, or fewer than 2 categories.
    """
    x, y = list(a), list(b)
    if len(x) != len(y):
        raise ValueError("vectors must have equal length")
    if not x:
        raise ValueError("empty vectors")
    k = len(categories)
    if k < 2:
        raise ValueError("need at least 2 categories")
    if weights not in ("quadratic", "linear"):
        raise ValueError("weights must be 'quadratic' or 'linear'")
    idx = {c: i for i, c in enumerate(categories)}
    try:
        xi = [idx[v] for v in x]
        yi = [idx[v] for v in y]
    except KeyError as e:
        raise ValueError(f"rating {e.args[0]!r} outside categories") from None
    n = len(x)
    obs = np.zeros((k, k))
    for i, j in zip(xi, yi):
        obs[i, j] += 1
    obs /= n
    exp = np.outer(obs.sum(axis=1), obs.sum(axis=0))
    d = np.abs(np.subtract.outer(np.arange(k), np.arange(k))) / (k - 1)
    w = d ** 2 if weights == "quadratic" else d
    e_dis = float((w * exp).sum())
    if e_dis == 0:
        return 1.0
    return 1.0 - float((w * obs).sum()) / e_dis


def within_one_agreement(a, b) -> float:
    """Share of pairs with |a_i - b_i| <= 1."""
    x, y = list(a), list(b)
    if len(x) != len(y):
        raise ValueError("vectors must have equal length")
    if not x:
        raise ValueError("empty vectors")
    return sum(1 for u, v in zip(x, y) if abs(u - v) <= 1) / len(x)
