"""Приклади пояснень E0–E5 для підрозділу 2.2 (writer-s2-2): справжній застосунок Project/ на тимчасовій БД.

Синтетичний учень (сід-обліковий запис student) розв’язує завдання справжнього змісту content/curriculum.json
через справжній маршрут /api/check (Flask test client). Результати тестів обчислює локальний CPython так, як їх
обчислює Pyodide у браузері (вивід, помилка, ok). ШІ вимкнено (немає ключа й моделей), мережі немає:
E5 — резервний тьютор на правилах. Пояснення для вчителя — ті самі виклики, що в /teacher/student/<id>.

Запуск (з кореня репозиторію):
  PYTHONUTF8=1 python scripts/examples/s2_2_explanations_demo.py materials/data/examples/s2-2-explanations
Вихід: examples.txt (тексти для підрозділу 2.2 і додатка app:explanations) і examples.json (повні записи);
повторний запуск дає той самий текст, крім часових міток спроб.
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / "Project"
OUT = (Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "materials" / "data" / "examples" / "s2-2-explanations").resolve()
OUT.mkdir(parents=True, exist_ok=True)

tmpdir = tempfile.mkdtemp(prefix="s22-")
os.environ["INS_DB_PATH"] = str(Path(tmpdir) / "ins.db")
os.environ.pop("INS_CONTENT_PATH", None)          # справжній зміст
os.environ["GEMINI_API_KEY"] = ""                 # load_dotenv не перезаписує наявні змінні
os.environ["GEMINI_MODELS"] = ""
sys.path.insert(0, str(PROJECT))
os.chdir(PROJECT)

import ai_tutor  # noqa: E402
import app as app_module  # noqa: E402
import db  # noqa: E402
import explain  # noqa: E402


def _no_client():
    raise AssertionError("мережевий виклик заборонено")


ai_tutor._get_client = _no_client
db.init_db()
student = db.get_user_by_username("student")
db.ack_ai_notice(student["id"])

CSRF = "s22-csrf"
client = app_module.app.test_client()
app_module.app.config["TESTING"] = True


def seed_csrf():
    with client.session_transaction() as sess:
        sess["csrf_token"] = CSRF


seed_csrf()
r = client.post("/login", data={"username": "student", "password": "student123", "csrf_token": CSRF})
assert r.status_code == 302, r.status_code
seed_csrf()

tasks = {t["title"]: dict(db.get_task(t["id"])) for t in db.list_all_tasks()}


def run_like_browser(code, stdin):
    """Один тест: як воркер Pyodide — stdout, хвіст stderr (8 рядків), ok, timeout (5 с)."""
    try:
        p = subprocess.run([sys.executable, "-I", "-X", "utf8", "-c", code], input=stdin, capture_output=True,
                           text=True, timeout=5, encoding="utf-8")
    except subprocess.TimeoutExpired:
        return {"ok": False, "output": "", "error": "", "timeout": True}
    err = "\n".join(p.stderr.strip().splitlines()[-8:])
    return {"ok": p.returncode == 0, "output": p.stdout, "error": err if p.returncode else p.stderr.strip(),
            "timeout": False}


log = []


def check(title, code=None, note=""):
    task = tasks[title]
    code = code if code is not None else task["reference_solution"]
    tests = db.task_tests(task)
    results = [run_like_browser(code, t["stdin"]) for t in tests]
    resp = client.post("/api/check", json={"task_id": task["id"], "code": code, "results": results},
                       headers={"X-CSRF-Token": CSRF})
    assert resp.status_code == 200, (resp.status_code, resp.get_data(as_text=True))
    data = resp.get_json()
    log.append({"task": title, "task_id": task["id"], "code": code, "note": note, "passed": data["passed"],
                "attempt_id": data["attempt_id"], "explanations": data["explanations"],
                "next": data["next"]})
    return data


# Синтетичний сценарій: перші три поняття — по три розв’язки еталонним кодом, далі «Цикл for і range».
for title in ("Привіт, світе", "Сума двох змінних", "Периметр прямокутника",
              "Привітання за іменем", "Наступне число", "Сума двох чисел",
              "Парне чи непарне", "Зріст для атракціону", "Більше з двох"):
    check(title, note="еталонний розв’язок")

OFF_BY_ONE = "n = int(input())\nfor i in range(1, n):\n    print(i)\n"
check("Від 1 до n", OFF_BY_ONE, note="синтетична помилка: межа range")
check("Від 1 до n", note="еталонний розв’язок")
check("Зворотний відлік", note="еталонний розв’язок")

# E5: чат без ШІ -> резервний тьютор на правилах (той самий маршрут /api/chat)
wrong_task = tasks["Парні числа до n"]
WRONG2 = "n = int(input())\nfor i in range(2, n, 2):\n    print(i)\n"
check("Парні числа до n", WRONG2, note="синтетична помилка: межа range")
chat = client.post("/api/chat", json={"message": "Чому моя програма не виводить останнє число?",
                                      "topic_id": wrong_task["topic_id"], "task_id": wrong_task["id"],
                                      "code": WRONG2, "output": ""},
                   headers={"X-CSRF-Token": CSRF}).get_json()

# Вчитель: ті самі виклики, що в /teacher/student/<id>
with app_module.app.app_context():
    state = app_module.build_state(student["id"])
    titles = state["titles"]
    concept_for = tasks["Від 1 до n"]["concept_id"]
    teacher_e1 = explain.explain_mastery(state["records"]["mastery"][concept_for], titles, "teacher").to_dict()
    teacher_e3 = explain.explain_next_step(state["records"]["mastery"][concept_for], titles, "teacher").to_dict()
    teacher_e2 = explain.explain_decision(state["records"]["decision"], titles, "teacher",
                                          app_module.default_foils(state)).to_dict()
    student_e2_now = explain.explain_decision(state["records"]["decision"], titles, "student",
                                              app_module.default_foils(state)).to_dict()
    first_fail = next(e for e in log if not e["passed"])
    att = next(a for a in state["attempts"] if a["id"] == first_fail["attempt_id"])
    diags = app_module.attempt_diagnoses(db.get_attempt(att["id"]) if hasattr(db, "get_attempt") else att,
                                         db.get_task(att["task_id"]))
    teacher_e4 = explain.explain_diagnoses(diags, app_module.CATALOGUE, "teacher").to_dict()
    config = app_module.live_config()
    e0_student = explain.about_ai(config, "student")
    e0_teacher = explain.about_ai(config, "teacher", app_module.config_hash(config))
    notice = explain.ai_notice(config)
    # E1 для учня щодо понять, яких він не торкався (not_started)
    untouched = next(c["id"] for c in state["concepts"]
                     if state["records"]["mastery"][c["id"]]["level"] == "not_started")
    e1_not_started = explain.explain_mastery(state["records"]["mastery"][untouched], titles, "student").to_dict()
    mastered = next(c["id"] for c in state["concepts"]
                    if state["records"]["mastery"][c["id"]]["level"] == "mastered")
    e1_mastered = explain.explain_mastery(state["records"]["mastery"][mastered], titles, "student").to_dict()

# Перевірка обмежень P-1..P-5 на всіх показаних учневі компонентах
violations = []


def scan(expl):
    for c in expl["components"]:
        if c["kind"] in explain.EXEMPT_KINDS:
            continue
        for p in explain.check_student_text(c["text"]):
            violations.append((expl["eid"], c["kind"], c["text"], p))


for e in log:
    for v in e["explanations"].values():
        if v:
            scan(v)
for v in (student_e2_now, e1_not_started, e1_mastered, chat["explanation"]):
    scan(v)

out = {"log": log, "chat": chat, "teacher": {"e1": teacher_e1, "e2": teacher_e2, "e3": teacher_e3, "e4": teacher_e4},
       "student_now": {"e2": student_e2_now, "e1_not_started": e1_not_started, "e1_mastered": e1_mastered},
       "e0": {"student": e0_student, "teacher": e0_teacher, "notice": notice},
       "student_text_violations": violations, "config_hash": app_module.config_hash(config)}
(OUT / "examples.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


def comps(expl):
    return "\n".join(f"    [{c['kind']}] {c['text']}" for c in expl["components"])


lines = []
for e in log:
    lines.append(f"== спроба #{e['attempt_id']} «{e['task']}» ({e['note']}): passed={e['passed']}")
    for key, v in e["explanations"].items():
        if v:
            lines.append(f"  {key.upper()} ({v['audience']}), labels={v['labels']}\n{comps(v)}")
lines.append("== E2 учень (поточний стан)\n" + comps(student_e2_now))
lines.append("== E1 учень not_started\n" + comps(e1_not_started))
lines.append("== E1 учень mastered\n" + comps(e1_mastered))
lines.append("== E5 учень (тьютор на правилах), labels=" + str(chat["explanation"]["labels"]) + "\n"
             + comps(chat["explanation"]))
for k, v in out["teacher"].items():
    lines.append(f"== {k.upper()} учитель\n" + comps(v))
    for c in v["components"]:
        if c["kind"] == "evidence_list":
            lines.append("    rows: " + json.dumps(c["data"].get("rows"), ensure_ascii=False)[:1500])
lines.append("== E0 сповіщення\n    " + "\n    ".join(notice))
for s in e0_student:
    lines.append(f"== E0 учень: {s['title']}\n    " + "\n    ".join(s["paragraphs"] + s["items"]))
lines.append(f"== порушення P-1..P-5: {violations}")
lines.append(f"== config_hash: {out['config_hash']}")
(OUT / "examples.txt").write_text("\n".join(lines), encoding="utf-8")
print("OK", OUT, "violations:", len(violations))
