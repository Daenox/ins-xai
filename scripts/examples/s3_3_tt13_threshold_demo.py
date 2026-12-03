"""Справжній вивід для твердження TT-13 (підрозділ 3.3): чи досяжний поріг опанування в межах одного поняття.

Учень розв’язує перше завдання поняття (S), а два наступні різні завдання не розв’язує за K_TRIES різних спроб
(F, F). Ролі спроб і P(L) рахує `Project/student_model.py` (A-OBS-1: одне спостереження на завдання; неуспіх
зараховується після K_TRIES різних невдалих спроб). Далі: k = attempts_to_mastery(P(L)), кількість завдань поняття
з `Project/content/curriculum.json` (через `content.load_content`) і кількість нерозв’язаних завдань — так само, як
їх рахує `app.compute_state` (завдання зі статусом new / in_progress).

`Project/` лише читається (без БД і без Flask). Запуск з кореня репозиторію:
    PYTHONUTF8=1 python scripts/examples/s3_3_tt13_threshold_demo.py --out materials/data/examples/s3-3-tt13.txt
"""
import argparse
import hashlib
import sys
from pathlib import Path

sys.dont_write_bytecode = True       # Project/ лише читається: без __pycache__ у ньому
PROJECT = Path(__file__).resolve().parents[2] / "Project"
sys.path.insert(0, str(PROJECT))
import content          # noqa: E402
import student_model    # noqa: E402

CONCEPT = "if-else"
SEQUENCE = (True, False, False)          # S, F, F на трьох різних завданнях


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def build_attempts(task_ids):
    """Спроби у хронологічному порядку: S — одна успішна; F — K_TRIES невдалих спроб із різним кодом."""
    attempts, n = [], 0
    for idx, ok in zip(task_ids, SEQUENCE):
        tries = 1 if ok else student_model.K_TRIES
        for i in range(tries):
            n += 1
            attempts.append(student_model.AttemptIn(id=n, task_id=idx, concept_id=CONCEPT, passed=ok,
                                                    code_sha256=sha(f"task {idx} version {i}"), origin="check"))
    return attempts


def render():
    data = content.load_content(str(PROJECT / "content" / "curriculum.json"))
    titles = {c["id"]: c["title"] for c in data["concepts"]}
    per_concept = {c["id"]: sum(1 for t in data["tasks"] if t["concept"] == c["id"]) for c in data["concepts"]}
    own = sorted((t for t in data["tasks"] if t["concept"] == CONCEPT), key=lambda t: (t["position"], t["id"]))
    slug = {i + 1: t["id"] for i, t in enumerate(own)}             # цілі id, як у БД, -> id завдання у змісті
    attempts = build_attempts(list(slug)[:len(SEQUENCE)])

    tr = student_model.trace(CONCEPT, attempts)
    status = student_model.task_status(attempts)
    left = sum(1 for i in slug if status.get(i, "new") in ("new", "in_progress"))
    k = student_model.attempts_to_mastery(tr.estimate)
    p = tr.params

    lines = [
        "# TT-13: S, F, F на трьох різних завданнях одного поняття (Project/student_model.py, без змін коду)",
        f"concept: {CONCEPT} «{titles[CONCEPT]}»",
        f"tasks_per_concept: {len(own)}",
        "tasks_per_concept_all: " + ", ".join(f"{c}={n}" for c, n in per_concept.items()),
        f"params: P(L0) = {p.p_l0}; P(T) = {p.p_t}; P(G) = {p.p_g}; P(S) = {p.p_s}; "
        f"threshold = {tr.threshold}; K_TRIES = {student_model.K_TRIES}",
        "sequence: " + " ".join("S" if ok else "F" for ok in SEQUENCE),
        "",
        "# ролі всіх спроб (A-OBS-1)",
    ]
    by_id = {a.id: a for a in attempts}
    for r in tr.roles:
        lines.append(f"attempt {r.attempt_id} task {slug[r.task_id]} passed={by_id[r.attempt_id].passed} "
                     f"role={r.role}")
    lines += ["", "# P(L) після кожного врахованого спостереження"]
    lines.append(f"start P(L) = {p.p_l0:.4f}")
    for n, st in enumerate(tr.steps, 1):
        lines.append(f"obs {n} task {slug[st.task_id]} {'S' if st.correct else 'F'} prior = {st.prior:.4f} "
                     f"posterior = {st.posterior:.4f} P(L) = {st.after:.4f}")
    lines += [
        "",
        f"estimate: {tr.estimate:.4f}",
        f"level: {student_model.level(tr)}",
        f"k: {k}",
        "tasks_status: " + ", ".join(f"{slug[i]}={status.get(i, 'new')}" for i in slug),
        f"tasks_left: {left}",
        f"pool_short: {k is None or k > left}",
    ]
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", help="файл для виводу (інакше stdout)")
    args = ap.parse_args(argv)
    text = render()
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text, encoding="utf-8", newline="\n")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
