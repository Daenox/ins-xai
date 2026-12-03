"""WP2a: журнал спроб (attempts) і новий контракт /api/check (SDD-5 WP2a)."""
import json

import pytest

import app as app_module
import db
import misconceptions
from conftest import login, post_form, post_json

CODE = 'print("Привіт, світ!")\n'


def rows(sql, params=()):
    with db.get_db() as conn:
        return conn.execute(sql, params).fetchall()


def user_id(username):
    return db.get_user_by_username(username)["id"]


def task_by_title(title):
    return rows("SELECT * FROM tasks WHERE title = ?", (title,))[0]


def res(output="", ok=True, error="", timeout=False):
    return {"ok": ok, "output": output, "error": error, "timeout": timeout}


def check(client, task, results, code=CODE):
    return post_json(client, "/api/check", {"task_id": task["id"], "code": code, "results": results})


def attempts():
    return rows("SELECT * FROM attempts ORDER BY id")


# ---------- Журнал спроб ----------

def test_check_logs_attempt_with_code_and_results(student_client):
    task = task_by_title("Привіт, світе")
    body = check(student_client, task, [res("Привіт, світ!\n")]).get_json()
    assert body["passed"] is True
    row = attempts()[0]
    assert body["attempt_id"] == row["id"]
    assert (row["user_id"], row["task_id"]) == (user_id("student"), task["id"])
    assert row["code"] == CODE
    assert row["code_sha256"] == db.code_hash(CODE)
    assert (row["passed"], row["origin"]) == (1, "check")
    assert json.loads(row["results_json"]) == [res("Привіт, світ!\n")]

    # невдала спроба теж потрапляє до журналу
    failed = check(student_client, task, [res("інше", error="ой")], code="print(1)").get_json()
    assert failed["passed"] is False
    last = attempts()[-1]
    assert (last["passed"], last["id"]) == (0, failed["attempt_id"])
    assert len(attempts()) == 2


def test_attempt_stores_truncated_outputs(student_client):
    task = task_by_title("Привіт, світе")
    check(student_client, task, [res("о" * 3000, error="е" * 3500)])
    stored = json.loads(attempts()[0]["results_json"])[0]
    assert len(stored["output"]) == db.MAX_STORED_OUTPUT == 2000
    assert len(stored["error"]) == 2000


def test_check_diagnoses_the_stored_truncated_results(student_client):
    """R1-025 (F3 для E4): /api/check діагностує ті самі обрізані до MAX_STORED_OUTPUT виводи, що зберігаються, тож
    відтворення (перегляд учителя, тьютор) дає той самий діагноз, який бачив учень. Вердикт -- за повним виводом."""
    task = task_by_title("Привіт, світе")
    frame = '  File "<exec>", line 2, in f\n    return f(n + 1)\n'
    error = ("Traceback (most recent call last):\n" + frame * 40
             + "RecursionError: maximum recursion depth exceeded")
    assert len(error) > db.MAX_STORED_OUTPUT
    results = [res("", ok=False, error=error)]
    code = "def f(n):\n    return f(n + 1)\nf(0)\n"
    # без обрізання діагноз інший (назва винятку стоїть наприкінці трасування) -- тест справді перевіряє обрізання
    tests = db.task_tests(task)
    full = app_module.diagnoses_for(app_module.make_submission(task, tests, code, results))
    cut = app_module.diagnoses_for(app_module.make_submission(task, tests, code, db.stored_results(results)))
    assert json.loads(json.dumps(full)) != json.loads(json.dumps(cut))
    body = check(student_client, task, results, code=code).get_json()
    assert body["passed"] is False
    shown = body["explanations"]["e4"]["record"]["diagnoses"]
    replay = app_module.attempt_diagnoses(attempts()[-1], task)
    assert shown == json.loads(json.dumps(replay)) == json.loads(json.dumps(cut))


def test_stored_results_is_the_single_truncation():
    results = [res("о" * 2500, error="е" * 10), res("ok")]
    stored = db.stored_results(results)
    assert [len(r["output"]) for r in stored] == [db.MAX_STORED_OUTPUT, 2]
    assert stored[0]["error"] == "е" * 10 and set(stored[0]) == {"ok", "output", "error", "timeout"}
    assert results[0]["output"] == "о" * 2500                       # вхід не змінюється


def test_code_hash_ignores_trailing_whitespace():
    assert db.code_hash("a  \nb\t\n\n\n") == db.code_hash("a\nb")
    assert db.code_hash("a\nb") != db.code_hash("a\n b")
    assert len(db.code_hash("")) == 64


def test_list_attempts_has_concept_and_is_chronological(student_client):
    t1, t2 = task_by_title("Привіт, світе"), task_by_title("Від 1 до 5")
    check(student_client, t1, [res("Привіт, світ!")])
    check(student_client, t2, [res("1\n2")])
    check(student_client, t1, [res("Привіт, світ!")])
    own = db.list_attempts(user_id("student"))
    assert [a["task_id"] for a in own] == [t1["id"], t2["id"], t1["id"]]
    assert [a["concept_id"] for a in own] == ["output-and-vars", "for-range", "output-and-vars"]
    by_user = db.list_attempts_for([user_id("student"), user_id("teacher")])
    assert len(by_user[user_id("student")]) == 3 and by_user[user_id("teacher")] == []


def test_done_tasks_derived_from_attempts(student_client):
    # Замінює baseline test_check_is_idempotent_in_task_done
    task = task_by_title("Привіт, світе")
    check(student_client, task, [res("Привіт, світ!")])
    check(student_client, task, [res("Привіт, світ!")])
    assert len(attempts()) == 2
    assert db.done_task_ids(user_id("student")) == {task["id"]}
    assert rows("SELECT * FROM task_done") == []        # стара таблиця більше не пишеться


def test_failed_attempts_do_not_complete_a_task(student_client):
    task = task_by_title("Привіт, світе")
    check(student_client, task, [res("інше")])
    assert db.done_task_ids(user_id("student")) == set()


def test_progress_derived_from_attempts(temp_db):
    sid = user_id("student")
    first, second = task_by_title("Привіт, світе"), task_by_title("Сума змінних")
    db.add_attempt(sid, first["id"], "", [res("x")], False)
    assert db.get_progress(sid)[0]["done"] == 0
    db.add_attempt(sid, first["id"], "", [res("x")], True)
    db.add_attempt(sid, first["id"], "", [res("x")], True)
    db.add_attempt(sid, second["id"], "", [res("x")], True)
    topic = db.get_progress(sid)[0]
    assert (topic["done"], topic["total"], topic["score"]) == (2, 3, 67)
    assert db.progress_table([sid]) == {sid: {first["topic_id"]: 67}}
    assert db.progress_table([]) == {}
    assert db.stats()["tasks_done"] == 2               # різні пари (учень, завдання)


def test_check_response_progress_counts_attempts(student_client):
    task = task_by_title("Привіт, світе")
    body = check(student_client, task, [res("Привіт, світ!")]).get_json()
    assert (body["progress"]["done"], body["progress"]["total"]) == (1, 3)


def test_legacy_task_done_migrated_once(temp_db):
    sid = user_id("student")
    t1, t2 = task_by_title("Привіт, світе"), task_by_title("Факторіал")
    with db.get_db() as conn:
        conn.execute("INSERT INTO task_done (user_id, task_id, done_at) VALUES (?, ?, '2026-01-02 03:04:05')",
                     (sid, t1["id"]))
        conn.execute("INSERT INTO task_done (user_id, task_id) VALUES (?, ?)", (sid, t2["id"]))
    assert attempts() == []
    db.init_db()
    legacy = attempts()
    assert len(legacy) == 2
    assert {a["task_id"] for a in legacy} == {t1["id"], t2["id"]}
    assert all((a["origin"], a["passed"], a["code"]) == ("legacy", 1, "") for a in legacy)
    assert [a["created_at"] for a in legacy if a["task_id"] == t1["id"]] == ["2026-01-02 03:04:05"]
    assert db.done_task_ids(sid) == {t1["id"], t2["id"]}   # зараховано як виконані
    db.init_db()
    assert len(attempts()) == 2                            # другий запуск нічого не додає


def test_legacy_migration_skipped_when_attempts_exist(temp_db):
    sid = user_id("student")
    task = task_by_title("Привіт, світе")
    db.add_attempt(sid, task["id"], "", [res("x")], False)
    with db.get_db() as conn:
        conn.execute("INSERT INTO task_done (user_id, task_id) VALUES (?, ?)", (sid, task["id"]))
    db.init_db()
    assert [a["origin"] for a in attempts()] == ["check"]


# ---------- Контракт /api/check ----------

def test_check_rejects_wrong_number_of_results(student_client):
    task = task_by_title("Парне чи непарне")                  # у фікстурі 2 тести
    assert len(db.task_tests(task)) == 2
    for results in ([res("парне")], [], [res("парне")] * 3, "не список", None, {"ok": True}):
        resp = check(student_client, task, results)
        assert resp.status_code == 400, results
        assert resp.get_json() == {"error": "Неповні результати перевірки."}
    assert attempts() == []


@pytest.mark.parametrize("bad", [
    {"ok": "true"}, {"ok": 1}, {"ok": None}, {"timeout": "false"}, {"timeout": 0},
    {"output": 5}, {"output": None}, {"error": ["x"]}, {"error": None},
    {"output": "x" * 4001}, {"error": "x" * 4001},
])
def test_check_rejects_non_boolean_ok_in_results(student_client, bad):
    task = task_by_title("Привіт, світе")
    resp = check(student_client, task, [dict(res("Привіт, світ!"), **bad)])
    assert resp.status_code == 400
    assert "error" in resp.get_json()
    assert attempts() == []


@pytest.mark.parametrize("missing", ["ok", "output", "error", "timeout"])
def test_check_rejects_result_with_missing_field(student_client, missing):
    task = task_by_title("Привіт, світе")
    result = res("Привіт, світ!")
    del result[missing]
    assert check(student_client, task, [result]).status_code == 400


def test_check_rejects_non_object_result(student_client):
    task = task_by_title("Привіт, світе")
    assert check(student_client, task, ["Привіт, світ!"]).status_code == 400


@pytest.mark.parametrize("code", [None, 5, ["x"], "я" * 4001])
def test_check_rejects_bad_code(student_client, code):
    task = task_by_title("Привіт, світе")
    resp = check(student_client, task, [res("Привіт, світ!")], code=code)
    assert resp.status_code == 400
    assert resp.get_json() == {"error": "Код задовгий або має неправильний формат."}
    assert attempts() == []


def test_check_accepts_code_of_exactly_max_length(student_client):
    task = task_by_title("Привіт, світе")
    assert check(student_client, task, [res("Привіт, світ!")], code="#" * 4000).status_code == 200


def test_check_requires_all_tests_to_pass(student_client):
    task = task_by_title("Парне чи непарне")
    assert check(student_client, task, [res("парне"), res("непарне")]).get_json()["passed"] is True
    # жорстко закодований вивід першого тесту не проходить прихований
    cheat = check(student_client, task, [res("парне"), res("парне")]).get_json()
    assert cheat["passed"] is False and cheat["message"].startswith("❌ Вивід не збігається")
    # помилка або тайм-аут в одному з тестів
    assert check(student_client, task, [res("парне"), res("", ok=False, error="E")]).get_json()["passed"] is False
    timeout = check(student_client, task, [res("парне"), res("непарне", timeout=True)]).get_json()
    assert timeout["passed"] is False and timeout["message"].startswith("❌ Програма завершилася з помилкою")


def test_check_unknown_task_is_404_without_attempt(student_client):
    resp = post_json(student_client, "/api/check", {"task_id": 99999, "code": "", "results": []})
    assert resp.status_code == 404
    assert attempts() == []


def test_expected_output_never_sent_to_client(student_client):
    task = task_by_title("Парне чи непарне")
    tests = [{"stdin": "VIS-IN-111", "expected": "VIS-OUT-222", "visible": True},
             {"stdin": "HID-IN-333", "expected": "HID-OUT-444", "visible": False}]
    with db.get_db() as conn:
        conn.execute("UPDATE tasks SET tests_json = ?, reference_solution = 'REF-SOL-555' WHERE id = ?",
                     (json.dumps(tests), task["id"]))
    page = student_client.get(f"/course/{task['topic_id']}?task={task['id']}").get_data(as_text=True)
    assert "VIS-OUT-222" in page and "VIS-IN-111" in page          # видимий приклад показано
    assert "HID-OUT-444" not in page                                # прихований очікуваний вивід — ні
    assert "HID-IN-333" in page                                     # але браузеру потрібен вхід, щоб запустити тест
    assert "REF-SOL-555" not in page
    # відповідь на невдалу спробу не містить ні очікуваного виводу, ні розв'язку
    failed = check(student_client, task, [res("1"), res("2")]).get_data(as_text=True)
    assert "HID-OUT-444" not in failed and "VIS-OUT-222" not in failed and "REF-SOL-555" not in failed


def test_teacher_task_has_single_hidden_test(temp_db):
    topic = db.list_topics()[0]
    db.add_task(topic["id"], "Своє", "умова", "", "42")
    task = task_by_title("Своє")
    assert db.task_tests(task) == [{"stdin": "", "expected": "42", "visible": False}]
    assert db.task_hints(task) == []
    assert task["concept_id"] is None and task["slug"] is None


def test_teacher_task_check_flow(student_client):
    topic = db.list_topics()[0]
    db.add_task(topic["id"], "Своє", "умова", "", "42")
    task = task_by_title("Своє")
    assert check(student_client, task, [res("42")]).get_json()["passed"] is True
    assert check(student_client, task, [res("42"), res("42")]).status_code == 400
    # завдання вчителя в журналі є, але поза моделлю (concept_id = NULL)
    assert db.list_attempts(user_id("student"))[0]["concept_id"] is None


def test_task_tests_and_hints_for_content_task(temp_db):
    task = task_by_title("Найбільше з трьох")
    tests = db.task_tests(task)
    assert [t["visible"] for t in tests] == [True, False, False]
    assert all(t["stdin"] for t in tests)
    assert [h["level"] for h in db.task_hints(task)] == [1, 2]


def test_verdict_and_diff_use_same_normalisation(student_client):
    # Вердикт збігається з класом відмінності E4: passed <=> classify_output_diff == "equal"
    assert not hasattr(app_module, "normalize")
    task = task_by_title("Привіт, світе")
    expected = "Привіт, світ!"
    for actual in ("Привіт, світ!", "Привіт, світ!  \n\n", "  Привіт, світ!\n", "привіт, світ!",
                   "Привіт,  світ!", "Привіт, світ!\nще", "", "Привіт, світ"):
        passed = check(student_client, task, [res(actual)]).get_json()["passed"]
        assert passed == (misconceptions.classify_output_diff(actual, expected)[0] == "equal"), repr(actual)
    task = task_by_title("Сума змінних")
    for actual in ("12", "12\n", "12.0", " 12 "):
        passed = check(student_client, task, [res(actual)]).get_json()["passed"]
        assert passed == (misconceptions.classify_output_diff(actual, "12")[0] == "equal"), repr(actual)


def test_attempts_are_deleted_with_user(admin_client):
    sid = user_id("student")
    db.add_attempt(sid, task_by_title("Привіт, світе")["id"], "", [res("x")], True)
    post_form(admin_client, f"/admin/users/{sid}/delete")
    assert attempts() == []


def test_teacher_progress_table_uses_attempts(client):
    sid = user_id("student")
    task = task_by_title("Привіт, світе")
    db.add_attempt(sid, task["id"], "", [res("x")], True)
    login(client, "teacher")
    page = client.get("/teacher").get_data(as_text=True)
    assert "33%" in page


def test_submission_carries_test_inputs_for_boundary_detector():
    # WP5b: M-BOUND-01 порівнює вхідні числа тесту зі сталими в умовах; вхідні дані беруться з тестів завдання
    task = {"id": 1, "concept_id": "if-else"}
    tests = [{"stdin": "130", "expected": "можна", "visible": True},
             {"stdin": "120", "expected": "можна", "visible": False}]
    results = [{"ok": True, "output": "можна", "error": "", "timeout": False},
               {"ok": True, "output": "не можна", "error": "", "timeout": False}]
    code = "h = int(input())\nif h > 120:\n    print('можна')\nelse:\n    print('не можна')"
    sub = app_module.make_submission(task, tests, code, results)
    assert sub.stdins == ("130", "120")
    catalogue = {"M-BOUND-01": app_module.CATALOGUE["M-BOUND-01"]}
    assert [d.rule_id for d in misconceptions.diagnose(sub, {**catalogue, "M-BOUND-01": {
        **catalogue["M-BOUND-01"], "concepts": []}})] == ["M-BOUND-01"]
