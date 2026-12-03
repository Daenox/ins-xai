"""Генератор синтетичних учнів WP9 (стандартна бібліотека `random`, зерно).

Прихована «істинна» поведінка учня -- свій набір параметрів BKT, узятий з діапазонів ДОВКОЛА припущень A-BKT-1..4
(навмисно не збігається з параметрами системи: система «вгадує» неточно). Стан знання кожного поняття прихований і
незалежний від інших понять (спрощення генератора: передумови на поведінку учня не впливають).

Усе синтетичне: числа тут -- налаштування генератора, а не твердження про реальних учнів.
"""
import hashlib
import random

import sim_glue
from sim_glue import selector, student_model

# Діапазони «істинних» параметрів (довкола A-BKT-1..4: 0,20 / 0,10 / 0,20 / 0,10).
TRUE_RANGES = {"p_l0": (0.05, 0.40), "p_t": (0.03, 0.25), "p_g": (0.05, 0.25), "p_s": (0.02, 0.18)}
Q_RANGE = (0.6, 1.0)                     # імовірність піти за рекомендацією (для політики "mixed")
P_DUPLICATE = 0.08                       # повторне надсилання того самого коду після невдачі
P_ABANDON = 0.10                         # залишити завдання після невдалої спроби (завдання лишається «у роботі»)
P_AFTER_RESOLVED = 0.05                  # зайва спроба після розв'язання
FAILS_BEFORE_PASS = (0.60, 0.25, 0.15)   # скільки невдалих спроб передує успіху: 0, 1, 2 (не більше K_TRIES - 1)
POLICIES = ("mixed", "adaptive", "fixed")


def generator_config() -> dict:
    """Налаштування генератора для results.json (щоб числа можна було відтворити й оцінити)."""
    p = student_model.DEFAULT_PARAMS
    return {
        "true_ranges": {k: list(v) for k, v in TRUE_RANGES.items()},
        "a_priori": {"p_l0": p.p_l0, "p_t": p.p_t, "p_g": p.p_g, "p_s": p.p_s},
        "q_range": list(Q_RANGE), "p_duplicate": P_DUPLICATE, "p_abandon": P_ABANDON,
        "p_after_resolved": P_AFTER_RESOLVED, "fails_before_pass": list(FAILS_BEFORE_PASS),
        "theta": student_model.MASTERY_THRESHOLD, "k_tries": student_model.K_TRIES,
        "concept_states": "незалежні; передумови на поведінку учня не впливають",
    }


def draw_true_params(rng: random.Random) -> student_model.BKTParams:
    """Прихований набір параметрів учня (без validate: обмеження C-3/C-4 стосуються системи, не учня)."""
    values = {k: rng.uniform(lo, hi) for k, (lo, hi) in TRUE_RANGES.items()}
    return student_model.BKTParams(**values)


def _digest(records) -> str:
    import json
    return hashlib.sha256(json.dumps(records, sort_keys=True, ensure_ascii=False, default=str,
                                     separators=(",", ":")).encode("utf-8")).hexdigest()


def state_digest(state) -> str:
    return _digest(state["records"])


def _rng(seed: int, index: int, salt: int) -> random.Random:
    return random.Random((seed * 1_000_003 + index) * 101 + salt)


def simulate_learner(world, index: int, seed: int, policy: str = "mixed", max_visits: int | None = None) -> dict:
    """Один синтетичний учень. Повертає журнал спроб (форма рядків attempts) і дайджести онлайн-станів.

    Стан після кожної спроби рахується тими самими модулями, що й у застосунку; за ним учень (залежно від політики)
    обирає наступне завдання. Риси учня (параметри, q, початкові знання) беруться з окремого генератора, тому
    різні політики порівнюють на однакових учнях.
    """
    if policy not in POLICIES:
        raise ValueError(f"невідома політика {policy!r}")
    traits = _rng(seed, index, 1)
    behave = _rng(seed, index, 2)
    true = draw_true_params(traits)
    q_drawn = traits.uniform(*Q_RANGE)               # завжди береться, щоб риси учня збігалися в різних політиках
    q = q_drawn if policy == "mixed" else 1.0
    know = {cid: traits.random() < true.p_l0 for cid in world.concept_ids}
    k_tries = student_model.K_TRIES
    theta = student_model.MASTERY_THRESHOLD
    max_visits = max_visits or 4 * len(world.tasks)

    tasks_by_id = {t["id"]: t for t in world.tasks}
    fixed_order = [t["id"] for cid in world.concept_ids for t in world.tasks_of(cid)]
    attempts, digests, visit_log = [], [], []
    plan, fails, last_hash = {}, {}, {}
    seq = [0]

    def add(task_id, passed, dup=False):
        seq[0] += 1
        n = seq[0]
        code = last_hash[task_id] if dup else hashlib.sha256(f"{index}:{task_id}:{n}".encode()).hexdigest()
        last_hash[task_id] = code
        attempts.append({"id": n, "task_id": task_id, "concept_id": tasks_by_id[task_id]["concept_id"],
                         "passed": bool(passed), "code_sha256": code, "origin": "check", "created_at": f"{n:08d}"})
        st = sim_glue.compute_state(world, attempts)
        digests.append(state_digest(st))
        return st

    state = sim_glue.compute_state(world, attempts)
    digests.append(state_digest(state))
    visits = 0
    end_reason = "max_visits"                     # якщо цикл вичерпав обмеження відвідувань
    end_concept_id = None                         # тема застрягання, якщо сеанс закінчило правило R-3 (R1-031)
    while visits < max_visits:
        rec = state["records"]["decision"]
        status = state["status"]
        unresolved = [t for t in fixed_order if status.get(t, "new") in ("new", "in_progress")]
        if policy == "fixed":
            if not unresolved:
                end_reason = "all_tasks"
                break
            if all(m["level"] == "mastered" for m in state["records"]["mastery"].values()):
                end_reason = "all_mastered"
                break
            task_id = unresolved[0]
        else:
            if rec["task_id"] is None:            # селектор не рекомендує завдання: R-3 (повторити передумову чи до вчителя) або R-END
                end_reason = rec["rule_id"]
                if end_reason == "R-3":
                    r3 = next(c for c in rec["rules_checked"] if c["rule_id"] == "R-3")
                    end_concept_id = r3["detail"]["concept_id"]
                break
            task_id = rec["task_id"]
            if policy == "mixed" and behave.random() >= q and unresolved:
                task_id = behave.choice(unresolved)
        visits += 1
        cid = tasks_by_id[task_id]["concept_id"]
        visit_log.append({"task_id": task_id, "concept_mastered": state["records"]["mastery"][cid]["level"] == "mastered"})
        if task_id not in plan:
            p_pass = (1 - true.p_s) if know[cid] else true.p_g
            will_pass = behave.random() < p_pass
            before = behave.choices(range(len(FAILS_BEFORE_PASS)), weights=FAILS_BEFORE_PASS)[0]
            plan[task_id] = (will_pass, min(before, k_tries - 1))
            fails[task_id] = 0
        will_pass, before = plan[task_id]
        while True:
            if fails[task_id] > 0 and behave.random() < P_DUPLICATE:
                state = add(task_id, False, dup=True)             # той самий код -- роль duplicate
            passed = will_pass and fails[task_id] == before
            state = add(task_id, passed)
            if passed:
                if behave.random() < P_AFTER_RESOLVED:
                    state = add(task_id, behave.random() < 0.5)   # зайва спроба -- роль after_resolved
                break
            fails[task_id] += 1
            if fails[task_id] >= k_tries:
                break
            if behave.random() < P_ABANDON:
                break                                             # учень залишив завдання «у роботі»
        if passed or fails[task_id] >= k_tries:                   # спостереження враховано: можливе навчання
            if not know[cid] and behave.random() < true.p_t:
                know[cid] = True
    return {"index": index, "policy": policy, "q": q,
            "true_params": {"p_l0": true.p_l0, "p_t": true.p_t, "p_g": true.p_g, "p_s": true.p_s},
            "attempts": attempts, "digests": digests, "visits": visits, "visit_log": visit_log,
            "end_reason": end_reason, "end_concept_id": end_concept_id,
            "knows_at_end": dict(know),
            "mastered_share": sum(m["level"] == "mastered" for m in state["records"]["mastery"].values())
            / len(state["records"]["mastery"])}
