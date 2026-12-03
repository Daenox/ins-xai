"""Тести WP4: selector.py -- правила R-T, R-3, R-1, R-2, R-END і запис рішення decision/1 (xai-design §5)."""
import dataclasses
import json
import random
import re

import pytest

import selector as sel
from selector import ConceptInfo, Override, SelectorInput, TaskInfo

# Граф передумов: a -> b, a -> c, (b, c) -> d. Позиції -- топологічний порядок.
CONCEPTS = (
    ConceptInfo(id="a", title="Змінні", position=1, prereqs=()),
    ConceptInfo(id="b", title="Розгалуження", position=2, prereqs=("a",)),
    ConceptInfo(id="c", title="Повторення", position=3, prereqs=("a",)),
    ConceptInfo(id="d", title="Списки", position=4, prereqs=("b", "c")),
)
TASKS = (
    TaskInfo(id=11, concept_id="a", position=1, title="a1"),
    TaskInfo(id=12, concept_id="a", position=2, title="a2"),
    TaskInfo(id=13, concept_id="a", position=3, title="a3"),
    TaskInfo(id=21, concept_id="b", position=1, title="b1"),
    TaskInfo(id=22, concept_id="b", position=2, title="b2"),
    TaskInfo(id=23, concept_id="b", position=3, title="b3"),
    TaskInfo(id=31, concept_id="c", position=1, title="c1"),
    TaskInfo(id=32, concept_id="c", position=2, title="c2"),
    TaskInfo(id=41, concept_id="d", position=1, title="d1"),
    TaskInfo(id=42, concept_id="d", position=2, title="d2"),
    TaskInfo(id=99, concept_id=None, position=1, title="додаткове"),
)
ALL_IDS = sorted(t.id for t in TASKS)


def make(estimates=None, status=None, current=None, trailing=0, override=None, tasks=TASKS, concepts=CONCEPTS):
    est = {"a": 0.2, "b": 0.2, "c": 0.2, "d": 0.2}
    est.update(estimates or {})
    return SelectorInput(concepts=concepts, tasks=tasks, estimates=est, task_status=dict(status or {}),
                         current_concept_id=current, trailing_failures=trailing, override=override,
                         anchor_attempt_id=1042, config_hash="3f9c2a1b")


def reasons(dec):
    return {e.task_id: e.reason for e in dec.excluded}


def exclusion(dec, task_id):
    return next(e for e in dec.excluded if e.task_id == task_id)


def check_partition(dec, task_ids=ALL_IDS):
    ids = list(dec.considered) + [e.task_id for e in dec.excluded]
    assert sorted(ids) == sorted(task_ids)
    assert len(ids) == len(set(ids))
    if dec.task_id is not None:
        assert dec.considered[0] == dec.task_id
    else:
        assert dec.considered == ()
    assert all(e.reason in sel.EXCLUSION_REASONS for e in dec.excluded)
    assert [e.task_id for e in dec.excluded] == sorted(e.task_id for e in dec.excluded)


# --- R-1 -------------------------------------------------------------------------------------------------------------

def test_r1_continue_current_unmastered_concept():
    dec = sel.select_next(make({"a": 0.97, "b": 0.5}, {21: "solved"}, current="b", trailing=2))
    assert (dec.rule_id, dec.task_id, dec.concept_id, dec.alternative_task_id) == ("R-1", 22, "b", None)
    assert [(r.rule_id, r.applies, r.reason) for r in dec.rules_checked] == [
        ("R-T", False, "no_override"),
        ("R-3", False, "trailing_failures_below_n"),
        ("R-1", True, "current_concept_unmastered"),
    ]
    assert dict(dec.rules_checked[1].detail) == {"trailing_failures": 2, "n": 5}
    assert dict(dec.rules_checked[2].detail) == {"concept_id": "b", "estimate": 0.5}
    assert dec.considered == (22,)
    assert reasons(dec) == {
        11: "concept_mastered", 12: "concept_mastered", 13: "concept_mastered",
        21: "resolved_correct", 23: "later_in_concept",
        31: "not_current_concept", 32: "not_current_concept",
        41: "concept_locked", 42: "concept_locked", 99: "no_concept",
    }
    assert dict(exclusion(dec, 23).detail) == {"chosen_task_id": 22}
    assert dict(exclusion(dec, 31).detail) == {"current_concept_id": "b"}
    assert dec.flags == ()
    check_partition(dec)


def test_r1_in_progress_task_first():
    # завдання в роботі на позиції 3 і нове на позиції 1: «спершу заверши розпочате»
    dec = sel.select_next(make({"a": 0.97}, {23: "in_progress"}, current="b"))
    assert (dec.rule_id, dec.task_id) == ("R-1", 23)
    assert reasons(dec)[21] == "another_in_progress"
    assert reasons(dec)[22] == "another_in_progress"
    assert dict(exclusion(dec, 21).detail) == {"chosen_task_id": 23}
    check_partition(dec)


# --- R-2 -------------------------------------------------------------------------------------------------------------

def test_r2_earliest_unmastered_unlocked_concept():
    dec = sel.select_next(make({"a": 0.97}))
    assert (dec.rule_id, dec.task_id, dec.concept_id) == ("R-2", 21, "b")
    assert [(r.rule_id, r.applies, r.reason) for r in dec.rules_checked] == [
        ("R-T", False, "no_override"), ("R-3", False, "no_current_concept"),
        ("R-1", False, "no_current_concept"), ("R-2", True, "earliest_unmastered_unlocked"),
    ]
    r2 = dec.rules_checked[-1].detail
    assert r2["concept_id"] == "b" and r2["prereqs"] == ["a"] and r2["estimate"] == 0.2
    assert reasons(dec)[31] == "later_concept"
    assert dict(exclusion(dec, 31).detail) == {"chosen_concept_id": "b", "chosen_position": 2, "position": 3}
    assert reasons(dec)[22] == "later_in_concept"
    assert reasons(dec)[41] == "concept_locked"
    check_partition(dec)

    # нічого не опановано -> перша тема; решта заблокована
    dec2 = sel.select_next(make())
    assert (dec2.rule_id, dec2.task_id) == ("R-2", 11)
    assert {reasons(dec2)[t] for t in (21, 31, 41)} == {"concept_locked"}
    # поточна тема опанована -> R-1 не застосовується
    dec3 = sel.select_next(make({"a": 0.97}, current="a"))
    assert dec3.rules_checked[2].reason == "current_concept_mastered"
    assert (dec3.rule_id, dec3.task_id) == ("R-2", 21)


def test_r2_skips_exhausted_concept_and_flags_it():
    status = {21: "solved", 22: "failed_out", 23: "failed_out"}
    dec = sel.select_next(make({"a": 0.97, "b": 0.5}, status, current="b"))
    assert dec.rules_checked[2].reason == "current_concept_exhausted"
    assert (dec.rule_id, dec.task_id, dec.concept_id) == ("R-2", 31, "c")
    assert dec.flags == ("pool_exhausted:b",)
    assert reasons(dec)[22] == "resolved_incorrect"
    skipped = dec.rules_checked[-1].detail["skipped"]
    assert skipped == [{"concept_id": "a", "reason": "concept_mastered"},
                       {"concept_id": "b", "reason": "pool_exhausted"}]
    check_partition(dec)


def test_locked_concept_tasks_excluded_with_missing_prereqs():
    dec = sel.select_next(make({"a": 0.97}))
    ex = exclusion(dec, 41)
    assert ex.reason == "concept_locked" and ex.concept_id == "d"
    assert ex.detail["missing"] == ["b", "c"]
    assert ex.detail["estimates"] == {"b": 0.2, "c": 0.2}
    assert sel.unlocked(CONCEPTS[3], {"a": 0.97, "b": 0.2, "c": 0.2}, 0.95) == ("b", "c")
    assert sel.unlocked(CONCEPTS[3], {"a": 0.97, "b": 0.96, "c": 0.2}, 0.95) == ("c",)
    assert sel.unlocked(CONCEPTS[0], {}, 0.95) == ()
    dec2 = sel.select_next(make({"a": 0.97, "b": 0.96}))
    assert exclusion(dec2, 41).detail["missing"] == ["c"]


# --- R-3 -------------------------------------------------------------------------------------------------------------

def test_r3_stuck_suggests_weakest_prerequisite_and_flags():
    inp = make({"a": 0.99, "b": 0.97, "c": 0.96, "d": 0.4}, current="d", trailing=5)
    dec = sel.select_next(inp)
    assert (dec.rule_id, dec.task_id, dec.concept_id) == ("R-3", 31, "c")
    assert dec.flags == ("stuck",)
    assert dec.alternative_task_id == 41          # те, що обрало б R-1
    r3 = dec.rules_checked[-1]
    assert (r3.rule_id, r3.applies, r3.reason) == ("R-3", True, "stuck")
    assert dict(r3.detail) == {"concept_id": "d", "trailing_failures": 5, "n": 5,
                               "review_concept_id": "c", "review_estimate": 0.96}
    assert reasons(dec)[41] == "stuck_review" and reasons(dec)[42] == "stuck_review"
    assert dict(exclusion(dec, 41).detail) == {"review_concept_id": "c", "trailing_failures": 5, "n": 5}
    assert reasons(dec)[32] == "later_in_concept"
    check_partition(dec)
    # рівні оцінки передумов -> за позицією
    tie = sel.select_next(make({"a": 0.99, "b": 0.96, "c": 0.96, "d": 0.4}, current="d", trailing=7))
    assert (tie.task_id, tie.concept_id) == (21, "b")


def test_r3_without_prerequisite_suggests_teacher():
    dec = sel.select_next(make(current="a", trailing=5, status={11: "in_progress"}))
    assert (dec.rule_id, dec.task_id, dec.concept_id) == ("R-3", None, None)
    assert dec.flags == ("stuck",)
    assert dec.alternative_task_id == 11
    assert dec.rules_checked[-1].detail["review_concept_id"] is None
    assert {reasons(dec)[t] for t in (11, 12, 13)} == {"stuck_review"}
    check_partition(dec)


def test_r3_precedes_r1():
    stuck = sel.select_next(make({"a": 0.97, "b": 0.5}, current="b", trailing=5))
    assert stuck.rule_id == "R-3"
    assert [r.rule_id for r in stuck.rules_checked] == ["R-T", "R-3"]
    assert stuck.alternative_task_id == 21
    # F4: менше за STUCK_N невдач -> R-3 не застосовується, і R-1 обирає завдання, що було альтернативою
    calm = sel.select_next(make({"a": 0.97, "b": 0.5}, current="b", trailing=4))
    assert (calm.rule_id, calm.task_id) == ("R-1", 21)
    # опанована поточна тема не «застрягає»
    mastered = sel.select_next(make({"a": 0.97}, current="a", trailing=9))
    assert mastered.rules_checked[1].reason == "current_concept_mastered"
    assert sel.select_next(make({"b": 0.5}, current="b", trailing=3), stuck_n=3).rule_id == "R-3"


# --- R-T -------------------------------------------------------------------------------------------------------------

def test_override_wins_and_is_recorded():
    ov = Override(id=7, task_id=42, note="Спробуй це")
    dec = sel.select_next(make({"a": 0.97, "b": 0.5}, {21: "solved"}, current="b", trailing=6, override=ov))
    assert (dec.rule_id, dec.task_id, dec.concept_id) == ("R-T", 42, "d")
    assert [r.rule_id for r in dec.rules_checked] == ["R-T"]
    rt = dec.rules_checked[0]
    assert (rt.applies, rt.reason) == (True, "override_active")
    assert dict(rt.detail) == {"override_id": 7, "task_id": 42, "note": "Спробуй це"}
    assert reasons(dec)[21] == "resolved_correct"
    assert reasons(dec)[99] == "no_concept"
    assert reasons(dec)[41] == "override_active"
    assert reasons(dec)[22] == "override_active"
    assert dict(exclusion(dec, 22).detail) == {"override_id": 7, "chosen_task_id": 42}
    check_partition(dec)
    # розв'язане або невідоме завдання -> призначення неактивне, рішення ухвалюють інші правила
    done = sel.select_next(make({"a": 0.97}, {42: "solved"}, override=Override(8, 42, "")))
    assert done.rules_checked[0].reason == "override_task_resolved" and done.rule_id == "R-2"
    unknown = sel.select_next(make({"a": 0.97}, override=Override(9, 777, "")))
    assert unknown.rules_checked[0].reason == "override_task_unknown" and unknown.rule_id == "R-2"


# --- R-END -----------------------------------------------------------------------------------------------------------

def test_r_end_all_mastered():
    dec = sel.select_next(make({"a": 0.99, "b": 0.97, "c": 0.96, "d": 0.95}))
    assert (dec.rule_id, dec.task_id, dec.concept_id) == ("R-END", None, None)
    assert dec.flags == ("all_mastered",)
    assert dec.rules_checked[-1].reason == "all_mastered" and dec.rules_checked[-1].applies
    assert dec.considered == ()
    assert set(reasons(dec).values()) == {"concept_mastered", "no_concept"}
    assert dec.to_dict()["mastered"] == ["a", "b", "c", "d"]
    check_partition(dec)


def test_r_end_no_candidates_flag():
    status = {11: "solved", 12: "failed_out", 13: "failed_out"}
    dec = sel.select_next(make({"a": 0.6}, status, current="a"))
    assert (dec.rule_id, dec.task_id) == ("R-END", None)
    assert dec.flags == ("pool_exhausted:a", "no_candidates")
    assert dec.rules_checked[-2].reason == "no_candidate_concept"
    assert dec.rules_checked[-1].reason == "no_candidates"
    assert {reasons(dec)[t] for t in (21, 31, 41)} == {"concept_locked"}
    check_partition(dec)
    # тем немає взагалі -> не «усе опановано», а «немає кандидатів»
    empty = sel.select_next(make(tasks=(), concepts=()))
    assert empty.flags == ("no_candidates",)
    check_partition(empty, [])


def test_tasks_without_concept_excluded_no_concept():
    dec = sel.select_next(make(status={99: "in_progress"}))
    assert reasons(dec)[99] == "no_concept" and exclusion(dec, 99).concept_id is None
    only = (TaskInfo(id=5, concept_id=None, position=1, title="x"),)
    dec2 = sel.select_next(make(tasks=only, concepts=(), estimates={}))
    assert dec2.task_id is None and reasons(dec2) == {5: "no_concept"}


# --- властивості: розбиття, порядок, повтор --------------------------------------------------------------------------

def random_inputs(n, seed=20261127):
    rng = random.Random(seed)
    statuses = ("new", "in_progress", "solved", "failed_out")
    for _ in range(n):
        est = {c.id: rng.choice([0.2, 0.5, 0.94, 0.95, 0.97, rng.random()]) for c in CONCEPTS}
        status = {t.id: rng.choice(statuses) for t in TASKS if rng.random() < 0.6}
        current = rng.choice([None, "a", "b", "c", "d"])
        override = Override(1, rng.choice(ALL_IDS + [500]), "нотатка") if rng.random() < 0.15 else None
        yield SelectorInput(concepts=CONCEPTS, tasks=TASKS, estimates=est, task_status=status,
                            current_concept_id=current, trailing_failures=rng.randint(0, 8), override=override,
                            anchor_attempt_id=rng.randint(1, 100), config_hash="h")


def test_partition_every_task_once():
    for inp in random_inputs(500):
        dec = sel.select_next(inp)
        check_partition(dec)
        assert dec.rule_id in {r for r, _ in sel.RULES}
        # обране завдання не розв'язане (крім R-3: повторення може бути вже розв'язаним) і не без поняття
        if dec.task_id is not None and dec.rule_id in ("R-1", "R-2"):
            assert inp.task_status.get(dec.task_id, "new") in ("new", "in_progress")
        if dec.rule_id in ("R-1", "R-2"):
            assert inp.estimates[dec.concept_id] < 0.95
        if dec.rule_id == "R-2":
            assert sel.unlocked(next(c for c in CONCEPTS if c.id == dec.concept_id), inp.estimates, 0.95) == ()


def test_tie_break_in_progress_then_position_then_id():
    tasks = (
        TaskInfo(id=30, concept_id="a", position=1, title="x"),
        TaskInfo(id=20, concept_id="a", position=1, title="y"),
        TaskInfo(id=10, concept_id="a", position=2, title="z"),
    )
    concepts = (CONCEPTS[0],)
    assert sel.select_next(make(tasks=tasks, concepts=concepts)).task_id == 20                       # id
    assert sel.select_next(make(tasks=tasks, concepts=concepts, status={20: "solved"})).task_id == 30  # позиція
    dec = sel.select_next(make(tasks=tasks, concepts=concepts, status={10: "in_progress"}))
    assert dec.task_id == 10                                                                          # в роботі
    assert reasons(dec) == {20: "another_in_progress", 30: "another_in_progress"}
    assert dec.tie_break == "in_progress_first,position,id"
    # порядок подання не впливає на рішення
    assert sel.select_next(make(tasks=tasks[::-1], concepts=concepts)).task_id == 20


def test_replay_identical_record():
    for inp in random_inputs(100, seed=3):
        a = sel.select_next(inp).to_dict()
        b = sel.select_next(dataclasses.replace(inp, tasks=inp.tasks[::-1], concepts=inp.concepts[::-1],
                                                estimates=dict(reversed(list(inp.estimates.items()))))).to_dict()
        assert a == b
        assert json.loads(json.dumps(a)) == a


def test_decision_to_dict_schema():
    d = sel.select_next(make({"a": 0.9701, "b": 0.8454}, {21: "solved", 22: "failed_out"}, current="b",
                             trailing=2)).to_dict()
    assert set(d) == {"schema", "config_hash", "anchor_attempt_id", "rule_id", "task_id", "concept_id",
                      "alternative_task_id", "rules_checked", "estimates", "mastered", "considered", "excluded",
                      "tie_break", "flags", "params"}
    assert d["schema"] == "decision/1"
    assert (d["config_hash"], d["anchor_attempt_id"]) == ("3f9c2a1b", 1042)
    assert (d["rule_id"], d["task_id"], d["concept_id"]) == ("R-1", 23, "b")
    assert d["estimates"] == {"a": 0.9701, "b": 0.8454, "c": 0.2, "d": 0.2}
    assert list(d["estimates"]) == ["a", "b", "c", "d"]
    assert d["mastered"] == ["a"]
    assert d["considered"] == [23]
    assert d["params"] == {"theta": 0.95, "stuck_n": 5}
    assert d["tie_break"] == "in_progress_first,position,id"
    assert d["flags"] == []
    assert all(set(r) == {"rule_id", "applies", "reason", "detail"} for r in d["rules_checked"])
    assert all(set(e) == {"task_id", "concept_id", "reason", "detail"} for e in d["excluded"])
    assert {"task_id": 22, "concept_id": "b", "reason": "resolved_incorrect", "detail": {}} in d["excluded"]
    lock = next(e for e in d["excluded"] if e["task_id"] == 41)
    assert lock["detail"]["missing"] == ["b", "c"]
    assert json.loads(json.dumps(d, ensure_ascii=False)) == d
    # запис -- копія: зміна словника не змінює рішення
    dec = sel.select_next(make({"a": 0.97}))
    dec.to_dict()["estimates"]["a"] = 0.0
    assert dec.to_dict()["estimates"]["a"] == 0.97


# --- контрфакти (F4) -------------------------------------------------------------------------------------------------

def test_counterfactual_unlock_removes_lock_reason():
    base = make({"a": 0.97, "c": 0.96, "b": 0.5}, current="b")
    dec = sel.select_next(base)
    assert exclusion(dec, 41).reason == "concept_locked" and exclusion(dec, 41).detail["missing"] == ["b"]
    raised = dataclasses.replace(base, estimates={**base.estimates, "b": 0.95})
    assert all(e.reason != "concept_locked" for e in sel.select_next(raised).excluded if e.task_id in (41, 42))
    # властивість: підняття всіх бракуючих передумов до theta знімає блокування цього завдання
    for inp in random_inputs(300, seed=11):
        for e in sel.select_next(inp).excluded:
            if e.reason != "concept_locked":
                continue
            est = dict(inp.estimates)
            for p in e.detail["missing"]:
                est[p] = 0.95
            again = reasons(sel.select_next(dataclasses.replace(inp, estimates=est)))
            assert again.get(e.task_id) != "concept_locked"


def test_lock_lists_missing_prerequisites_in_curriculum_order():
    """R1-010: бракуючі передумови в записі -- у порядку програми (position, id), а не в порядку переліку prereqs,
    щоб пояснення називало їх так, як учень їх проходитиме."""
    reordered = CONCEPTS[:3] + (dataclasses.replace(CONCEPTS[3], prereqs=("c", "b")),)
    dec = sel.select_next(make({"a": 0.97}, concepts=reordered))
    lock = exclusion(dec, 41)
    assert lock.reason == "concept_locked"
    assert list(lock.detail["missing"]) == ["b", "c"]
    assert list(lock.detail["estimates"]) == ["b", "c"]


def test_counterfactual_mastered_concept_becomes_candidate():
    base = make({"a": 0.97})
    dec = sel.select_next(base)
    assert exclusion(dec, 11).reason == "concept_mastered"
    assert dict(exclusion(dec, 11).detail) == {"estimate": 0.97, "theta": 0.95}
    lowered = sel.select_next(dataclasses.replace(base, estimates={**base.estimates, "a": 0.94}))
    assert (lowered.task_id, lowered.considered) == (11, (11,))


# --- константи ------------------------------------------------------------------------------------------------------

def test_rules_constant_has_ukrainian_descriptions():
    assert [r for r, _ in sel.RULES] == ["R-T", "R-3", "R-1", "R-2", "R-END"]
    forbidden = ("ймовірн", "параметр", "модел", "байєс", "баєс", "апріорн", "апостеріорн", "bkt")
    for rule_id, text in sel.RULES:
        filled = text.format(stuck_n=sel.STUCK_N)
        assert re.search(r"[а-щьюяєіїґ]", filled.lower()), rule_id
        assert "{" not in filled
        assert not any(stem in filled.lower() for stem in forbidden), rule_id
    assert "{stuck_n}" in dict(sel.RULES)["R-3"]
    assert sel.STUCK_N == 5
    assert sel.EXCLUSION_REASONS == frozenset({
        "resolved_correct", "resolved_incorrect", "concept_mastered", "concept_locked", "not_current_concept",
        "later_concept", "later_in_concept", "another_in_progress", "override_active", "stuck_review", "no_concept",
    })


def test_invalid_input_rejected():
    with pytest.raises(ValueError):
        sel.select_next(make(tasks=TASKS + (TaskInfo(id=1, concept_id="zzz", position=1, title="?"),)))
    with pytest.raises(ValueError):
        sel.select_next(make(current="zzz"))
    with pytest.raises(ValueError):
        sel.select_next(make(status={11: "done"}))
    with pytest.raises(ValueError):
        sel.select_next(SelectorInput(CONCEPTS, TASKS, {"a": 0.2}, {}, None, 0, None, None, "h"))
    with pytest.raises(ValueError):
        sel.select_next(make(tasks=TASKS + (TASKS[0],)))


# --- STUCK_N читається під час виклику (D27; xai-design §8.3 (c)) ---------------------------------------------------

def test_stuck_n_read_at_call_time(monkeypatch):
    inp = make({"a": 0.99, "b": 0.97, "c": 0.96, "d": 0.4}, current="d", trailing=2)
    assert sel.select_next(inp).rule_id == "R-1"
    monkeypatch.setattr(sel, "STUCK_N", 2)
    dec = sel.select_next(inp)
    assert dec.rule_id == "R-3" and dec.rules_checked[1].detail["n"] == 2
