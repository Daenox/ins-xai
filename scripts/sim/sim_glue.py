"""Склейка WP9: підключає справжні модулі Project/ (без Flask і БД) і будує стан учня зі спроб.

`compute_state` тут -- дзеркало чистої частини `Project/app.py::compute_state`: ті самі виклики `student_model` і
`selector`, ті самі записи. Дзеркало потрібне, бо `app.py` тягне Flask; збіг записів перевіряє
`scripts/tests/test_simulate_learners.py::test_glue_matches_app_compute_state`.

Усе, що рахує цей модуль, синтетичне: жодних даних реальних учнів.
"""
import hashlib
import json
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / "Project"
if str(PROJECT) not in sys.path:
    sys.path.insert(0, str(PROJECT))

import content  # noqa: E402
import explain  # noqa: E402
import selector  # noqa: E402
import student_model  # noqa: E402

DEFAULT_CONTENT = PROJECT / "content" / "curriculum.json"


@dataclass(frozen=True)
class World:
    """Зміст (поняття, завдання з цілими id за порядком у файлі) і незмінна конфігурація рішень."""
    concepts: list
    tasks: list
    titles: dict
    config_hash: str
    content_sha256: str
    content_name: str

    @property
    def concept_ids(self):
        return [c["id"] for c in sorted(self.concepts, key=lambda c: (c["position"], c["id"]))]

    def tasks_of(self, cid):
        return [t for t in sorted(self.tasks, key=lambda t: (t["position"], t["id"])) if t["concept_id"] == cid]


def live_config():
    p = student_model.DEFAULT_PARAMS
    return {"bkt": {"p_l0": p.p_l0, "p_t": p.p_t, "p_g": p.p_g, "p_s": p.p_s},
            "theta": student_model.MASTERY_THRESHOLD, "k_tries": student_model.K_TRIES,
            "almost_k": student_model.ALMOST_K, "k_cap": student_model.K_CAP, "stuck_n": selector.STUCK_N}


def config_hash(config) -> str:
    canonical = json.dumps(config, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:8]


def load_world(path=None) -> World:
    """Читає й перевіряє файл змісту справжнім `content.load_content`; sha256 файлу йде в results.json."""
    path = Path(path) if path else DEFAULT_CONTENT
    data = content.load_content(str(path))
    raw = path.read_bytes()
    concepts = [{"id": c["id"], "title": c["title"], "position": c["position"], "prereqs": list(c.get("prereqs", []))}
                for c in data["concepts"]]
    tasks = [{"id": i, "slug": t["id"], "concept_id": t["concept"], "position": t["position"], "title": t["title"]}
             for i, t in enumerate(data["tasks"], start=1)]
    titles = {"concepts": {c["id"]: c["title"] for c in concepts}, "tasks": {t["id"]: t["title"] for t in tasks}}
    return World(concepts=concepts, tasks=tasks, titles=titles, config_hash=config_hash(live_config()),
                 content_sha256=hashlib.sha256(raw).hexdigest(), content_name=path.name)


def _attempt_key(a):
    return (a["created_at"], a["id"])


def compute_state(world: World, attempts, *, anchor_attempt_id=None, override=None, params=None):
    """Стан учня зі спроб (дзеркало app.compute_state); `params` -- лише для чутливості (за замовчуванням A-BKT)."""
    concepts, tasks = world.concepts, world.tasks
    ordered = sorted(attempts, key=_attempt_key)
    if anchor_attempt_id is not None:
        ids = [a["id"] for a in ordered]
        if anchor_attempt_id not in ids:
            raise LookupError(f"спроби #{anchor_attempt_id} немає серед спроб учня")
        ordered = ordered[:ids.index(anchor_attempt_id) + 1]
    anchor = ordered[-1]["id"] if ordered else None
    params = params or student_model.DEFAULT_PARAMS
    theta = student_model.MASTERY_THRESHOLD
    k_tries = student_model.K_TRIES

    ins = [student_model.AttemptIn(id=a["id"], task_id=a["task_id"], concept_id=a["concept_id"],
                                   passed=bool(a["passed"]), code_sha256=a["code_sha256"], origin=a["origin"])
           for a in ordered]
    concept_ids = world.concept_ids
    traces = student_model.traces(concept_ids, ins, params, theta)
    status = student_model.task_status(ins)
    _, all_roles = student_model.observations(ins)
    roles = {r.attempt_id: r.role for r in all_roles}

    def unresolved(t):
        return status.get(t["id"], "new") in ("new", "in_progress")

    tasks_sorted = sorted(tasks, key=lambda t: (t["position"], t["id"]))
    mastery = {}
    for cid in concept_ids:
        own = [t for t in tasks_sorted if t["concept_id"] == cid]
        first = next((t for t in own if unresolved(t)), own[0] if own else None)
        rec = traces[cid].to_record(sum(1 for t in own if unresolved(t)))
        rec.update(
            k_tries=k_tries, almost_k=student_model.ALMOST_K, anchor_attempt_id=anchor,
            first_task_id=first["id"] if first else None,
            attempt_meta=[{"attempt_id": a["id"], "created_at": a["created_at"], "passed": bool(a["passed"])}
                          for a in ordered if a["concept_id"] == cid],
        )
        mastery[cid] = rec

    current = next((a["concept_id"] for a in reversed(ordered) if a["concept_id"] is not None), None)
    inp = selector.SelectorInput(
        concepts=tuple(selector.ConceptInfo(c["id"], c["title"], c["position"], tuple(c["prereqs"]))
                       for c in concepts),
        tasks=tuple(selector.TaskInfo(t["id"], t["concept_id"], t["position"], t["title"]) for t in tasks),
        estimates={cid: traces[cid].estimate for cid in concept_ids},
        task_status=status,
        current_concept_id=current,
        trailing_failures=student_model.trailing_failures(traces[current]) if current else 0,
        override=selector.Override(override["id"], override["task_id"], override.get("note") or "")
        if override else None,
        anchor_attempt_id=anchor,
        config_hash=world.config_hash,
    )
    decision = selector.select_next(inp, threshold=theta, stuck_n=selector.STUCK_N)
    return {
        "attempts": ordered, "traces": traces, "status": status, "roles": roles, "inp": inp, "decision": decision,
        "records": {"mastery": mastery, "decision": decision.to_dict()},
    }


def default_foils(world: World, state):
    """Типові «чому не» (дзеркало app.default_foils без завдання, яке учень переглядає)."""
    rec = state["records"]["decision"]
    excluded = {x["task_id"] for x in rec["excluded"]}
    if rec["concept_id"] is None:
        return ()
    order = world.concept_ids
    pos = order.index(rec["concept_id"])
    if pos + 1 < len(order):
        nxt = next((t["id"] for t in sorted(world.tasks, key=lambda t: (t["position"], t["id"]))
                    if t["concept_id"] == order[pos + 1]), None)
        if nxt is not None and nxt in excluded:
            return (nxt,)
    return ()


def render_student_components(world: World, state):
    """Усі тексти для учня з одного стану: E1 і E3 для кожного поняття, E2 з типовими фолами.

    Повертає список (джерело, текст) для check_student_text; `teacher_note` і `ai_text` пропускаються (EXEMPT_KINDS).
    Одночасно рендерить варіанти для вчителя (щоб помилка в них теж виявилася як виняток).
    """
    titles = world.titles
    texts = []

    def collect(expl, tag):
        for comp in expl.components:
            if comp.kind in explain.EXEMPT_KINDS:
                continue
            if comp.kind == "evidence_list":
                continue
            texts.append((f"{tag}:{comp.kind}", comp.text))
            reasons = comp.data.get("task_reasons") if isinstance(comp.data, dict) else None
            for tid, text in (reasons or {}).items():
                texts.append((f"{tag}:task_reason:{tid}", text))

    recs = state["records"]
    for cid in world.concept_ids:
        rec = recs["mastery"][cid]
        collect(explain.explain_mastery(rec, titles, "student"), f"E1[{cid}]")
        collect(explain.explain_next_step(rec, titles, "student"), f"E3[{cid}]")
        explain.explain_mastery(rec, titles, "teacher")
        explain.explain_next_step(rec, titles, "teacher")
    foils = default_foils(world, state)
    collect(explain.explain_decision(recs["decision"], titles, "student", foils), "E2")
    explain.explain_decision(recs["decision"], titles, "teacher", foils)
    return texts
