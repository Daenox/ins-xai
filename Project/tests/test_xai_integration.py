"""Інтеграція XAI (WP6): відповіді API і сторінки показують пояснення, обчислені тим самим кодом,
що й рішення (F2), і відтворювані зі збережених спроб (F3); похідний стан ніде не зберігається (T-2).
"""
import html
import json
import re

import pytest
from markupsafe import escape

import app as app_module
import db
import explain
import student_model as sm
from conftest import login, post_json


def rows(sql, params=()):
    with db.get_db() as conn:
        return conn.execute(sql, params).fetchall()


def user_id(username):
    return db.get_user_by_username(username)["id"]


def task_by_title(title):
    return rows("SELECT * FROM tasks WHERE title = ?", (title,))[0]


def check(client, title, outputs, ok=True, code="print(1)", error=""):
    task = task_by_title(title)
    if isinstance(outputs, str):
        outputs = [outputs]
    results = [{"ok": ok, "output": o, "error": error, "timeout": False} for o in outputs]
    resp = post_json(client, "/api/check", {"task_id": task["id"], "code": code, "results": results})
    assert resp.status_code == 200, resp.get_json()
    return resp.get_json()


def visible_text(page):
    """Видимий текст сторінки: без <script>, <style>, тегів (і їхніх атрибутів)."""
    page = re.sub(r"<script\b.*?</script>", " ", page, flags=re.S)
    page = re.sub(r"<style\b.*?</style>", " ", page, flags=re.S)
    page = re.sub(r"<[^>]+>", " ", page)
    return html.unescape(page)


def roundtrip(value):
    return json.loads(json.dumps(value, ensure_ascii=False))


# ---------- /api/check ----------

def test_check_response_carries_explanations(student_client):
    body = check(student_client, "Від 1 до 5", "1\n2\n3\n4\n", code="for i in range(1, 5):\n    print(i)\n")
    assert body["passed"] is False
    assert set(body) == {"passed", "message", "progress", "attempt_id", "explanations", "next"}
    ex = body["explanations"]
    assert set(ex) == {"e4", "e1", "e3", "e2"}
    assert ex["e4"]["eid"] == "E4" and ex["e4"]["audience"] == "student"
    what = [c for c in ex["e4"]["components"] if c["kind"] == "what"][0]["text"]
    assert what.startswith("Логічна помилка: цикл виконався на один раз менше")
    assert ex["e4"]["labels"] == ["Логічна помилка"]
    assert ex["e4"]["record"]["diagnoses"][0]["rule_id"] == "M-RANGE-01"
    assert ex["e1"]["eid"] == "E1" and ex["e3"]["eid"] == "E3" and ex["e2"]["eid"] == "E2"
    # підказка R-1: продовжуй те саме завдання (воно розпочате)
    assert body["next"]["task_id"] == task_by_title("Від 1 до 5")["id"]
    assert body["next"]["url"].startswith("/course/")
    # учню не надсилаються очікувані виводи прихованих тестів і самооцінка ШІ
    raw = json.dumps(body, ensure_ascii=False)
    assert "1\\n2\\n3\\n4\\n5" not in raw and "confidence" not in raw
    # пройдена перевірка: діагнозу немає
    ok = check(student_client, "Від 1 до 5", "1\n2\n3\n4\n5\n", code="for i in range(1, 6):\n    print(i)\n")
    assert ok["passed"] is True and ok["explanations"]["e4"] is None


def test_check_response_explanations_match_replayed_state(student_client):
    first = check(student_client, "Від 1 до 5", "1\n2\n3\n4\n5\n", code="for i in range(1, 6): print(i)")
    # пізніша спроба: відтворення на момент першої має брати лише префікс спроб
    check(student_client, "Сума до 100", "0", code="print(0)")
    uid = user_id("student")
    replay = app_module.build_state(uid, first["attempt_id"])
    ex = first["explanations"]
    assert ex["e2"]["record"] == roundtrip(replay["records"]["decision"])
    assert ex["e2"]["record"]["anchor_attempt_id"] == first["attempt_id"]
    concept = task_by_title("Від 1 до 5")["concept_id"]
    assert ex["e1"]["record"] == roundtrip(replay["records"]["mastery"][concept])
    assert ex["e3"]["record"] == ex["e1"]["record"]
    # рівень = student_model.level для відтвореної траси
    assert ex["e1"]["record"]["level"] == sm.level(replay["traces"][concept])
    # текст збігається з рендером відтвореного запису (F1/F2)
    again = explain.explain_decision(replay["records"]["decision"], replay["titles"], "student",
                                     app_module.default_foils(replay, task_by_title("Від 1 до 5")["id"]))
    assert ex["e2"]["components"] == roundtrip(again.to_dict()["components"])
    # причини для вкладок, які сторінка оновлює після перевірки, — з того самого відтвореного запису
    why = [c for c in ex["e2"]["components"] if c["kind"] == "why"][0]
    reasons = explain.task_reasons(replay["records"]["decision"], replay["titles"], "student")
    assert why["data"]["task_reasons"] == {str(k): v for k, v in reasons.items()}
    # поточний стан уже інший: друга спроба змістила поточне поняття (той самий concept, нове рішення)
    now = app_module.build_state(uid)
    assert now["records"]["decision"]["anchor_attempt_id"] != first["attempt_id"]


def test_check_teacher_task_has_no_model_explanations(student_client):
    topic = db.list_topics()[0]
    db.add_task(topic["id"], "Без поняття", "", "", "x")
    body = check(student_client, "Без поняття", "y")
    assert body["passed"] is False
    assert body["explanations"]["e4"] is None and body["explanations"]["e1"] is None
    assert body["explanations"]["e3"] is None and body["explanations"]["e2"]["eid"] == "E2"


# ---------- Сторінки учня ----------

def test_dashboard_shows_labels_and_reasons(student_client):
    check(student_client, "Привіт, світе", "Привіт, світ!\n")
    page = student_client.get("/student").get_data(as_text=True)
    text = visible_text(page)
    for c in db.list_concepts():
        assert c["title"] in text
    assert text.count("Чому?") >= len(db.list_concepts())
    assert text.count("Що далі?") >= len(db.list_concepts())
    assert "Ще вчуся" in text and "Ще не розпочато" in text
    assert "Рекомендоване завдання" in text
    state = app_module.build_state(user_id("student"))
    e2 = explain.explain_decision(state["records"]["decision"], state["titles"], "student")
    why = [c.text for c in e2.components if c.kind == "why"][0]
    assert html.escape(why, quote=False) in page or why in text


def test_dashboard_has_no_numbers_for_students(student_client):
    for title, out in (("Привіт, світе", "Привіт, світ!\n"), ("Сума змінних", "0"), ("Сума змінних", "1")):
        check(student_client, title, out, code=f"print({out!r})")
    page = student_client.get("/student").get_data(as_text=True)
    text = visible_text(page)
    assert not re.search(r"\d+[.,]\d+", text), re.search(r".{20}\d+[.,]\d+.{20}", text)
    assert "%" not in text
    unquoted = re.sub(r"«[^«»]*»", "", text).casefold()
    for stem in explain.FORBIDDEN_STEMS:
        assert stem not in unquoted, stem
    assert "estimate" not in page and "самооцінка" not in page


def test_course_tabs_carry_exclusion_reasons(student_client):
    check(student_client, "Від 1 до 5", "1\n2\n3\n4\n5\n", code="for i in range(1, 6): print(i)")
    task = task_by_title("Сума до 100")
    page = student_client.get(f"/course/{task['topic_id']}?task={task['id']}").get_data(as_text=True)
    state = app_module.build_state(user_id("student"))
    reasons = explain.task_reasons(state["records"]["decision"], state["titles"], "student")
    for t in db.list_tasks(task["topic_id"]):
        assert f'title="{escape(reasons[t["id"]])}"' in page
    # статус розв'язаного завдання позначено ✓
    solved = task_by_title("Від 1 до 5")["id"]
    assert re.search(rf'id="tab-{solved}"[^>]*>\s*✓', page)


# ---------- Учитель ----------

@pytest.fixture
def two_classes(temp_db):
    db.create_user("teacher2", "teacher2pass", "teacher")
    cls_b = rows("SELECT id FROM classes WHERE name = '9-Б'")[0]["id"]
    cls_a = rows("SELECT id FROM classes WHERE name = '9-А'")[0]["id"]
    db.set_class_teacher(cls_b, user_id("teacher2"))
    db.create_user("pupil_bravo", "pupilpass2", "student", cls_b)
    return {"a": cls_a, "b": cls_b}


def test_teacher_trace_view_lists_all_attempts_with_roles(client, two_classes):
    login(client, "student")
    check(client, "Від 1 до 5", "1\n2\n3\n4\n", code="for i in range(1, 5):\n    print(i)\n")
    check(client, "Від 1 до 5", "1\n2\n3\n4\n", code="for i in range(1, 5):\n    print(i)\n")   # повтор
    check(client, "Від 1 до 5", "1\n2\n3\n4\n5\n", code="for i in range(1, 6):\n    print(i)\n")
    topic = db.list_topics()[0]
    db.add_task(topic["id"], "Без поняття", "", "", "x")
    check(client, "Без поняття", "x")
    uid = user_id("student")
    login(client, "teacher")
    resp = client.get(f"/teacher/student/{uid}")
    assert resp.status_code == 200
    page = resp.get_data(as_text=True)
    state = app_module.build_state(uid)
    assert len(state["attempts"]) == 4
    for a in state["attempts"]:
        assert f'id="attempt-{a["id"]}" data-role="{state["roles"][a["id"]]}"' in page
    assert {state["roles"][a["id"]] for a in state["attempts"]} == {"try", "duplicate", "obs_correct",
                                                                    "no_concept"}
    concept = task_by_title("Від 1 до 5")["concept_id"]
    after = state["records"]["mastery"][concept]["steps"][0]["after"]
    assert explain.fmt_num(after) in page and re.search(r"\b0,\d\d\b", page)
    assert explain.ROUNDING_NOTE in page
    # розбір кожної невдалої спроби з тими самими діагнозами
    assert "M-RANGE-01" in page
    # рішення на момент спроби (F3, видно вчителеві)
    first = state["attempts"][0]["id"]
    resp = client.get(f"/teacher/student/{uid}?at={first}")
    assert resp.status_code == 200 and f"#{first}" in resp.get_data(as_text=True)
    assert client.get(f"/teacher/student/{uid}?at=999999").status_code == 404


def test_teacher_trace_view_foreign_student_404(client, two_classes):
    login(client, "teacher")
    assert client.get(f"/teacher/student/{user_id('pupil_bravo')}").status_code == 404
    assert client.get(f"/teacher/student/{user_id('teacher2')}").status_code == 404
    assert client.get(f"/teacher/student/{user_id('student')}").status_code == 200
    login(client, "teacher2", "teacher2pass")
    assert client.get(f"/teacher/student/{user_id('student')}").status_code == 404
    login(client, "student")
    assert client.get(f"/teacher/student/{user_id('student')}").status_code == 302


def test_teacher_typical_errors_from_diagnoses(client, two_classes):
    login(client, "student")
    check(client, "Привіт, світе", "", ok=False, code="pirnt('Привіт, світ!')",
          error="Traceback (most recent call last):\n  File \"<exec>\", line 1, in <module>\n"
                "NameError: name 'pirnt' is not defined")
    check(client, "Сума змінних", "13", code="print(13)")
    login(client, "pupil_bravo", "pupilpass2")
    check(client, "Сума змінних", "", ok=False, code="print(1/0)", error="ZeroDivisionError: division by zero")
    login(client, "teacher")
    page = client.get("/teacher").get_data(as_text=True)
    text = visible_text(page)
    assert "Типові помилки (за правилами каталогу)" in text
    catalogue = app_module.CATALOGUE
    assert catalogue["M-NAME-01"]["title"] in text            # NameError учня з власного класу
    assert catalogue["M-OUT-01"]["title"] in text
    assert catalogue["M-RUN-01"]["title"] not in text         # помилка учня чужого класу не рахується
    assert "Трасування" in text
    # матриця рівнів: P(L) учителеві видно в підказці
    assert re.search(r'title="P\(L\) = 0,\d\d"', page)


# ---------- Похідний стан не зберігається ----------

def test_no_derived_state_stored(student_client):
    check(student_client, "Від 1 до 5", "1\n2\n3\n4\n", code="for i in range(1, 5): print(i)")
    student_client.get("/student")
    db.init_db()
    with db.get_db() as conn:
        tables = [r["name"] for r in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")]
        columns = {t: [c["name"] for c in conn.execute(f"PRAGMA table_info({t})")] for t in tables}
    banned = ("mastery", "p_l", "level", "decision", "diagnos", "estimate", "confidence")
    for table, cols in columns.items():
        for name in [table, *cols]:
            assert not any(b in name.lower() for b in banned), f"{table}.{name}"


def test_decision_record_carries_config_hash(student_client, monkeypatch):
    body = check(student_client, "Привіт, світе", "Привіт, світ!\n")
    rec = body["explanations"]["e2"]["record"]
    expected = app_module.config_hash(app_module.live_config())
    assert re.fullmatch(r"[0-9a-f]{8}", expected)
    assert rec["config_hash"] == expected
    assert rec["params"]["theta"] == sm.MASTERY_THRESHOLD
    # зміна конфігурації змінює хеш і параметри запису (значення читаються під час виклику)
    monkeypatch.setattr(sm, "MASTERY_THRESHOLD", 0.9)
    changed = app_module.build_state(user_id("student"))["records"]["decision"]
    assert changed["config_hash"] != expected
    assert changed["config_hash"] == app_module.config_hash(app_module.live_config())
    assert changed["params"]["theta"] == 0.9
