"""Characterization-тести: фіксують ПОТОЧНУ поведінку застосунку (навіть слабкі місця),
щоб подальші пакети робіт могли змінювати код безпечно."""
import json
import os
import sqlite3
import subprocess
import sys

import pytest

import ai_tutor
import app as app_module
import db
import explain
from conftest import TEST_CSRF, login, post_form, post_json


def rows(sql, params=()):
    with db.get_db() as conn:
        return conn.execute(sql, params).fetchall()


def user_id(username):
    return db.get_user_by_username(username)["id"]


def task_by_title(title):
    return rows("SELECT * FROM tasks WHERE title = ?", (title,))[0]


def check_payload(task, output, ok=True, code="print(1)"):
    """Тіло /api/check у контракті WP2a: код і результат запуску єдиного тесту завдання."""
    return {"task_id": task["id"], "code": code,
            "results": [{"ok": ok, "output": output, "error": "" if ok else "Помилка", "timeout": False}]}


# WP7b (SDD-7): FIVE_FIELDS / OK_REPLY замінено полями запису tutor/2
TUTOR_FIELDS = {"schema", "source", "model", "reply", "used_evidence_valid", "used_evidence_invalid",
                "explanation", "hint_level", "allowed_hint_level", "confidence", "flags", "fallback_reason",
                "blocked_reply", "packet_ids"}
OK_RECORD = {"schema": "tutor/2", "source": "llm", "model": "m1", "reply": "ок", "used_evidence_valid": ["task"],
             "used_evidence_invalid": [], "explanation": "x", "hint_level": 1, "allowed_hint_level": 1,
             "confidence": 1, "flags": [], "fallback_reason": None, "blocked_reply": None, "packet_ids": ["task"]}


# ---------- Вхід ----------

@pytest.mark.parametrize("username,page", [
    ("student", "/student"),
    ("teacher", "/teacher"),
    ("admin", "/admin"),
])
def test_login_redirects_by_role(client, username, page):
    resp = login(client, username)
    assert resp.status_code == 302
    assert resp.headers["Location"] == "/"          # login -> index
    resp = client.get("/")
    assert resp.status_code == 302
    assert resp.headers["Location"] == page         # index -> сторінка ролі
    assert client.get(page).status_code == 200


def test_login_wrong_password_stays_on_login_with_error(client):
    resp = login(client, "student", "wrong")
    assert resp.status_code == 302
    assert resp.headers["Location"] == "/login"
    page = client.get("/login")
    assert page.status_code == 200
    assert "Неправильний логін або пароль." in page.get_data(as_text=True)
    assert client.get("/student").status_code == 302  # сесії немає


def test_login_unknown_user_same_error(client):
    resp = login(client, "nobody", "x")
    assert resp.headers["Location"] == "/login"


def test_anonymous_redirected_to_login(client):
    for url in ("/", "/student", "/teacher", "/admin"):
        resp = client.get(url)
        assert resp.status_code == 302
        assert resp.headers["Location"] == "/login"


# test_logout_via_get_clears_session — переписано у WP1 (SDD-7): див. test_security.py::test_logout_post_clears_session + test_logout_get_is_405


# ---------- role_required ----------

@pytest.mark.parametrize("url", ["/teacher", "/admin"])
def test_student_is_refused_on_staff_pages(student_client, url):
    resp = student_client.get(url)
    assert resp.status_code == 302
    assert resp.headers["Location"] == "/"           # редірект на index
    follow = student_client.get(resp.headers["Location"])
    assert follow.headers["Location"] == "/student"  # ... а той — на сторінку учня
    # flash-повідомлення про брак прав видно на наступній сторінці
    page = student_client.get("/student").get_data(as_text=True)
    assert "Недостатньо прав для цієї сторінки." in page


def test_teacher_can_open_teacher_but_not_admin(client):
    login(client, "teacher")
    assert client.get("/teacher").status_code == 200
    resp = client.get("/admin")
    assert resp.status_code == 302 and resp.headers["Location"] == "/"


def test_admin_can_open_teacher_page_but_not_student_api(admin_client):
    assert admin_client.get("/teacher").status_code == 200
    resp = post_json(admin_client, "/api/check", check_payload({"id": 1}, ""))
    assert resp.status_code == 302 and resp.headers["Location"] == "/"


def test_deleted_user_session_is_dropped(client):
    login(client, "student")
    db.delete_user(user_id("student"))
    resp = client.get("/student")
    assert resp.status_code == 302 and resp.headers["Location"] == "/login"


# ---------- /api/check ----------
# WP2a (SDD-7): новий контракт (код + results по тестах), ті самі твердження; прогрес — з attempts.

def test_check_correct_output_passes_and_is_recorded(student_client):
    task = task_by_title("Привіт, світе")
    resp = post_json(student_client, "/api/check", check_payload(task, "Привіт, світ!\n"))
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["passed"] is True
    assert body["message"] == "✅ Правильно! Завдання зараховано."
    assert body["progress"]["id"] == task["topic_id"]
    assert (body["progress"]["done"], body["progress"]["total"]) == (1, 3)
    attempts = rows("SELECT * FROM attempts WHERE user_id = ?", (user_id("student"),))
    assert [(a["task_id"], a["passed"]) for a in attempts] == [(task["id"], 1)]


def test_check_ignores_trailing_whitespace(student_client):
    task = task_by_title("Від 1 до 5")
    resp = post_json(student_client, "/api/check", check_payload(task, "1  \n2\n3\t\n4\n5\n\n"))
    assert resp.get_json()["passed"] is True


def test_check_wrong_output_is_not_passed(student_client):
    task = task_by_title("Привіт, світе")
    resp = post_json(student_client, "/api/check", check_payload(task, "інше"))
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["passed"] is False
    assert body["message"].startswith("❌ Вивід не збігається")
    assert [a["passed"] for a in rows("SELECT * FROM attempts")] == [0]    # спробу записано, завдання не зараховано
    assert db.done_task_ids(user_id("student")) == set()


def test_check_runtime_error_is_not_passed(student_client):
    task = task_by_title("Привіт, світе")
    resp = post_json(student_client, "/api/check", check_payload(task, "Привіт, світ!", ok=False))
    body = resp.get_json()
    assert body["passed"] is False
    assert body["message"].startswith("❌ Програма завершилася з помилкою")
    assert db.done_task_ids(user_id("student")) == set()


def test_check_unknown_task_is_404(student_client):
    resp = post_json(student_client, "/api/check", check_payload({"id": 99999}, "x"))
    assert resp.status_code == 404
    assert resp.get_json() == {"error": "Завдання не знайдено"}


def test_check_missing_task_id_is_404(student_client):
    resp = post_json(student_client, "/api/check", {})
    assert resp.status_code == 404


def test_check_empty_expected_output_passes_if_ran_ok(student_client):
    topic = db.list_topics()[0]
    db.add_task(topic["id"], "Без виводу", "", "", "")
    task = task_by_title("Без виводу")
    resp = post_json(student_client, "/api/check", check_payload(task, "будь-що"))
    assert resp.get_json()["passed"] is True


# test_check_ok_flag_is_truthiness_of_any_value — переписано у WP1 (SDD-7): див. test_security.py::test_check_ok_must_be_boolean


def test_check_response_has_exactly_six_keys(student_client):
    # WP2a: до {passed, message, progress} додано attempt_id; WP6 (SDD-7): ще explanations (E4, E1, E3, E2) і next
    task = task_by_title("Сума змінних")
    body = post_json(student_client, "/api/check", check_payload(task, "0")).get_json()
    assert set(body) == {"passed", "message", "progress", "attempt_id", "explanations", "next"}
    assert set(body["explanations"]) == {"e4", "e1", "e3", "e2"}


# test_check_is_idempotent_in_task_done — переписано у WP2a (SDD-7): див. test_attempts.py::test_done_tasks_derived_from_attempts


# ---------- /api/chat ----------

# test_chat_without_api_key_returns_fallback — переписано у WP7b (SDD-7): див. test_ai_tutor.py::test_rule_fallback_without_key


@pytest.mark.parametrize("payload", [{"message": ""}, {"message": "   "}, {}])
def test_chat_empty_message_is_400(student_client, payload):
    resp = post_json(student_client, "/api/chat", payload)
    assert resp.status_code == 400
    assert resp.get_json() == {"error": "Порожнє повідомлення"}
    assert rows("SELECT * FROM chat_history") == []


# test_chat_null_message_counts_as_text_none — переписано у WP1 (SDD-7): див. test_security.py::test_chat_message_null_is_400


def test_chat_non_json_body_is_400(student_client):
    resp = student_client.post("/api/chat", data="не json", content_type="text/plain",
                               headers={"X-CSRF-Token": TEST_CSRF})
    assert resp.status_code == 400


def test_chat_stores_reply_and_xai_json(student_client, monkeypatch):
    # WP7b: фальшивий ask_tutor(message, packet, history, guard_ctx); зберігається запис tutor/2
    fixed = dict(OK_RECORD, reply="Подумай про умову.", confidence=77, model="m1")
    calls = []

    def fake_ask(message, packet, history, guard_ctx):
        calls.append({"message": message, "packet": packet, "history": history, "guard_ctx": guard_ctx})
        return fixed

    monkeypatch.setattr(app_module, "ask_tutor", fake_ask)
    task = task_by_title("Парне чи непарне")
    topic = db.get_topic(task["topic_id"])
    resp = post_json(student_client, "/api/chat", {
        "message": "Допоможи", "topic_id": topic["id"], "task_id": task["id"],
        "code": "n = 14", "output": "",
    })
    assert resp.status_code == 200
    body = resp.get_json()
    assert set(body) == {"tutor", "explanation"}
    assert body["tutor"] == ai_tutor.student_view(fixed)
    assert body["explanation"] == explain.explain_tutor_reply(fixed, "student").to_dict()

    assert calls[0]["message"] == "Допоможи"
    assert calls[0]["history"] == []
    task_item = next(i for i in calls[0]["packet"]["evidence"] if i["id"] == "task")
    assert task_item["title"] == task["title"] and task_item["statement"] == task["body"]
    assert "output" not in [i["id"] for i in calls[0]["packet"]["evidence"]]   # програму ще не запускали
    assert calls[0]["guard_ctx"]["reference_solution"] == task["reference_solution"]

    saved = rows("SELECT * FROM chat_history")
    assert len(saved) == 1
    row = saved[0]
    assert row["user_id"] == user_id("student")
    assert (row["topic_id"], row["task_id"]) == (topic["id"], task["id"])
    assert row["user_message"] == "Допоможи"
    assert row["tutor_response"] == fixed["reply"]
    assert json.loads(row["xai_json"]) == fixed


def test_chat_without_task_has_no_context(student_client, monkeypatch):
    seen = {}

    def fake_ask(message, packet, history, guard_ctx):
        seen["packet"] = packet
        return OK_RECORD

    monkeypatch.setattr(app_module, "ask_tutor", fake_ask)
    post_json(student_client, "/api/chat", {"message": "привіт", "topic_id": 1})  # task_id немає
    assert "task" not in [i["id"] for i in seen["packet"]["evidence"]]
    row = rows("SELECT * FROM chat_history")[0]
    assert row["topic_id"] == 1 and row["task_id"] is None

    # справжній тьютор на правилах (ключа немає) чесно каже, що без завдання не допоможе
    monkeypatch.setattr(app_module, "ask_tutor", ai_tutor.ask_tutor)
    resp = post_json(student_client, "/api/chat", {"message": "привіт", "topic_id": 1})
    assert resp.get_json()["tutor"]["reply"] == "Без ШІ я можу підказати лише щодо поточного завдання."


# test_chat_truncates_code_to_max_context — переписано у WP7b (SDD-7): див. test_ai_tutor.py::test_packet_code_lines_match_truncated_code


# test_chat_message_length_is_not_capped — переписано у WP1 (SDD-7): див. test_security.py::test_chat_message_too_long_is_400


def test_chat_history_is_passed_to_tutor_per_topic(student_client, monkeypatch):
    seen = []

    def fake_ask(message, packet, history, guard_ctx):
        seen.append(history)
        return OK_RECORD

    monkeypatch.setattr(app_module, "ask_tutor", fake_ask)
    post_json(student_client, "/api/chat", {"message": "перше", "topic_id": 1})
    post_json(student_client, "/api/chat", {"message": "друге", "topic_id": 1})
    post_json(student_client, "/api/chat", {"message": "інший курс", "topic_id": 2})
    assert [h["user_message"] for h in seen[1]] == ["перше"]
    assert seen[2] == []


# ---------- ai_tutor ----------
# WP7b (SDD-7): _parse повертає dict | None, очищення полів response/2 — у _sanitize.

def test_parse_valid_json_sanitises_fields():
    data = ai_tutor._parse(json.dumps({
        "reply": "  Привіт  ", "used_evidence": [" task ", "code:L1", 5], "explanation": " Бо так ",
        "hint_level": "2", "confidence": 55,
    }))
    assert ai_tutor._sanitize(data) == {"reply": "Привіт", "used_evidence": ["task", "code:L1", "5"],
                                        "explanation": "Бо так", "hint_level": 2, "confidence": 55}


@pytest.mark.parametrize("raw,expected", [(150, 100), (-5, 0), ("42", 42), (42.9, 42),
                                          ("abc", None), (None, None)])
def test_parse_confidence_clamped(raw, expected):
    out = ai_tutor._sanitize({"reply": "r", "hint_level": 1, "confidence": raw})
    assert out["confidence"] == expected


def test_parse_missing_fields_get_defaults():
    assert ai_tutor._sanitize({"reply": " r ", "hint_level": 1}) == {
        "reply": "r", "used_evidence": [], "explanation": "", "hint_level": 1, "confidence": None}
    assert ai_tutor._sanitize({}) is None                                  # порожня відповідь
    assert ai_tutor._sanitize({"reply": "r"}) is None                      # без рівня підказки
    assert ai_tutor._sanitize({"reply": "r", "hint_level": True}) is None


@pytest.mark.parametrize("bad", ["не json", "", None, "{oops"])
def test_parse_invalid_json_returns_fallback(bad):
    assert ai_tutor._parse(bad) is None


# test_parse_non_object_json_raises — переписано у WP1 (SDD-7): див. test_security.py::test_parse_non_object_json_returns_fallback


def test_ask_tutor_without_key_returns_fallback():
    packet = ai_tutor.build_packet(task={"title": "Т", "statement": "У"}, concept=None, mastery=None, check=None,
                                   diagnoses=[], hints=[{"level": 1, "text": "Підказка."}], examples=[],
                                   code="", output="", allowed_level=1)
    ctx = {"reference_solution": None, "hidden_expected": [], "known_names": []}
    assert ai_tutor.ask_tutor("q", packet, [], ctx) == ai_tutor.rule_reply(packet, "llm_disabled", first=True)


def test_fallback_structure():
    fb = ai_tutor.rule_reply({"schema": "packet/1", "allowed_hint_level": 1, "evidence": []}, "llm_disabled")
    assert TUTOR_FIELDS <= set(fb)
    assert fb["schema"] == "tutor/2" and fb["source"] == "rules" and fb["confidence"] is None
    assert fb["fallback_reason"] == "llm_disabled" and fb["model"] is None


def test_get_client_is_blocked_in_tests():
    with pytest.raises(AssertionError):
        ai_tutor._get_client()


# ---------- Адмін ----------

def test_admin_cannot_delete_self(admin_client):
    admin_id = user_id("admin")
    resp = post_form(admin_client, f"/admin/users/{admin_id}/delete")
    assert resp.status_code == 302 and resp.headers["Location"] == "/admin"
    assert db.get_user(admin_id) is not None
    assert "Не можна видалити власний акаунт." in admin_client.get("/admin").get_data(as_text=True)


def test_admin_can_delete_other_user(admin_client):
    sid = user_id("student")
    post_form(admin_client, f"/admin/users/{sid}/delete")
    assert db.get_user(sid) is None


def test_admin_cannot_change_own_role(admin_client):
    admin_id = user_id("admin")
    resp = post_form(admin_client, f"/admin/users/{admin_id}/edit",
                     {"username": "admin", "role": "student"})
    assert resp.status_code == 302 and resp.headers["Location"] == "/admin"
    assert db.get_user(admin_id)["role"] == "admin"
    assert admin_client.get("/admin").status_code == 200  # доступ не втрачено


def test_admin_can_change_other_users_role(admin_client):
    sid = user_id("student")
    post_form(admin_client, f"/admin/users/{sid}/edit", {"username": "student", "role": "teacher"})
    assert db.get_user(sid)["role"] == "teacher"


# test_admin_post_has_no_csrf_protection — переписано у WP1 (SDD-7): див. test_security.py::test_post_form_without_csrf_is_rejected


# ---------- БД ----------

def test_init_db_is_idempotent(temp_db):
    def counts():
        return {t: rows(f"SELECT COUNT(*) AS n FROM {t}")[0]["n"]
                for t in ("classes", "users", "topics", "tasks")}

    before = counts()
    assert before == {"classes": 2, "users": 3, "topics": 5, "tasks": 12}
    db.init_db()
    db.init_db()
    assert counts() == before


# test_init_db_does_not_reseed_deleted_task — переписано у WP2a (SDD-7): курси й завдання зі змісту повертаються
# (файл змісту — джерело істини), а завдання вчителя лишаються: див. test_content.py::test_sync_restores_deleted_content_task
# і test_content.py::test_sync_keeps_teacher_tasks


def test_get_db_reads_db_path_at_call_time(tmp_path, monkeypatch):
    path = tmp_path / "other.db"
    monkeypatch.setattr(db, "DB_PATH", str(path))
    conn = db.get_db()
    conn.close()
    assert path.exists()
    assert isinstance(conn, sqlite3.Connection)


def test_default_db_path_is_next_to_db_module():
    default = os.path.join(os.path.dirname(os.path.abspath(db.__file__)), "ins.db")
    out = subprocess.run(
        [sys.executable, "-c", "import db; print(db.DB_PATH)"],
        cwd=os.path.dirname(os.path.abspath(db.__file__)),
        env={k: v for k, v in os.environ.items() if k != "INS_DB_PATH"},
        capture_output=True, text=True, check=True,
    )
    assert out.stdout.strip() == default


def test_import_app_does_not_create_database(tmp_path):
    # Імпорт app не повинен створювати БД (init_db() — лише в __main__ та CLI).
    target = tmp_path / "import-check.db"
    env = dict(os.environ, INS_DB_PATH=str(target))
    project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    subprocess.run([sys.executable, "-c", "import app"], cwd=project_dir, env=env, check=True)
    assert not target.exists()


def test_init_db_cli_command_creates_database(tmp_path):
    target = tmp_path / "cli.db"
    env = dict(os.environ, INS_DB_PATH=str(target), PYTHONUTF8="1")
    project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    subprocess.run([sys.executable, "-m", "flask", "--app", "app", "init-db"],
                   cwd=project_dir, env=env, check=True, capture_output=True)
    assert target.exists()
    con = sqlite3.connect(target)
    assert con.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 3
    con.close()
