"""Прозорість і нагляд (WP8): сповіщення про ШІ, «Як працює ШІ» (E0) з живої конфігурації, призначення завдань
учителем (R-T), CSV-експорт і ліміт запитів до чату."""
import csv
import html
import io
import json
import re

import pytest

import ai_tutor
import app as app_module
import db
import explain
import selector
import student_model as sm
from conftest import TEST_CSRF, login, post_form, post_json


# ---------- допоміжне ----------

def rows(sql, params=()):
    with db.get_db() as conn:
        return conn.execute(sql, params).fetchall()


def user_id(username):
    return db.get_user_by_username(username)["id"]


def class_id(name):
    return rows("SELECT id FROM classes WHERE name = ?", (name,))[0]["id"]


def task_by_title(title):
    return rows("SELECT * FROM tasks WHERE title = ?", (title,))[0]


def unack(username):
    with db.get_db() as conn:
        conn.execute("UPDATE users SET ai_notice_ack_at = NULL WHERE username = ?", (username,))


def visible_text(page):
    page = re.sub(r"<script\b.*?</script>", " ", page, flags=re.S)
    page = re.sub(r"<style\b.*?</style>", " ", page, flags=re.S)
    page = re.sub(r"<[^>]+>", " ", page)
    return re.sub(r"\s+", " ", html.unescape(page))


def about_page(client):
    resp = client.get("/about-ai")
    assert resp.status_code == 200
    return visible_text(resp.get_data(as_text=True))


def solve(client, title, output):
    task = task_by_title(title)
    resp = post_json(client, "/api/check", {"task_id": task["id"], "code": "print(1)",
                                            "results": [{"ok": True, "output": output, "error": "", "timeout": False}]})
    assert resp.status_code == 200, resp.get_json()
    return resp.get_json()


@pytest.fixture
def two_teachers(temp_db):
    """9-А — у teacher (учень student), 9-Б — у teacher2 (учень pupil_bravo)."""
    db.create_user("teacher2", "teacher2pass", "teacher")
    db.set_class_teacher(class_id("9-Б"), user_id("teacher2"))
    db.create_user("pupil_bravo", "pupilpass2", "student", class_id("9-Б"))


# ---------- сповіщення про ШІ ----------

def test_first_login_redirects_to_ai_notice(client):
    for username, page in (("student", "/student"), ("teacher", "/teacher"), ("admin", "/admin")):
        unack(username)
        login(client, username, ack=False)
        resp = client.get(page)
        assert resp.status_code == 302 and resp.headers["Location"].endswith("/ai-notice"), username
        client.post("/logout", data={"csrf_token": TEST_CSRF})
    login(client, "student", ack=False)
    # сповіщення, публічна сторінка й вихід не блокуються; API відповідає JSON-помилкою
    assert client.get("/ai-notice").status_code == 200
    assert client.get("/about-ai").status_code == 200
    assert post_json(client, "/api/chat", {"message": "привіт"}).status_code == 403
    body = client.get("/ai-notice").get_data(as_text=True)
    assert "Зрозуміло" in body and "/about-ai" in body
    assert post_form(client, "/logout").status_code == 302


def test_ack_sets_timestamp_and_unblocks(client):
    unack("student")
    login(client, "student", ack=False)
    assert db.get_user_by_username("student")["ai_notice_ack_at"] is None
    assert client.post("/ai-notice/ack").status_code == 400            # без CSRF-токена
    assert client.get("/student").status_code == 302
    resp = post_form(client, "/ai-notice/ack")
    assert resp.status_code == 302
    assert db.get_user_by_username("student")["ai_notice_ack_at"]
    assert client.get("/student").status_code == 200


def test_ai_notice_text_is_short_and_follows_vocabulary(client):
    for enabled in (True, False):
        sentences = explain.ai_notice({"llm_enabled": enabled})
        assert 1 <= len(sentences) <= 5
        text = " ".join(sentences)
        assert not any(stem in text.casefold() for stem in explain.FORBIDDEN_STEMS)
    assert "вимкнено" in " ".join(explain.ai_notice({"llm_enabled": False}))
    assert "вимкнено" not in " ".join(explain.ai_notice({"llm_enabled": True}))


# ---------- /about-ai (E0) ----------

def test_about_ai_public_without_login(client):
    resp = client.get("/about-ai")
    assert resp.status_code == 200
    text = visible_text(resp.get_data(as_text=True))
    assert "Що це за система" in text and "Твої дані" in text and "Чого система не знає" in text
    assert "Як працює ШІ" in text                                    # посилання в навігації й підвалі
    # публічна сторінка не містить персональних даних
    assert "student123" not in resp.get_data(as_text=True)


def test_about_ai_renders_live_threshold(client, monkeypatch):
    assert "0,95" in about_page(client)
    monkeypatch.setattr(sm, "MASTERY_THRESHOLD", 0.9)
    text = about_page(client)
    assert "0,90" in text and "0,95" not in text
    # рівень учня числа не містить
    pupil = " ".join(p for s in explain.about_ai(app_module.live_config(), "student") for p in s["paragraphs"])
    assert "0,9" not in pupil


def test_about_ai_renders_live_k_tries(client, monkeypatch):
    assert "не більше ніж за 3 спроби" in about_page(client)
    monkeypatch.setattr(sm, "K_TRIES", 4)
    assert "не більше ніж за 4 спроби" in about_page(client)
    monkeypatch.setattr(sm, "K_TRIES", 5)
    assert "не більше ніж за 5 спроб," in about_page(client)
    monkeypatch.setattr(sm, "ALMOST_K", 2)
    assert "ALMOST_K = 2" in about_page(client)


def test_about_ai_shows_llm_disabled_without_models(client, monkeypatch):
    assert "ШІ-тьютор вимкнено: працює тьютор на правилах" in about_page(client)
    # ключ без моделей — теж вимкнено; ключ і моделі — увімкнено, а ідентифікатори моделей бачить лише вчительський рівень
    monkeypatch.setenv("GEMINI_API_KEY", "xxx-test-key")
    assert "ШІ-тьютор вимкнено" in about_page(client)
    monkeypatch.setenv("GEMINI_MODELS", "test-model-a,test-model-b")
    text = about_page(client)
    assert "ШІ-тьютор вимкнено" not in text
    assert "test-model-a" in text and "test-model-b" in text
    pupil = json.dumps(explain.about_ai(app_module.live_config(), "student"), ensure_ascii=False)
    assert "test-model-a" not in pupil
    assert "xxx-test-key" not in text                                # ключ не показується ніколи


def test_about_ai_lists_rules_and_catalogue(client, monkeypatch):
    text = about_page(client)
    for rule_id, _ in selector.RULES:
        assert rule_id in text
    for entry in app_module.CATALOGUE.values():
        assert entry["title"] in text
    for entry in app_module.CATALOGUE.values():
        for source in entry.get("sources") or ():
            assert source in text                                     # джерела — на рівні вчителя
    monkeypatch.setattr(selector, "STUCK_N", 7)
    assert "сягає 7" in about_page(client)
    # учнівський рівень: кожне правило має короткий текст, а список збігається з живим переліком
    sections = {s["id"]: s for s in explain.about_ai(app_module.live_config(), "student")}
    assert len(sections["selection"]["items"]) == len(selector.RULES)


def test_about_ai_lists_never_sent_fields(client, monkeypatch):
    text = about_page(client)
    for field in ai_tutor.NEVER_SENT + ai_tutor.PACKET_FIELDS:
        assert field in text
    monkeypatch.setattr(ai_tutor, "NEVER_SENT", ("тестове-поле-ніколи",))
    monkeypatch.setattr(ai_tutor, "PACKET_FIELDS", ("тестове-поле-надсилається",))
    text = about_page(client)
    assert "тестове-поле-ніколи" in text and "тестове-поле-надсилається" in text
    assert "еталонний розв’язок" not in text


def test_about_ai_states_e5_not_guaranteed(client):
    sections = {s["id"]: s for s in explain.about_ai(app_module.live_config(), "student")}
    ai = " ".join(sections["tutor"]["paragraphs"] + sections["tutor"]["items"])
    assert "може не збігатися з тим, як він справді дійшов відповіді" in ai
    assert "система обчислює сама" in ai
    assert "може не збігатися з тим, як він справді дійшов відповіді" in about_page(client)


def test_about_ai_pupil_texts_within_limits(client, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "xxx-test-key")
    monkeypatch.setenv("GEMINI_MODELS", "test-model-a")
    bad = sm.BKTParams(p_l0=0.05, p_t=sm.DEFAULT_PARAMS.p_t, p_g=sm.DEFAULT_PARAMS.p_g, p_s=sm.DEFAULT_PARAMS.p_s)
    for params in (sm.DEFAULT_PARAMS, bad):                 # інваріанти виконано і порушено
        monkeypatch.setattr(sm, "DEFAULT_PARAMS", params)
        for enabled_models in ("", "test-model-a"):
            monkeypatch.setenv("GEMINI_MODELS", enabled_models)
            for section in explain.about_ai(app_module.live_config(), "student"):
                texts = section["paragraphs"] + section["items"]
                for lst in section["lists"]:                  # поля пакета й поля, що ніколи не надсилаються
                    texts += [lst["title"], *lst["items"]]
                for text in texts:
                    assert explain.check_student_text(text) == [], (section["id"], text)


def test_e0_statements_backed_by_invariants(client, monkeypatch):
    config = app_module.live_config()
    pupil = {s["id"]: s for s in explain.about_ai(config, "student")}
    mastery = " ".join(pupil["mastery"]["paragraphs"])
    claim = "Розв’язані завдання підвищують оцінку теми, нерозв’язані — знижують."
    assert claim in mastery
    # (1) C-2/C-4: правильна відповідь підвищує оцінку, неправильна — знижує на всьому шляху від P(L0)
    p = sm.DEFAULT_PARAMS
    for m in [p.p_l0 + i * (1 - p.p_l0) / 50 for i in range(50)]:
        assert sm.update(m, True, p) > m
        assert sm.update(m, False, p) < m
    # (2) твердження не з’являється, якщо інваріант порушено (P(L0) нижче нерухомої точки L*)
    bad = sm.BKTParams(p_l0=0.05, p_t=p.p_t, p_g=p.p_g, p_s=p.p_s)
    assert sm.update(bad.p_l0, False, bad) > bad.p_l0
    with monkeypatch.context() as mp:
        mp.setattr(sm, "DEFAULT_PARAMS", bad)
        broken = {s["id"]: s for s in explain.about_ai(app_module.live_config(), "student")}
        assert claim not in " ".join(broken["mastery"]["paragraphs"])
        assert "Увага" in " ".join(broken["mastery"]["paragraphs"])
        assert claim not in about_page(client)
    # (3) «враховується один раз»: через K_TRIES невдалих різних спроб завдання вирішене, далі спроби не рахуються
    attempts = [sm.AttemptIn(id=i, task_id=1, concept_id="c", passed=False, code_sha256=f"h{i}", origin="check")
                for i in range(1, 12)]
    n = next(i for i in range(1, 12) if sm.task_status(attempts[:i]) == {1: "failed_out"})
    assert n == config["k_tries"]
    _, roles = sm.observations(attempts)
    assert [r.role for r in roles[n:]] == ["after_resolved"] * (len(roles) - n)
    solved = attempts[:n - 1] + [sm.AttemptIn(id=n, task_id=1, concept_id="c", passed=True, code_sha256="ok",
                                              origin="check")]
    assert sm.task_status(solved) == {1: "solved"}
    twice = [sm.AttemptIn(id=i, task_id=1, concept_id="c", passed=False, code_sha256="same", origin="check")
             for i in (1, 2)]
    assert [r.role for r in sm.observations(twice)[1]] == ["try", "duplicate"]        # «повтор того самого коду»
    forms = explain.plural_uk(n, ("спробу", "спроби", "спроб"))
    assert f"не більше ніж за {n} {forms}" in " ".join(pupil["attempts"]["paragraphs"])
    # (4) «правила по черзі»: селектор перевіряє правила саме в тому порядку, у якому їх показано учневі
    decision = app_module.build_state(user_id("student"))["records"]["decision"]
    checked = [c["rule_id"] for c in decision["rules_checked"]]
    shown = [s for s in pupil["selection"]["items"]]
    assert checked and checked == [r[0] for r in selector.RULES][:len(checked)]
    assert shown == [selector.PUPIL_RULES[r[0]].replace("{stuck_n}", str(selector.STUCK_N)) for r in selector.RULES]
    assert decision["rule_id"] == checked[-1]                   # спрацювало останнє перевірене правило
    # (5) «можна відкрити будь-яке завдання»: сторінка курсу відкриває саме заблоковане завдання, а не рекомендоване
    login(client, "student")
    last = task_by_title("Факторіал")
    assert decision["task_id"] != last["id"]
    page = client.get(f"/course/{last['topic_id']}?task={last['id']}").get_data(as_text=True)
    assert f'"id": {last["id"]}' in page and "Факторіал" in visible_text(page)
    # (6) «ніколи не надсилається»: у пакеті немає імені, еталонного розв’язку й відповідей прихованих тестів
    task = db.get_task(task_by_title("Привіт, світе")["id"])
    packet, ctx = app_module.tutor_inputs(db.get_user_by_username("student"), task, "print(1)", "1")
    raw = json.dumps(packet, ensure_ascii=False)
    assert "student" not in raw.replace("student_text", "")
    assert task["reference_solution"] and task["reference_solution"] not in raw
    assert all(h not in raw for h in ctx["hidden_expected"] if len(h) > 3)
    # (7) учнівський рівень не містить заборонених слів і чисел із десятковою комою
    whole = " ".join(t for s in pupil.values() for t in s["paragraphs"] + s["items"]).casefold()
    assert not any(stem in whole for stem in explain.FORBIDDEN_STEMS)


def test_config_hash_shown_and_in_decision_record(client):
    expected = app_module.config_hash(app_module.live_config())
    assert re.fullmatch(r"[0-9a-f]{8}", expected)
    assert expected in about_page(client)
    login(client, "student")
    body = solve(client, "Привіт, світе", "Привіт, світ!\n")
    assert body["explanations"]["e2"]["record"]["config_hash"] == expected
    client.post("/logout", data={"csrf_token": TEST_CSRF})
    login(client, "teacher")
    page = visible_text(client.get(f"/teacher/student/{user_id('student')}").get_data(as_text=True))
    assert f"Хеш конфігурації: {expected}" in page


def test_config_hash_covers_decision_configuration_only(client, monkeypatch):
    # D27 (xai-design §8.3 (c)): хеш змінюють лише константи, від яких залежить запис рішення
    before = app_module.config_hash(app_module.live_config())
    for module, name, value in ((sm, "K_TRIES", 4), (sm, "MASTERY_THRESHOLD", 0.9), (sm, "ALMOST_K", 2),
                                (sm, "K_CAP", 40), (selector, "STUCK_N", 6),
                                (sm, "DEFAULT_PARAMS", sm.BKTParams(p_l0=0.25, p_t=0.1, p_g=0.2, p_s=0.1))):
        with monkeypatch.context() as mp:
            mp.setattr(module, name, value)
            assert app_module.config_hash(app_module.live_config()) != before, name
    with monkeypatch.context() as mp:
        mp.setitem(app_module.CATALOGUE["M-OUT-01"], "priority", 91)
        assert app_module.config_hash(app_module.live_config()) != before
    # налаштування розгортання показано на /about-ai, але не хешовано
    with monkeypatch.context() as mp:
        mp.setenv("GEMINI_MODELS", "test-model-a")
        mp.setenv("GEMINI_API_KEY", "test-key")
        mp.setattr(ai_tutor, "HISTORY_LIMIT", 3)
        mp.setattr(app_module, "MAX_CODE", 1234)
        mp.setattr(app_module, "CHAT_RATE", (2, 60))
        config = app_module.live_config()
        assert config["models"] == ["test-model-a"] and config["history_limit"] == 3
        assert app_module.config_hash(config) == before
    assert app_module.config_hash(app_module.live_config()) == before


def test_config_hash_unchanged_by_gemini_models(client, monkeypatch):
    monkeypatch.delenv("GEMINI_MODELS", raising=False)
    without = app_module.config_hash(app_module.live_config())
    monkeypatch.setenv("GEMINI_MODELS", "model-x,model-y")
    assert app_module.live_config()["models"] == ["model-x", "model-y"]
    assert app_module.config_hash(app_module.live_config()) == without


def test_nav_has_link_to_about_ai(client):
    assert 'href="/about-ai"' in client.get("/login").get_data(as_text=True)
    login(client, "student")
    assert 'href="/about-ai"' in client.get("/student").get_data(as_text=True)


# ---------- R-T: призначення вчителем ----------

def assign(client, student, title, note=""):
    return post_form(client, f"/teacher/student/{user_id(student)}/assign",
                     {"task_id": task_by_title(title)["id"], "note": note})


def test_override_first_and_explained(client):
    login(client, "teacher")
    before = app_module.build_state(user_id("student"))
    assert before["records"]["decision"]["rule_id"] == "R-2"
    resp = assign(client, "student", "Факторіал", "Спробуй на дозвіллі")
    assert resp.status_code == 302
    override = db.active_override(user_id("student"))
    assert override["task_id"] == task_by_title("Факторіал")["id"] and override["teacher_id"] == user_id("teacher")
    after = app_module.build_state(user_id("student"))
    decision = after["records"]["decision"]
    assert decision["rule_id"] == "R-T" and decision["task_id"] == override["task_id"]
    # призначення змінює рішення, але не оцінки
    assert {c: m["estimate"] for c, m in after["records"]["mastery"].items()} == \
           {c: m["estimate"] for c, m in before["records"]["mastery"].items()}
    # E2 для учня і вчителя
    client.post("/logout", data={"csrf_token": TEST_CSRF})
    login(client, "student")
    page = visible_text(client.get("/student").get_data(as_text=True))
    assert "Це завдання призначив учитель." in page and "Коментар учителя: Спробуй на дозвіллі" in page
    # учень розв’язує призначене завдання — призначення вичерпано, правило R-T більше не діє
    solve(client, "Факторіал", "120\n")
    assert app_module.build_state(user_id("student"))["records"]["decision"]["rule_id"] != "R-T"


def test_override_note_is_capped_and_replaces_previous(client):
    login(client, "teacher")
    assign(client, "student", "Факторіал", "x" * 201)
    assert db.active_override(user_id("student")) is None
    assign(client, "student", "Факторіал", "x" * 200)
    first = db.active_override(user_id("student"))
    assign(client, "student", "Пошук мінімуму", "")
    second = db.active_override(user_id("student"))
    assert second["id"] != first["id"] and second["task_id"] == task_by_title("Пошук мінімуму")["id"]
    old = rows("SELECT * FROM overrides WHERE id = ?", (first["id"],))[0]
    assert old["cancelled_at"] is not None                            # попереднє призначення зафіксовано як скасоване
    before = len(rows("SELECT id FROM overrides"))
    post_form(client, f"/teacher/student/{user_id('student')}/assign", {"task_id": 999999, "note": ""})
    assert len(rows("SELECT id FROM overrides")) == before                    # неіснуюче завдання не призначається


def test_override_scoped_to_teacher_classes(client, two_teachers):
    login(client, "teacher2", "teacher2pass")
    resp = assign(client, "student", "Факторіал")                       # учень 9-А — чужий
    assert resp.status_code == 404
    assert db.active_override(user_id("student")) is None
    assert assign(client, "pupil_bravo", "Факторіал").status_code == 302
    bravo = db.active_override(user_id("pupil_bravo"))
    assert bravo is not None
    # чужий учитель не може скасувати
    client.post("/logout", data={"csrf_token": TEST_CSRF})
    login(client, "teacher")
    assert post_form(client, f"/teacher/overrides/{bravo['id']}/cancel").status_code == 404
    assert db.active_override(user_id("pupil_bravo")) is not None
    # учень не може призначати
    client.post("/logout", data={"csrf_token": TEST_CSRF})
    login(client, "student")
    post_form(client, f"/teacher/student/{user_id('student')}/assign", {"task_id": task_by_title("Факторіал")["id"]})
    assert db.active_override(user_id("student")) is None
    # без CSRF-токена — відмова
    client.post("/logout", data={"csrf_token": TEST_CSRF})
    login(client, "teacher")
    assert client.post(f"/teacher/student/{user_id('student')}/assign",
                       data={"task_id": task_by_title("Факторіал")["id"]}).status_code == 400
    # адмін може призначати будь-кому
    client.post("/logout", data={"csrf_token": TEST_CSRF})
    login(client, "admin")
    assert assign(client, "pupil_bravo", "Пошук мінімуму").status_code == 302


def test_override_cancel_logged(client):
    login(client, "teacher")
    assign(client, "student", "Факторіал", "нотатка")
    override = db.active_override(user_id("student"))
    assert post_form(client, f"/teacher/overrides/{override['id']}/cancel").status_code == 302
    row = rows("SELECT * FROM overrides WHERE id = ?", (override["id"],))[0]
    assert row["cancelled_at"] is not None and row["cancelled_by"] == user_id("teacher")   # запис лишається в журналі
    assert db.active_override(user_id("student")) is None
    assert app_module.build_state(user_id("student"))["records"]["decision"]["rule_id"] != "R-T"
    page = visible_text(client.get(f"/teacher/student/{user_id('student')}").get_data(as_text=True))
    assert "Призначення завдань" in page and "скасовано" in page
    assert db.cancel_override(override["id"], user_id("teacher")) is False         # повторно не скасовується


def test_override_replay_uses_override_active_at_the_anchor(client):
    login(client, "student")
    first = solve(client, "Привіт, світе", "Привіт, світ!\n")["attempt_id"]
    ov = db.add_override(user_id("student"), task_by_title("Факторіал")["id"], user_id("teacher"), "")
    with db.get_db() as conn:                                          # призначення пізніше за першу спробу
        conn.execute("UPDATE attempts SET created_at = '2020-01-01 10:00:00' WHERE id = ?", (first,))
        conn.execute("UPDATE overrides SET created_at = '2020-01-01 11:00:00' WHERE id = ?", (ov,))
    assert app_module.build_state(user_id("student"), first)["records"]["decision"]["rule_id"] != "R-T"
    assert app_module.build_state(user_id("student"))["records"]["decision"]["rule_id"] == "R-T"


# ---------- CSV-експорт ----------

def parse_csv(response):
    text = response.get_data(as_text=True).lstrip(chr(0xFEFF))
    return list(csv.reader(io.StringIO(text), delimiter=";"))


def test_csv_export_scoped(client, two_teachers):
    login(client, "student")
    post_json(client, "/api/check", {"task_id": task_by_title("Привіт, світе")["id"], "code": "SECRET_CODE_MARKER = 1",
                                     "results": [{"ok": True, "output": "Привіт, світ!\n", "error": "", "timeout": False}]})
    post_json(client, "/api/chat", {"message": "SECRET_CHAT_MARKER"})
    client.post("/logout", data={"csrf_token": TEST_CSRF})
    assert client.get("/teacher/export.csv").status_code == 302                  # без входу
    login(client, "teacher")
    resp = client.get("/teacher/export.csv")
    assert resp.status_code == 200 and resp.mimetype == "text/csv"
    assert "attachment" in resp.headers["Content-Disposition"]
    table = parse_csv(resp)
    body = resp.get_data(as_text=True)
    assert "pupil_bravo" not in body                                              # чужий клас
    assert "SECRET_CODE_MARKER" not in body and "SECRET_CHAT_MARKER" not in body  # D20 (4): ні коду, ні чатів
    header, data = table[0], table[1:]
    assert {"клас", "учень", "поняття", "рівень", "оцінка"} <= set(header)
    pupils = {row[header.index("учень")] for row in data}
    assert pupils == {"student"}
    levels = {row[header.index("рівень")] for row in data}
    assert levels <= set(explain.LEVEL_LABELS.values())
    assert len(data) == len(app_module.content_structure()[0])                    # учень × поняття
    estimates = [row[header.index("оцінка")] for row in data]
    assert all(re.fullmatch(r"\d,\d\d", e) for e in estimates)
    # інший учитель і адмін
    client.post("/logout", data={"csrf_token": TEST_CSRF})
    login(client, "teacher2", "teacher2pass")
    assert {r[header.index("учень")] for r in parse_csv(client.get("/teacher/export.csv"))[1:]} == {"pupil_bravo"}
    client.post("/logout", data={"csrf_token": TEST_CSRF})
    login(client, "admin")
    assert {r[header.index("учень")] for r in parse_csv(client.get("/teacher/export.csv"))[1:]} == {"student", "pupil_bravo"}
    client.post("/logout", data={"csrf_token": TEST_CSRF})
    login(client, "student")
    assert client.get("/teacher/export.csv").status_code == 302                   # роль student — відмова


def test_csv_export_neutralises_formula_cells(client):
    for name in ("=cmd", "+sum", "-neg", "@at"):
        db.create_user(name, "pupilpass3", "student", class_id("9-А"))
    db.add_class("=HYPERLINK(1)")
    db.create_user("pupil_formula_class", "pupilpass3", "student", class_id("=HYPERLINK(1)"))
    db.set_class_teacher(class_id("=HYPERLINK(1)"), user_id("teacher"))
    login(client, "teacher")
    body = client.get("/teacher/export.csv").get_data(as_text=True)
    for name in ("=cmd", "+sum", "-neg", "@at"):
        assert ";" + name + ";" not in body and ";'" + name + ";" in body
    lines = body.splitlines()
    assert not any(line.startswith("=HYPERLINK(1);") for line in lines)
    assert any(line.startswith("'=HYPERLINK(1);") for line in lines)


# ---------- ліміт запитів до чату ----------

def test_chat_rate_limit_429(client):
    login(client, "student")
    for _ in range(6):
        assert post_json(client, "/api/chat", {"message": "привіт"}).status_code == 200
    resp = post_json(client, "/api/chat", {"message": "привіт"})
    assert resp.status_code == 429 and "error" in resp.get_json()
    assert db.chat_count_since(user_id("student"), 60) == 6
    # інший користувач не обмежений
    client.post("/logout", data={"csrf_token": TEST_CSRF})
    db.create_user("pupil2", "pupilpass4", "student", class_id("9-А"))
    login(client, "pupil2", "pupilpass4")
    assert post_json(client, "/api/chat", {"message": "привіт"}).status_code == 200


def test_chat_count_since_ignores_old_rows(temp_db):
    sid = user_id("student")
    db.save_chat(sid, "a", {"reply": "x"}, None, None)
    with db.get_db() as conn:
        conn.execute("UPDATE chat_history SET created_at = datetime('now', '-120 seconds')")
    db.save_chat(sid, "b", {"reply": "x"}, None, None)
    assert db.chat_count_since(sid, 60) == 1 and db.chat_count_since(sid, 600) == 2


# ---------- тьютор на правилах: рядок E3 «що далі» (залишок WP7b) ----------

def packet_with_level(label, k, **extra):
    mastery = dict({"label": label, "k": k}, **extra)
    return ai_tutor.build_packet(task={"title": "Т", "statement": "умова"}, concept={"title": "Цикл for"},
                                 mastery=mastery, check=None, diagnoses=[], hints=[], examples=[], code="",
                                 output="", allowed_level=1)


@pytest.mark.parametrize("k", [1, 2, 5, 21])
def test_rule_reply_e3_line_matches_dashboard_text(k):
    rec = {"level": "learning", "k": k, "k_tries": sm.K_TRIES, "pool_short": False, "remaining_tasks": 30}
    expected = explain.explain_next_step(rec, {}, "student").get("next").text
    packet = packet_with_level(explain.LEVEL_LABELS["learning"], k, k_tries=sm.K_TRIES)
    reply = ai_tutor.rule_reply(packet, "llm_disabled")
    assert expected in reply["reply"]
    assert reply["parts"][-1] == {"id": "level", "kind": "next", "text": expected}
    assert "level" in reply["used_evidence_valid"] and "level" in reply["explanation"]
    assert explain.check_student_text(expected) == []


def test_rule_reply_e3_line_for_mastered_and_pool_short():
    done = ai_tutor.rule_reply(packet_with_level(explain.LEVEL_LABELS["mastered"], 0), "llm_disabled")
    assert "Можна переходити до наступної теми." in done["reply"]
    short = ai_tutor.rule_reply(packet_with_level(explain.LEVEL_LABELS["learning"], 3, k_tries=3, pool_short=True),
                                "llm_disabled")
    rec = {"level": "learning", "k": 3, "k_tries": 3, "pool_short": True}
    assert explain.explain_next_step(rec, {}, "student").get("next").text in short["reply"]
    assert ai_tutor.MASTERED_LABEL == explain.LEVEL_LABELS["mastered"]


def test_rule_reply_keeps_generic_line_without_level_data():
    packet = packet_with_level(explain.LEVEL_LABELS["learning"], None)
    reply = ai_tutor.rule_reply(packet, "llm_disabled")
    assert reply["reply"] == ai_tutor.GENERIC_TEXT
    bare = ai_tutor.build_packet(task={"title": "Т", "statement": "у"}, concept=None, mastery=None, check=None,
                                 diagnoses=[], hints=[], examples=[], code="", output="", allowed_level=1)
    assert ai_tutor.rule_reply(bare, "llm_disabled")["reply"] == ai_tutor.GENERIC_TEXT


def test_rule_reply_e3_line_follows_diagnosis_and_hint(client):
    """Наскрізно: чат без ШІ після невдалої перевірки дає діагноз, підказку й рядок «що далі» з тими самими k."""
    login(client, "student")
    task = task_by_title("Від 1 до 5")
    post_json(client, "/api/check", {"task_id": task["id"], "code": "for i in range(1, 5): print(i)",
                                     "results": [{"ok": True, "output": "1\n2\n3\n4\n", "error": "", "timeout": False}]})
    resp = post_json(client, "/api/chat", {"message": "допоможи", "topic_id": task["topic_id"], "task_id": task["id"],
                                           "code": "for i in range(1, 5): print(i)", "output": "1 2 3 4"})
    tutor = resp.get_json()["tutor"]
    reply = tutor["reply"]
    rec = app_module.build_state(user_id("student"))["records"]["mastery"][task["concept_id"]]
    e3 = explain.explain_next_step(rec, {}, "student").get("next").text
    last = db.list_attempts(user_id("student"))[-1]
    diag = app_module.attempt_diagnoses(last, db.get_task(task["id"]))[0]["student_text"]
    hint = next(h["text"] for h in db.task_hints(db.get_task(task["id"])) if h["level"] == 1)
    assert diag in reply and hint in reply and e3 in reply
    assert reply.index(diag) < reply.index(hint) < reply.index(e3)     # діагноз → підказка → «що далі»
    assert [p["kind"] for p in tutor["parts"]] == ["what", "next", "next"]


def test_override_may_assign_teacher_task_without_concept(client):
    topic = db.list_topics()[0]
    db.add_task(topic["id"], "Моє завдання", "умова", "", "ok")
    login(client, "teacher")
    assert assign(client, "student", "Моє завдання", "додатково").status_code == 302
    decision = app_module.build_state(user_id("student"))["records"]["decision"]
    assert decision["rule_id"] == "R-T" and decision["task_id"] == task_by_title("Моє завдання")["id"]
    client.post("/logout", data={"csrf_token": TEST_CSRF})
    login(client, "student")
    page = visible_text(client.get("/student").get_data(as_text=True))
    assert "Це завдання призначив учитель." in page


def test_about_ai_labels_design_assumptions(client):
    # WP5b: правило без прямого джерела позначено як проєктне припущення, а не «—» і не вигаданим джерелом
    text = about_page(client)
    assumed = [e for e in app_module.CATALOGUE.values() if e.get("design_assumption")]
    assert assumed, "у каталозі фікстури є правила з design_assumption"
    for entry in assumed:
        assert entry["design_assumption"] in text
    assert "проєктне припущення" in text
    cfg = app_module.live_config()
    assert all("design_assumption" in e for rid, e in cfg["catalogue"].items()
               if app_module.CATALOGUE[rid].get("design_assumption"))


# ---------- виправлення за рев’ю WP8 (docs/reviews/wp8-review.md) ----------

def pupil_sections():
    return {s["id"]: s for s in explain.about_ai(app_module.live_config(), "student")}


def teacher_sections():
    return {s["id"]: s for s in explain.about_ai(app_module.live_config(), "teacher")}


def test_about_ai_pupil_guard_claim_is_about_the_check_not_the_outcome(client):
    # M1: запобіжник евристичний (xai-design §7.6) — учню не обіцяємо, що готового розв’язку не буде
    tutor = " ".join(pupil_sections()["tutor"]["paragraphs"])
    assert "тьютор не дає" not in tutor
    assert explain.E0_GUARD_NOTE in tutor
    assert "перевіряє, чи не схожа відповідь на готовий розв’язок" in explain.E0_GUARD_NOTE
    assert "може щось пропустити" in explain.E0_GUARD_NOTE
    assert explain.check_student_text(explain.E0_GUARD_NOTE) == []
    assert explain.E0_GUARD_NOTE in about_page(client)


def test_about_ai_pupil_rules_rendered_from_selector(client, monkeypatch):
    # m3: учнівські правила — з selector.PUPIL_RULES і живого STUCK_N, по одному на кожне правило RULES
    assert set(selector.PUPIL_RULES) == {r[0] for r in selector.RULES}
    items = pupil_sections()["selection"]["items"]
    assert len(items) == len(selector.RULES)
    assert any(f"стає {selector.STUCK_N}," in i for i in items)
    monkeypatch.setattr(selector, "STUCK_N", 7)
    items = pupil_sections()["selection"]["items"]
    assert any("стає 7," in i for i in items) and not any("кілька" in i for i in items)
    assert "стає 7," in about_page(client)
    monkeypatch.setitem(selector.PUPIL_RULES, "R-1", "Тестовий текст правила R-1.")
    assert "Тестовий текст правила R-1." in pupil_sections()["selection"]["items"]
    # учнівські тексти — не конфігурація рішень: хеш від них не залежить
    assert "pupil_rules" not in app_module.DECISION_KEYS
    for text in selector.PUPIL_RULES.values():
        assert explain.check_student_text(text.replace("{stuck_n}", "5")) == [], text


def test_about_ai_pupil_catalogue_shows_error_classes(client):
    # m4: учнівський рівень каталогу — назва й клас помилки
    items = pupil_sections()["misconceptions"]["items"]
    for rid, entry in app_module.CATALOGUE.items():
        expected = f"{entry['title']} ({explain.CLASS_LABELS[entry['error_class']]})"
        assert expected in items, rid
        assert explain.check_student_text(expected) == []


def test_about_ai_wording_nits(client):
    pupil, teacher = pupil_sections(), teacher_sections()
    # нит 1: видалити можна лише обліковий запис цілком
    assert "Вони зберігаються, доки адміністратор не видалить твій обліковий запис." in pupil["data"]["paragraphs"]
    # нит 2: рішення залежать і від призначень учителя
    assert "зі збережених спроб і призначень учителя" in teacher["about"]["paragraphs"][0]
    # нит 3: CSV містить клас і логін учня
    assert "клас, логін учня, мітки рівнів і оцінку" in " ".join(teacher["data"]["paragraphs"])
    login(client, "teacher")
    assert "клас, логін, рівні й оцінки" in visible_text(client.get("/teacher").get_data(as_text=True))
    # нит 8: незавершене завдання невдачею не вважається
    attempts = " ".join(pupil["attempts"]["paragraphs"])
    assert f"а після {sm.K_TRIES} невдалих спроб — невдачею" in attempts


def test_csv_bom_is_escaped_in_source():
    # нит 4: BOM записано як екранований символ, а не невидимий літерал
    import inspect
    assert chr(0xFEFF) not in inspect.getsource(app_module.export_csv)


def test_ai_notice_gate_lets_unacknowledged_user_switch_account(client):
    # нит 7: на спільному комп’ютері можна увійти під іншим обліковим записом, не підтверджуючи сповіщення за попереднього
    unack("student")
    login(client, "student", ack=False)
    resp = post_form(client, "/login", {"username": "teacher", "password": "teacher123"})
    assert resp.status_code == 302 and not resp.headers["Location"].endswith("/ai-notice")
    with client.session_transaction() as sess:
        assert sess["user_id"] == user_id("teacher")
    assert db.get_user_by_username("student")["ai_notice_ack_at"] is None


def test_ai_notice_gate_blocks_post_forms(client):
    # m6: непідтверджене сповіщення блокує й POST-форми (а не лише сторінки й /api/*)
    unack("admin")
    login(client, "admin", ack=False)
    resp = post_form(client, "/admin/classes", {"name": "10-В"})
    assert resp.status_code == 302 and resp.headers["Location"].endswith("/ai-notice")
    assert not rows("SELECT id FROM classes WHERE name = '10-В'")


def test_override_cancel_requires_csrf(client):
    # m6: скасування призначення без CSRF-токена відхиляється
    login(client, "teacher")
    assign(client, "student", "Факторіал")
    override = db.active_override(user_id("student"))
    assert client.post(f"/teacher/overrides/{override['id']}/cancel").status_code == 400
    assert db.active_override(user_id("student")) is not None


def test_assign_resolved_task_refused_and_active_override_kept(client):
    # m1: завдання, яке учень уже завершив, не замінює чинне призначення (R-T для нього ніколи не спрацює)
    login(client, "student")
    solve(client, "Привіт, світе", "Привіт, світ!\n")
    client.post("/logout", data={"csrf_token": TEST_CSRF})
    login(client, "teacher")
    assign(client, "student", "Факторіал", "спершу це")
    working = db.active_override(user_id("student"))
    assert assign(client, "student", "Привіт, світе").status_code == 302
    assert db.active_override(user_id("student"))["id"] == working["id"]
    page = visible_text(client.get(f"/teacher/student/{user_id('student')}").get_data(as_text=True))
    assert "учень уже завершив" in page and "Призначення не збережено" in page
    assert app_module.build_state(user_id("student"))["records"]["decision"]["rule_id"] == "R-T"


def test_override_table_shows_derived_done_state(client):
    # m1: виконане призначення не показується як «чинне» (xai-design §5.8: чинне = не розв’язане й не скасоване)
    login(client, "teacher")
    assign(client, "student", "Привіт, світе")
    page = visible_text(client.get(f"/teacher/student/{user_id('student')}").get_data(as_text=True))
    assert "чинне" in page and "виконано учнем" not in page
    client.post("/logout", data={"csrf_token": TEST_CSRF})
    login(client, "student")
    solve(client, "Привіт, світе", "Привіт, світ!\n")
    client.post("/logout", data={"csrf_token": TEST_CSRF})
    login(client, "teacher")
    page = visible_text(client.get(f"/teacher/student/{user_id('student')}").get_data(as_text=True))
    assert "виконано учнем" in page and "чинне" not in page


def fail_n(client, title, n):
    task = task_by_title(title)
    for i in range(n):
        resp = post_json(client, "/api/check", {"task_id": task["id"], "code": f"print({i})",
                                                "results": [{"ok": True, "output": f"{i}\n", "error": "",
                                                             "timeout": False}]})
        assert resp.status_code == 200


def test_class_overview_uses_the_pupils_real_decision(client):
    # m2: прапорці огляду класу — з того самого рішення, яке отримує учень (з урахуванням призначення R-T)
    login(client, "student")
    fail_n(client, "Привіт, світе", 2)
    fail_n(client, "Сума змінних", 3)
    stuck = app_module.build_state(user_id("student"))["records"]["decision"]
    assert stuck["rule_id"] == "R-3" and "stuck" in stuck["flags"]
    db.add_override(user_id("student"), task_by_title("Факторіал")["id"], user_id("teacher"), "")
    real = app_module.build_state(user_id("student"))["records"]["decision"]
    assert real["rule_id"] == "R-T" and "stuck" not in real["flags"]
    concepts, tasks = app_module.content_structure()
    matrix, _ = app_module.class_overview(db.list_students(), concepts, tasks)
    assert "stuck" not in matrix[user_id("student")]["flags"]


# ---------- M2: відтворення призначень за водяним знаком id спроби, а не за секундами ----------

def same_second(attempt_ids=(), override_ids=(), stamp="2026-01-01 10:00:00"):
    """ОДНАКОВИЙ час спробам і призначенням (створення й скасування): відтворення не може спиратися на годинник."""
    with db.get_db() as conn:
        for a in attempt_ids:
            conn.execute("UPDATE attempts SET created_at = ? WHERE id = ?", (stamp, a))
        for o in override_ids:
            conn.execute("UPDATE overrides SET created_at = ?, cancelled_at = CASE WHEN cancelled_at IS NULL "
                         "THEN NULL ELSE ? END WHERE id = ?", (stamp, stamp, o))


def check_and_replay(client, title, output="0\n"):
    """Подання через /api/check: (id спроби, запис рішення E2, показаний учневі)."""
    task = task_by_title(title)
    body = post_json(client, "/api/check", {"task_id": task["id"], "code": f"print({output!r})",
                                            "results": [{"ok": True, "output": output, "error": "",
                                                         "timeout": False}]}).get_json()
    return body["attempt_id"], body["explanations"]["e2"]["record"]


def test_override_replay_assign_after_attempt_same_second(client):
    login(client, "student")
    first, shown = check_and_replay(client, "Привіт, світе")
    assert shown["rule_id"] != "R-T"
    ov = db.add_override(user_id("student"), task_by_title("Факторіал")["id"], user_id("teacher"), "")
    same_second([first], [ov])
    assert app_module.build_state(user_id("student"), first)["records"]["decision"] == shown   # F3: поле в поле
    assert app_module.build_state(user_id("student"))["records"]["decision"]["rule_id"] == "R-T"


def test_override_replay_cancel_after_attempt_same_second(client):
    login(client, "student")
    ov = db.add_override(user_id("student"), task_by_title("Факторіал")["id"], user_id("teacher"), "")
    first, shown = check_and_replay(client, "Привіт, світе")
    assert shown["rule_id"] == "R-T"
    db.cancel_override(ov, user_id("teacher"))
    same_second([first], [ov])
    assert app_module.build_state(user_id("student"), first)["records"]["decision"] == shown
    assert app_module.build_state(user_id("student"))["records"]["decision"]["rule_id"] != "R-T"


def test_override_replay_reassign_after_attempt_same_second(client):
    login(client, "student")
    a = db.add_override(user_id("student"), task_by_title("Факторіал")["id"], user_id("teacher"), "")
    first, shown = check_and_replay(client, "Привіт, світе")
    assert shown["rule_id"] == "R-T" and shown["task_id"] == task_by_title("Факторіал")["id"]
    b = db.add_override(user_id("student"), task_by_title("Пошук мінімуму")["id"], user_id("teacher"), "")
    same_second([first], [a, b])
    assert app_module.build_state(user_id("student"), first)["records"]["decision"] == shown
    now = app_module.build_state(user_id("student"))["records"]["decision"]
    assert now["rule_id"] == "R-T" and now["task_id"] == task_by_title("Пошук мінімуму")["id"]


def test_override_watermark_columns_added_to_old_db(temp_db):
    assert "after_attempt_id" in db.SCHEMA and "cancelled_after_attempt_id" in db.SCHEMA
    with db.get_db() as conn:                     # стара база без колонок: init_db додає їх (_add_column)
        conn.execute("ALTER TABLE overrides DROP COLUMN after_attempt_id")
        conn.execute("ALTER TABLE overrides DROP COLUMN cancelled_after_attempt_id")
    db.init_db()
    cols = {r["name"] for r in rows("PRAGMA table_info(overrides)")}
    assert {"after_attempt_id", "cancelled_after_attempt_id"} <= cols


def test_teacher_at_view_shows_override_active_at_that_attempt(client):
    # m6: сторінка вчителя «рішення на спробі #n» показує R-T для спроби, зробленої під час дії призначення
    login(client, "student")
    before, _ = check_and_replay(client, "Привіт, світе")
    ov = db.add_override(user_id("student"), task_by_title("Факторіал")["id"], user_id("teacher"), "")
    during, shown = check_and_replay(client, "Привіт, світе", "1\n")
    db.cancel_override(ov, user_id("teacher"))
    assert shown["rule_id"] == "R-T"
    client.post("/logout", data={"csrf_token": TEST_CSRF})
    login(client, "teacher")
    sid = user_id("student")
    page = visible_text(client.get(f"/teacher/student/{sid}?at={during}").get_data(as_text=True))
    at_state = app_module.build_state(sid, during)
    rendered = explain.explain_decision(at_state["records"]["decision"], at_state["titles"], "teacher",
                                        app_module.default_foils(at_state))
    first = re.sub(r"\s+", " ", rendered.components[0].text)
    now = visible_text(client.get(f"/teacher/student/{sid}").get_data(as_text=True))
    assert "R-T" in first and first in page and first not in now
    assert app_module.build_state(sid, during)["records"]["decision"] == shown
    assert app_module.build_state(sid, before)["records"]["decision"]["rule_id"] != "R-T"


# ---------- M3: ліміт чату під одночасними запитами ----------

def test_chat_rate_limit_holds_under_concurrent_requests(temp_db, monkeypatch):
    import threading
    import time

    def slow_tutor(message, packet, history, guard_ctx):
        time.sleep(0.3)
        return ai_tutor.rule_reply(packet, "llm_disabled")

    monkeypatch.setattr(app_module, "ask_tutor", slow_tutor)
    app_module.app.config["TESTING"] = True
    monkeypatch.setattr(app_module.app, "secret_key", "test-secret")
    limit, _ = app_module.CHAT_RATE
    n = limit + 6
    codes, lock = [], threading.Lock()
    barrier = threading.Barrier(n)

    def worker():
        with app_module.app.test_client() as c:
            login(c, "student")
            barrier.wait()
            code = post_json(c, "/api/chat", {"message": "привіт"}).status_code
            with lock:
                codes.append(code)

    threads = [threading.Thread(target=worker) for _ in range(n)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(60)
    assert sorted(codes) == [200] * limit + [429] * (n - limit), codes
    assert db.chat_count_since(user_id("student"), 60) == limit
    assert len(db.get_chat_history(user_id("student"))) == limit          # заглушок не лишилося


def test_chat_pending_row_removed_on_tutor_error(client, monkeypatch):
    def broken(*args):
        raise RuntimeError("збій")

    monkeypatch.setattr(app_module, "ask_tutor", broken)
    login(client, "student")
    with pytest.raises(RuntimeError):
        post_json(client, "/api/chat", {"message": "привіт"})
    assert db.chat_count_since(user_id("student"), 60) == 0
    assert rows("SELECT COUNT(*) AS n FROM chat_history")[0]["n"] == 0


def test_pending_chat_rows_hidden_from_history(temp_db):
    sid = user_id("student")
    pending = db.reserve_chat(sid, 6, 60, "очікує", None, None)
    assert pending is not None
    assert db.get_chat_history(sid) == []                                  # заглушка не потрапляє в історію
    assert db.chat_count_since(sid, 60) == 1                                # але враховується лімітом
    db.complete_chat(pending, {"reply": "ок"})
    assert [h["tutor_response"] for h in db.get_chat_history(sid)] == ["ок"]
    assert db.reserve_chat(sid, 1, 60, "ще", None, None) is None            # ліміт вичерпано
