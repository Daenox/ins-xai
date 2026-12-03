"""Модель учня: Bayesian Knowledge Tracing (BKT) з одним спостереженням на завдання (xai-design §4).

Чистий модуль: лише стандартна бібліотека, жодних Flask чи db. Оцінки не зберігаються ніде -- їх щоразу
відтворюють зі спроб (progress is derived, not stored; F3).

Значення параметрів -- ПРИПУЩЕННЯ проєкту (A-BKT-1..5, A-OBS-1, A-LVL-1 у docs/specs/xai-design.md §14),
а не оцінки з даних: даних учнів немає, параметри не підбиралися.

Формули записано арифметично-узагальнено: з float вони працюють у застосунку, а з fractions.Fraction дають точні
значення (так тести звіряються з точним робочим прикладом xai-design §4.7).
"""
import math
from dataclasses import dataclass
from typing import Mapping, Sequence  # noqa: F401  (Mapping -- для сигнатур, як у специфікації)


@dataclass(frozen=True)
class BKTParams:
    """Чотири параметри BKT без забування: P(L0), P(T), P(G), P(S)."""
    p_l0: float
    p_t: float
    p_g: float
    p_s: float

    def validate(self) -> None:
        """ValueError, якщо порушено обмеження C-1..C-4 (xai-design §4.3)."""
        values = {"P(L0)": self.p_l0, "P(T)": self.p_t, "P(G)": self.p_g, "P(S)": self.p_s}
        for name, value in values.items():
            if not 0 < value < 1:
                raise ValueError(f"C-1: {name} = {value} має лежати строго між 0 і 1")
        if self.p_g + self.p_s >= 1:
            raise ValueError(f"C-2: G + S = {self.p_g + self.p_s} >= 1 -- модель вироджена: правильна відповідь "
                             "не свідчила б на користь опанування")
        if not (self.p_g < 0.3 and self.p_s < 0.2):
            raise ValueError(f"C-3: потрібно G < 0,3 і S < 0,2 (обмеження плану), маємо G = {self.p_g}, "
                             f"S = {self.p_s}")
        l_star = wrong_answer_fixed_point(self)
        if not self.p_l0 > l_star:
            raise ValueError(f"C-4: P(L0) = {self.p_l0} <= L* = {l_star:.6f} -- неправильна відповідь могла б "
                             "підвищити оцінку")


DEFAULT_PARAMS = BKTParams(p_l0=0.2, p_t=0.1, p_g=0.2, p_s=0.1)   # припущення A-BKT-1..4
MASTERY_THRESHOLD = 0.95                                          # A-BKT-5
K_TRIES = 3                                                       # A-OBS-1
ALMOST_K = 1                                                      # A-LVL-1
K_CAP = 50                                                        # межа прямої симуляції (xai-design §4.5)
ROLES = ("try", "duplicate", "obs_correct", "obs_incorrect", "after_resolved", "legacy", "no_concept")
LEVELS = ("not_started", "learning", "almost", "mastered")
TASK_STATUSES = ("new", "in_progress", "solved", "failed_out")


@dataclass(frozen=True)
class AttemptIn:
    """Одна спроба (рядок attempts), подана у хронологічному порядку (created_at, id)."""
    id: int
    task_id: int
    concept_id: str | None
    passed: bool
    code_sha256: str
    origin: str                      # "check" | "legacy"


@dataclass(frozen=True)
class AttemptRole:
    attempt_id: int
    task_id: int
    role: str


@dataclass(frozen=True)
class Step:
    """Одне враховане спостереження: оцінка до, апостеріорна P(L | o) і оцінка після переходу навчання."""
    attempt_id: int
    task_id: int
    correct: bool
    prior: float
    posterior: float
    after: float

    @property
    def d_evidence(self) -> float:
        """Δ доказу: зміна за формулою Байєса, p_t - m_(t-1)."""
        return self.posterior - self.prior

    @property
    def d_learning(self) -> float:
        """Δ навчання: (1 - p_t)·T >= 0."""
        return self.after - self.posterior

    @property
    def delta(self) -> float:
        """Повна зміна на момент спроби: m_t - m_(t-1) = Δ доказу + Δ навчання (не «внесок» спроби)."""
        return self.after - self.prior


@dataclass(frozen=True)
class Trace:
    """Траса одного поняття: усі кроки BKT і ролі всіх його спроб."""
    concept_id: str
    params: BKTParams
    threshold: float
    steps: tuple[Step, ...]
    roles: tuple[AttemptRole, ...]

    @property
    def estimate(self) -> float:
        """Оцінка після останнього переходу; без спостережень -- P(L0)."""
        return self.steps[-1].after if self.steps else self.params.p_l0

    def to_record(self, remaining_tasks: int) -> dict:
        """Запис опанування (звичайний dict) для explain.py і склеювального коду; нічого не обчислює повторно."""
        m = self.estimate
        lvl = level(self)
        k = attempts_to_mastery(m, self.params, self.threshold)
        if lvl == "mastered":
            # точний контрфакт: одна неправильна відповідь, застосована до m
            wrong = update(m, False, self.params)
            level_if_next_wrong = _level_from(wrong, True, self.params, self.threshold, ALMOST_K)
        else:
            level_if_next_wrong = None
        largest = None
        if self.steps:
            best = None
            for st in self.steps:                       # за рівності |Δ| -- найпізніша спроба
                if best is None or abs(st.delta) >= abs(best.delta):
                    best = st
            largest = {"attempt_id": best.attempt_id, "task_id": best.task_id,
                       "direction": "up" if best.delta > 0 else "down"}
        return {
            "concept_id": self.concept_id,
            "estimate": m,
            "threshold": self.threshold,
            "level": lvl,
            "k": k,
            "level_if_next_wrong": level_if_next_wrong,
            "largest_change": largest,
            "n_solved": sum(1 for st in self.steps if st.correct),
            "n_failed": sum(1 for st in self.steps if not st.correct),
            "remaining_tasks": remaining_tasks,
            "pool_short": k is None or k > remaining_tasks,
            "params": {"p_l0": self.params.p_l0, "p_t": self.params.p_t,
                       "p_g": self.params.p_g, "p_s": self.params.p_s},
            "steps": [{"attempt_id": st.attempt_id, "task_id": st.task_id, "correct": st.correct,
                       "prior": st.prior, "posterior": st.posterior, "after": st.after,
                       "d_evidence": st.d_evidence, "d_learning": st.d_learning, "delta": st.delta}
                      for st in self.steps],
            "roles": [{"attempt_id": r.attempt_id, "task_id": r.task_id, "role": r.role} for r in self.roles],
        }


# --- рівняння (B1)-(B4) ----------------------------------------------------------------------------------------------

def posterior(m: float, correct: bool, params: BKTParams) -> float:
    """(B1)/(B2): P(L | спостереження) за формулою Байєса."""
    g, s = params.p_g, params.p_s
    if correct:
        return m * (1 - s) / (m * (1 - s) + (1 - m) * g)
    return m * s / (m * s + (1 - m) * (1 - g))


def transition(p: float, params: BKTParams) -> float:
    """(B3): перехід навчання m_t = p_t + (1 - p_t)·T."""
    return p + (1 - p) * params.p_t


def update(m: float, correct: bool, params: BKTParams) -> float:
    """Одне спостереження: (B3)∘(B1) або (B3)∘(B2). Результат -- нова оцінка."""
    return transition(posterior(m, correct, params), params)


def p_correct(m: float, params: BKTParams) -> float:
    """(B4): прогноз правильної відповіді (лише для вчителя)."""
    return m * (1 - params.p_s) + (1 - m) * params.p_g


def wrong_answer_fixed_point(params: BKTParams) -> float:
    """L*: нерухома точка неправильної відповіді, update(L*, False) = L* (менший корінь квадратного рівняння).

    (S - (1 - G))·L² + ((1 - G)(1 + T) - S)·L - T(1 - G) = 0 (xai-design §4.3, C-4). Потребує G + S < 1.
    """
    a, b, t = float(params.p_s), float(1 - params.p_g), float(params.p_t)
    qa, qb, qc = a - b, b * (1 + t) - a, -t * b
    disc = math.sqrt(qb * qb - 4 * qa * qc)
    return min((-qb + disc) / (2 * qa), (-qb - disc) / (2 * qa))


# --- спроби -> спостереження (A-OBS-1) -------------------------------------------------------------------------------

def _core_roles(attempts: Sequence[AttemptIn], k_tries: int) -> list[str]:
    """Ролі за станом завдання (без урахування поняття); legacy не змінює стан жодного завдання."""
    roles, resolved, fails, last_hash = [], set(), {}, {}
    for a in attempts:
        if a.origin == "legacy":
            roles.append("legacy")
            continue
        task = a.task_id
        if task in resolved:
            role = "after_resolved"
        elif last_hash.get(task) == a.code_sha256:
            role = "duplicate"
        elif a.passed:
            role = "obs_correct"
            resolved.add(task)
        else:
            fails[task] = fails.get(task, 0) + 1
            if fails[task] >= k_tries:
                role = "obs_incorrect"
                resolved.add(task)
            else:
                role = "try"
        roles.append(role)
        last_hash[task] = a.code_sha256
    return roles


def observations(attempts: Sequence[AttemptIn],
                 k_tries: int | None = None) -> tuple[list[tuple[int, int, bool]], list[AttemptRole]]:
    """Одне спостереження на завдання. Повертає (враховані (attempt_id, task_id, correct), ролі всіх спроб).

    Спроби обробляються в поданому порядку; склеювальний код подає їх за (created_at, id).
    Стан кожного завдання незалежний, а завдання має не більше одного поняття, тому спроби завдань без поняття
    отримують роль no_concept і не впливають на інші завдання. k_tries=None -- поточне K_TRIES.
    """
    k_tries = K_TRIES if k_tries is None else k_tries
    counted, roles = [], []
    for a, role in zip(attempts, _core_roles(attempts, k_tries)):
        if role != "legacy" and a.concept_id is None:
            role = "no_concept"
        if role in ("obs_correct", "obs_incorrect"):
            counted.append((a.id, a.task_id, role == "obs_correct"))
        roles.append(AttemptRole(attempt_id=a.id, task_id=a.task_id, role=role))
    return counted, roles


def trace(concept_id: str, attempts: Sequence[AttemptIn], params: BKTParams | None = None,
          threshold: float | None = None) -> Trace:
    """Траса одного поняття з усіх спроб (спроби інших понять відкидаються).

    None -- поточні DEFAULT_PARAMS / MASTERY_THRESHOLD (читаються під час виклику, xai-design §8.3 (c)).
    """
    params = DEFAULT_PARAMS if params is None else params
    threshold = MASTERY_THRESHOLD if threshold is None else threshold
    own = [a for a in attempts if a.concept_id == concept_id]
    counted, roles = observations(own)
    m = params.p_l0
    steps = []
    for aid, task, ok in counted:
        post = posterior(m, ok, params)
        after = transition(post, params)
        steps.append(Step(attempt_id=aid, task_id=task, correct=ok, prior=m, posterior=post, after=after))
        m = after
    return Trace(concept_id=concept_id, params=params, threshold=threshold, steps=tuple(steps), roles=tuple(roles))


def traces(concept_ids: Sequence[str], attempts: Sequence[AttemptIn], params: BKTParams | None = None,
           threshold: float | None = None) -> dict[str, Trace]:
    """Траси для кожного поняття (у поданому порядку); поняття без спроб мають оцінку P(L0)."""
    return {cid: trace(cid, attempts, params, threshold) for cid in concept_ids}


# --- пряма симуляція (E3) і рівні -------------------------------------------------------------------------------------

def attempts_to_mastery(m: float, params: BKTParams | None = None, threshold: float | None = None,
                        cap: int | None = None) -> int | None:
    """k(m): найменша кількість правильних спостережень поспіль, після яких оцінка >= threshold.

    None -- недосяжно в межах cap. Обчислюється ітерацією тієї самої функції update, тому точне в межах моделі.
    Аргументи None -- поточні DEFAULT_PARAMS / MASTERY_THRESHOLD / K_CAP (читаються під час виклику).
    """
    params = DEFAULT_PARAMS if params is None else params
    threshold = MASTERY_THRESHOLD if threshold is None else threshold
    cap = K_CAP if cap is None else cap
    k = 0
    while m < threshold:
        if k >= cap:
            return None
        m = update(m, True, params)
        k += 1
    return k


def _level_from(m: float, has_observations: bool, params: BKTParams, threshold: float, almost_k: int) -> str:
    if not has_observations:
        return "not_started"
    k = attempts_to_mastery(m, params, threshold)
    if k == 0:
        return "mastered"
    if k is not None and k <= almost_k:
        return "almost"
    return "learning"


def level(trace: Trace, almost_k: int | None = None) -> str:
    """Рівень із k (A-LVL-1): not_started / learning / almost / mastered. almost_k=None -- поточне ALMOST_K."""
    almost_k = ALMOST_K if almost_k is None else almost_k
    return _level_from(trace.estimate, bool(trace.steps), trace.params, trace.threshold, almost_k)


def task_status(attempts: Sequence[AttemptIn], k_tries: int | None = None) -> dict[int, str]:
    """Статус кожного завдання, що має спроби; завдань без спроб у словнику немає (вони «new»).

    solved / failed_out -- завдання має спостереження (obs_correct / obs_incorrect; ті самі правила K_TRIES і для
    завдань без поняття); інакше перенесене виконання (legacy, passed) -- solved, бо legacy зараховується як виконання
    (SDD-2.3), хоч BKT його не враховує; інакше будь-яка спроба з перевірки -- in_progress.
    k_tries=None -- поточне K_TRIES.
    """
    k_tries = K_TRIES if k_tries is None else k_tries
    status: dict[int, str] = {}
    legacy_done: set[int] = set()
    for a, role in zip(attempts, _core_roles(attempts, k_tries)):
        if role == "legacy":
            if a.passed:
                legacy_done.add(a.task_id)
            continue
        if role == "obs_correct":
            status[a.task_id] = "solved"
        elif role == "obs_incorrect":
            status[a.task_id] = "failed_out"
        elif a.task_id not in status:
            status[a.task_id] = "in_progress"
    for task in legacy_done:
        if status.get(task, "in_progress") == "in_progress":
            status[task] = "solved"
    return status


def trailing_failures(trace: Trace) -> int:
    """Невдалі різні спроби (try / obs_incorrect) у понятті після його останнього obs_correct (для R-3)."""
    n = 0
    for r in trace.roles:
        if r.role == "obs_correct":
            n = 0
        elif r.role in ("try", "obs_incorrect"):
            n += 1
    return n
