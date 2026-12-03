"""Вибір наступного завдання: явні правила R-T, R-3, R-1, R-2, R-END і запис рішення decision/1 (xai-design §5).

Чистий модуль: лише стандартна бібліотека; не імпортує ні Flask, ні db, ні student_model -- склеювальний код
у app.py передає готові числа (оцінки з тих самих трас, які рендерить E1; F2) і статуси завдань.

Детермінованість (F3): жодної випадковості й годинника; поняття впорядковуються за (position, id), завдання -- за
(в роботі спершу, position, id); повторний виклик із тими самими входами дає рівний запис.

Кожне завдання потрапляє рівно в один зі списків: considered (обране) або excluded (з причиною), щоб на будь-яке
«чому не це завдання?» була відповідь із того самого запису (F1, F4).
"""
from dataclasses import dataclass
from typing import Mapping

STUCK_N = 5                                 # A-SEL-1: невдалих різних спроб поспіль у поточній темі
SCHEMA = "decision/1"
TIE_BREAK = "in_progress_first,position,id"
_STATUSES = ("new", "in_progress", "solved", "failed_out")

# (rule_id, український опис для /about-ai; {stuck_n} підставляється з живої константи)
RULES: tuple[tuple[str, str], ...] = (
    ("R-T", "Якщо вчитель призначив завдання, система пропонує саме його."),
    ("R-3", "Якщо кількість невдалих спроб поспіль у поточній темі сягає {stuck_n}, система радить повторити "
            "попередню тему, на яку спирається поточна і яку засвоєно найслабше, або звернутися до вчителя; "
            "учитель теж бачить цю підказку."),
    ("R-1", "Якщо поточну тему ще не опановано, система пропонує наступне нерозв’язане завдання цієї теми: "
            "спершу розпочате, далі — за порядком."),
    ("R-2", "Інакше система пропонує перше нерозв’язане завдання найранішої в програмі неопанованої теми, "
            "для якої вже опановано всі потрібні попередні теми."),
    ("R-END", "Якщо таких завдань немає, система повідомляє, що всі теми опановано, або радить звернутися "
              "до вчителя."),
)

# Учнівські тексти тих самих правил для /about-ai (E0, xai-design §8.2): ключі — ті самі rule_id, що в RULES
# (тест test_about_ai_pupil_rules_rendered_from_selector); {stuck_n} підставляється з живої константи.
# Це тексти для показу, а не конфігурація рішень: до хешу конфігурації вони не входять.
PUPIL_RULES: dict[str, str] = {
    "R-T": "Якщо вчитель призначив завдання, система пропонує саме його.",
    "R-3": "Якщо невдалих спроб поспіль у темі стає {stuck_n}, система радить повторити попередню тему або "
           "звернутися до вчителя.",
    "R-1": "Якщо поточну тему ще не опановано, система пропонує наступне нерозв’язане завдання цієї теми.",
    "R-2": "Інакше система пропонує завдання найранішої неопанованої теми, для якої вже опановано потрібні попередні.",
    "R-END": "Якщо завдань немає, система каже, що все опановано, або радить звернутися до вчителя.",
}

# 11 кодів причин виключення (xai-design §5.4)
EXCLUSION_REASONS: frozenset[str] = frozenset({
    "resolved_correct", "resolved_incorrect", "concept_mastered", "concept_locked", "not_current_concept",
    "later_concept", "later_in_concept", "another_in_progress", "override_active", "stuck_review", "no_concept",
})


@dataclass(frozen=True)
class ConceptInfo:
    id: str
    title: str
    position: int
    prereqs: tuple[str, ...]


@dataclass(frozen=True)
class TaskInfo:
    id: int
    concept_id: str | None
    position: int
    title: str


@dataclass(frozen=True)
class Override:
    id: int
    task_id: int
    note: str


@dataclass(frozen=True)
class SelectorInput:
    concepts: tuple[ConceptInfo, ...]
    tasks: tuple[TaskInfo, ...]
    estimates: Mapping[str, float]
    task_status: Mapping[int, str]          # завдань без спроб може не бути -> «new»
    current_concept_id: str | None
    trailing_failures: int
    override: Override | None
    anchor_attempt_id: int | None
    config_hash: str


@dataclass(frozen=True)
class RuleCheck:
    rule_id: str
    applies: bool
    reason: str
    detail: Mapping[str, object]


@dataclass(frozen=True)
class Exclusion:
    task_id: int
    concept_id: str | None
    reason: str
    detail: Mapping[str, object]


def _plain(value):
    """Глибока копія у звичайні dict/list (JSON-сумісно; запис не ділить стан із рішенням)."""
    if isinstance(value, Mapping):
        return {k: _plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    return value


@dataclass(frozen=True)
class Decision:
    rule_id: str
    task_id: int | None
    concept_id: str | None
    alternative_task_id: int | None
    rules_checked: tuple[RuleCheck, ...]
    considered: tuple[int, ...]
    excluded: tuple[Exclusion, ...]
    flags: tuple[str, ...]
    estimates: Mapping[str, float]
    params: Mapping[str, float]
    anchor_attempt_id: int | None
    config_hash: str
    tie_break: str = TIE_BREAK

    def to_dict(self) -> dict:
        """Запис схеми decision/1 (xai-design §5.3). Ніде не зберігається -- відтворюється на вимогу."""
        theta = self.params["theta"]
        return {
            "schema": SCHEMA,
            "config_hash": self.config_hash,
            "anchor_attempt_id": self.anchor_attempt_id,
            "rule_id": self.rule_id,
            "task_id": self.task_id,
            "concept_id": self.concept_id,
            "alternative_task_id": self.alternative_task_id,
            "rules_checked": [{"rule_id": r.rule_id, "applies": r.applies, "reason": r.reason,
                               "detail": _plain(r.detail)} for r in self.rules_checked],
            "estimates": dict(self.estimates),
            "mastered": [cid for cid, m in self.estimates.items() if m >= theta],
            "considered": list(self.considered),
            "excluded": [{"task_id": e.task_id, "concept_id": e.concept_id, "reason": e.reason,
                          "detail": _plain(e.detail)} for e in self.excluded],
            "tie_break": self.tie_break,
            "flags": list(self.flags),
            "params": dict(self.params),
        }


def unlocked(concept: ConceptInfo, estimates: Mapping[str, float], threshold: float) -> tuple[str, ...]:
    """Бракуючі передумови (оцінка < threshold) у порядку concept.prereqs; порожній кортеж -- тему відкрито."""
    return tuple(p for p in concept.prereqs if estimates.get(p) is None or estimates[p] < threshold)


def _validate(inp: SelectorInput) -> None:
    ids = [c.id for c in inp.concepts]
    if len(ids) != len(set(ids)):
        raise ValueError("selector: повторювані id понять")
    known = set(ids)
    for c in inp.concepts:
        if c.id not in inp.estimates:
            raise ValueError(f"selector: немає оцінки для поняття {c.id!r}")
        for p in c.prereqs:
            if p not in known:
                raise ValueError(f"selector: невідома передумова {p!r} поняття {c.id!r}")
    tids = [t.id for t in inp.tasks]
    if len(tids) != len(set(tids)):
        raise ValueError("selector: повторювані id завдань")
    for t in inp.tasks:
        if t.concept_id is not None and t.concept_id not in known:
            raise ValueError(f"selector: завдання {t.id} має невідоме поняття {t.concept_id!r}")
    for tid, st in inp.task_status.items():
        if st not in _STATUSES:
            raise ValueError(f"selector: невідомий статус {st!r} завдання {tid}")
    if inp.current_concept_id is not None and inp.current_concept_id not in known:
        raise ValueError(f"selector: невідоме поточне поняття {inp.current_concept_id!r}")


def select_next(inp: SelectorInput, threshold: float = 0.95, stuck_n: int | None = None) -> Decision:
    """Наступне рекомендоване завдання за правилами R-T, R-3, R-1, R-2, R-END (перше застосовне перемагає).

    Записуються всі перевірені правила (до переможного включно) з причиною, чому кожне застосовне чи ні.
    stuck_n=None -- поточне STUCK_N (читається під час виклику). threshold склеювальний код завжди передає
    явно (student_model.MASTERY_THRESHOLD під час виклику): selector не імпортує student_model.
    """
    stuck_n = STUCK_N if stuck_n is None else stuck_n
    _validate(inp)
    concepts = sorted(inp.concepts, key=lambda c: (c.position, c.id))
    cby = {c.id: c for c in concepts}
    tasks = sorted(inp.tasks, key=lambda t: (t.position, t.id))
    tby = {t.id: t for t in tasks}
    est = {c.id: inp.estimates[c.id] for c in concepts}

    def status(t: TaskInfo) -> str:
        return inp.task_status.get(t.id, "new")

    def unresolved(t: TaskInfo) -> bool:
        return status(t) in ("new", "in_progress")

    def mastered(cid: str) -> bool:
        return est[cid] >= threshold

    def first_unresolved(cid: str) -> TaskInfo | None:
        cand = [t for t in tasks if t.concept_id == cid and unresolved(t)]
        return min(cand, key=lambda t: (0 if status(t) == "in_progress" else 1, t.position, t.id), default=None)

    def first_task(cid: str) -> TaskInfo | None:
        return next((t for t in tasks if t.concept_id == cid), None)

    checks: list[RuleCheck] = []
    flags: list[str] = []
    rule_id = None
    chosen: TaskInfo | None = None
    alternative: TaskInfo | None = None
    review_cid: str | None = None
    cur = inp.current_concept_id
    ov = inp.override

    # R-T: активне призначення вчителя
    if ov is None:
        checks.append(RuleCheck("R-T", False, "no_override", {}))
    elif ov.task_id not in tby:
        checks.append(RuleCheck("R-T", False, "override_task_unknown", {"override_id": ov.id, "task_id": ov.task_id}))
    elif not unresolved(tby[ov.task_id]):
        checks.append(RuleCheck("R-T", False, "override_task_resolved",
                                {"override_id": ov.id, "task_id": ov.task_id, "status": status(tby[ov.task_id])}))
    else:
        checks.append(RuleCheck("R-T", True, "override_active",
                                {"override_id": ov.id, "task_id": ov.task_id, "note": ov.note}))
        rule_id, chosen = "R-T", tby[ov.task_id]

    # R-3: застрягання в поточній неопанованій темі
    if rule_id is None:
        if cur is None:
            checks.append(RuleCheck("R-3", False, "no_current_concept", {}))
        elif mastered(cur):
            checks.append(RuleCheck("R-3", False, "current_concept_mastered",
                                    {"concept_id": cur, "estimate": est[cur], "theta": threshold}))
        elif inp.trailing_failures < stuck_n:
            checks.append(RuleCheck("R-3", False, "trailing_failures_below_n",
                                    {"trailing_failures": inp.trailing_failures, "n": stuck_n}))
        else:
            prereqs = [cby[p] for p in cby[cur].prereqs if first_task(p) is not None]
            review = min(prereqs, key=lambda c: (est[c.id], c.position, c.id), default=None)
            review_cid = review.id if review else None
            checks.append(RuleCheck("R-3", True, "stuck", {
                "concept_id": cur, "trailing_failures": inp.trailing_failures, "n": stuck_n,
                "review_concept_id": review_cid, "review_estimate": est[review_cid] if review else None}))
            rule_id = "R-3"
            chosen = first_task(review_cid) if review else None
            alternative = first_unresolved(cur)
            flags.append("stuck")

    # R-1: продовжити поточну тему
    if rule_id is None:
        if cur is None:
            checks.append(RuleCheck("R-1", False, "no_current_concept", {}))
        elif mastered(cur):
            checks.append(RuleCheck("R-1", False, "current_concept_mastered",
                                    {"concept_id": cur, "estimate": est[cur], "theta": threshold}))
        elif first_unresolved(cur) is None:
            checks.append(RuleCheck("R-1", False, "current_concept_exhausted",
                                    {"concept_id": cur, "estimate": est[cur]}))
        else:
            checks.append(RuleCheck("R-1", True, "current_concept_unmastered",
                                    {"concept_id": cur, "estimate": est[cur]}))
            rule_id, chosen = "R-1", first_unresolved(cur)

    # R-2: найраніша неопанована відкрита тема з нерозв'язаними завданнями
    if rule_id is None:
        skipped = []
        target = None
        for c in concepts:
            if mastered(c.id):
                skipped.append({"concept_id": c.id, "reason": "concept_mastered"})
            elif first_unresolved(c.id) is None:
                skipped.append({"concept_id": c.id, "reason": "pool_exhausted"})
                flags.append(f"pool_exhausted:{c.id}")
            elif unlocked(c, est, threshold):
                skipped.append({"concept_id": c.id, "reason": "concept_locked"})
            else:
                target = c
                break
        if target is None:
            checks.append(RuleCheck("R-2", False, "no_candidate_concept", {"skipped": skipped}))
        else:
            checks.append(RuleCheck("R-2", True, "earliest_unmastered_unlocked", {
                "concept_id": target.id, "estimate": est[target.id], "prereqs": list(target.prereqs),
                "skipped": skipped}))
            rule_id, chosen = "R-2", first_unresolved(target.id)

    # R-END: кандидатів немає
    if rule_id is None:
        end = "all_mastered" if concepts and all(mastered(c.id) for c in concepts) else "no_candidates"
        checks.append(RuleCheck("R-END", True, end, {}))
        flags.append(end)
        rule_id = "R-END"

    chosen_cid = chosen.concept_id if chosen else None
    excluded = []
    for t in sorted(tasks, key=lambda t: t.id):
        if chosen is not None and t.id == chosen.id:
            continue
        reason, detail = _exclusion_reason(t, rule_id, chosen, chosen_cid, status, mastered, est, cby,
                                           threshold, inp, review_cid, stuck_n)
        excluded.append(Exclusion(task_id=t.id, concept_id=t.concept_id, reason=reason, detail=detail))

    return Decision(
        rule_id=rule_id,
        task_id=chosen.id if chosen else None,
        concept_id=chosen_cid,
        alternative_task_id=alternative.id if alternative else None,
        rules_checked=tuple(checks),
        considered=(chosen.id,) if chosen else (),
        excluded=tuple(excluded),
        flags=tuple(flags),
        estimates=est,
        params={"theta": threshold, "stuck_n": stuck_n},
        anchor_attempt_id=inp.anchor_attempt_id,
        config_hash=inp.config_hash,
    )


def _exclusion_reason(t, rule_id, chosen, chosen_cid, status, mastered, est, cby, threshold, inp, review_cid,
                      stuck_n):
    """Одна причина для кожного необраного завдання; порядок пріоритетів -- у docs/state/wp3-wp4-model-selector.md.

    Спершу властивості самого завдання (без поняття, розв'язане), далі та сама тема, що й обране завдання, далі стан
    теми (опанована, заблокована), і лише потім причина від переможного правила.
    """
    if t.concept_id is None:
        return "no_concept", {}
    st = status(t)
    if st == "solved":
        return "resolved_correct", {}
    if st == "failed_out":
        return "resolved_incorrect", {}
    cid = t.concept_id
    if chosen is not None and cid == chosen_cid:
        if rule_id == "R-T":
            return "override_active", {"override_id": inp.override.id, "chosen_task_id": chosen.id}
        if status(chosen) == "in_progress" and st != "in_progress":
            return "another_in_progress", {"chosen_task_id": chosen.id}
        return "later_in_concept", {"chosen_task_id": chosen.id}
    stuck_detail = {"review_concept_id": review_cid, "trailing_failures": inp.trailing_failures, "n": stuck_n}
    if rule_id == "R-3" and cid == inp.current_concept_id:
        return "stuck_review", stuck_detail
    if mastered(cid):
        return "concept_mastered", {"estimate": est[cid], "theta": threshold}
    missing = unlocked(cby[cid], est, threshold)
    if missing:
        missing = sorted(missing, key=lambda p: (cby[p].position, p))     # порядок програми (R1-010)
        return "concept_locked", {"missing": missing, "estimates": {p: est[p] for p in missing}}
    if rule_id == "R-T":
        return "override_active", {"override_id": inp.override.id, "chosen_task_id": chosen.id}
    if rule_id == "R-3":
        return "stuck_review", stuck_detail
    if rule_id == "R-1":
        return "not_current_concept", {"current_concept_id": inp.current_concept_id}
    if rule_id == "R-2":
        return "later_concept", {"chosen_concept_id": chosen_cid, "chosen_position": cby[chosen_cid].position,
                                 "position": cby[cid].position}
    # R-END: кожна тема опанована, вичерпана або заблокована, тож сюди дійти неможливо
    raise AssertionError(f"selector: завдання {t.id} не класифіковано (правило {rule_id})")
