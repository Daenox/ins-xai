"""Відтворюваний робочий приклад BKT для docs/specs/xai-design.md (точна арифметика Fraction).

Числа в специфікації та в тестах WP3 беруться звідси, а не вигадуються. Параметри --
ПРИПУЩЕННЯ проєкту (A-BKT-1..4 у xai-design.md), а не емпіричні оцінки.

Usage:
  python scripts/spec/bkt_worked_example.py            # Markdown-таблиці в stdout
  python scripts/spec/bkt_worked_example.py --json out.json
"""
import argparse
import json
import math
import sys
from fractions import Fraction as F

# Припущення A-BKT-1..4 (див. xai-design.md, розд. «Модель учня»)
PARAMS = {"p_l0": F(1, 5), "p_t": F(1, 10), "p_g": F(1, 5), "p_s": F(1, 10)}
THETA = F(19, 20)   # поріг опанування 0,95 [cand: Corbett & Anderson 1994 -- to verify]
ALMOST_K = 1        # «майже»: до опанування бракує не більше ALMOST_K правильних спостережень
K_TRIES = 3         # A-OBS-1: завдання дає одне спостереження; «правильно» = розв'язано не більше ніж за K_TRIES різних спроб

# Робочий приклад: (attempt_id, task, passed, code_hash) у хронологічному порядку, одне поняття
EXAMPLE = [
    (1, "t1", False, "h1"),   # невдала спроба серії t1
    (2, "t1", False, "h1"),   # той самий код -> дублікат, не рахується до K
    (3, "t1", True, "h2"),    # t1 розв'язано за 2 різні спроби -> спостереження «правильно»
    (4, "t1", True, "h2"),    # t1 уже має спостереження -> ігнорується
    (5, "t2", True, "h3"),    # спостереження «правильно»
    (6, "t3", False, "h4"),
    (7, "t3", False, "h5"),
    (8, "t3", False, "h6"),   # третя різна невдала спроба -> спостереження «неправильно»
    (9, "t3", True, "h7"),    # завдання зараховане (прогрес), але спостереження вже є -> ігнорується
    (10, "t4", True, "h8"),
    (11, "t5", True, "h9"),
]


def posterior(m, correct, p):
    """P(L | спостереження) за формулою Байєса."""
    g, s = p["p_g"], p["p_s"]
    if correct:
        return m * (1 - s) / (m * (1 - s) + (1 - m) * g)
    return m * s / (m * s + (1 - m) * (1 - g))


def transition(x, p):
    """Перехід навчання: P(L_t) = x + (1 - x) * P(T)."""
    return x + (1 - x) * p["p_t"]


def update(m, correct, p):
    return transition(posterior(m, correct, p), p)


def attempts_to_mastery(m, p, theta=THETA, cap=50):
    """Мінімальне k правильних спостережень поспіль, після яких оцінка >= theta (None, якщо > cap)."""
    k = 0
    while m < theta:
        if k >= cap:
            return None
        m = update(m, True, p)
        k += 1
    return k


def level(m, n_obs, p, theta=THETA, almost_k=ALMOST_K):
    if n_obs == 0:
        return "not_started"
    k = attempts_to_mastery(m, p, theta)
    if k == 0:
        return "mastered"
    if k is not None and k <= almost_k:
        return "almost"
    return "learning"


def observations(attempts, k_tries=K_TRIES):
    """Одне спостереження на завдання (A-OBS-1).

    Ролі спроб: obs_correct (розв'язано не більше ніж за k_tries різних спроб), obs_incorrect (k_tries-та різна
    невдала спроба), try (невдала спроба серії, ще без спостереження), duplicate (той самий код, що й попередня
    спроба цього завдання), after_resolved (завдання вже має спостереження).
    """
    counted, roles = [], []
    resolved, fails, last_hash = set(), {}, {}
    for aid, task, ok, code_hash in attempts:
        if task in resolved:
            role = "after_resolved"
        elif last_hash.get(task) == code_hash:
            role = "duplicate"
        elif ok:
            role = "obs_correct"
            counted.append((aid, task, True))
            resolved.add(task)
        else:
            fails[task] = fails.get(task, 0) + 1
            if fails[task] >= k_tries:
                role = "obs_incorrect"
                counted.append((aid, task, False))
                resolved.add(task)
            else:
                role = "try"
        roles.append((aid, role))
        last_hash[task] = code_hash
    return counted, roles


def trace(attempts, p):
    counted, roles = observations(attempts)
    m = p["p_l0"]
    steps = []
    for aid, task, ok in counted:
        post = posterior(m, ok, p)
        after = transition(post, p)
        steps.append({"attempt_id": aid, "task": task, "correct": ok, "prior": m,
                      "posterior": post, "after": after,
                      "d_evidence": post - m, "d_learning": after - post, "delta": after - m})
        m = after
    return steps, roles


def wrong_answer_fixed_point(p):
    """L*: g0(L*) = L*, де g0(m) = update(m, False). Для m > L* неправильна відповідь знижує оцінку.

    Квадратне рівняння (a - b)L^2 + (b(1 + T) - a)L - Tb = 0, a = S, b = 1 - G; менший корінь.
    """
    a, b, t = float(p["p_s"]), float(1 - p["p_g"]), float(p["p_t"])
    qa, qb, qc = a - b, b * (1 + t) - a, -t * b
    disc = math.sqrt(qb * qb - 4 * qa * qc)
    roots = sorted(((-qb + disc) / (2 * qa), (-qb - disc) / (2 * qa)))
    return roots[0]


def almost_boundary(p, theta=THETA):
    """m*: найменше m, для якого одна правильна відповідь дає оцінку >= theta (точний вираз)."""
    post = (theta - p["p_t"]) / (1 - p["p_t"])
    g, s = p["p_g"], p["p_s"]
    return post * g / ((1 - s) * (1 - post) + post * g)


def fmt(x, nd=4):
    return f"{float(x):.{nd}f}".replace(".", ",")


def report(p=PARAMS):
    steps, roles = trace(EXAMPLE, p)
    lines = ["| спроба | завдання | результат | m до | P(L|спостереж.) | m після | Δ доказ | Δ навчання | Δ | k (E3) | рівень |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    n = 0
    for st in steps:
        n += 1
        k = attempts_to_mastery(st["after"], p)
        lines.append(" | ".join([
            f"| {st['attempt_id']}", st["task"], "✓" if st["correct"] else "✗",
            fmt(st["prior"]), fmt(st["posterior"]), fmt(st["after"]),
            fmt(st["d_evidence"]), fmt(st["d_learning"]), fmt(st["delta"]),
            str(k), level(st["after"], n, p)]) + " |")
    final = steps[-1]["after"] if steps else p["p_l0"]
    total = sum((st["delta"] for st in steps), F(0))
    out = {
        "params": {k: str(v) for k, v in p.items()},
        "theta": str(THETA),
        "k_tries": K_TRIES,
        "roles": roles,
        "final_estimate": str(final),
        "final_estimate_float": float(final),
        "sum_of_deltas_equals_final_minus_prior": total == final - p["p_l0"],
        "k_from_prior": attempts_to_mastery(p["p_l0"], p),
        "almost_boundary": str(almost_boundary(p)),
        "almost_boundary_float": float(almost_boundary(p)),
        "wrong_answer_fixed_point_float": wrong_answer_fixed_point(p),
        "table_md": "\n".join(lines),
    }
    return out, steps


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", help="зберегти результат у JSON")
    a = ap.parse_args(argv)
    out, _ = report()
    print(out["table_md"])
    print()
    for key in ("params", "theta", "k_tries", "roles", "final_estimate", "final_estimate_float",
                "sum_of_deltas_equals_final_minus_prior", "k_from_prior", "almost_boundary",
                "almost_boundary_float", "wrong_answer_fixed_point_float"):
        print(f"{key}: {out[key]}")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)
    return 0


if __name__ == "__main__":
    sys.exit(main())
