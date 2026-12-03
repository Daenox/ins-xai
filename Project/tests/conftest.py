"""Спільні фікстури: тимчасова БД, клієнт Flask, вхід, заборона реальних викликів Gemini."""
import os
import shutil

import pytest

# Тести працюють на фікстурі, що відтворює колишній сід (5 тем -> 5 понять -> 12 завдань), а не на реальному
# змісті. Змінну треба задати ДО імпорту app/db: імпорт app перевіряє контент.
FIXTURE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "curriculum_test.json")
os.environ["INS_CONTENT_PATH"] = FIXTURE_PATH

import ai_tutor
import app as app_module
import db

SEED_PASSWORDS = {"admin": "admin123", "teacher": "teacher123", "student": "student123"}


LIVE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "live")


def live_llm_allowed(path) -> bool:
    """Справжній Gemini дозволено лише тестам з tests/live і лише з INS_LIVE_LLM=1 (за замовчуванням — ні)."""
    return (os.environ.get("INS_LIVE_LLM") == "1"
            and os.path.commonpath([os.path.abspath(str(path)), LIVE_DIR]) == LIVE_DIR)


@pytest.fixture(autouse=True)
def no_network(request, monkeypatch):
    """Жоден тест не може звернутися до Gemini: ключа й моделей немає, а клієнт кидає AssertionError.

    GEMINI_MODELS теж прибираємо: load_dotenv() міг підставити значення з реального .env (WP7b).
    Виняток — лише живі тести tests/live з INS_LIVE_LLM=1 (tests/live/test_live_llm.py).
    """
    if live_llm_allowed(request.node.path):
        return
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_MODELS", raising=False)

    def forbidden():
        raise AssertionError("Тест намагався створити реальний клієнт Gemini")

    monkeypatch.setattr(ai_tutor, "_get_client", forbidden)


@pytest.fixture(scope="session")
def seeded_db_template(tmp_path_factory):
    """Один раз за сесію створюємо БД із тестовими даними (хешування паролів повільне)."""
    path = str(tmp_path_factory.mktemp("template") / "template.db")
    old = db.DB_PATH
    db.DB_PATH = path
    try:
        db.init_db()
        # Сід-користувачі вже ознайомлені зі сповіщенням про ШІ (WP8): інші тести перевіряють свою поведінку
        with db.get_db() as conn:
            conn.execute("UPDATE users SET ai_notice_ack_at = CURRENT_TIMESTAMP")
    finally:
        db.DB_PATH = old
    return path


@pytest.fixture
def temp_db(tmp_path, monkeypatch, seeded_db_template):
    """Свіжа БД із тестовими даними у тимчасовому файлі (копія шаблону)."""
    target = str(tmp_path / "test.db")
    shutil.copyfile(seeded_db_template, target)
    monkeypatch.setattr(db, "DB_PATH", target)
    return target


@pytest.fixture
def client(temp_db, monkeypatch):
    app_module.app.config["TESTING"] = True
    monkeypatch.setattr(app_module.app, "secret_key", "test-secret")
    with app_module.app.test_client() as c:
        yield c


TEST_CSRF = "test-csrf"


def seed_csrf(client):
    """Кладе відомий CSRF-токен у сесію тестового клієнта."""
    with client.session_transaction() as sess:
        sess["csrf_token"] = TEST_CSRF


def login(client, username, password=None, ack=True):
    """Входить під користувачем (за замовчуванням — пароль із тестових даних).

    Вхід очищує сесію (і CSRF-токен), тому після нього токен засіваємо знову. Користувачі, створені тестом
    після шаблонної БД, теж «ознайомлені» зі сповіщенням про ШІ, якщо його ще не підтверджено: інакше кожна
    сторінка вела б на /ai-notice (ack=False вимикає це). Сам механізм перевіряє tests/test_transparency.py (він знімає підтвердження).
    """
    password = password if password is not None else SEED_PASSWORDS[username]
    seed_csrf(client)
    resp = client.post("/login", data={"username": username, "password": password,
                                       "csrf_token": TEST_CSRF})
    seed_csrf(client)
    user = db.get_user_by_username(username)
    if ack and user is not None and resp.status_code == 302:
        db.ack_ai_notice(user["id"])
    return resp


def post_form(client, url, data=None):
    """POST форми з полем csrf_token."""
    return client.post(url, data=dict(data or {}, csrf_token=TEST_CSRF))


def post_json(client, url, payload):
    """POST JSON із заголовком X-CSRF-Token (як робить fetch на сторінці)."""
    return client.post(url, json=payload, headers={"X-CSRF-Token": TEST_CSRF})


@pytest.fixture
def student_client(client):
    login(client, "student")
    return client


@pytest.fixture
def admin_client(client):
    login(client, "admin")
    return client
