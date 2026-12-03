"""WP1: тести безпеки (SDD-4, S-01..S-18). Частина з них замінює baseline-тести «Слабке місце» (SDD-7)."""
import json
import os
import re
import subprocess
import sys

import pytest

import ai_tutor
import app as app_module
import db
from conftest import TEST_CSRF, login, post_form, post_json, seed_csrf

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OK_REPLY = {"reply": "ок", "topic": "Інше", "detected_gap": "немає",
            "explanation": "x", "confidence": 1}


def rows(sql, params=()):
    with db.get_db() as conn:
        return conn.execute(sql, params).fetchall()


def user_id(username):
    return db.get_user_by_username(username)["id"]


def class_id(name):
    return rows("SELECT id FROM classes WHERE name = ?", (name,))[0]["id"]


def task_by_title(title):
    return rows("SELECT * FROM tasks WHERE title = ?", (title,))[0]


# ---------- S-01 / S-02: SECRET_KEY і debug ----------

def _import_app_secret(tmp_path):
    # SECRET_KEY="" — «не задано»; порожнє значення також не дає load_dotenv() підставити ключ із .env
    env = dict(os.environ, SECRET_KEY="", PYTHONUTF8="1", INS_DB_PATH=str(tmp_path / "s.db"))
    out = subprocess.run([sys.executable, "-c", "import app; print(app.app.secret_key)"],
                         cwd=PROJECT_DIR, env=env, capture_output=True, check=True,
                         encoding="utf-8")
    return out.stdout.strip(), out.stderr


def test_secret_key_is_random_when_env_missing(tmp_path):
    key1, err1 = _import_app_secret(tmp_path)
    key2, _ = _import_app_secret(tmp_path)
    assert re.fullmatch(r"[0-9a-f]{64}", key1)
    assert re.fullmatch(r"[0-9a-f]{64}", key2)
    assert key1 != key2
    assert "SECRET_KEY" in err1  # попередження в лозі


def test_debug_off_unless_env(monkeypatch):
    monkeypatch.delenv("INS_DEBUG", raising=False)
    assert app_module.debug_enabled() is False
    monkeypatch.setenv("INS_DEBUG", "0")
    assert app_module.debug_enabled() is False
    monkeypatch.setenv("INS_DEBUG", "1")
    assert app_module.debug_enabled() is True
    with open(os.path.join(PROJECT_DIR, "app.py"), encoding="utf-8") as f:
        assert "debug=True" not in f.read()


# ---------- S-03: CSRF ----------

def test_post_form_without_csrf_is_rejected(admin_client):
    # Замінює baseline test_admin_post_has_no_csrf_protection
    resp = admin_client.post("/admin/classes", data={"name": "7-В"})
    assert resp.status_code == 400
    assert "7-В" not in [c["name"] for c in db.list_classes()]
    resp = admin_client.post("/admin/classes", data={"name": "7-В", "csrf_token": "чужий"})
    assert resp.status_code == 400
    assert "7-В" not in [c["name"] for c in db.list_classes()]


def test_post_json_without_csrf_header_is_rejected(student_client):
    resp = student_client.post("/api/chat", json={"message": "привіт"})
    assert resp.status_code == 400
    assert "error" in resp.get_json()
    resp = student_client.post("/api/chat", json={"message": "привіт"},
                               headers={"X-CSRF-Token": "wrong"})
    assert resp.status_code == 400
    assert rows("SELECT * FROM chat_history") == []


def test_post_with_valid_csrf_is_accepted(admin_client, monkeypatch):
    resp = post_form(admin_client, "/admin/classes", {"name": "7-В"})
    assert resp.status_code == 302
    assert "7-В" in [c["name"] for c in db.list_classes()]


def test_post_json_with_valid_csrf_is_accepted(student_client, monkeypatch):
    monkeypatch.setattr(app_module, "ask_tutor", lambda *a, **k: OK_REPLY)
    resp = post_json(student_client, "/api/chat", {"message": "привіт"})
    assert resp.status_code == 200


def test_csrf_token_rendered_in_forms_and_meta(admin_client):
    page = admin_client.get("/admin").get_data(as_text=True)
    assert 'name="csrf_token"' in page
    assert TEST_CSRF in page
    assert '<meta name="csrf-token"' in page


def test_course_page_sends_csrf_header_and_caps_chat_payload(student_client):
    """fetch на сторінці курсу надсилає X-CSRF-Token і обрізає код/вивід до MAX_CONTEXT,
    щоб великий вивід не давав 413 (сервер однаково обрізає до тієї ж довжини)."""
    page = student_client.get("/course/1").get_data(as_text=True)
    assert '<meta name="csrf-token"' in page
    assert '"X-CSRF-Token"' in page
    assert f"const MAX_CONTEXT = {app_module.MAX_CONTEXT};" in page
    assert "codeBox.value.slice(0, MAX_CONTEXT)" in page
    # WP2a: змінну lastRun замінено на lastText (текст останнього запуску)
    assert "lastText.slice(0, MAX_CONTEXT)" in page


@pytest.mark.parametrize("who,url", [
    (None, "/login"), ("student", "/student"), ("student", "/course/1"),
    ("teacher", "/teacher"), ("admin", "/admin"), ("admin", "/admin?edit=1"),
])
def test_every_post_form_has_csrf_field(client, who, url):
    if who:
        login(client, who)
    page = client.get(url).get_data(as_text=True)
    forms = re.findall(r'<form method="post"[^>]*>\s*(<input[^>]*>)?', page)
    assert forms, url
    for first_input in forms:
        assert 'name="csrf_token"' in (first_input or ""), url


def test_login_requires_csrf(client):
    resp = client.post("/login", data={"username": "student", "password": "student123"})
    assert resp.status_code == 400
    assert client.get("/student").headers["Location"] == "/login"


def test_login_page_sets_csrf_token(client):
    page = client.get("/login").get_data(as_text=True)
    with client.session_transaction() as sess:
        token = sess["csrf_token"]
    assert f'value="{token}"' in page
    resp = client.post("/login", data={"username": "student", "password": "student123",
                                       "csrf_token": token})
    assert resp.status_code == 302 and resp.headers["Location"] == "/"


def test_login_regenerates_csrf_token(client):
    seed_csrf(client)
    client.post("/login", data={"username": "student", "password": "student123",
                                "csrf_token": TEST_CSRF})
    with client.session_transaction() as sess:
        assert sess.get("csrf_token") != TEST_CSRF


# ---------- S-04: вихід ----------

def test_logout_get_is_405(student_client):
    # Замінює baseline test_logout_via_get_clears_session (разом із наступним)
    assert student_client.get("/logout").status_code == 405
    assert student_client.get("/student").status_code == 200  # сесія жива


def test_logout_post_clears_session(student_client):
    resp = post_form(student_client, "/logout")
    assert resp.status_code == 302
    assert resp.headers["Location"] == "/login"
    assert student_client.get("/student").headers["Location"] == "/login"


def test_logout_is_a_form_in_nav(student_client):
    page = student_client.get("/student").get_data(as_text=True)
    assert re.search(r'<form[^>]*method="post"[^>]*action="/logout"', page)


# ---------- S-05 / S-06: доступ учителя через класи ----------

@pytest.fixture
def two_classes(temp_db):
    """9-А належить учителю teacher, 9-Б — учителю teacher2; у кожному по учню."""
    db.create_user("teacher2", "teacher2pass", "teacher")
    db.set_class_teacher(class_id("9-Б"), user_id("teacher2"))
    db.create_user("pupil_alpha", "pupilpass1", "student", class_id("9-А"))
    db.create_user("pupil_bravo", "pupilpass2", "student", class_id("9-Б"))
    # прогалина учня з чужого класу не повинна з'являтися в аналітиці вчителя
    db.save_chat(user_id("pupil_bravo"), "q",
                 dict(OK_REPLY, detected_gap="прогалина-браво"), None, None)
    return {"a": class_id("9-А"), "b": class_id("9-Б")}


def test_seed_teacher_owns_seed_classes(temp_db):
    assert db.teacher_class_ids(user_id("teacher")) == {class_id("9-А"), class_id("9-Б")}


def test_teacher_sees_only_students_of_own_classes(client, two_classes):
    login(client, "teacher")
    page = client.get("/teacher").get_data(as_text=True)
    assert "pupil_alpha" in page
    assert "pupil_bravo" not in page
    assert "прогалина-браво" not in page
    assert "9-Б" not in page  # чужий клас не видно в жодному списку
    # фільтр за чужим класом не відкриває його учнів
    page = client.get(f"/teacher?class_id={two_classes['b']}").get_data(as_text=True)
    assert "pupil_bravo" not in page


def test_teacher_cannot_open_foreign_student_history_idor(client, two_classes):
    login(client, "teacher")
    assert client.get(f"/teacher?student_id={user_id('pupil_bravo')}").status_code == 404
    assert client.get(f"/teacher?student_id={user_id('pupil_alpha')}").status_code == 200
    # не-учень (адмін) теж не відкривається як «учень»
    assert client.get(f"/teacher?student_id={user_id('admin')}").status_code == 404


def test_teacher_without_classes_sees_nobody(client, two_classes):
    db.create_user("teacher3", "teacher3pass", "teacher")
    login(client, "teacher3", "teacher3pass")
    page = client.get("/teacher").get_data(as_text=True)
    assert "pupil_alpha" not in page and "pupil_bravo" not in page
    assert ">student<" not in page


def test_admin_sees_all_students(admin_client, two_classes):
    page = admin_client.get("/teacher").get_data(as_text=True)
    assert "pupil_alpha" in page and "pupil_bravo" in page
    assert admin_client.get(f"/teacher?student_id={user_id('pupil_bravo')}").status_code == 200


def test_teacher_cannot_move_foreign_student(client, two_classes):
    login(client, "teacher")
    bravo, alpha = user_id("pupil_bravo"), user_id("pupil_alpha")
    # чужого учня — не можна
    resp = post_form(client, f"/teacher/students/{bravo}/class", {"class_id": two_classes["a"]})
    assert resp.status_code == 404
    assert db.get_user(bravo)["class_id"] == two_classes["b"]
    # свого учня в чужий клас — не можна
    post_form(client, f"/teacher/students/{alpha}/class", {"class_id": two_classes["b"]})
    assert db.get_user(alpha)["class_id"] == two_classes["a"]
    # свого учня між своїми класами — можна
    db.add_class("9-В")
    db.set_class_teacher(class_id("9-В"), user_id("teacher"))
    post_form(client, f"/teacher/students/{alpha}/class", {"class_id": class_id("9-В")})
    assert db.get_user(alpha)["class_id"] == class_id("9-В")


def test_admin_can_move_any_student(admin_client, two_classes):
    bravo = user_id("pupil_bravo")
    post_form(admin_client, f"/teacher/students/{bravo}/class", {"class_id": two_classes["a"]})
    assert db.get_user(bravo)["class_id"] == two_classes["a"]


def test_admin_sets_and_clears_class_teacher(admin_client, two_classes):
    b = two_classes["b"]
    resp = post_form(admin_client, f"/admin/classes/{b}/teacher",
                     {"teacher_id": user_id("teacher")})
    assert resp.status_code == 302
    assert b in db.teacher_class_ids(user_id("teacher"))
    # не-вчителя призначити не можна
    post_form(admin_client, f"/admin/classes/{b}/teacher", {"teacher_id": user_id("student")})
    assert rows("SELECT teacher_id FROM classes WHERE id = ?", (b,))[0][0] == user_id("teacher")
    post_form(admin_client, f"/admin/classes/{b}/teacher", {"teacher_id": ""})
    assert rows("SELECT teacher_id FROM classes WHERE id = ?", (b,))[0][0] is None
    assert post_form(admin_client, "/admin/classes/99999/teacher", {}).status_code == 404


def test_teacher_cannot_set_class_teacher(client, two_classes):
    login(client, "teacher")
    post_form(client, f"/admin/classes/{two_classes['b']}/teacher",
              {"teacher_id": user_id("teacher")})
    assert two_classes["b"] not in db.teacher_class_ids(user_id("teacher"))


# ---------- S-07 / S-08: повідомлення чату ----------

def test_chat_message_too_long_is_400(student_client, monkeypatch):
    # Замінює baseline test_chat_message_length_is_not_capped
    monkeypatch.setattr(app_module, "ask_tutor", lambda *a, **k: OK_REPLY)
    resp = post_json(student_client, "/api/chat", {"message": "я" * 1001})
    assert resp.status_code == 400
    assert resp.get_json() == {"error": "Повідомлення задовге (максимум 1000 символів)."}
    assert rows("SELECT * FROM chat_history") == []
    resp = post_json(student_client, "/api/chat", {"message": "я" * 1000})
    assert resp.status_code == 200


def test_chat_message_null_is_400(student_client):
    # Замінює baseline test_chat_null_message_counts_as_text_none
    resp = post_json(student_client, "/api/chat", {"message": None})
    assert resp.status_code == 400
    assert resp.get_json() == {"error": "Порожнє повідомлення"}
    assert rows("SELECT * FROM chat_history") == []


@pytest.mark.parametrize("message", [123, True, ["a"], {"a": 1}])
def test_chat_message_non_string_is_400(student_client, message):
    resp = post_json(student_client, "/api/chat", {"message": message})
    assert resp.status_code == 400
    assert "error" in resp.get_json()
    assert rows("SELECT * FROM chat_history") == []


@pytest.mark.parametrize("body", [[1, 2], "рядок", 5])
def test_chat_json_body_must_be_object(student_client, body):
    resp = post_json(student_client, "/api/chat", body)
    assert resp.status_code == 400
    assert rows("SELECT * FROM chat_history") == []


def test_chat_ids_of_wrong_type_are_ignored(student_client, monkeypatch):
    seen = {}

    # WP7b: новий підпис ask_tutor(message, packet, history, guard_ctx); без завдання в пакеті немає task
    def fake_ask(message, packet, history, guard_ctx):
        seen["packet"] = packet
        return OK_REPLY

    monkeypatch.setattr(app_module, "ask_tutor", fake_ask)
    resp = post_json(student_client, "/api/chat",
                     {"message": "m", "topic_id": [1], "task_id": {"x": 1}})
    assert resp.status_code == 200
    assert seen["packet"]["evidence"] == []
    row = rows("SELECT * FROM chat_history")[0]
    assert row["topic_id"] is None and row["task_id"] is None


@pytest.mark.parametrize("field", ["code", "output"])
def test_chat_code_and_output_must_be_strings(student_client, field):
    payload = {"message": "m", "topic_id": 1, "task_id": 1, field: ["x"]}
    resp = post_json(student_client, "/api/chat", payload)
    assert resp.status_code == 400
    assert rows("SELECT * FROM chat_history") == []


# ---------- S-09: /api/check ----------
# WP2a: контракт змінено (SDD-5): замість `ok` + `output` клієнт надсилає `code` і `results` по тестах.
# Суворість перевірки типів збережено; докладніше — tests/test_attempts.py.

def check_payload(task, **changes):
    result = {"ok": True, "output": "Привіт, світ!", "error": "", "timeout": False}
    result.update(changes)
    return {"task_id": task["id"], "code": "print(1)", "results": [result]}


@pytest.mark.parametrize("ok", ["false", "true", 1, 0, None, [], {}])
def test_check_ok_must_be_boolean(student_client, ok):
    # Замінює baseline test_check_ok_flag_is_truthiness_of_any_value
    task = task_by_title("Привіт, світе")
    resp = post_json(student_client, "/api/check", check_payload(task, ok=ok))
    assert resp.status_code == 400
    assert "error" in resp.get_json()
    assert rows("SELECT * FROM attempts") == []


def test_check_ok_missing_is_400(student_client):
    task = task_by_title("Привіт, світе")
    payload = check_payload(task)
    del payload["results"][0]["ok"]
    assert post_json(student_client, "/api/check", payload).status_code == 400


@pytest.mark.parametrize("output", [123, ["Привіт, світ!"], None])
def test_check_output_must_be_string(student_client, output):
    task = task_by_title("Привіт, світе")
    resp = post_json(student_client, "/api/check", check_payload(task, output=output))
    assert resp.status_code == 400
    assert rows("SELECT * FROM attempts") == []


@pytest.mark.parametrize("task_id", [True, [1], "1", 1.0])
def test_check_task_id_must_be_int(student_client, task_id):
    resp = post_json(student_client, "/api/check", {"task_id": task_id, "code": "", "results": []})
    assert resp.status_code == 404
    assert rows("SELECT * FROM attempts") == []


def test_check_json_body_must_be_object(student_client):
    resp = post_json(student_client, "/api/check", [1])
    assert resp.status_code == 404  # як і порожній об'єкт: завдання не вказано


# ---------- S-10: розмір запиту ----------

def test_request_body_over_limit_is_413(student_client):
    resp = post_json(student_client, "/api/chat", {"message": "a" * (70 * 1024)})
    assert resp.status_code == 413
    assert "error" in resp.get_json()
    assert rows("SELECT * FROM chat_history") == []


# ---------- S-11: _parse ----------

@pytest.mark.parametrize("raw", ["[1, 2]", "null", "42", '"рядок"', "true"])
def test_parse_non_object_json_returns_fallback(raw):
    # Замінює baseline test_parse_non_object_json_raises; WP7b (SDD-7): _parse повертає None,
    # а ask_tutor тоді відповідає тьютором на правилах (fallback_reason = bad_response)
    assert ai_tutor._parse(raw) is None


# ---------- S-12: сід ----------

def test_seed_topics_only_when_empty(temp_db):
    # WP2a: курси зі змісту (slug) синхронізуються з файлом на кожному init_db() і повертаються
    # (test_content.py::test_sync_restores_deleted_content_task); видалена тема вчителя (без slug) не воскресає.
    assert db.add_topic("Мій курс", "")
    with db.get_db() as conn:
        conn.execute("DELETE FROM topics WHERE title = 'Мій курс'")
    db.init_db()
    titles = [r["title"] for r in rows("SELECT title FROM topics")]
    assert len(titles) == 5 and "Мій курс" not in titles


def test_init_db_assigns_seed_classes_on_old_database(tmp_path, monkeypatch):
    """Стара БД без classes.teacher_id: після оновлення сід-учитель отримує сід-класи."""
    path = str(tmp_path / "old.db")
    monkeypatch.setattr(db, "DB_PATH", path)
    db.init_db()
    with db.get_db() as conn:
        conn.execute("PRAGMA foreign_keys = OFF")
        conn.executescript("""
            CREATE TABLE classes_old (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE NOT NULL);
            INSERT INTO classes_old SELECT id, name FROM classes;
            DROP TABLE classes;
            ALTER TABLE classes_old RENAME TO classes;
        """)
    db.init_db()
    assert db.teacher_class_ids(user_id("teacher")) == {class_id("9-А"), class_id("9-Б")}
    # повторний запуск не перепризначає клас, з якого адмін зняв учителя
    db.set_class_teacher(class_id("9-Б"), None)
    db.init_db()
    assert db.teacher_class_ids(user_id("teacher")) == {class_id("9-А")}


# ---------- S-13: очікуваний вивід ----------

def test_course_page_does_not_contain_expected_output(student_client):
    topic = db.list_topics()[0]
    db.add_task(topic["id"], "Секретне", "Виведи щось.", "", "SENTINEL-EXPECTED-7f3a")
    task = task_by_title("Секретне")
    page = student_client.get(f"/course/{topic['id']}?task={task['id']}").get_data(as_text=True)
    assert "SENTINEL-EXPECTED-7f3a" not in page
    assert "Очікуваний вивід" not in page
    # WP2a: видимі тести показуються як приклади, тож «5050» тепер на сторінці є; еталонний розв'язок — ніколи
    other = task_by_title("Сума до 100")
    page = student_client.get(f"/course/{other['topic_id']}?task={other['id']}").get_data(as_text=True)
    assert "total += i" not in page and "range(1, 101)" not in page
    # прихований очікуваний вивід (див. test_attempts.py::test_expected_output_never_sent_to_client) не показується


# ---------- S-14: демо-акаунти ----------

def test_login_page_hides_demo_accounts_by_default(client, monkeypatch):
    monkeypatch.delenv("INS_DEMO", raising=False)
    page = client.get("/login").get_data(as_text=True)
    assert "admin123" not in page and "student123" not in page
    monkeypatch.setenv("INS_DEMO", "1")
    page = client.get("/login").get_data(as_text=True)
    assert "student123" in page


# ---------- S-15: cookie ----------

def test_session_cookie_samesite_lax(client):
    seed_csrf(client)
    resp = client.post("/login", data={"username": "student", "password": "student123",
                                       "csrf_token": TEST_CSRF})
    cookie = next(c for c in resp.headers.getlist("Set-Cookie") if c.startswith("session="))
    assert "SameSite=Lax" in cookie
    assert "HttpOnly" in cookie
    assert app_module.app.config["SESSION_COOKIE_SAMESITE"] == "Lax"


# ---------- S-16: JSON-помилки API ----------

def test_api_errors_are_json(student_client):
    resp = student_client.get("/api/chat")
    assert resp.status_code == 405
    assert "error" in resp.get_json()
    resp = post_json(student_client, "/api/nope", {})
    assert resp.status_code == 404
    assert "error" in resp.get_json()
    resp = student_client.post("/api/chat", json={"message": "x"})  # без CSRF
    assert resp.status_code == 400
    assert "error" in resp.get_json()
    # поза /api/ — звичайна HTML-сторінка
    resp = student_client.get("/logout")
    assert resp.status_code == 405 and resp.mimetype == "text/html"


# ---------- S-17: заголовки ----------

def test_security_headers_present(client):
    resp = client.get("/login")
    assert resp.headers["X-Content-Type-Options"] == "nosniff"
    assert resp.headers["X-Frame-Options"] == "DENY"
    assert resp.headers["Referrer-Policy"] == "same-origin"


# ---------- S-18: пароль ----------

def test_admin_password_min_length(admin_client):
    post_form(admin_client, "/admin/users", {"username": "newbie", "password": "short7!", "role": "student"})
    assert db.get_user_by_username("newbie") is None
    assert "щонайменше 8 символів" in admin_client.get("/admin").get_data(as_text=True)
    post_form(admin_client, "/admin/users", {"username": "newbie", "password": "long-enough", "role": "student"})
    assert db.get_user_by_username("newbie") is not None
    # редагування з коротким паролем теж відхиляється
    sid = user_id("student")
    old_hash = db.get_user(sid)["password_hash"]
    post_form(admin_client, f"/admin/users/{sid}/edit",
              {"username": "student", "role": "student", "password": "abc"})
    assert db.get_user(sid)["password_hash"] == old_hash
