"""Тести explain.py (WP6): пояснення E1–E4 рендеряться лише із записів рішень (F1), їхні твердження
збігаються із записом (T-6, T-7), а тексти для учня дотримуються обмежень P-1..P-5 (xai-design §9.2).

Записи будуються тим самим склеювальним кодом, що й у застосунку (app.compute_state), над синтетичними
спробами — без бази даних.
"""
import itertools
import json
import os
import random
import re

import pytest

import app as app_module
import content
import explain
import misconceptions as mc
import selector as sel
import student_model as sm
from conftest import FIXTURE_PATH

# ---------- Синтетична структура змісту (як у фікстурі, але з розгалуженням передумов) ----------

CONCEPTS = [
    {"id": "c1", "title": "Виведення", "position": 1, "prereqs": []},
    {"id": "c2", "title": "Умови", "position": 2, "prereqs": ["c1"]},
    {"id": "c3", "title": "Цикл for", "position": 3, "prereqs": ["c2"]},
    {"id": "c4", "title": "Списки", "position": 4, "prereqs": ["c2"]},
    {"id": "c5", "title": "Алгоритми", "position": 5, "prereqs": ["c3", "c4"]},
]
TASKS = (
    [{"id": 10 + i, "concept_id": "c1", "position": i, "title": f"Вивід {i}"} for i in range(1, 5)]
    + [{"id": 20 + i, "concept_id": "c2", "position": i, "title": f"Умова {i}"} for i in range(1, 5)]
    + [{"id": 30 + i, "concept_id": "c3", "position": i, "title": f"Цикл {i}"} for i in range(1, 6)]
    + [{"id": 40 + i, "concept_id": "c4", "position": i, "title": f"Список {i}"} for i in range(1, 5)]
    + [{"id": 50 + i, "concept_id": "c5", "position": i, "title": f"Алгоритм {i}"} for i in range(1, 5)]
    + [{"id": 99, "concept_id": None, "position": 1, "title": "Додаткове"}]
)
TASK_CONCEPT = {t["id"]: t["concept_id"] for t in TASKS}
TASK_TITLE = {t["id"]: t["title"] for t in TASKS}
CONCEPT_TITLE = {c["id"]: c["title"] for c in CONCEPTS}


def A(aid, task, passed, code=None, origin="check"):
    """Одна синтетична спроба (форма рядка attempts ⋈ tasks.concept_id)."""
    return {"id": aid, "task_id": task, "concept_id": TASK_CONCEPT[task], "passed": passed,
            "code_sha256": code if code is not None else f"h{aid}", "origin": origin,
            "created_at": "2026-11-27 10:00:00"}


def state(attempts, concepts=CONCEPTS, tasks=TASKS, override=None):
    return app_module.compute_state(attempts, concepts, tasks, override=override, config_hash_value="testhash")


# Робочий приклад xai-design §4.7 (поняття c3, завдання 31..35)
WORKED = [
    A(1, 31, False, "a"), A(2, 31, False, "a"), A(3, 31, True, "b"), A(4, 31, True, "c"),
    A(5, 32, True), A(6, 33, False, "x"), A(7, 33, False, "y"), A(8, 33, False, "z"),
    A(9, 33, True, "w"), A(10, 34, True), A(11, 35, True),
]


def texts(expl, kinds=None):
    return [c.text for c in expl.components if kinds is None or c.kind in kinds]


def component(expl, kind):
    found = [c for c in expl.components if c.kind == kind]
    assert found, f"немає компонента {kind}"
    return found[0]


def level_of(m):
    """Незалежне обчислення рівня з оцінки (для контрфакту), без student_model.level."""
    k = sm.attempts_to_mastery(m)
    if k == 0:
        return "mastered"
    if k is not None and k <= sm.ALMOST_K:
        return "almost"
    return "learning"


# ---------- E1 ----------

def test_e1_faithful_to_trace():
    st = state(WORKED[:10])                                    # після спроби 10: m = 0,8454, almost, k = 1
    rec = st["records"]["mastery"]["c3"]
    tr = st["traces"]["c3"]
    assert rec["level"] == sm.level(tr) == "almost"
    e = explain.explain_mastery(rec, st["titles"], "student")
    assert e.eid == "E1" and e.audience == "student" and e.record == rec
    label = component(e, "label")
    assert label.text == explain.LEVEL_LABELS["almost"] == "Майже вдається"
    assert label.data["level"] == "almost"
    why = component(e, "why").text
    assert "Враховано 4 завдання теми «Цикл for»: розв’язано — 3, не розв’язано — 1." in why
    # найбільша зміна = argmax |Δ| (F4): спроба 3, завдання 31, підвищила
    deltas = [(abs(s.delta), s.attempt_id, s.task_id, s.delta) for s in tr.steps]
    _, aid, task, delta = max(deltas, key=lambda d: (d[0], d[1]))
    assert (aid, task) == (3, 31) and delta > 0
    assert "Найбільше оцінку підвищило завдання «Цикл 1»." in why
    # учитель бачить ті самі значення з тієї самої траси
    t = explain.explain_mastery(rec, st["titles"], "teacher")
    assert explain.fmt_num(rec["estimate"]) == "0,85"
    assert "P(L) = 0,85" in component(t, "what").text


def test_e1_direction_word_matches_delta_sign():
    seen = set()
    for n in range(1, 7):
        for outcome in itertools.product([True, False], repeat=n):
            attempts = []
            aid = 0
            for i, ok in enumerate(outcome):          # кожне завдання -- одне спостереження
                task = [31, 32, 33, 34, 35, 11][i] if i < 5 else None
                if task is None:
                    break
                if ok:
                    aid += 1
                    attempts.append(A(aid, task, True))
                else:
                    for _ in range(sm.K_TRIES):
                        aid += 1
                        attempts.append(A(aid, task, False))
            st = state(attempts)
            rec = st["records"]["mastery"]["c3"]
            if not rec["steps"]:
                continue
            best = None
            for s in rec["steps"]:                    # ties -> найпізніша
                if best is None or abs(s["delta"]) >= abs(best["delta"]):
                    best = s
            why = component(explain.explain_mastery(rec, st["titles"], "student"), "why").text
            word = "підвищило" if best["delta"] > 0 else "знизило"
            other = "знизило" if word == "підвищило" else "підвищило"
            assert f"Найбільше оцінку {word} завдання «{TASK_TITLE[best['task_id']]}»." in why
            assert other not in why
            seen.add(word)
    assert seen == {"підвищило", "знизило"}


def test_e1_why_not_k_matches_attempts_to_mastery():
    checked = 0
    for prefix in range(0, len(WORKED) + 1):
        st = state(WORKED[:prefix])
        rec = st["records"]["mastery"]["c3"]
        if rec["level"] not in ("learning", "almost"):
            continue
        k = sm.attempts_to_mastery(rec["estimate"])
        assert rec["k"] == k
        # F4: k правильних відповідей сягають θ, а k - 1 -- ні
        m = rec["estimate"]
        for _ in range(k - 1):
            m = sm.update(m, True, sm.DEFAULT_PARAMS)
        assert m < sm.MASTERY_THRESHOLD <= sm.update(m, True, sm.DEFAULT_PARAMS)
        why_not = component(explain.explain_mastery(rec, st["titles"], "student"), "why_not").text
        noun = explain.plural_uk(k, ("завдання", "завдання", "завдань"))
        tries = explain.plural_uk(sm.K_TRIES, ("спробу", "спроби", "спроб"))
        # R1-026: та сама умова, що й в E3 (кожне -- не більше ніж за K_TRIES спроби)
        assert why_not == (f"Ще не «Опановано»: потрібно розв’язати ще {k} {noun} цієї теми, "
                           f"кожне — не більше ніж за {sm.K_TRIES} {tries}.")
        checked += 1
    assert checked >= 3


def test_e1_why_not_pool_short_matches_e3():
    """R1-026: коли завдань може не вистачити, E1 не обіцяє «ще k завдань», а каже те саме, що й E3."""
    attempts = [A(i, 11 + (i - 1) // 3, False) for i in range(1, 10)]
    st = state(attempts)
    rec = st["records"]["mastery"]["c1"]
    assert rec["pool_short"] and rec["k"] is not None and rec["level"] != "mastered"
    why_not = component(explain.explain_mastery(rec, st["titles"], "student"), "why_not").text
    assert why_not == "Ще не «Опановано»: завдань у цій темі може не вистачити."
    assert "потрібно розв’язати" not in why_not
    e3 = component(explain.explain_next_step(rec, st["titles"], "student"), "next").text
    assert e3.startswith("Завдань у цій темі може не вистачити.")
    assert explain.check_student_text(why_not) == []


def test_e1_why_not_never_contradicts_e3():
    """R1-026: на тій самій панелі E1 «чому не» і E3 спираються на одні поля запису (k, k_tries, pool_short) і
    формулюють ту саму умову; перевірка на всіх префіксах випадкових журналів."""
    rng = random.Random(7)
    checked = {"short": 0, "k": 0}
    task_ids = [t["id"] for t in TASKS if t["concept_id"]]
    for _ in range(60):
        log = [A(i + 1, rng.choice(task_ids), rng.random() < 0.5) for i in range(rng.randint(1, 30))]
        for n in range(len(log) + 1):
            st = state(log[:n])
            for rec in st["records"]["mastery"].values():
                if rec["level"] in ("mastered", "not_started"):
                    continue
                e1 = component(explain.explain_mastery(rec, st["titles"], "student"), "why_not").text
                e3 = component(explain.explain_next_step(rec, st["titles"], "student"), "next").text
                assert explain.check_student_text(e1) == []
                if rec["pool_short"]:
                    assert "потрібно розв’язати" not in e1 and "не вистачити" in e3
                    if rec["k"] is not None:
                        assert "не вистачити" in e1
                    checked["short"] += 1
                else:
                    cond = e1.split("потрібно розв’язати ", 1)[1].rstrip(".")
                    assert e3 == f"Розв’яжи {cond}, і тему буде опановано."
                    checked["k"] += 1
    assert checked["short"] > 0 and checked["k"] > 0


def test_e1_mastered_if_next_wrong_counterfactual():
    st = state(WORKED)
    rec = st["records"]["mastery"]["c3"]
    assert rec["level"] == "mastered"
    expected_level = level_of(sm.update(rec["estimate"], False, sm.DEFAULT_PARAMS))
    assert rec["level_if_next_wrong"] == expected_level == "almost"
    why_not = component(explain.explain_mastery(rec, st["titles"], "student"), "why_not").text
    assert why_not == "Якщо наступне завдання не вийде, тема стане «Майже вдається»."
    # інші гілки шаблону -- з того самого поля запису
    for lvl, tail in (("mastered", "залишиться «Опановано»"), ("learning", "стане «Ще вчуся»")):
        changed = dict(rec, level_if_next_wrong=lvl)
        text = component(explain.explain_mastery(changed, st["titles"], "student"), "why_not").text
        assert text == f"Якщо наступне завдання не вийде, тема {tail}."


def test_e1_not_started_has_no_why_not_and_names_first_task():
    st = state([])
    rec = st["records"]["mastery"]["c1"]
    e = explain.explain_mastery(rec, st["titles"], "student")
    assert component(e, "label").text == "Ще не розпочато"
    assert not [c for c in e.components if c.kind == "why_not"]
    assert component(e, "next").text == "Почни із завдання «Вивід 1»."


def test_e1_arrow_only_when_anchor_attempt_counted():
    st = state(WORKED[:3])                                       # спроба 3 -- obs_correct
    what = component(explain.explain_mastery(st["records"]["mastery"]["c3"], st["titles"], "student"), "what")
    assert what.text == "Тема «Цикл for»: Ще вчуся ↑."
    st = state(WORKED[:6])                                       # спроба 6 -- try: не врахована
    what = component(explain.explain_mastery(st["records"]["mastery"]["c3"], st["titles"], "student"), "what")
    assert what.text == "Тема «Цикл for»: Майже вдається."
    st = state(WORKED[:8])                                       # спроба 8 -- obs_incorrect
    what = component(explain.explain_mastery(st["records"]["mastery"]["c3"], st["titles"], "student"), "what")
    assert what.text.endswith("↓.")


# ---------- E3 ----------

def test_e3_k_matches_record():
    st = state(WORKED[:5])
    rec = st["records"]["mastery"]["c3"]
    assert rec["level"] == "almost" and rec["k"] == 1 and not rec["pool_short"]
    e = explain.explain_next_step(rec, st["titles"], "student")
    assert e.eid == "E3"
    nxt = component(e, "next")
    tries = explain.plural_uk(sm.K_TRIES, ("спробу", "спроби", "спроб"))
    assert nxt.text == (f"Розв’яжи ще 1 завдання цієї теми, кожне — не більше ніж за {sm.K_TRIES} {tries}, "
                        "і тему буде опановано.")
    assert nxt.data["k"] == rec["k"]
    # той самий шаблон з іншим k -- інша форма слова
    st0 = state([])
    text = component(explain.explain_next_step(st0["records"]["mastery"]["c3"], st0["titles"], "student"),
                     "next").text
    assert text.startswith(f"Розв’яжи ще {sm.attempts_to_mastery(sm.DEFAULT_PARAMS.p_l0)} завдання цієї теми")
    mastered = state(WORKED)["records"]["mastery"]["c3"]
    assert component(explain.explain_next_step(mastered, st["titles"], "student"), "next").text == \
        "Можна переходити до наступної теми."


def test_e3_pool_short_message():
    # поняття c1 має 4 завдання; три провалено -> лишилося одне, а k > 1
    attempts = [A(i, 11 + (i - 1) // 3, False) for i in range(1, 10)]
    st = state(attempts)
    rec = st["records"]["mastery"]["c1"]
    assert rec["remaining_tasks"] == 1 and rec["k"] > 1 and rec["pool_short"]
    nxt = component(explain.explain_next_step(rec, st["titles"], "student"), "next")
    assert nxt.text == "Завдань у цій темі може не вистачити. Попроси вчителя про додаткові."
    assert nxt.data["pool_short"] is True
    teacher = explain.explain_next_step(rec, st["titles"], "teacher")
    assert "pool_short" in " ".join(texts(teacher))


# ---------- E2 ----------

def _mini_decision(estimates, statuses, current, trailing, concepts, tasks, override=None):
    inp = sel.SelectorInput(
        concepts=tuple(sel.ConceptInfo(c["id"], c["title"], c["position"], tuple(c["prereqs"])) for c in concepts),
        tasks=tuple(sel.TaskInfo(t["id"], t["concept_id"], t["position"], t["title"]) for t in tasks),
        estimates=estimates, task_status=statuses, current_concept_id=current, trailing_failures=trailing,
        override=override, anchor_attempt_id=None, config_hash="testhash")
    return sel.select_next(inp).to_dict()


TITLES = {"concepts": CONCEPT_TITLE, "tasks": TASK_TITLE}
EST = {"c1": 0.2, "c2": 0.2, "c3": 0.2, "c4": 0.2, "c5": 0.2}


def test_e2_main_line_per_rule():
    hi = 0.97
    cases = []
    # R-1
    rec = _mini_decision(dict(EST, c1=hi, c2=hi), {31: "in_progress"}, "c3", 1, CONCEPTS, TASKS)
    assert rec["rule_id"] == "R-1"
    cases.append((rec, "Тему «Цикл for» ще не опановано, тому продовжуємо її: це наступне нерозв’язане завдання.",
                  None))
    # R-2 з передумовами і без
    rec = _mini_decision(dict(EST, c1=hi), {}, "c1", 0, CONCEPTS, TASKS)
    assert rec["rule_id"] == "R-2" and rec["concept_id"] == "c2"
    cases.append((rec, "Тема «Умови» — наступна неопанована в програмі, а все потрібне для неї вже опановано.", None))
    rec = _mini_decision(EST, {}, None, 0, CONCEPTS, TASKS)
    assert rec["rule_id"] == "R-2" and rec["concept_id"] == "c1"
    cases.append((rec, "Тема «Виведення» — наступна неопанована в програмі.", None))
    # R-3 з повторенням і без передумови
    rec = _mini_decision(dict(EST, c1=hi, c2=0.9), {31: "in_progress"}, "c3", 5, CONCEPTS, TASKS)
    assert rec["rule_id"] == "R-3"
    cases.append((rec, "Останні 5 спроб у темі «Цикл for» були невдалими.",
                  "Повтори тему «Умови»: переглянь завдання «Умова 1». Учитель теж бачить цю підказку."))
    rec = _mini_decision(EST, {11: "in_progress"}, "c1", 6, CONCEPTS, TASKS)
    assert rec["rule_id"] == "R-3" and rec["task_id"] is None
    cases.append((rec, "Останні 6 спроб у темі «Виведення» були невдалими.",
                  "Звернися до вчителя — він теж бачить цю підказку."))
    # R-END
    rec = _mini_decision({c: hi for c in EST}, {}, "c5", 0, CONCEPTS, TASKS)
    assert rec["rule_id"] == "R-END" and "all_mastered" in rec["flags"]
    cases.append((rec, "Усі теми опановано!", None))
    one = [CONCEPTS[0]]
    rec = _mini_decision({"c1": 0.1}, {11: "failed_out"}, None, 0, one, [TASKS[0]])
    assert rec["rule_id"] == "R-END" and "no_candidates" in rec["flags"]
    cases.append((rec, "Завдань для наступного кроку немає.", "Звернися до вчителя."))

    for rec, why, nxt in cases:
        e = explain.explain_decision(rec, TITLES, "student")
        assert e.eid == "E2"
        assert component(e, "why").text == why
        nexts = [c.text for c in e.components if c.kind == "next"]
        assert nexts == ([nxt] if nxt else [])

    # R-T: рядок + коментар учителя окремим компонентом (слова вчителя)
    rec = _mini_decision(EST, {}, None, 0, CONCEPTS, TASKS, override=sel.Override(7, 33, "Повтори цикли"))
    e = explain.explain_decision(rec, TITLES, "student")
    assert component(e, "why").text == "Це завдання призначив учитель."
    assert component(e, "teacher_note").text == "Коментар учителя: Повтори цикли"


def test_e2_contrastive_from_record_only():
    st = state(WORKED[:3] + [A(12, 41, False)])      # поточне поняття -- c4 (заблоковане), R-1 обере 41
    rec = st["records"]["decision"]
    foils = (31, 51)
    e = explain.explain_decision(rec, st["titles"], "student", foils)
    # рендер із JSON-копії запису дає той самий текст: потрібен лише запис (і назви)
    copy = json.loads(json.dumps(rec))
    assert explain.explain_decision(copy, st["titles"], "student", foils).to_dict()["components"] == \
        e.to_dict()["components"]
    excluded = {x["task_id"]: x for x in rec["excluded"]}
    whynots = [c for c in e.components if c.kind == "why_not"]
    assert [c.data["task_id"] for c in whynots] == [31, 51]
    for c in whynots:
        assert c.data["reason"] == excluded[c.data["task_id"]]["reason"]
        assert c.text.startswith(f"Чому не «{TASK_TITLE[c.data['task_id']]}»? ")
    # зміна запису змінює текст (текст -- функція запису, а не стану)
    changed = json.loads(json.dumps(rec))
    for x in changed["excluded"]:
        if x["task_id"] == 51:
            x["reason"], x["detail"] = "no_concept", {}
    text51 = [c.text for c in explain.explain_decision(changed, st["titles"], "student", (51,)).components
              if c.kind == "why_not"][0]
    assert text51 == "Чому не «Алгоритм 1»? Це додаткове завдання: воно не впливає на оцінку тем."
    # обране завдання не є фолом
    assert not [c for c in explain.explain_decision(rec, st["titles"], "student", (rec["task_id"],)).components
                if c.kind == "why_not"]


STUDENT_REASON_TEXTS = {
    "resolved_correct": "Це завдання вже розв’язано.",
    "resolved_incorrect": "Це завдання вже враховано як нерозв’язане, але повернутися до нього можна будь-коли.",
    "no_concept": "Це додаткове завдання: воно не впливає на оцінку тем.",
}


def test_e2_foil_reason_matches_exclusion():
    # кожна причина виключення має свій шаблон; текст фола = текст причини з того самого запису
    st = state(WORKED[:5])
    rec = st["records"]["decision"]
    reasons = explain.task_reasons(rec, st["titles"], "student")
    for x in rec["excluded"]:
        text = explain.reason_text(x, rec, st["titles"], "student")
        assert reasons[x["task_id"]] == text
        foil = [c for c in explain.explain_decision(rec, st["titles"], "student", (x["task_id"],)).components
                if c.kind == "why_not"][0]
        assert foil.text == f"Чому не «{TASK_TITLE[x['task_id']]}»? {text}"
        if x["reason"] in STUDENT_REASON_TEXTS:
            assert text == STUDENT_REASON_TEXTS[x["reason"]]
    # F4 (concept_locked): підняти бракуючу передумову до θ -> причина «заблоковано» зникає
    locked = [x for x in rec["excluded"] if x["reason"] == "concept_locked"]
    assert locked
    x = locked[0]
    missing = x["detail"]["missing"][0]
    assert explain.reason_text(x, rec, st["titles"], "student") == (
        f"Спершу варто опанувати тему «{CONCEPT_TITLE[missing]}», "
        f"бо «{CONCEPT_TITLE[x['concept_id']]}» спирається на неї.")
    est = dict(rec["estimates"], **{missing: sm.MASTERY_THRESHOLD})
    statuses = {t: s for t, s in st["status"].items()}
    raised = _mini_decision(est, statuses, "c3", 0, CONCEPTS, TASKS)
    again = [y for y in raised["excluded"] if y["task_id"] == x["task_id"]]
    assert not again or again[0]["reason"] != "concept_locked" or missing not in again[0]["detail"]["missing"]


def test_e2_every_reason_code_has_distinct_student_template():
    st = state(WORKED[:5])
    rec = st["records"]["decision"]
    details = {
        "resolved_correct": {}, "resolved_incorrect": {}, "no_concept": {},
        "concept_mastered": {"estimate": 0.97, "theta": 0.95},
        "concept_locked": {"missing": ["c2"], "estimates": {"c2": 0.5}},
        "not_current_concept": {"current_concept_id": "c3"},
        "later_concept": {"chosen_concept_id": "c3", "chosen_position": 3, "position": 4},
        "later_in_concept": {"chosen_task_id": 32},
        "another_in_progress": {"chosen_task_id": 32},
        "override_active": {"override_id": 1, "chosen_task_id": 32},
        "stuck_review": {"review_concept_id": "c2", "trailing_failures": 5, "n": 5},
    }
    assert set(details) == sel.EXCLUSION_REASONS
    rendered = {}
    for reason, detail in details.items():
        x = {"task_id": 41, "concept_id": "c4", "reason": reason, "detail": detail}
        rendered[reason] = explain.reason_text(x, rec, st["titles"], "student")
        assert explain.check_student_text(rendered[reason]) == []
        assert len(explain.split_sentences(rendered[reason])) == 1
        assert explain.reason_text(x, rec, st["titles"], "teacher")
    assert len(set(rendered.values())) == len(rendered)


REAL_CONTENT = content.load_content(os.path.join(os.path.dirname(app_module.__file__),
                                                            "content", "curriculum.json"))


def _real_decision(estimates=None):
    concepts = [{"id": c["id"], "title": c["title"], "position": c["position"], "prereqs": c.get("prereqs") or []}
                for c in REAL_CONTENT["concepts"]]
    tasks = [{"id": t["id"], "concept_id": t["concept"], "position": t["position"], "title": t["title"]}
             for t in REAL_CONTENT["tasks"]]
    est = {c["id"]: 0.2 for c in concepts}
    est.update(estimates or {})
    titles = {"concepts": {c["id"]: c["title"] for c in concepts}, "tasks": {t["id"]: t["title"] for t in tasks}}
    return _mini_decision(est, {}, None, 0, concepts, tasks), titles, concepts, tasks


def test_e2_lock_names_all_missing_prerequisites_real_curriculum():
    """R1-010 (F4): «Відбір і підсумки» має дві передумови; текст для учня називає обидві, у порядку програми,
    і зміна лише названих умов (обидві теми опановано) знімає блокування, а зміна лише першої -- ні."""
    rec, titles, concepts, tasks = _real_decision()
    lock = next(x for x in rec["excluded"] if x["concept_id"] == "list-filter-sum")
    assert lock["reason"] == "concept_locked"
    assert lock["detail"]["missing"] == ["accumulators", "list-iteration"]       # position 7, 9
    student = explain.reason_text(lock, rec, titles, "student")
    assert student == ("Спершу варто опанувати теми «Сума й лічильник у циклі» і «Список і його елементи», "
                       "бо «Відбір і підсумки» спирається на них.")
    assert explain.check_student_text(student) == []
    assert len(explain.split_sentences(student)) == 1
    teacher = explain.reason_text(lock, rec, titles, "teacher")
    assert teacher.index("«Сума й лічильник у циклі»") < teacher.index("«Список і його елементи»")
    # F4: усі названі умови -> блокування знято; лише перша з них -> ще заблоковано
    raised = _real_decision({"accumulators": sm.MASTERY_THRESHOLD, "list-iteration": sm.MASTERY_THRESHOLD})[0]
    again = next(x for x in raised["excluded"] if x["task_id"] == lock["task_id"])
    assert again["reason"] != "concept_locked"
    partial = _real_decision({"accumulators": sm.MASTERY_THRESHOLD})[0]
    again = next(x for x in partial["excluded"] if x["task_id"] == lock["task_id"])
    assert again["reason"] == "concept_locked" and again["detail"]["missing"] == ["list-iteration"]
    assert explain.reason_text(again, partial, titles, "student") == (
        "Спершу варто опанувати тему «Список і його елементи», бо «Відбір і підсумки» спирається на неї.")


@pytest.mark.parametrize("n", [1, 2, 3])
def test_e2_lock_text_names_every_missing_in_record_order(n):
    st = state(WORKED[:5])
    rec = st["records"]["decision"]
    missing = ["c1", "c2", "c3"][:n]
    x = {"task_id": 51, "concept_id": "c5", "reason": "concept_locked",
         "detail": {"missing": missing, "estimates": {p: 0.5 for p in missing}}}
    text = explain.reason_text(x, rec, st["titles"], "student")
    expected = {1: "тему «Виведення», бо «Алгоритми» спирається на неї.",
                2: "теми «Виведення» і «Умови», бо «Алгоритми» спирається на них.",
                3: "теми «Виведення», «Умови» і «Цикл for», бо «Алгоритми» спирається на них."}[n]
    assert text == "Спершу варто опанувати " + expected
    assert explain.check_student_text(text) == []
    foil = [c for c in explain.explain_decision(dict(rec, excluded=rec["excluded"] + [x]), st["titles"], "student",
                                                (51,)).components if c.kind == "why_not"]
    assert explain.check_student_text(foil[-1].text) == []


def test_e2_lock_text_with_long_titles_stays_within_limits():
    """Довгі назви: повна форма перевищила б 25 слів -> коротка форма без «бо …», але з УСІМА назвами."""
    st = state(WORKED[:5])
    rec = st["records"]["decision"]
    titles = {"concepts": {"p1": "Перша довга назва теми про цикли", "p2": "Друга довга назва теми про списки",
                           "p3": "Третя довга назва теми про рядки",
                           "t": "Підсумкова тема з довгою назвою про алгоритми"}, "tasks": {}}
    x = {"task_id": 51, "concept_id": "t", "reason": "concept_locked",
         "detail": {"missing": ["p1", "p2", "p3"], "estimates": {}}}
    text = explain.reason_text(x, rec, titles, "student")
    assert explain.check_student_text(text) == []
    assert len(explain.split_sentences(text)) == 1
    for p in ("p1", "p2", "p3"):
        assert f"«{titles['concepts'][p]}»" in text
    assert text == ("Спершу варто опанувати теми «Перша довга назва теми про цикли», «Друга довга назва "
                    "теми про списки» і «Третя довга назва теми про рядки».")


@pytest.mark.parametrize("n", [1, 2, 3, 4])
def test_e2_lock_text_fits_with_longest_allowed_titles(n):
    """Назви понять -- до content.MAX_CONCEPT_TITLE_WORDS слів: до чотирьох бракуючих передумов текст вкладається."""
    words = content.MAX_CONCEPT_TITLE_WORDS
    title = lambda i: " ".join(["Назва"] * (words - 1) + [f"теми{i}"])
    titles = {"concepts": {f"p{i}": title(i) for i in range(n)} | {"t": title(9)}, "tasks": {}}
    x = {"task_id": 1, "concept_id": "t", "reason": "concept_locked",
         "detail": {"missing": [f"p{i}" for i in range(n)], "estimates": {}}}
    text = explain.reason_text(x, state(WORKED[:5])["records"]["decision"], titles, "student")
    assert explain.check_student_text(text) == [], text
    assert all(f"«{title(i)}»" in text for i in range(n))


@pytest.mark.parametrize("path", ["content/curriculum.json", "tests/fixtures/curriculum_test.json"])
def test_e2_lock_text_for_every_concept_fits_limits(path):
    """Найгірший випадок змісту: бракує всіх передумов теми -- текст для учня все одно в межах P-1..P-5."""
    data = content.load_content(os.path.join(os.path.dirname(app_module.__file__), path))
    titles = {"concepts": {c["id"]: c["title"] for c in data["concepts"]}, "tasks": {}}
    rec = state(WORKED[:5])["records"]["decision"]
    for c in data["concepts"]:
        if not c.get("prereqs"):
            continue
        x = {"task_id": 1, "concept_id": c["id"], "reason": "concept_locked",
             "detail": {"missing": list(c["prereqs"]), "estimates": {}}}
        text = explain.reason_text(x, rec, titles, "student")
        assert explain.check_student_text(text) == [], (c["id"], text)
        assert all(f"«{titles['concepts'][p]}»" in text for p in c["prereqs"])


def test_e2_teacher_lists_rules_exclusions_flags_and_hash():
    st = state(WORKED[:5])
    rec = st["records"]["decision"]
    e = explain.explain_decision(rec, st["titles"], "teacher")
    joined = json.dumps(e.to_dict()["components"], ensure_ascii=False)
    for check in rec["rules_checked"]:
        assert check["rule_id"] in joined and check["reason"] in joined
    for x in rec["excluded"]:
        assert x["reason"] in joined
    assert rec["config_hash"] in joined


# ---------- E4 ----------

CATALOGUE = content.catalogue(content.load_content(FIXTURE_PATH))


def diag(rule_id, evidence, test_index=None):
    entry = CATALOGUE[rule_id]
    d = mc.Diagnosis(rule_id, entry["error_class"], entry["priority"], evidence, tuple(entry["sources"]), test_index)
    return dict(d.to_dict(), student_text=mc.student_text(d))


def test_e4_renders_top_diagnosis_with_class_label():
    diags = [diag("M-RANGE-01", {"kind": "missing_last", "line": 1, "test_index": 0}, 0),
             diag("M-OUT-01", {"test_index": 0, "visible": True, "diff_class": "missing_lines", "line": 5}, 0)]
    e = explain.explain_diagnoses(diags, CATALOGUE, "student")
    assert e.eid == "E4"
    what = component(e, "what")
    assert what.text == diags[0]["student_text"]
    assert what.text.startswith("Логічна помилка")
    assert e.labels == ("Логічна помилка",)
    assert component(e, "next").text == CATALOGUE["M-RANGE-01"]["student_hint"]
    assert "M-OUT-01" not in json.dumps([c.text for c in e.components], ensure_ascii=False)
    assert diags[1]["student_text"] not in texts(e)
    assert e.record == {"diagnoses": diags}


def test_e4_no_diagnosis_honest_message():
    e = explain.explain_diagnoses([], CATALOGUE, "student")
    assert texts(e) == ["Автоматична перевірка не впізнала типової помилки. "
                        "Порівняй вивід з умовою або спитай тьютора."]
    t = explain.explain_diagnoses([], CATALOGUE, "teacher")
    assert "жоден детектор не спрацював" in " ".join(texts(t))


def test_e4_teacher_shows_all_with_sources():
    diags = [diag("M-ASSIGN-01", {"line": 2, "source_line": "if x = 5:", "message": "invalid syntax"}),
             diag("M-SYN-01", {"line": 2, "offset": 6, "hint_key": "generic", "message": "invalid syntax",
                               "source_line": "if x = 5:"})]
    e = explain.explain_diagnoses(diags, CATALOGUE, "teacher")
    rows = component(e, "evidence_list").data["rows"]
    assert [r["rule_id"] for r in rows] == ["M-ASSIGN-01", "M-SYN-01"]
    for r, d in zip(rows, diags):
        assert r["sources"] == list(d["sources"]) and r["sources"]
        assert r["error_class"] == d["error_class"]
        assert r["teacher_note"] == CATALOGUE[d["rule_id"]]["teacher_note"]


# ---------- Обмеження текстів для учня ----------

LONG_CONCEPT = "Дуже довга назва цієї теми"            # 5 слів (межа завантажувача)
LONG_TASK = "Завдання з дуже довгою назвою {n}"         # 6 слів


def _long(concepts, tasks):
    lc = [dict(c, title=LONG_CONCEPT) for c in concepts]
    lt = [dict(t, title=LONG_TASK.format(n=t["id"])) for t in tasks]
    return lc, lt


def _student_texts_of_state(st, rng):
    out = []
    rec = st["records"]["decision"]
    for cid, mrec in st["records"]["mastery"].items():
        out.append(explain.explain_mastery(mrec, st["titles"], "student"))
        out.append(explain.explain_next_step(mrec, st["titles"], "student"))
    viewing = rng.choice([t["id"] for t in TASKS])
    out.append(explain.explain_decision(rec, st["titles"], "student",
                                        app_module.default_foils(st, viewing)))
    reasons = list(explain.task_reasons(rec, st["titles"], "student").values())
    return out, reasons


def _e4_variants():
    E = [
        diag("M-ASSIGN-01", {"line": 123, "source_line": "if x = 5:", "message": "m"}),
        *[diag("M-IND-01", {"line": 7, "kind": k, "message": "m"}) for k in mc.IND_HINTS],
        *[diag("M-SYN-01", {"line": 88, "offset": 3, "hint_key": k, "message": "m", "source_line": "x"})
          for k in mc.SYN_HINTS],
        diag("M-NAME-01", {"name": "pirnt_very_long_name", "line": 3, "close_match": "print",
                           "looks_like_text": False}),
        diag("M-NAME-01", {"name": "Привіт", "line": 3, "close_match": None, "looks_like_text": True}),
        diag("M-NAME-01", {"name": "zzz", "line": None, "close_match": None, "looks_like_text": False}),
        *[diag("M-RANGE-01", {"kind": k, "line": 12, "test_index": 0}, 0)
          for k in ("missing_last", "missing_first", "extra_last", "extra_first")],
        diag("M-RUN-01", {"test_index": 0, "exception": None, "line": None, "timeout": True}, 0),
        diag("M-RUN-01", {"test_index": 0, "exception": "WeirdError", "line": 4, "timeout": False}, 0),
        *[diag("M-RUN-01", {"test_index": 0, "exception": exc, "line": 4, "timeout": False}, 0)
          for exc in mc.RUN_HINTS],
        *[diag("M-OUT-01", {"test_index": 1, "visible": vis, "diff_class": cls, "line": 12}, 1)
          for vis in (True, False) for cls in mc.OUT_HINTS],
        # тематичні детектори WP5b (довгі імена й великі номери рядків — найгірший випадок для P-2)
        diag("M-ELIF-01", {"test_index": 0, "visible": False, "lines": [120, 125], "line": 125,
                           "names": ["temperatura"]}, 0),
        *[diag("M-BOUND-01", {"test_index": 0, "visible": False, "line": 140, "op": op, "alt": alt,
                              "constant": "18"}, 0) for op, alt in (("<", "<="), ("<=", "<"), (">", ">="), (">=", ">"))],
        diag("M-LOOPOUT-01", {"test_index": 0, "visible": True, "line": 133, "name": "suma_vsikh_chysel"}, 0),
        diag("M-ACC-01", {"test_index": 0, "line": 131, "name": "suma_vsikh_chysel", "loop_line": 130}, 0),
        diag("M-IDXVAL-01", {"test_index": 0, "line": 144, "var": "element", "seq": "temperatury"}, 0),
        *[diag("M-INDEX-01", {"test_index": 0, "line": 150, "shape": shape, "shape_line": 149}, 0)
          for shape in ("range_len_plus_one", "le_len", "subscript_len")],
    ]
    assert {d["rule_id"] for d in E} == set(mc.DETECTORS)
    return [explain.explain_diagnoses([d], CATALOGUE, "student") for d in E] + \
        [explain.explain_diagnoses([], CATALOGUE, "student")]


def _targeted_sequences():
    """Сценарії, що гарантовано покривають рідкісні гілки (R-3, R-END, усі рівні)."""
    seqs = []
    # усе розв'язано -> усі теми опановано (R-END all_mastered)
    seqs.append([A(i + 1, t["id"], True) for i, t in enumerate(TASKS) if t["concept_id"]])
    # застрягання в c1 (без передумови) і в c3 (з повторенням)
    seqs.append([A(i, 11 + (i - 1) // 3, False) for i in range(1, 7)])
    pre = [A(i + 1, t, True) for i, t in enumerate([11, 12, 13, 21, 22, 23])]
    seqs.append(pre + [A(100 + i, 31 + (i - 1) // 3, False) for i in range(1, 7)])
    seqs.append(pre)                                   # c1, c2 опановано -> R-2 (c3), c4 -- later_concept
    # пул c1 вичерпано без застрягання -> R-END no_candidates
    fails = [A(i, 12 + (i - 1) // 3, False) for i in range(1, 10)]
    seqs.append(fails + [A(20, 11, True)])
    # спроби завдання без поняття
    seqs.append([A(1, 99, False), A(2, 99, True), A(3, 11, True)])
    return seqs


def test_student_texts_respect_limits():
    rng = random.Random(42)
    lc, lt = _long(CONCEPTS, TASKS)
    task_ids = [t["id"] for t in TASKS]
    sequences = _targeted_sequences()
    for _ in range(80):                                # синтетичні учні (детермінований seed)
        p = rng.random()
        n = rng.randint(0, 70)
        seq = []
        for i in range(n):
            task = rng.choice(task_ids)
            seq.append(A(i + 1, task, rng.random() < p, rng.choice("abc")))
        sequences.append(seq)
    seen_rules, seen_reasons, seen_levels = set(), set(), set()
    explanations, reason_texts = _e4_variants(), []
    for seq in sequences:
        for cut in sorted({0, len(seq) // 3, (2 * len(seq)) // 3, len(seq)}):
            override = None
            if rng.random() < 0.25:
                override = {"id": 1, "task_id": rng.choice(task_ids), "note": "Коментар учителя без обмежень."}
            for concepts, tasks in ((CONCEPTS, TASKS), (lc, lt)):
                st = state(seq[:cut], concepts, tasks, override)
                rec = st["records"]["decision"]
                seen_rules.add(rec["rule_id"])
                seen_reasons.update(x["reason"] for x in rec["excluded"])
                seen_levels.update(m["level"] for m in st["records"]["mastery"].values())
                exps, reasons = _student_texts_of_state(st, rng)
                explanations += exps
                reason_texts += reasons
    assert seen_rules >= {"R-T", "R-3", "R-1", "R-2", "R-END"}
    assert seen_reasons == set(sel.EXCLUSION_REASONS)
    assert seen_levels == set(sm.LEVELS)
    violations = []
    for e in explanations:
        assert e.audience == "student"
        for c in e.components:
            if c.kind in explain.EXEMPT_KINDS:
                continue
            for v in explain.check_student_text(c.text):
                violations.append((e.eid, c.kind, c.text, v))
    for text in reason_texts:
        for v in explain.check_student_text(text):
            violations.append(("tab", "reason", text, v))
    assert violations == []


def test_forbidden_stems_ignore_quoted_titles():
    assert explain.check_student_text("Тема «Інформаційні моделі» ще не опанована.") == []
    assert explain.check_student_text("Тема «Ймовірність і параметри» поруч.") == []
    for bad in ("Це модель твоїх знань.", "Ймовірність висока.", "Параметр системи.", "Так каже BKT.",
                "Апріорна оцінка.", "Байєсове правило."):
        assert any(v.startswith("P-3") for v in explain.check_student_text(bad)), bad


def test_check_student_text_flags_decimals_and_percent():
    for bad in ("Оцінка 0,85.", "Оцінка 0.85.", "Виконано 85%.", "Лишилося 3,5 завдання."):
        assert any(v.startswith("P-4") for v in explain.check_student_text(bad)), bad
    assert explain.check_student_text("Розв’яжи ще 3 завдання, кожне — не більше ніж за 3 спроби.") == []
    assert explain.check_student_text("Синтаксична помилка в рядку 12: зайвий відступ.") == []
    # P-1, P-2, P-5
    assert any(v.startswith("P-1") for v in explain.check_student_text("Раз. Два. Три."))
    long = " ".join(["слово"] * 26) + "."
    assert any(v.startswith("P-2") for v in explain.check_student_text(long))
    assert any(v.startswith("P-5") for v in explain.check_student_text("Рівень: almost."))
    # крапки й знаки питання всередині «…» не ділять речення
    assert len(explain.split_sentences("Чому не «Що? Де. Коли!»? Бо так.")) == 2


def test_plural_uk():
    forms = ("спроба", "спроби", "спроб")
    expected = {1: "спроба", 2: "спроби", 4: "спроби", 5: "спроб", 11: "спроб", 12: "спроб", 14: "спроб",
                21: "спроба", 22: "спроби", 25: "спроб", 111: "спроб", 0: "спроб"}
    for n, form in expected.items():
        assert explain.plural_uk(n, forms) == form, n


# ---------- Учитель ----------

def test_teacher_view_shows_full_trace():
    st = state(WORKED)
    rec = st["records"]["mastery"]["c3"]
    e = explain.explain_mastery(rec, st["titles"], "teacher")
    assert e.audience == "teacher"
    rows = component(e, "evidence_list").data["rows"]
    assert [r["attempt_id"] for r in rows] == list(range(1, 12))              # кожна спроба поняття
    assert [r["role"] for r in rows] == ["try", "duplicate", "obs_correct", "after_resolved", "obs_correct",
                                         "try", "try", "obs_incorrect", "after_resolved", "obs_correct",
                                         "obs_correct"]
    steps = {s["attempt_id"]: s for s in rec["steps"]}
    for r in rows:
        s = steps.get(r["attempt_id"])
        if s is None:
            assert r["after"] == ""
        else:
            assert r["prior"] == explain.fmt_num(s["prior"])
            assert r["posterior"] == explain.fmt_num(s["posterior"])
            assert r["after"] == explain.fmt_num(s["after"])
            assert r["delta"] == explain.fmt_signed(s["delta"])
    assert rows[2]["after"] == "0,58" and rows[-1]["after"] == "0,96"
    notes = " ".join(texts(e, {"teacher_note"}))
    assert explain.ROUNDING_NOTE in notes
    assert "P(L0) + Σ Δ = P(L) ✓" in notes
    assert explain.DELTA_NOTE in notes
    what = component(e, "what").text
    assert "P(L) = 0,96" in what and "θ = 0,95" in what and "k = 0" in what
    params = " ".join(texts(e))
    assert "P(L0) = 0,20" in params and "P(T) = 0,10" in params and "K_TRIES = 3" in params


def test_explanation_to_dict_roundtrip():
    st = state(WORKED[:7])
    exps = [explain.explain_mastery(st["records"]["mastery"]["c3"], st["titles"], a) for a in explain.AUDIENCES]
    exps += [explain.explain_decision(st["records"]["decision"], st["titles"], "student", (51,)),
             explain.explain_next_step(st["records"]["mastery"]["c3"], st["titles"], "teacher"),
             explain.explain_diagnoses([diag("M-RUN-01", {"test_index": 0, "exception": "TypeError", "line": 2,
                                                          "timeout": False}, 0)], CATALOGUE, "student")]
    for e in exps:
        d = e.to_dict()
        assert set(d) == {"eid", "audience", "components", "labels", "record"}
        assert json.loads(json.dumps(d, ensure_ascii=False)) == d
        assert explain.Explanation.from_dict(d) == e
        assert explain.Explanation.from_dict(d).to_dict() == d


def test_unknown_audience_rejected():
    st = state([])
    with pytest.raises(ValueError):
        explain.explain_mastery(st["records"]["mastery"]["c1"], st["titles"], "parent")


# ---------- Константи рішень читаються під час виклику й на шляху застосунку (D27; xai-design §8.3 (c)) ----------

def test_compute_state_follows_k_tries(monkeypatch):
    attempts = [A(1, 11, False, "a"), A(2, 11, False, "b")]
    assert state(attempts)["status"] == {11: "in_progress"}
    monkeypatch.setattr(sm, "K_TRIES", 2)
    st = state(attempts)
    assert st["status"] == {11: "failed_out"}
    assert st["roles"] == {1: "try", 2: "obs_incorrect"}
    assert st["records"]["mastery"]["c1"]["k_tries"] == 2


def test_compute_state_follows_threshold_and_almost_k(monkeypatch):
    attempts = [A(1, 11, True)]
    assert state(attempts)["records"]["mastery"]["c1"]["level"] == "learning"
    with monkeypatch.context() as mp:
        mp.setattr(sm, "ALMOST_K", 2)
        assert state(attempts)["records"]["mastery"]["c1"]["level"] == "almost"
    monkeypatch.setattr(sm, "MASTERY_THRESHOLD", 0.3)
    rec = state(attempts)["records"]["mastery"]["c1"]
    assert rec["level"] == "mastered" and rec["threshold"] == 0.3


def test_compute_state_follows_stuck_n(monkeypatch):
    attempts = [A(1, 21, False, "a"), A(2, 21, False, "b")]
    assert state(attempts)["decision"].rule_id == "R-1"
    monkeypatch.setattr(sel, "STUCK_N", 2)
    assert state(attempts)["decision"].rule_id == "R-3"


def test_e4_teacher_row_shows_design_assumption():
    d = diag("M-ACC-01", {"test_index": 0, "line": 3, "name": "s", "loop_line": 2}, 0)
    rows = explain.explain_diagnoses([d], CATALOGUE, "teacher").get("evidence_list").data["rows"]
    assert rows[0]["sources"] == [] and rows[0]["design_assumption"] == CATALOGUE["M-ACC-01"]["design_assumption"]
    d2 = diag("M-ELIF-01", {"test_index": 0, "visible": True, "lines": [2, 4], "line": 4, "names": ["t"]}, 0)
    rows2 = explain.explain_diagnoses([d2], CATALOGUE, "teacher").get("evidence_list").data["rows"]
    assert rows2[0]["sources"] == ["ettles2018"] and rows2[0]["design_assumption"] == ""
