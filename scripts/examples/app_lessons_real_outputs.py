"""Реальні тексти системи для додатка app:lessons: E4 після невдалої перевірки і відповідь тьютора на правилах.

Запуск (з кореня репозиторію): PYTHONUTF8=1 python scripts/examples/app_lessons_real_outputs.py <task_id> <файл із кодом учня>
Напр.: ... if-else-02 materials/data/examples/app-lessons/bound.py > materials/data/examples/app-lessons/if-else-02.txt
(також accumulators-01 acc.py, list-filter-sum-03 lst.py)
Тимчасова БД у scratchpad; GEMINI_API_KEY знято, тож чат відповідає тьютором на правилах.
"""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.getcwd(), "Project"))
tmp = tempfile.mkdtemp()
os.environ["INS_DB_PATH"] = os.path.join(tmp, "ins.db")
os.environ.pop("GEMINI_API_KEY", None)
os.environ.pop("GEMINI_MODELS", None)
sys.path.insert(0, ROOT)
CODE_FILE = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else ""   # до chdir: шлях відносно кореня
os.chdir(ROOT)

import app as appmod  # noqa: E402
import db  # noqa: E402
import ai_tutor  # noqa: E402

os.environ.pop("GEMINI_API_KEY", None)   # app.py читає .env під час імпорту: знімаємо ключ і після нього
os.environ.pop("GEMINI_MODELS", None)


def _no_network():
    raise RuntimeError("мережа заборонена")


ai_tutor._get_client = _no_network
db.init_db()
task_id, code_file = sys.argv[1], CODE_FILE
code = open(code_file, encoding="utf-8").read()
cur = json.load(open("content/curriculum.json", encoding="utf-8"))
task = next(t for t in cur["tasks"] if t["id"] == task_id)

results = []
for t in task["tests"]:
    p = subprocess.run([sys.executable, "-I", "-X", "utf8", "-c", code], input=t.get("stdin", ""), capture_output=True,
                       text=True, timeout=5, encoding="utf-8")
    results.append({"ok": p.returncode == 0, "timeout": False, "output": p.stdout, "error": p.stderr[-2000:]})

c = appmod.app.test_client()
CSRF = "x"
with c.session_transaction() as s:
    s["csrf_token"] = CSRF
c.post("/login", data={"username": "student", "password": "student123", "csrf_token": CSRF})
with c.session_transaction() as s:
    s["csrf_token"] = CSRF
user = db.get_user_by_username("student") if hasattr(db, "get_user_by_username") else None
if user is None:
    import sqlite3
    con = sqlite3.connect(os.environ["INS_DB_PATH"])
    uid = con.execute("SELECT id FROM users WHERE username='student'").fetchone()[0]
else:
    uid = user["id"]
db.ack_ai_notice(uid)

db_task = None
import sqlite3
con = sqlite3.connect(os.environ["INS_DB_PATH"])
con.row_factory = sqlite3.Row
cols = [r[1] for r in con.execute("PRAGMA table_info(tasks)")]
row = con.execute("SELECT * FROM tasks WHERE title = ?", (task["title"],)).fetchone()
tid, topic_id = row["id"], row["topic_id"]

h = {"X-CSRF-Token": CSRF}
r = c.post("/api/check", json={"task_id": tid, "code": code, "results": results}, headers=h)
data = r.get_json()
print("CHECK message:", data.get("message"))
for k, e in (data.get("explanations") or {}).items():
    if e:
        for comp in e["components"]:
            print("  ", k, comp["kind"], "|", comp["text"])
r = c.post("/api/chat", json={"message": "Чому не проходить перевірка?", "topic_id": topic_id, "task_id": tid,
                              "code": code, "output": results[0]["output"]}, headers=h)
data = r.get_json()
print("CHAT status", r.status_code)
exp = data.get("explanation") or {}
for comp in exp.get("components", []):
    print("   E5", comp["kind"], "|", comp["text"])
print("   labels", exp.get("labels"))
