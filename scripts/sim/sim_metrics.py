"""Метрики WP9: відтворюваність, контрфактична точність E3, контрастні збурення F4, мітки, тексти для учня.

Кожну метрику рахують ЗІ ЖУРНАЛУ спроб (після JSON-круга, у зворотному порядку, префіксом до спроби-якоря), а не зі
станів, які бачив генератор: так перевіряється саме відтворення (F3), а не тавтологія.
Усе синтетичне.
"""
import dataclasses
import json
import math
from collections import Counter, defaultdict

import sim_glue
from sim_glue import explain, selector, student_model
from sim_generator import state_digest

MAX_EXAMPLES = 5
LEVEL_RANK = {"not_started": 0, "learning": 1, "almost": 2, "mastered": 3}
FAKE_BASE = 10 ** 6                              # id вигаданих завдань для гіпотетичних спроб


def canonical(rec) -> str:
    return json.dumps(rec, sort_keys=True, ensure_ascii=False, default=str, separators=(",", ":"))


def records_equal(a, b) -> bool:
    return canonical(a) == canonical(b)


def pct(part: int, total: int) -> str:
    """Відсоток з однією цифрою після коми й десятковою комою для TeX; ніколи не округлюється вгору до 100,0."""
    if total == 0 or part == total:
        return "100{,}0"
    value = math.floor(part / total * 1000) / 10
    return f"{value:.1f}".replace(".", "{,}")


def pct_plain(part: int, total: int) -> float:
    return 100.0 if total == 0 or part == total else math.floor(part / total * 1000) / 10


# ---------- Один учень: усі перевірки з журналу ----------------------------------------------------------------------

class Tally:
    """Лічильники й приклади збоїв; додаються між учнями."""

    def __init__(self):
        self.c = defaultdict(Counter)
        self.examples = defaultdict(list)

    def add(self, group, key, n=1):
        self.c[group][key] += n

    def example(self, group, text):
        if len(self.examples[group]) < MAX_EXAMPLES:
            self.examples[group].append(text)

    def merge(self, other):
        for group, counter in other.c.items():
            self.c[group].update(counter)
        for group, items in other.examples.items():
            for text in items:
                self.example(group, text)


def _attempt_ins(state):
    return [student_model.AttemptIn(id=a["id"], task_id=a["task_id"], concept_id=a["concept_id"],
                                    passed=bool(a["passed"]), code_sha256=a["code_sha256"], origin=a["origin"])
            for a in state["attempts"]]


def _fake(cid, j, passed, tag):
    return student_model.AttemptIn(id=FAKE_BASE + j, task_id=FAKE_BASE + (0 if tag == "w" else j), concept_id=cid,
                                   passed=passed, code_sha256=f"{tag}{j}", origin="check")


def check_e3(world, state, tally, label):
    """E3: k правильних спостережень поспіль досягають θ рівно на k-му; k-1 ще не досягають (мінімальність)."""
    ins = _attempt_ins(state)
    for cid in world.concept_ids:
        rec = state["records"]["mastery"][cid]
        tr = state["traces"][cid]
        k = rec["k"]
        tally.add("e3", "checked")
        if k is None:
            tally.add("e3", "unreachable")
            fakes = [_fake(cid, j, True, "c") for j in range(student_model.K_CAP)]
            ok = student_model.trace(cid, ins + fakes, tr.params, tr.threshold).estimate < tr.threshold
        else:
            tally.add("e3", "checked_reachable")
            fakes = [_fake(cid, j, True, "c") for j in range(k)]
            after = student_model.trace(cid, ins + fakes, tr.params, tr.threshold)
            reaches = after.estimate >= tr.threshold and (k > 0 or rec["estimate"] >= tr.threshold)
            if k == 0:
                minimal = True
            else:
                before = student_model.trace(cid, ins + fakes[:k - 1], tr.params, tr.threshold)
                minimal = before.estimate < tr.threshold
            if minimal:
                tally.add("e3", "minimal")
            ok = reaches and minimal and (student_model.level(after) == "mastered")
        if ok:
            tally.add("e3", "correct")
        else:
            tally.example("e3", f"{label} {cid}: k={k}")


def check_e1(world, state, tally, label):
    """E1: найбільша зміна -- справді argmax |Δ| (за рівності -- найпізніша), напрям слова -- знак Δ;
    контрфакт «якщо наступне завдання не вийде» збігається з рівнем після однієї невдалої спостереженої спроби."""
    ins = _attempt_ins(state)
    for cid in world.concept_ids:
        rec = state["records"]["mastery"][cid]
        steps = rec["steps"]
        if steps:
            deltas = [(abs(s["after"] - s["prior"]), i) for i, s in enumerate(steps)]
            best = max(deltas)[1]                         # за рівності |Δ| -- найбільший індекс (найпізніша)
            lc = rec["largest_change"]
            expect_dir = "up" if steps[best]["after"] - steps[best]["prior"] > 0 else "down"
            tally.add("e1_largest", "checked")
            if lc["attempt_id"] == steps[best]["attempt_id"] and lc["direction"] == expect_dir:
                tally.add("e1_largest", "correct")
            else:
                tally.example("e1_largest", f"{label} {cid}")
        if rec["level"] == "mastered":
            tr = state["traces"][cid]
            fails = [_fake(cid, j, False, "w") for j in range(student_model.K_TRIES)]
            after = student_model.trace(cid, ins + fails, tr.params, tr.threshold)
            tally.add("e1_next_wrong", "checked")
            if student_model.level(after) == rec["level_if_next_wrong"]:
                tally.add("e1_next_wrong", "correct")
            else:
                tally.example("e1_next_wrong", f"{label} {cid}")


def _reason_of(decision, task_id):
    if decision.task_id == task_id:
        return "chosen", {}
    for e in decision.excluded:
        if e.task_id == task_id:
            return e.reason, e.detail
    return "missing", {}


def check_partition(state, world, tally, label):
    rec = state["records"]["decision"]
    ids = [e["task_id"] for e in rec["excluded"]] + list(rec["considered"])
    tally.add("partition", "total")
    if sorted(ids) == sorted(t["id"] for t in world.tasks):
        tally.add("partition", "ok")
    else:
        tally.example("partition", label)


def check_contrastive(state, tally, label):
    """F4: для кожного виключення з визначеним збуренням зміна ЛИШЕ цієї умови змінює результат, як сказано."""
    inp, decision = state["inp"], state["decision"]
    theta, stuck_n = student_model.MASTERY_THRESHOLD, selector.STUCK_N
    cby = {c.id: c for c in inp.concepts}
    for ex in decision.excluded:
        reason, tid = ex.reason, ex.task_id
        tally.add("contrastive", f"seen:{reason}")
        try:
            if reason == "concept_locked":
                # текст для учня називає ВСІ бракуючі передумови (R1-010): підняти всі названі до θ -> блокування зникає
                est = dict(inp.estimates)
                for p in ex.detail["missing"]:
                    est[p] = max(est[p], theta)
                new = selector.select_next(dataclasses.replace(inp, estimates=est), theta, stuck_n)
                ok = _reason_of(new, tid)[0] != "concept_locked"
            elif reason == "concept_mastered":
                est = dict(inp.estimates)
                est[ex.concept_id] = theta / 2
                new = selector.select_next(dataclasses.replace(inp, estimates=est), theta, stuck_n)
                ok = _reason_of(new, tid)[0] != "concept_mastered"
            elif reason in ("resolved_correct", "resolved_incorrect"):
                status = dict(inp.task_status)
                status.pop(tid)
                new = selector.select_next(dataclasses.replace(inp, task_status=status), theta, stuck_n)
                ok = _reason_of(new, tid)[0] not in ("resolved_correct", "resolved_incorrect")
            elif reason == "not_current_concept":
                new = selector.select_next(dataclasses.replace(inp, current_concept_id=ex.concept_id), theta, stuck_n)
                ok = _reason_of(new, tid)[0] != "not_current_concept"
            elif reason == "stuck_review":
                new = selector.select_next(dataclasses.replace(inp, trailing_failures=stuck_n - 1), theta, stuck_n)
                r3 = next((c for c in new.rules_checked if c.rule_id == "R-3"), None)
                ok = (r3 is None or not r3.applies) and _reason_of(new, tid)[0] != "stuck_review"
            else:
                continue                                   # причина без визначеного збурення (звітується окремо)
        except Exception as exc:                           # noqa: BLE001 -- збій перевірки = порушення
            ok = False
            tally.example("contrastive", f"{label} task {tid} {reason}: {type(exc).__name__}: {exc}")
        tally.add("contrastive", f"checked:{reason}")
        if ok:
            tally.add("contrastive", f"holds:{reason}")
        else:
            tally.example("contrastive", f"{label} task {tid} {reason}")


def check_texts(world, state, tally, label):
    for source, text in sim_glue.render_student_components(world, state):
        problems = explain.check_student_text(text)
        tally.add("student_text", "texts_checked")
        if problems:
            tally.add("student_text", "violations", len(problems))
            tally.example("student_text", f"{label} {source}: {problems[0]} | {text[:60]}")


def analyze_learner(world, learner, contrastive_every=1) -> Tally:
    """Усі метрики одного учня з його журналу (JSON-круг, зворотний порядок, префікс до якоря)."""
    tally = Tally()
    log = json.loads(json.dumps(learner["attempts"]))
    shuffled = list(reversed(log))
    anchors = [None] + [a["id"] for a in log]
    prev_level = {cid: ("not_started", 0) for cid in world.concept_ids}
    seen_obs, flipped = set(), set()
    for i, anchor in enumerate(anchors):
        label = f"learner {learner['index']} anchor {anchor}"
        state = sim_glue.compute_state(world, [] if anchor is None else shuffled, anchor_attempt_id=anchor)
        tally.add("replay", "total")
        if state_digest(state) == learner["digests"][i]:
            tally.add("replay", "equal")
        else:
            tally.example("replay", label)
        check_e3(world, state, tally, label)
        check_e1(world, state, tally, label)
        check_partition(state, world, tally, label)
        if i % contrastive_every == 0:
            check_contrastive(state, tally, label)
        check_texts(world, state, tally, label)
        for cid in world.concept_ids:
            rec = state["records"]["mastery"][cid]
            n = len(rec["steps"])
            old_level, old_n = prev_level[cid]
            if n != old_n and n > 0:
                seen_obs.add(cid)
                if rec["level"] != old_level and old_level != "not_started":
                    tally.add("labels", "changes")
                if LEVEL_RANK[rec["level"]] < LEVEL_RANK[old_level] and old_level != "not_started":
                    tally.add("labels", "downgrades")
                    flipped.add(cid)
            prev_level[cid] = (rec["level"], n)
    tally.add("labels", "learner_concepts", len(world.concept_ids))
    tally.add("labels", "learner_concepts_observed", len(seen_obs))
    tally.add("labels", "learner_concepts_with_downgrade", len(flipped))
    return tally


def build_metrics(tally: Tally, n_learners: int) -> dict:
    """Зведення лічильників у структуру results.json["metrics"]."""
    c = tally.c
    rep, e3, e1l, e1w = c["replay"], c["e3"], c["e1_largest"], c["e1_next_wrong"]
    con, part, txt, lab = c["contrastive"], c["partition"], c["student_text"], c["labels"]
    reasons = sorted({k.split(":", 1)[1] for k in con if k.startswith("seen:")})
    by_reason = {r: {"seen": con[f"seen:{r}"], "checked": con[f"checked:{r}"], "holds": con[f"holds:{r}"]}
                 for r in reasons}
    checked = sum(v["checked"] for v in by_reason.values())
    holds = sum(v["holds"] for v in by_reason.values())
    obs = lab["learner_concepts_observed"]
    return {
        "decisions": rep["total"],
        "replay_equality": {"total": rep["total"], "equal": rep["equal"], "failures": tally.examples["replay"]},
        "e3_counterfactual": {"checked": e3["checked"], "correct": e3["correct"],
                              "checked_reachable": e3["checked_reachable"], "minimal": e3["minimal"],
                              "unreachable": e3["unreachable"], "failures": tally.examples["e3"]},
        "e1_largest_change": {"checked": e1l["checked"], "correct": e1l["correct"],
                              "failures": tally.examples["e1_largest"]},
        "e1_next_wrong": {"checked": e1w["checked"], "correct": e1w["correct"],
                          "failures": tally.examples["e1_next_wrong"]},
        "contrastive": {"checked": checked, "holds": holds, "by_reason": by_reason,
                        "failures": tally.examples["contrastive"]},
        "partition": {"total": part["total"], "ok": part["ok"]},
        "label_stability": {
            "learners": n_learners, "learner_concepts": lab["learner_concepts"],
            "learner_concepts_observed": obs, "downgrades": lab["downgrades"], "changes": lab["changes"],
            "learner_concepts_with_downgrade": lab["learner_concepts_with_downgrade"],
            "downgrades_per_observed_learner_concept": round(lab["downgrades"] / obs, 4) if obs else 0.0,
            "share_with_downgrade": round(lab["learner_concepts_with_downgrade"] / obs, 4) if obs else 0.0},
        "student_text": {"texts_checked": txt["texts_checked"], "violations": txt["violations"],
                         "examples": tally.examples["student_text"]},
    }


# ---------- Чутливість до параметрів (чисте обчислення, без симуляції) ----------------------------------------------

def sensitivity_cell(params) -> dict:
    """k(P(L0)) і ширина смуги «майже»: найменше m, для якого k(m) <= ALMOST_K, до θ (бісекція; k(m) монотонне)."""
    theta = student_model.MASTERY_THRESHOLD
    lo, hi = 0.0, theta
    for _ in range(60):
        mid = (lo + hi) / 2
        k = student_model.attempts_to_mastery(mid, params, theta)
        if k is not None and k <= student_model.ALMOST_K:
            hi = mid
        else:
            lo = mid
    return {"k_prior": student_model.attempts_to_mastery(params.p_l0, params, theta),
            "almost_from": round(hi, 6), "almost_width": round(theta - hi, 6)}


GRID_VALUES = {"p_l0": (0.10, 0.20, 0.30, 0.40), "p_t": (0.05, 0.10, 0.15, 0.20),
               "p_g": (0.10, 0.15, 0.20, 0.25), "p_s": (0.05, 0.10, 0.15)}


def sensitivity_grid() -> dict:
    """Один параметр змінюється, решта -- A-BKT; плюс повна сітка допустимих (C-1..C-4) комбінацій."""
    base = student_model.DEFAULT_PARAMS
    one_at_a_time = []
    for name, values in GRID_VALUES.items():
        cells = []
        for v in values:
            p = dataclasses.replace(base, **{name: v})
            try:
                p.validate()
            except ValueError:
                cells.append({"value": v, "valid": False})
                continue
            cells.append(dict(value=v, valid=True, **sensitivity_cell(p)))
        one_at_a_time.append({"parameter": name, "cells": cells})
    full, invalid = [], 0
    names = list(GRID_VALUES)
    import itertools
    for combo in itertools.product(*(GRID_VALUES[n] for n in names)):
        p = student_model.BKTParams(**dict(zip(names, combo)))
        try:
            p.validate()
        except ValueError:
            invalid += 1
            continue
        full.append(sensitivity_cell(p))
    ks = [c["k_prior"] for c in full if c["k_prior"] is not None]
    widths = [c["almost_width"] for c in full]
    return {"one_at_a_time": one_at_a_time,
            "full_grid": {"cells": len(full) + invalid, "valid": len(full), "invalid": invalid,
                          "k_prior_min": min(ks), "k_prior_max": max(ks),
                          "almost_width_min": min(widths), "almost_width_max": max(widths)}}


# ---------- Адаптивний порядок проти фіксованого (описово, синтетично) ----------------------------------------------

def policy_summary(learners, first_concept_id=None) -> dict:
    """Середні на учня + чому закінчився сеанс (end_reasons) і скільки учнів спробували лише одне поняття.

    Адаптивний сеанс у симуляції закінчується, коли селектор не рекомендує завдання (R-3 або R-END: у класі в цю мить
    рішення переходить до вчителя, чого симуляція не моделює), тому порівняння описує правила передачі й розмір пулу
    завдань, а не якість вибору. `end_r3_first_concept` -- скільки сеансів закінчило R-3 у першій темі програми
    (`first_concept_id`): там немає передумови для повторення, тож селектор лише передає учня вчителеві (R1-031).
    """
    n = len(learners)
    visits = sum(l["visits"] for l in learners)
    wasted = sum(1 for l in learners for v in l["visit_log"] if v["concept_mastered"])
    return {
        "learners": n,
        "end_reasons": dict(sorted(Counter(l["end_reason"] for l in learners).items())),
        "end_r3_first_concept": sum(1 for l in learners if l["end_reason"] == "R-3"
                                    and l.get("end_concept_id") is not None
                                    and l.get("end_concept_id") == first_concept_id),
        "learners_one_concept_only": sum(1 for l in learners if len({a["concept_id"] for a in l["attempts"]}) == 1),
        "mean_visits": round(visits / n, 3),
        "mean_attempts": round(sum(len(l["attempts"]) for l in learners) / n, 3),
        "mean_visits_to_already_mastered_concept": round(wasted / n, 3),
        "mean_share_mastered_by_estimate": round(sum(l["mastered_share"] for l in learners) / n, 4),
        "mean_share_truly_known": round(sum(sum(l["knows_at_end"].values()) / len(l["knows_at_end"])
                                            for l in learners) / n, 4),
    }
