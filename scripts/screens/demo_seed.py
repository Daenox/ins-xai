"""Демонстраційна БД для знімків екрана (WP10): синтетичні учні «Учень 1…», без реальних імен.

Спроби створюються через справжні маршрути застосунку (/api/check, /api/chat) тестовим клієнтом Flask, тож
рівні засвоєння, рішення й діагнози перераховує сам застосунок. Єдине, що тут імітується, — результат запуску
коду в браузері (Pyodide): код виконується локально підпроцесом (це власні синтетичні фрагменти).
Результат детермінований для заданого --seed.

Використання:  python scripts/screens/demo_seed.py --db <шлях> --seed 7
"""
import argparse
import functools
import json
import os
import random
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / "Project"
DEMO_PASSWORD = "demo-pass-1"          # синтетичні облікові записи; пароль відомий лише для демонстрації
CLASS_NAME = "7-А (демо)"
PUPIL_COUNT = 8
RUN_TIMEOUT = 3

# Профілі учнів: (ймовірність помилки на кожній спробі, скільки завдань пройдено підряд, ймовірність здатися)
PROFILES = {"strong": (0.15, 14, 0.0), "medium": (0.45, 10, 0.1), "weak": (0.75, 7, 0.3)}


def _load_app(db_path):
    """Імпортує застосунок з Project/ на заданій БД; без ключів Gemini, зі справжнім змістом."""
    for key in ("GEMINI_API_KEY", "GEMINI_MODELS"):
        os.environ[key] = ""                  # порожнє значення: load_dotenv його не перезапише
    os.environ.pop("INS_CONTENT_PATH", None)
    os.environ["INS_DB_PATH"] = str(db_path)
    sys.path.insert(0, str(PROJECT))
    import db
    import app as app_module
    db.DB_PATH = str(db_path)
    return app_module, db


@functools.lru_cache(maxsize=None)
def _run_cached(code, stdin_text):
    """Виконує код підпроцесом і повертає {ok, output, error, timeout} у форматі браузерного запуску."""
    try:
        p = subprocess.run([sys.executable, "-I", "-X", "utf8", "-c", code], input=stdin_text, capture_output=True,
                           text=True, encoding="utf-8", timeout=RUN_TIMEOUT,
                           env={"PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1",
                                "SYSTEMROOT": os.environ.get("SYSTEMROOT", "")})
    except subprocess.TimeoutExpired:
        return {"ok": False, "output": "", "error": "", "timeout": True}
    return {"ok": p.returncode == 0, "output": p.stdout.strip("\n"), "error": p.stderr[-2000:].strip(),
            "timeout": False}


def run_code(code, stdin_text):
    return dict(_run_cached(code, stdin_text))


# ---------- Хибні варіанти еталонного розв'язку ----------

def _mut_range(code):
    new = re.sub(r"range\((.*?) \+ 1\)", r"range(\1)", code, count=1)
    return new if new != code else None


def _mut_colon(code):
    lines = code.split("\n")
    for i, line in enumerate(lines):
        if re.match(r"\s*(if|elif|else|for|while)\b.*:\s*$", line):
            lines[i] = line.rstrip()[:-1]
            return "\n".join(lines)
    return None


def _mut_name(code):
    return code.rstrip("\n") + "\nprint(rezultat)\n"


def _mut_output(code):
    lines = code.rstrip("\n").split("\n")
    for i in range(len(lines) - 1, -1, -1):
        m = re.match(r"(\s*)print\((.*)\)\s*$", lines[i])
        if m:
            lines[i] = f'{m.group(1)}print("Відповідь:", {m.group(2)})'
            return "\n".join(lines) + "\n"
    return None


def _mut_accumulator(code):
    """Накопичувач скидається в циклі: рядок «x = 0» перед циклом дублюється в тілі циклу."""
    lines = code.split("\n")
    for i, line in enumerate(lines):
        m = re.match(r"(\w+) = 0$", line)
        if m:
            for j in range(i + 1, len(lines)):
                if re.match(r"\s+\S", lines[j]) and lines[j - 1].rstrip().endswith(":"):
                    indent = re.match(r"\s+", lines[j]).group(0)
                    lines.insert(j, f"{indent}{m.group(1)} = 0")
                    return "\n".join(lines)
    return None


MUTATIONS = (_mut_range, _mut_accumulator, _mut_colon, _mut_name, _mut_output)


def wrong_variants(reference):
    return [m(reference) for m in MUTATIONS if m(reference) and m(reference) != reference]


# ---------- Основна процедура ----------

def _session(client, user_id):
    with client.session_transaction() as sess:
        sess.clear()
        sess["user_id"] = user_id
        sess["csrf_token"] = "demo-csrf"


def _post(client, url, payload):
    resp = client.post(url, json=payload, headers={"X-CSRF-Token": "demo-csrf"})
    assert resp.status_code == 200, (url, resp.status_code, resp.get_data(as_text=True)[:200])
    return resp.get_json()


def _check(client, task, code):
    tests = json.loads(task["tests_json"]) if task["tests_json"] else []
    results = [run_code(code, t.get("stdin") or "") for t in tests]
    return _post(client, "/api/check", {"task_id": task["id"], "code": code, "results": results})


def seed(db_path, seed=7, pupils=PUPIL_COUNT):
    """Створює свіжу демонстраційну БД за шляхом db_path (існуючий файл замінюється)."""
    db_path = Path(db_path)
    if db_path.exists():
        db_path.unlink()
    app_module, db = _load_app(db_path)
    rng = random.Random(seed)
    db.init_db()
    assert db.add_class(CLASS_NAME)
    teacher = db.get_user_by_username(db.SEED_TEACHER)
    class_id = next(c["id"] for c in db.list_classes() if c["name"] == CLASS_NAME)
    db.set_class_teacher(class_id, teacher["id"])

    tasks = [t for t in db.list_all_tasks() if t["concept_id"]]
    tasks = [db.get_task(t["id"]) for t in tasks]
    order = sorted(tasks, key=lambda t: (t["topic_id"], t["position"], t["id"]))
    profile_names = ["strong", "strong", "medium", "medium", "medium", "weak", "weak", "medium"]
    app_module.app.config["TESTING"] = True
    app_module.app.secret_key = "demo-seed-secret"
    client = app_module.app.test_client()
    pupil_ids = []
    for i in range(1, pupils + 1):
        name = f"Учень {i}"
        assert db.create_user(name, DEMO_PASSWORD, "student", class_id)
        user = db.get_user_by_username(name)
        db.ack_ai_notice(user["id"])
        pupil_ids.append((user["id"], profile_names[(i - 1) % len(profile_names)]))

    for uid, profile in pupil_ids:
        p_wrong, n_tasks, p_giveup = PROFILES[profile]
        _session(client, uid)
        for task in order[:n_tasks]:
            reference = task["reference_solution"]
            variants = wrong_variants(reference)
            giving_up = False
            for _ in range(3):
                if variants and rng.random() < p_wrong:
                    _check(client, task, rng.choice(variants))
                    if rng.random() < p_giveup:
                        giving_up = True
                        break
                else:
                    break
            if not giving_up:
                _check(client, task, reference)
        # один-два запити до тьютора (правила: ключів Gemini немає), щоб історія чату не була порожньою
        task = order[min(n_tasks, len(order) - 1)]
        _post(client, "/api/chat", {"message": "Не розумію, з чого почати.", "topic_id": task["topic_id"],
                                    "task_id": task["id"], "code": task["starter_code"], "output": ""})
    return str(db_path)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--db", required=True, help="шлях до нової демонстраційної БД (не Project/ins.db)")
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    if Path(args.db).resolve() == (PROJECT / "ins.db").resolve():
        sys.exit("Відмова: це робоча БД проєкту.")
    print(seed(args.db, args.seed))


if __name__ == "__main__":
    main()
