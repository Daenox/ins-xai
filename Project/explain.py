"""Пояснення E1–E4 для учня й учителя (WP6; xai-design §§3, 9).

Чистий модуль: лише стандартна бібліотека. Він не імпортує ні модель учня, ні селектор, ні детектори, ні БД:
кожне пояснення рендериться із ЗАПИСУ того самого обчислення, яке ухвалило рішення (F1, F2). Значення, що самі є
контрфактами (k, рівень після гіпотетичної невдачі, причини виключення), обчислюють student_model / selector, і
вони приходять у записі. Тут лише форматування.

Записи — звичайні dict (JSON-сумісні). `titles` = {"concepts": {id: назва}, "tasks": {id: назва}} — назви для
вставлення в «…»; вони не є частиною запису.

E5 (відповідь тьютора, WP7b) — наприкінці файлу; E0 (/about-ai) — WP8.
"""
import json
import re
from dataclasses import dataclass, field
from typing import Mapping, Sequence

AUDIENCES = ("student", "teacher")
LEVEL_LABELS = {"not_started": "Ще не розпочато", "learning": "Ще вчуся",
                "almost": "Майже вдається", "mastered": "Опановано"}
FORBIDDEN_STEMS = ("ймовірн", "параметр", "модел", "байєс", "баєс", "апріорн", "апостеріорн", "bkt")
MAX_SENTENCES = 2
MAX_WORDS = 25
COMPONENT_KINDS = ("label", "what", "why", "why_not", "next", "teacher_note", "ai_text", "evidence_list")
EXEMPT_KINDS = ("teacher_note", "ai_text")   # слова вчителя і текст ШІ (позначений міткою) не перевіряються

# Клас помилки (9 ІФО 2.2.2-2); має збігатися з misconceptions.CLASS_PREFIX (тест E4 перевіряє префікс тексту)
CLASS_LABELS = {"syntax": "Синтаксична помилка", "runtime": "Помилка під час виконання",
                "logic": "Логічна помилка"}

ROUNDING_NOTE = "Значення округлено; сума змін може відрізнятися від підсумку в межах округлення."
DELTA_NOTE = "Δ — зміна на момент спроби, а не внесок спроби, якби її не було."
NO_DIAG_STUDENT = ("Автоматична перевірка не впізнала типової помилки. "
                   "Порівняй вивід з умовою або спитай тьютора.")
NO_DIAG_TEACHER = "жоден детектор не спрацював"

ROLE_LABELS = {
    "try": "невдала спроба, рахується до K_TRIES",
    "duplicate": "повтор того самого коду — пропущено",
    "obs_correct": "спостереження: розв’язано",
    "obs_incorrect": "спостереження: не розв’язано (K_TRIES невдач)",
    "after_resolved": "після врахування завдання — пропущено",
    "legacy": "перенесено зі старої таблиці — BKT не враховує",
    "no_concept": "завдання поза моделлю — BKT не враховує",
}

_TASK_FORMS = ("завдання", "завдання", "завдань")
_TRY_ACC_FORMS = ("спробу", "спроби", "спроб")          # «за N спробу/спроби/спроб»
_TRY_FORMS = ("спроба", "спроби", "спроб")


# ---------- Структура пояснення ----------

@dataclass(frozen=True)
class Component:
    kind: str               # label | what | why | why_not | next | teacher_note | ai_text | evidence_list
    text: str
    data: Mapping[str, object] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {"kind": self.kind, "text": self.text, "data": _plain(self.data)}


@dataclass(frozen=True)
class Explanation:
    eid: str                # E0..E5
    audience: str
    components: tuple[Component, ...]
    labels: tuple[str, ...]
    record: Mapping[str, object]

    def to_dict(self) -> dict:
        return {"eid": self.eid, "audience": self.audience,
                "components": [c.to_dict() for c in self.components],
                "labels": list(self.labels), "record": _plain(self.record)}

    @classmethod
    def from_dict(cls, d: Mapping) -> "Explanation":
        return cls(eid=d["eid"], audience=d["audience"],
                   components=tuple(Component(c["kind"], c["text"], dict(c.get("data") or {}))
                                    for c in d["components"]),
                   labels=tuple(d["labels"]), record=d["record"])

    def get(self, kind: str) -> Component | None:
        """Перший компонент цього виду (для шаблонів)."""
        return next((c for c in self.components if c.kind == kind), None)

    def of(self, kind: str) -> list[Component]:
        return [c for c in self.components if c.kind == kind]


def _plain(value):
    """Глибока копія у звичайні dict/list (JSON-сумісно)."""
    if isinstance(value, Mapping):
        return {k: _plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    return value


def _check_audience(audience: str) -> None:
    if audience not in AUDIENCES:
        raise ValueError(f"невідома аудиторія: {audience!r}")


# ---------- Мова й числа ----------

def plural_uk(n: int, forms: tuple[str, str, str]) -> str:
    """Форма іменника для числа n: (1 спроба, 2 спроби, 5 спроб)."""
    n = abs(int(n))
    if n % 10 == 1 and n % 100 != 11:
        return forms[0]
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return forms[1]
    return forms[2]


def fmt_num(x, digits: int = 2) -> str:
    """Число для вчителя: десяткова кома, 2 знаки (0,85). None -> «—»."""
    if x is None:
        return "—"
    return f"{float(x):.{digits}f}".replace(".", ",")


def fmt_signed(x, digits: int = 2) -> str:
    """Зміна зі знаком: +0,38 / −0,36."""
    if x is None:
        return "—"
    s = fmt_num(abs(float(x)), digits)
    return ("−" if float(x) < 0 else "+") + s


# ---------- Перевірка текстів для учня (P-1..P-5, xai-design §9.2) ----------

_QUOTED = re.compile(r"«[^«»]*»")
_SENT_END = re.compile(r"[.!?…]")
_SENT_SPLIT = re.compile(r"(?<=[.!?…])\s+")
_WORD = re.compile(r"[\w’'-]+")
_DECIMAL = re.compile(r"\d+[.,]\d+")
_LEVEL_CODES = re.compile(r"\b(?:not_started|learning|almost|mastered)\b")


def split_sentences(text: str) -> list[str]:
    """Речення тексту; розділові знаки всередині «…» (назви, код) речення не ділять."""
    masked = _QUOTED.sub(lambda m: _SENT_END.sub("·", m.group()), text.strip())
    return [s for s in _SENT_SPLIT.split(masked) if s.strip()]


def check_student_text(text: str) -> list[str]:
    """Порушення правил тексту для учня; порожній список — текст у межах."""
    problems = []
    sentences = split_sentences(text)
    if len(sentences) > MAX_SENTENCES:
        problems.append(f"P-1: {len(sentences)} речення (максимум {MAX_SENTENCES})")
    for s in sentences:
        words = len(_WORD.findall(s))
        if words > MAX_WORDS:
            problems.append(f"P-2: {words} слів у реченні (максимум {MAX_WORDS}): {s[:40]}…")
    unquoted = _QUOTED.sub(" ", text).casefold()
    for stem in FORBIDDEN_STEMS:
        if stem in unquoted:
            problems.append(f"P-3: заборонене слово «{stem}…»")
    if _DECIMAL.search(text) or "%" in text:
        problems.append("P-4: десятковий дріб або відсоток")
    if _LEVEL_CODES.search(text):
        problems.append("P-5: рівень названо не однією з чотирьох міток")
    return problems


# ---------- Назви ----------

def _title(titles: Mapping, kind: str, key) -> str:
    table = titles.get(kind) or {}
    if key in table:
        return table[key]
    if str(key) in table:
        return table[str(key)]
    return f"#{key}"


def _concept(titles, cid):
    return _title(titles, "concepts", cid)


def _task(titles, tid):
    return _title(titles, "tasks", tid)


# ---------- Спільні формулювання E1 «чому не» і E3 (R1-026) ----------

POOL_SHORT_TEXT = "Завдань у цій темі може не вистачити"
POOL_SHORT_WHY_NOT = f"Ще не «Опановано»: {POOL_SHORT_TEXT[0].lower()}{POOL_SHORT_TEXT[1:]}."     # E1, pool_short


def _k_condition(k: int, tries: int) -> str:
    """Контрфакт E3 для учня: «ще k завдань цієї теми, кожне — не більше ніж за N спроби» (і E1, і E3)."""
    return (f"ще {k} {plural_uk(k, _TASK_FORMS)} цієї теми, кожне — не більше ніж за "
            f"{tries} {plural_uk(tries, _TRY_ACC_FORMS)}")


# ---------- E1: оцінка опанування ----------

def explain_mastery(rec: Mapping, titles: Mapping, audience: str) -> Explanation:
    """E1 «Чому так оцінено тему?» із запису траси (student_model.Trace.to_record + поля склеювального коду)."""
    _check_audience(audience)
    level = rec["level"]
    label = LEVEL_LABELS[level]
    concept = _concept(titles, rec["concept_id"])
    bar = {"level": level, "width": round(float(rec["estimate"]) * 100),
           "tick": round(float(rec["threshold"]) * 100)}
    steps = rec.get("steps") or []
    by_attempt = {s["attempt_id"]: s for s in steps}
    largest = rec.get("largest_change")
    if audience == "student":
        comps = [Component("label", label, bar)]
        arrow = ""
        if steps and steps[-1]["attempt_id"] == rec.get("anchor_attempt_id"):
            arrow = " ↑" if steps[-1]["delta"] > 0 else " ↓"     # остання спроба щойно змінила оцінку
        comps.append(Component("what", f"Тема «{concept}»: {label}{arrow}.", {"level": level}))
        if level == "not_started":
            comps.append(Component("why", "У цій темі ще немає врахованих завдань."))
            first = rec.get("first_task_id")
            if first is not None:
                comps.append(Component("next", f"Почни із завдання «{_task(titles, first)}».",
                                       {"task_id": first}))
        else:
            n_solved, n_failed = rec["n_solved"], rec["n_failed"]
            n = n_solved + n_failed
            why = (f"Враховано {n} {plural_uk(n, _TASK_FORMS)} теми «{concept}»: "
                   f"розв’язано — {n_solved}, не розв’язано — {n_failed}.")
            if largest:
                verb = "підвищило" if largest["direction"] == "up" else "знизило"
                why += f" Найбільше оцінку {verb} завдання «{_task(titles, largest['task_id'])}»."
            comps.append(Component("why", why, {"largest_change": largest}))
            if level == "mastered":
                after_wrong = rec.get("level_if_next_wrong")
                tail = ("залишиться «Опановано»" if after_wrong == "mastered"
                        else f"стане «{LEVEL_LABELS[after_wrong]}»")
                comps.append(Component("why_not", f"Якщо наступне завдання не вийде, тема {tail}.",
                                       {"level_if_next_wrong": after_wrong}))
            else:
                # R1-026: та сама умова й та сама гілка pool_short, що й в E3 (одна панель -- одне твердження)
                k = rec.get("k")
                if k is None:
                    text = "Ще не «Опановано»: до позначки ще далеко."
                elif rec.get("pool_short"):
                    text = POOL_SHORT_WHY_NOT
                else:
                    text = f"Ще не «Опановано»: потрібно розв’язати {_k_condition(k, rec['k_tries'])}."
                comps.append(Component("why_not", text, {"k": k, "pool_short": bool(rec.get("pool_short"))}))
        return Explanation("E1", audience, tuple(comps), (label,), rec)

    # учитель: числа, параметри, повна траса
    k = rec.get("k")
    comps = [Component("label", f"{label} ({level})", dict(bar, estimate=rec["estimate"])),
             Component("what", f"P(L) = {fmt_num(rec['estimate'])}; θ = {fmt_num(rec['threshold'])}; "
                               f"рівень: {level}; k = {k if k is not None else 'недосяжно'}.")]
    why = f"Спостережень: {rec['n_solved'] + rec['n_failed']} (✓ {rec['n_solved']}, ✗ {rec['n_failed']})."
    if largest:
        s = by_attempt.get(largest["attempt_id"])
        why += (f" Найбільша зміна: спроба #{largest['attempt_id']} «{_task(titles, largest['task_id'])}»"
                f" (Δ = {fmt_signed(s['delta']) if s else '—'}).")
    comps.append(Component("why", why))
    if level == "mastered":
        comps.append(Component("why_not", f"Після однієї невдачі рівень стане: {rec.get('level_if_next_wrong')}."))
    elif k is not None:
        comps.append(Component("why_not", f"До θ потрібно ще k = {k} правильних спостережень; нерозв’язаних "
                                          f"завдань поняття: {rec['remaining_tasks']}"
                                          f"{' (pool_short)' if rec.get('pool_short') else ''}."))
    meta = {m["attempt_id"]: m for m in rec.get("attempt_meta") or []}
    rows = []
    for r in rec.get("roles") or []:
        aid = r["attempt_id"]
        s = by_attempt.get(aid)
        m = meta.get(aid) or {}
        passed = m.get("passed")
        rows.append({
            "attempt_id": aid, "task_id": r["task_id"], "task": _task(titles, r["task_id"]),
            "role": r["role"], "role_label": ROLE_LABELS.get(r["role"], r["role"]),
            "created_at": m.get("created_at", ""),
            "verdict": "" if passed is None else ("✓" if passed else "✗"),
            "prior": fmt_num(s["prior"]) if s else "", "posterior": fmt_num(s["posterior"]) if s else "",
            "after": fmt_num(s["after"]) if s else "",
            "d_evidence": fmt_signed(s["d_evidence"]) if s else "",
            "d_learning": fmt_signed(s["d_learning"]) if s else "",
            "delta": fmt_signed(s["delta"]) if s else "",
        })
    comps.append(Component("evidence_list", "Траса спроб поняття", {"rows": rows}))
    p = rec["params"]
    comps.append(Component("teacher_note",
                           f"Параметри (апріорні припущення): P(L0) = {fmt_num(p['p_l0'])}; P(T) = {fmt_num(p['p_t'])}; "
                           f"P(G) = {fmt_num(p['p_g'])}; P(S) = {fmt_num(p['p_s'])}; K_TRIES = {rec.get('k_tries')}; "
                           f"ALMOST_K = {rec.get('almost_k')}."))
    total = p["p_l0"] + sum(s["delta"] for s in steps)
    ok = abs(total - rec["estimate"]) <= 1e-9
    comps.append(Component("teacher_note", f"{ROUNDING_NOTE} P(L0) + Σ Δ = P(L) {'✓' if ok else '✗'}"))
    comps.append(Component("teacher_note", DELTA_NOTE))
    return Explanation("E1", audience, tuple(comps), (label,), rec)


# ---------- E3: що зробити далі ----------

def explain_next_step(rec: Mapping, titles: Mapping, audience: str) -> Explanation:
    """E3 «Що зробити, щоб опанувати тему?» — k із прямої симуляції в записі (умовне твердження моделі)."""
    _check_audience(audience)
    level, k, short = rec["level"], rec.get("k"), bool(rec.get("pool_short"))
    data = {"k": k, "pool_short": short, "remaining_tasks": rec.get("remaining_tasks")}
    if audience == "student":
        if level == "mastered":
            text = "Можна переходити до наступної теми."
        elif short:
            text = f"{POOL_SHORT_TEXT}. Попроси вчителя про додаткові."
        else:
            text = f"Розв’яжи {_k_condition(k, rec['k_tries'])}, і тему буде опановано."
        return Explanation("E3", audience, (Component("next", text, data),), (LEVEL_LABELS[level],), rec)
    text = (f"k = {k if k is not None else 'недосяжно'} правильних спостережень до θ (кожне — не більше ніж за "
            f"K_TRIES = {rec.get('k_tries')} спроби); нерозв’язаних завдань поняття: {rec.get('remaining_tasks')}; "
            + ("pool_short: завдань може не вистачити." if short else "завдань достатньо."))
    return Explanation("E3", audience, (Component("next", text, data),), (LEVEL_LABELS[level],), rec)


# ---------- E2: чому це завдання, а не інше ----------

def _winning_check(rec: Mapping) -> Mapping:
    return next((c for c in rec["rules_checked"] if c["applies"]), {"rule_id": rec["rule_id"], "detail": {}})


def _join_uk(names: Sequence[str]) -> str:
    """«А» / «А» і «Б» / «А», «Б» і «В»."""
    quoted = [f"«{n}»" for n in names]
    return quoted[0] if len(quoted) == 1 else ", ".join(quoted[:-1]) + " і " + quoted[-1]


def _locked_text(concept: str, missing: Sequence[str]) -> str:
    """Причина «заблоковано» для учня: УСІ бракуючі передумови в порядку запису (порядок програми), бо F4 вимагає,
    щоб зміна названих умов знімала блокування (R1-010). Якщо повна форма перевищує MAX_WORDS слів (довгі назви),
    речення втрачає «бо …», але все одно називає кожну передумову."""
    many = len(missing) > 1
    head = f"Спершу варто опанувати {'теми' if many else 'тему'} {_join_uk(missing)}"
    full = f"{head}, бо «{concept}» спирається на {'них' if many else 'неї'}."
    return full if len(_WORD.findall(full)) <= MAX_WORDS else head + "."


def reason_text(ex: Mapping, rec: Mapping, titles: Mapping, audience: str) -> str:
    """Текст причини виключення одного завдання (xai-design §5.4). Для учня — одне речення."""
    _check_audience(audience)
    reason, d = ex["reason"], ex.get("detail") or {}
    concept = _concept(titles, ex.get("concept_id"))
    if audience == "student":
        if reason == "resolved_correct":
            return "Це завдання вже розв’язано."
        if reason == "resolved_incorrect":
            return "Це завдання вже враховано як нерозв’язане, але повернутися до нього можна будь-коли."
        if reason == "concept_mastered":
            return f"Тему «{concept}» уже опановано."
        if reason == "concept_locked":
            return _locked_text(concept, [_concept(titles, p) for p in d["missing"]])
        if reason == "not_current_concept":
            return (f"Ти зараз працюєш над темою «{_concept(titles, d.get('current_concept_id'))}», "
                    f"і її ще не опановано.")
        if reason == "later_concept":
            return f"Тема «{_concept(titles, d.get('chosen_concept_id'))}» іде раніше в програмі й ще не опанована."
        if reason == "later_in_concept":
            return f"У темі «{concept}» завдання йдуть по порядку; спершу — «{_task(titles, d.get('chosen_task_id'))}»."
        if reason == "another_in_progress":
            return f"Спершу заверши розпочате завдання «{_task(titles, d.get('chosen_task_id'))}»."
        if reason == "override_active":
            return f"Учитель призначив тобі завдання «{_task(titles, d.get('chosen_task_id'))}»."
        if reason == "stuck_review":
            review = d.get("review_concept_id")
            if review is None:
                return "Зараз корисніше звернутися до вчителя."
            return f"Зараз корисніше повторити тему «{_concept(titles, review)}»."
        if reason == "no_concept":
            return "Це додаткове завдання: воно не впливає на оцінку тем."
        raise ValueError(f"невідома причина виключення: {reason!r}")
    # учитель
    theta = rec.get("params", {}).get("theta")
    if reason == "resolved_correct":
        return "розв’язано (obs_correct)"
    if reason == "resolved_incorrect":
        return "враховано як нерозв’язане (obs_incorrect після K_TRIES невдалих спроб)"
    if reason == "concept_mastered":
        return f"«{concept}»: P(L) = {fmt_num(d.get('estimate'))} ≥ θ = {fmt_num(d.get('theta', theta))}"
    if reason == "concept_locked":
        est = d.get("estimates") or {}
        missing = ", ".join(f"«{_concept(titles, p)}» (P(L) = {fmt_num(est.get(p))} < θ)" for p in d["missing"])
        return f"«{concept}» заблоковано; бракує передумов: {missing}"
    if reason == "not_current_concept":
        return f"R-1 обмежує кандидатів поточним поняттям «{_concept(titles, d.get('current_concept_id'))}»"
    if reason == "later_concept":
        return (f"R-2: «{_concept(titles, d.get('chosen_concept_id'))}» має позицію {d.get('chosen_position')} "
                f"< {d.get('position')}")
    if reason == "later_in_concept":
        return f"порядок у понятті (position, id): спершу «{_task(titles, d.get('chosen_task_id'))}»"
    if reason == "another_in_progress":
        return f"спершу розпочате (in_progress_first): «{_task(titles, d.get('chosen_task_id'))}»"
    if reason == "override_active":
        return f"діє призначення вчителя #{d.get('override_id')}"
    if reason == "stuck_review":
        review = d.get("review_concept_id")
        return (f"R-3: невдалих спроб поспіль {d.get('trailing_failures')} ≥ STUCK_N = {d.get('n')}; "
                f"повторення: {('«' + _concept(titles, review) + '»') if review else 'немає передумови — до вчителя'}")
    if reason == "no_concept":
        return "поза моделлю учня (завдання без поняття)"
    raise ValueError(f"невідома причина виключення: {reason!r}")


def _main_line(rec: Mapping, titles: Mapping) -> tuple[str, str | None, str | None]:
    """(why, next, коментар учителя) для учня за правилом, що спрацювало (xai-design §5.5)."""
    rule, win = rec["rule_id"], _winning_check(rec)
    d = win.get("detail") or {}
    if rule == "R-T":
        note = (d.get("note") or "").strip()
        return "Це завдання призначив учитель.", None, (f"Коментар учителя: {note[:200]}" if note else None)
    if rule == "R-3":
        n = d.get("trailing_failures")
        why = f"Останні {n} {plural_uk(n, _TRY_FORMS)} у темі «{_concept(titles, d.get('concept_id'))}» були невдалими."
        if rec.get("task_id") is not None and d.get("review_concept_id"):
            nxt = (f"Повтори тему «{_concept(titles, d['review_concept_id'])}»: переглянь завдання "
                   f"«{_task(titles, rec['task_id'])}». Учитель теж бачить цю підказку.")
        else:
            nxt = "Звернися до вчителя — він теж бачить цю підказку."
        return why, nxt, None
    if rule == "R-1":
        return (f"Тему «{_concept(titles, rec['concept_id'])}» ще не опановано, тому продовжуємо її: "
                "це наступне нерозв’язане завдання."), None, None
    if rule == "R-2":
        line = f"Тема «{_concept(titles, rec['concept_id'])}» — наступна неопанована в програмі"
        line += ", а все потрібне для неї вже опановано." if d.get("prereqs") else "."
        return line, None, None
    if win.get("reason") == "all_mastered" or "all_mastered" in rec.get("flags", []):
        return "Усі теми опановано!", None, None
    return "Завдань для наступного кроку немає.", "Звернися до вчителя.", None


def task_reasons(rec: Mapping, titles: Mapping, audience: str) -> dict:
    """{task_id: текст} для кожного завдання з розбиття considered ∪ excluded (підказки на вкладках)."""
    out = {}
    if rec.get("task_id") is not None:
        why = _main_line(rec, titles)[0] if audience == "student" else f"обрано правилом {rec['rule_id']}"
        out[rec["task_id"]] = f"Рекомендоване завдання. {why}" if audience == "student" else why
    for ex in rec["excluded"]:
        out[ex["task_id"]] = reason_text(ex, rec, titles, audience)
    return out


def explain_decision(rec: Mapping, titles: Mapping, audience: str, foils: Sequence[int] = ()) -> Explanation:
    """E2 «Чому це завдання, а не інше?» із запису decision/1; фоли — контрастні «чому не».

    Кожне завдання є в розбитті considered ∪ excluded, тож на кожен фол є причина з того самого запису.
    """
    _check_audience(audience)
    excluded = {ex["task_id"]: ex for ex in rec["excluded"]}
    chosen = rec.get("task_id")
    comps = []
    if audience == "student":
        why, nxt, note = _main_line(rec, titles)
        if chosen is not None:
            comps.append(Component("what", f"Рекомендоване завдання: «{_task(titles, chosen)}».",
                                   {"task_id": chosen, "rule_id": rec["rule_id"]}))
        # причини для вкладок завдань — з того самого запису (ключі-рядки: дані йдуть у JSON)
        reasons = {str(tid): text for tid, text in task_reasons(rec, titles, audience).items()}
        comps.append(Component("why", why, {"rule_id": rec["rule_id"], "task_reasons": reasons}))
        if note:
            comps.append(Component("teacher_note", note))
    else:
        if chosen is not None:
            what = (f"Спрацювало правило {rec['rule_id']}: завдання «{_task(titles, chosen)}» (#{chosen}), "
                    f"поняття «{_concept(titles, rec.get('concept_id'))}».")
        else:
            what = f"Спрацювало правило {rec['rule_id']}: завдання не обрано ({_winning_check(rec).get('reason')})."
        if rec.get("alternative_task_id") is not None:
            what += f" Альтернатива (R-1): «{_task(titles, rec['alternative_task_id'])}»."
        comps.append(Component("what", what, {"task_id": chosen, "rule_id": rec["rule_id"]}))
        comps.append(Component("evidence_list", "Перевірені правила", {"rows": [
            {"rule_id": c["rule_id"], "applies": c["applies"], "reason": c["reason"],
             "detail": _detail_text(c.get("detail") or {})} for c in rec["rules_checked"]]}))
        groups = {}
        for ex in rec["excluded"]:
            groups.setdefault(ex["reason"], []).append(
                {"task_id": ex["task_id"], "task": _task(titles, ex["task_id"]),
                 "text": reason_text(ex, rec, titles, "teacher")})
        comps.append(Component("evidence_list", "Виключені завдання за причинами", {"rows": [
            {"reason": reason, "tasks": items} for reason, items in groups.items()]}))
    for foil in foils:
        if foil == chosen or foil not in excluded:
            continue
        ex = excluded[foil]
        text = reason_text(ex, rec, titles, audience)
        if audience == "student":
            text = f"Чому не «{_task(titles, foil)}»? {text}"
        else:
            text = f"Чому не «{_task(titles, foil)}» (#{foil}): {ex['reason']} — {text}"
        comps.append(Component("why_not", text, {"task_id": foil, "reason": ex["reason"]}))
    if audience == "student":
        if nxt:
            comps.append(Component("next", nxt, {"rule_id": rec["rule_id"]}))
    else:
        est = "; ".join(f"«{_concept(titles, c)}» = {fmt_num(m)}" for c, m in rec.get("estimates", {}).items())
        comps.append(Component("teacher_note",
                               f"Прапорці: {', '.join(rec.get('flags') or []) or 'немає'}. "
                               f"Порядок вибору: {rec.get('tie_break')}. Оцінки P(L) на спробі "
                               f"#{rec.get('anchor_attempt_id')}: {est or '—'}. "
                               f"θ = {fmt_num(rec.get('params', {}).get('theta'))}, "
                               f"STUCK_N = {rec.get('params', {}).get('stuck_n')}. "
                               f"Хеш конфігурації: {rec.get('config_hash')}."))
    return Explanation("E2", audience, tuple(comps), (), rec)


def _detail_text(detail: Mapping) -> str:
    """Деталі перевірки правила для вчителя: числа з десятковою комою."""
    parts = []
    for key, value in detail.items():
        if isinstance(value, float):
            value = fmt_num(value)
        elif isinstance(value, (list, dict)):
            value = json.dumps(value, ensure_ascii=False)
        parts.append(f"{key} = {value}")
    return "; ".join(parts)


# ---------- E4: діагноз помилки ----------

def explain_diagnoses(diags: Sequence[Mapping], catalogue: Mapping, audience: str) -> Explanation:
    """E4 «Чому мій розв’язок неправильний?» зі списку діагнозів (уже відсортованого за пріоритетом).

    Текст для учня (`student_text`) склеювальний код вкладає з misconceptions.student_text — функції того самого
    запису діагнозу; explain.py детекторів не імпортує.
    """
    _check_audience(audience)
    record = {"diagnoses": [dict(d) for d in diags]}
    if not diags:
        if audience == "student":
            return Explanation("E4", audience, (Component("what", NO_DIAG_STUDENT),), (), record)
        return Explanation("E4", audience, (Component("what", f"Діагнози: {NO_DIAG_TEACHER}."),), (), record)
    top = diags[0]
    cls_label = CLASS_LABELS.get(top.get("error_class"), "Помилка")
    entry = catalogue.get(top["rule_id"]) or {}
    if audience == "student":
        what = top.get("student_text") or f"{cls_label}: {entry.get('title', top['rule_id'])}."
        comps = [Component("what", what, {"rule_id": top["rule_id"], "error_class": top.get("error_class")})]
        if entry.get("student_hint"):
            comps.append(Component("next", entry["student_hint"], {"rule_id": top["rule_id"]}))
        return Explanation("E4", audience, tuple(comps), (cls_label,), record)
    rows = []
    for d in diags:
        e = catalogue.get(d["rule_id"]) or {}
        rows.append({
            "rule_id": d["rule_id"], "title": e.get("title", ""), "error_class": d.get("error_class"),
            "class_label": CLASS_LABELS.get(d.get("error_class"), ""), "priority": d.get("priority"),
            "evidence": _detail_text(d.get("evidence") or {}), "sources": list(d.get("sources") or []),
            "design_assumption": e.get("design_assumption", ""),
            "test_index": d.get("test_index"), "teacher_note": e.get("teacher_note", ""),
            "student_text": d.get("student_text", ""),
        })
    comps = (Component("what", f"Діагнозів: {len(diags)}; учню показано {top['rule_id']} ({cls_label})."),
             Component("evidence_list", "Усі діагнози (за пріоритетом)", {"rows": rows}))
    return Explanation("E4", audience, comps, (cls_label,), record)


# ---------- E5: відповідь тьютора (WP7b; xai-design §§7.8, 9.3, 9.4) ----------
# Заземлено й позначено, але НЕ вірне пояснення: пояснення ШІ може не відображати справжніх причин відповіді (§7.9).

# Поля запису tutor/2 лише для вчителя; має збігатися з ai_tutor.TEACHER_ONLY (перевіряє тест)
TUTOR_TEACHER_ONLY = ("confidence", "blocked_reply", "blocked_meta", "model", "model_errors", "packet")
LABEL_AI = "Згенеровано ШІ, може бути неточним"
LABEL_PARTIAL_REFS = "Частину посилань тьютора не підтверджено"
LABEL_NO_REFS = "Тьютор не послався на дані системи"
LABEL_RULES = "Підказка системи (без ШІ)"
LABEL_REPLACED = "Відповідь ШІ замінено підказкою системи"
LABEL_LEGACY = "відповідь старого формату"
RULES_NOTE = "Без ШІ тьютор не розуміє запитання, але підказує до поточного завдання."
AI_EXPLANATION_PREFIX = "Пояснення від ШІ:"
LEGACY_ERROR_PREFIX = "Технічна помилка:"
EVIDENCE_PREFIX = "На що спирався тьютор:"
HINT_NAMES = {1: "Напрямок", 2: "Конкретна підказка", 3: "Аналогічний приклад", 4: "План розв’язання"}

_EVIDENCE_NAMES = {"task": "умова завдання", "concept": "тема", "level": "твій прогрес у темі",
                   "check": "результат перевірки", "output": "вивід програми"}
_EVIDENCE_PREFIXES = (("diag:", "результат перевірки"), ("hint:", "підказка до завдання"),
                      ("example:", "приклад з умови"))
MAX_LISTED_LINES = 3


def evidence_names(ids: Sequence[str]) -> list[str]:
    """Зрозумілі назви посилань (без повторів); рядки коду об’єднано: «твій код, рядки 1, 3»."""
    names, lines = [], []
    for eid in ids:
        if eid.startswith("code:L") and eid[6:].isdigit():
            if not lines:
                names.append(None)                  # місце для назви коду — там, де його згадано вперше
            lines.append(int(eid[6:]))
            continue
        name = _EVIDENCE_NAMES.get(eid) or next((n for p, n in _EVIDENCE_PREFIXES if eid.startswith(p)), None)
        if name and name not in names:
            names.append(name)
    if lines:
        listed = ", ".join(str(n) for n in lines[:MAX_LISTED_LINES])
        code = (f"твій код, рядок {listed}" if len(lines) == 1
                else f"твій код, рядки {listed}" + (" та інші" if len(lines) > MAX_LISTED_LINES else ""))
        names[names.index(None)] = code
    return names


def _evidence_sentences(names: Sequence[str]) -> str:
    """«На що спирався тьютор: …», розбите на речення так, щоб кожне мало ≤ MAX_WORDS слів (P-2)."""
    sentences, current, prefix = [], [], EVIDENCE_PREFIX
    for name in names:
        trial = f"{prefix} {'; '.join(current + [name])}."
        if current and len(_WORD.findall(trial)) > MAX_WORDS:
            sentences.append(f"{prefix} {'; '.join(current)}.")
            current, prefix = [], "А також:"
        current.append(name)
    if current:
        sentences.append(f"{prefix} {'; '.join(current)}.")
    return " ".join(sentences)


def _is_legacy(rec: Mapping) -> bool:
    return "schema" not in rec                      # п’ятипольний запис до WP7b


def _legacy_error(rec: Mapping) -> bool:
    return str(rec.get("explanation") or "").startswith(LEGACY_ERROR_PREFIX)


def _tutor_labels(rec: Mapping) -> tuple[str, ...]:
    if _is_legacy(rec):
        return (() if _legacy_error(rec) else (LABEL_AI,)) + (LABEL_LEGACY,)
    if rec.get("source") == "rules":
        reason = str(rec.get("fallback_reason") or "")
        replaced = reason == "rejected_refs" or reason.startswith("guard:")
        return (LABEL_RULES,) + ((LABEL_REPLACED,) if replaced else ())
    labels = [LABEL_AI]
    valid, invalid = rec.get("used_evidence_valid"), rec.get("used_evidence_invalid")
    if valid and invalid:
        labels.append(LABEL_PARTIAL_REFS)
    if not valid and not invalid:
        labels.append(LABEL_NO_REFS)
    return tuple(labels)


_CODE_ID_AFTER_WORD = re.compile(r"(\b(?:ряд\w*|lines?)\s+)code:L(\d+)", re.IGNORECASE)
_CODE_ID = re.compile(r"\bcode:L(\d+)")


def pupil_code_refs(text: str) -> str:
    """D55 (F-B): внутрішній id «code:L2» у тексті ШІ для учня -> «рядок 2» («у рядку code:L3» -> «у рядку 3»).

    Має збігатися з guards.pupil_code_refs (перевіряє тест); учитель бачить сирий текст.
    """
    return _CODE_ID.sub(r"рядок \1", _CODE_ID_AFTER_WORD.sub(r"\1\2", text or ""))


def _pupil_record(rec: Mapping) -> dict:
    """Запис для учня: без полів для вчителя, тексти ШІ без внутрішніх id рядків коду."""
    record = {k: v for k, v in rec.items() if k not in TUTOR_TEACHER_ONLY}
    for key in ("reply", "explanation"):
        if isinstance(record.get(key), str):
            record[key] = pupil_code_refs(record[key])
    return record


def _ai_explanation(rec: Mapping) -> list[Component]:
    text = str(rec.get("explanation") or "").strip()
    if not text:
        return []
    return [Component("ai_text", f"{AI_EXPLANATION_PREFIX} {text}", {"part": "explanation"})]


def _student_tutor_components(rec: Mapping, labels: Sequence[str]) -> list[Component]:
    label_comps = [Component("label", label) for label in labels]
    reply = str(rec.get("reply") or "")
    if _is_legacy(rec):
        if _legacy_error(rec):                       # старий збій: системний текст, не ШІ
            return [Component("what", reply)] + label_comps
        return [Component("ai_text", reply, {"part": "reply"})] + label_comps + _ai_explanation(rec)
    if rec.get("source") == "rules":
        parts = rec.get("parts") or [{"id": None, "kind": "next", "text": reply}]
        comps = [Component(p["kind"], p["text"], {"evidence_id": p.get("id")}) for p in parts] + label_comps
        used = rec.get("used_evidence_valid") or []
        if used:
            comps.append(Component("why", f"Підказку сформовано правилами системи: "
                                          f"{', '.join(evidence_names(used))}.", {"ids": list(used)}))
        if rec.get("first_rules_reply"):
            comps.append(Component("why_not", RULES_NOTE))
        return comps
    comps = [Component("ai_text", reply, {"part": "reply"})] + label_comps
    valid = rec.get("used_evidence_valid") or []
    if valid:
        names = evidence_names(valid)
        comps.append(Component("evidence_list", _evidence_sentences(names), {"ids": list(valid), "names": names}))
    return comps + _ai_explanation(rec)


def _packet_rows(packet: Mapping | None) -> list[dict]:
    rows = []
    for item in (packet or {}).get("evidence") or ():
        rows.append({"key": item.get("id"),
                     "value": "; ".join(f"{k} = {v}" for k, v in item.items() if k not in ("id", "kind"))})
    return rows


def _teacher_tutor_components(rec: Mapping, labels: Sequence[str]) -> list[Component]:
    comps = [Component("label", label) for label in labels]
    conf = rec.get("confidence")
    reply = Component("ai_text", str(rec.get("reply") or ""), {"part": "reply"})
    if _is_legacy(rec):
        comps += [Component("what", "Запис старого формату (до WP7b): тему й прогалину визначив ШІ."), reply,
                  Component("teacher_note", f"Тема: {rec.get('topic')}; прогалина: {rec.get('detected_gap')}; "
                                            f"пояснення: {rec.get('explanation')}.")]
        if conf is not None:
            comps.append(Component("teacher_note", f"Самооцінка ШІ (некалібрована): {conf}."))
        return comps
    level = rec.get("hint_level")
    level_text = f"{level} «{HINT_NAMES.get(level, '')}»" if level else "—"
    if rec.get("source") == "llm":
        comps += [Component("what", f"Джерело: ШІ, модель {rec.get('model')}. Рівень підказки: заявлений "
                                    f"{level_text}, дозволений {rec.get('allowed_hint_level')}."), reply]
        comps += _ai_explanation(rec)
        if conf is not None:
            comps.append(Component("teacher_note", f"Самооцінка ШІ (некалібрована): {conf}."))
    else:
        model = f"; відповідала модель {rec.get('model')}" if rec.get("model") else ""
        comps += [Component("what", f"Джерело: правила системи (причина: {rec.get('fallback_reason')}{model}). "
                                    f"Рівень підказки: {level_text}, дозволений {rec.get('allowed_hint_level')}."),
                  reply, Component("teacher_note", str(rec.get("explanation") or ""))]
    meta = rec.get("blocked_meta") or {}
    if rec.get("blocked_reply"):
        comps.append(Component("teacher_note", f"Заблокована відповідь ШІ ({rec.get('fallback_reason')}): "
                                               f"{rec['blocked_reply']}", {"blocked_meta": meta}))
        if meta.get("confidence") is not None:
            comps.append(Component("teacher_note",
                                   f"Самооцінка ШІ (некалібрована) у заблокованій відповіді: {meta['confidence']}."))
    source = meta if meta else rec                   # посилання, які заявив ШІ
    rows = [
        {"key": "Дійсні посилання", "value": ", ".join(source.get("used_evidence_valid") or []) or "—"},
        {"key": "Недійсні посилання", "value": ", ".join(source.get("used_evidence_invalid") or []) or "—"},
        {"key": "Прапорці", "value": ", ".join(rec.get("flags") or []) or "—"},
        {"key": "Причина заміни", "value": rec.get("fallback_reason") or "—"},
        {"key": "Помилки моделей", "value": ", ".join(rec.get("model_errors") or []) or "—"},
        {"key": "Id пакета", "value": ", ".join(rec.get("packet_ids") or []) or "—"},
    ]
    comps.append(Component("evidence_list", "Перевірка на сервері", {"rows": rows}))
    if rec.get("packet"):
        sent = rec.get("fallback_reason") != "llm_disabled"     # без ключа чи моделей пакет нікуди не йшов
        comps.append(Component("evidence_list", "Пакет доказів (надіслано ШІ)" if sent
                               else "Пакет доказів (ШІ вимкнено, нікуди не надсилався)",
                               {"rows": _packet_rows(rec["packet"])}))
    comps.append(Component("teacher_note", "Заземлення ≠ вірність: перевірено лише існування посилань, рівень "
                                           "підказки й запобіжник; чи справді ШІ використав ці дані, невідомо."))
    return comps


def explain_tutor_reply(rec: Mapping, audience: str) -> Explanation:
    """E5 із запису tutor/2 (або старого п’ятипольного). Мітки є завжди; учень не бачить полів TUTOR_TEACHER_ONLY."""
    _check_audience(audience)
    labels = _tutor_labels(rec)
    if audience == "student":
        record = _pupil_record(rec)
        return Explanation("E5", audience, tuple(_student_tutor_components(record, labels)), labels, record)
    return Explanation("E5", audience, tuple(_teacher_tutor_components(rec, labels)), labels, rec)


# ---------- E0: «Як працює система?» (/about-ai) і сповіщення про ШІ (WP8; xai-design §8) ----------
# Усі значення беруться з живої конфігурації (app.live_config), яку модуль лише форматує. Якісні твердження
# («розв’язані завдання підвищують оцінку…») показуються лише доти, доки відповідний інваріант виконується.

E0_MASTERY_CLAIM = "Розв’язані завдання підвищують оцінку теми, нерозв’язані — знижують."
E0_AI_EXPLANATION_NOTE = ("Коли ШІ пояснює, чому так відповів, це пояснення може не збігатися з тим, як він справді "
                          "дійшов відповіді. Підказки на правилах система обчислює сама, тому їхнє пояснення точне.")
# Запобіжник евристичний (xai-design §7.6): учневі описуємо перевірку, а не гарантуємо результат (рев’ю WP8, M1)
E0_GUARD_NOTE = ("Перед показом система перевіряє, чи не схожа відповідь на готовий розв’язок. Ця перевірка "
                 "зменшує ризик, але може щось пропустити.")
_FAILED_GEN_FORMS = ("невдалої спроби", "невдалих спроб", "невдалих спроб")    # «після N невдалої/невдалих спроб»
E0_LLM_DISABLED = "ШІ-тьютор вимкнено: працює тьютор на правилах."
LLM_PROVIDER = "Google Gemini"


def ai_notice(config: Mapping) -> list[str]:
    """Речення сповіщення про ШІ (≤ 5; лексика учнівська, без слова «модель»; xai-design §8.4)."""
    if config.get("llm_enabled"):
        first = ["Ця система використовує штучний інтелект.",
                 "Оцінки й рекомендації формують правила, які можна перевірити, а підказки в чаті пише ШІ, "
                 "і вони можуть бути неточними.",
                 "Ім’я користувача ШІ не передається."]
    else:
        first = ["Ця система може використовувати штучний інтелект.",
                 "Зараз ШІ-тьютор вимкнено: підказки в чаті дає система за правилами.",
                 "Оцінки й рекомендації теж формують правила, які можна перевірити."]
    return first + ["Докладніше — на сторінці «Як працює ШІ»."]


def _section(sid: str, title: str, paragraphs=(), items=(), lists=()) -> dict:
    return {"id": sid, "title": title, "paragraphs": list(paragraphs), "items": list(items),
            "lists": [{"title": t, "items": list(i)} for t, i in lists]}


def _rule_text(description: str, stuck_n) -> str:
    return description.replace("{stuck_n}", str(stuck_n))


def _ok(flag: bool) -> str:
    return "виконано" if flag else "ПОРУШЕНО"


def about_ai(config: Mapping, audience: str, config_hash: str | None = None) -> list[dict]:
    """Розділи сторінки «Як працює ШІ» (xai-design §8.2).

    student — простий текст (≤ 2 речення в абзаці, без десяткових чисел, без слів «ймовірність/параметр/модель…»);
    teacher — доповнення з числами й параметрами, яке сторінка показує під «Для вчителів і батьків — докладніше».
    Кожен розділ: {id, title, paragraphs, items, lists}.
    """
    _check_audience(audience)
    cfg = config
    k_tries, almost_k = cfg.get("k_tries"), cfg.get("almost_k")
    stuck_n, theta = cfg.get("stuck_n"), cfg.get("theta")
    inv = cfg.get("invariants") or {}
    monotone = bool(inv.get("c2", True) and inv.get("c4", True))
    rules = [(r[0], r[1]) for r in cfg.get("rules") or ()]
    pupil_rules = cfg.get("pupil_rules") or {}
    catalogue = cfg.get("catalogue") or {}
    enabled = bool(cfg.get("llm_enabled"))
    models = list(cfg.get("models") or ())
    hints = cfg.get("hint_levels") or {}
    hint_keys = sorted(hints, key=int)
    packet_fields, never_sent = list(cfg.get("packet_fields") or ()), list(cfg.get("never_sent") or ())
    rate = cfg.get("chat_rate") or (None, None)
    by_priority = sorted(catalogue.items(), key=lambda kv: (kv[1].get("priority") or 0, kv[0]))

    if audience == "student":
        if monotone:
            mastery = [f"{E0_MASTERY_CLAIM} Тему вважають опанованою, коли оцінка досягає позначки на смужці."]
        else:
            mastery = ["Увага: налаштування системи зараз порушують власні обмеження, тож оцінка може змінюватися "
                       "несподівано. Повідом про це вчителя."]
        forms = plural_uk(k_tries or 0, _TRY_ACC_FORMS)
        tutor = [f"Тьютор у чаті — це штучний інтелект ({LLM_PROVIDER})."] if enabled else [
            E0_LLM_DISABLED, "Він підказує до поточного завдання, але не розуміє запитань."]
        tutor += [f"Кожна відповідь має мітку: «{LABEL_AI}» або «{LABEL_RULES}».",
                  "Підказки відкриваються поступово: " + " → ".join(hints[k] for k in hint_keys) + ".",
                  E0_GUARD_NOTE,
                  "Якщо ШІ недоступний або відповідь не пройшла перевірку, підказку дає система за правилами.",
                  E0_AI_EXPLANATION_NOTE]
        see = "Що бачить ШІ-тьютор" if enabled else "Що бачив би ШІ-тьютор, якби його ввімкнули"
        return [
            _section("about", "Що це за система",
                     ["Система пропонує завдання з програмування, перевіряє розв’язки й пояснює свої рішення."]),
            _section("mastery", "Як система вирішує, чи опанована тема", mastery),
            _section("attempts", "Як рахуються спроби",
                     [f"Кожне завдання враховується один раз: успіхом, якщо його розв’язано не більше ніж за "
                      f"{k_tries} {forms}, а після {k_tries} {plural_uk(k_tries or 0, _FAILED_GEN_FORMS)} — невдачею.",
                      "Повторне надсилання того самого коду спробою не вважається."]),
            _section("selection", "Як система обирає наступне завдання",
                     ["Система радить наступне завдання за такими правилами, по черзі.",
                      "Ти можеш відкрити будь-яке завдання сам."],
                     [_rule_text(pupil_rules.get(rid, desc), stuck_n) for rid, desc in rules]),
            _section("misconceptions", "Як система шукає типові помилки",
                     ["Після перевірки система шукає в розв’язку типові помилки з відомого списку."],
                     [f"{e.get('title') or rid} ({CLASS_LABELS.get(e.get('error_class'), e.get('error_class'))})"
                      for rid, e in by_priority]),
            _section("tutor", "ШІ-тьютор: що він бачить і чого не бачить", tutor, (),
                     [(see, packet_fields), ("Чого тьютор ніколи не бачить", never_sent)]),
            _section("limits", "Чого система не знає",
                     ["Оцінка — це припущення системи, а не оцінка вчителя.", "Тьютор може помилятися.",
                      "Система впізнає лише типові помилки зі свого списку.",
                      "Програми виконуються у твоєму браузері."]),
            _section("data", "Твої дані",
                     ["Система зберігає твої розв’язки з кодом і повідомлення в чаті.",
                      "Їх бачать твій учитель і адміністратор.",
                      "Вони зберігаються, доки адміністратор не видалить твій обліковий запис.",
                      "ШІ не отримує твого імені, логіна й класу.",
                      "Не пиши в чаті прізвище, телефон чи адресу."]),
        ]

    # учитель і батьки: числа, параметри, джерела
    p = cfg.get("bkt") or {}
    about = ["Кожне рішення й пояснення відтворюється зі збережених спроб і призначень учителя, а не береться з "
             "пам’яті."]
    if config_hash:
        about.append(f"Хеш конфігурації: {config_hash}. Те саме значення записано в кожному записі рішення "
                     "на сторінці трасування учня: якщо хеші різні, пояснення створено за іншої конфігурації.")
    mastery = [f"Поріг опанування θ = {fmt_num(theta)}. Рівень «Майже вдається»: оцінка нижча за θ, але її можна "
               f"підняти до θ не більше ніж {almost_k} правильними спостереженнями (ALMOST_K = {almost_k}).",
               f"Параметри BKT — апріорні припущення проєкту, а не оцінки з даних: P(L0) = {fmt_num(p.get('p_l0'))}; "
               f"P(T) = {fmt_num(p.get('p_t'))}; P(G) = {fmt_num(p.get('p_g'))}; P(S) = {fmt_num(p.get('p_s'))}. "
               f"Пряма симуляція обмежена K_CAP = {cfg.get('k_cap')} кроками.",
               f"Інваріанти: C-2 (G + S < 1) — {_ok(inv.get('c2', True))}; C-4 (P(L0) > L*, тобто неправильна "
               f"відповідь не підвищує оцінку) — {_ok(inv.get('c4', True))}. Від них залежить речення "
               f"для учнів про підвищення й зниження оцінки."]
    equations = ["(B1) P(L | ✓) = m(1 − S) / (m(1 − S) + (1 − m)G)",
                 "(B2) P(L | ✗) = mS / (mS + (1 − m)(1 − G))",
                 "(B3) m′ = P + (1 − P)T; нова оцінка — (B3) після (B1) чи (B2)"]
    if enabled:
        provider = (f"Провайдер: {LLM_PROVIDER}; ідентифікатори (GEMINI_MODELS, у порядку спроб): "
                    f"{', '.join(models)}.")
    else:
        provider = ("ШІ вимкнено: немає ключа API або GEMINI_MODELS порожній; пакет доказів нікуди не "
                    "надсилається.")
    return [
        _section("about", "Що це за система", about),
        _section("mastery", "Як система вирішує, чи опанована тема", mastery, equations),
        _section("attempts", "Як рахуються спроби",
                 [f"K_TRIES = {k_tries}: завдання дає одне спостереження — «розв’язано», якщо успіх не пізніше "
                  f"{k_tries}-ї різної спроби, і «не розв’язано» після {k_tries} невдалих різних спроб. Дублікати "
                  "коду й спроби після врахування завдання пропускаються; завдання без поняття й перенесені "
                  "записи модель не враховує."]),
        _section("selection", "Як система обирає наступне завдання",
                 [f"STUCK_N = {stuck_n}. Правила перевіряються по черзі, спрацьовує перше застосовне; запис рішення "
                  f"містить причину для кожного виключеного завдання. Порядок за рівності: {cfg.get('tie_break')}."],
                 [f"{rid}: {_rule_text(desc, stuck_n)}" for rid, desc in rules]),
        _section("misconceptions", "Як система шукає типові помилки",
                 ["Каталог детермінованих детекторів; діагноз перевірено на позитивних і негативних прикладах, "
                  "але не гарантовано."],
                 [f"{rid}: {e.get('title')} — {CLASS_LABELS.get(e.get('error_class'), e.get('error_class'))}, "
                  f"пріоритет {e.get('priority')}; джерела: {', '.join(e.get('sources') or ()) or '—'}"
                  + (f"; проєктне припущення: {e['design_assumption']}" if e.get("design_assumption") else "")
                  for rid, e in by_priority]),
        _section("tutor", "ШІ-тьютор: що він бачить і чого не бачить",
                 [provider,
                  "Драбина підказок: " + "; ".join(f"{k} «{hints[k]}»" for k in hint_keys) + ".",
                  f"У пакет потрапляє до {cfg.get('max_context')} символів коду й виводу та останні "
                  f"{cfg.get('history_limit')} повідомлень курсу. Ліміт чату: {rate[0]} запитів за {rate[1]} с.",
                  "Сервер перевіряє, що посилання тьютора існують, номери рядків дійсні, рівень підказки не "
                  "перевищує дозволеного, а відповідь не схожа на готовий розв’язок; інакше відповідає система за "
                  "правилами. Самооцінка ШІ некалібрована й показується лише вчителю.",
                  "Заземлення не означає вірності: пояснення ШІ може не відображати справжніх причин відповіді."]),
        _section("limits", "Чого система не знає",
                 ["Пояснення вірне щодо обчислення, але не гарантує, що оцінка відповідає справжнім знанням учня: "
                  "параметри — припущення, а не результат навчання на даних.",
                  "Система не бачить роботи поза платформою й не відрізняє списування від самостійного розв’язку."]),
        _section("data", "Твої дані",
                 [f"Учитель бачить лише учнів своїх класів, адміністратор — усіх. Ліміти запиту: код до "
                  f"{cfg.get('max_code')} символів, вивід тесту до {cfg.get('max_output')}, повідомлення до "
                  f"{cfg.get('max_message')}.",
                  "Експорт CSV містить клас, логін учня, мітки рівнів і оцінку, без коду й текстів чату."]),
    ]
