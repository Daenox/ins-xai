"""Робота з базою даних SQLite: створення таблиць, тестові дані та прості запити."""
import hashlib
import json
import os
import sqlite3

from werkzeug.security import generate_password_hash

import content

# Шлях до БД: з env INS_DB_PATH (тести), інакше ins.db поруч із цим файлом
DB_PATH = os.getenv("INS_DB_PATH", os.path.join(os.path.dirname(os.path.abspath(__file__)), "ins.db"))


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # доступ до колонок за назвою: row["username"]
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# ---------- Ініціалізація ----------

SCHEMA = """
CREATE TABLE IF NOT EXISTS classes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    teacher_id INTEGER REFERENCES users(id) ON DELETE SET NULL  -- учитель класу (доступ до учнів)
);

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'student' CHECK (role IN ('student', 'teacher', 'admin')),
    class_id INTEGER REFERENCES classes(id),
    ai_notice_ack_at TEXT                              -- коли користувач підтвердив сповіщення про ШІ (WP8)
);

-- Тема = курс (slug є лише в тем із content/curriculum.json; NULL — тема вчителя)
CREATE TABLE IF NOT EXISTS topics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT UNIQUE NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    slug TEXT,
    position INTEGER NOT NULL DEFAULT 0
);

-- Поняття (навички) з content/curriculum.json; id — стабільний slug
CREATE TABLE IF NOT EXISTS concepts (
    id TEXT PRIMARY KEY,
    topic_id INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
    position INTEGER NOT NULL,
    title TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    curriculum_refs TEXT NOT NULL DEFAULT '[]'      -- JSON-список кодів «9 ІФО ...»
);

CREATE TABLE IF NOT EXISTS concept_prereq (
    concept_id TEXT NOT NULL REFERENCES concepts(id) ON DELETE CASCADE,
    prereq_id  TEXT NOT NULL REFERENCES concepts(id) ON DELETE CASCADE,
    PRIMARY KEY (concept_id, prereq_id)
);

-- Практичні завдання курсу (slug і concept_id є лише в завдань зі змісту; NULL — завдання вчителя)
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    topic_id INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
    position INTEGER NOT NULL DEFAULT 0,
    title TEXT NOT NULL,
    body TEXT NOT NULL DEFAULT '',
    starter_code TEXT NOT NULL DEFAULT '',
    expected_output TEXT NOT NULL DEFAULT '',
    slug TEXT,
    concept_id TEXT REFERENCES concepts(id),         -- NULL = поза моделлю учня
    tests_json TEXT,                                  -- NULL -> один прихований тест з expected_output
    hints_json TEXT NOT NULL DEFAULT '[]',
    reference_solution TEXT                           -- лише на сервері: ніколи не показується і не надсилається
);

-- Журнал усіх перевірок: єдине джерело для моделі учня й прогресу
CREATE TABLE IF NOT EXISTS attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    task_id INTEGER NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
    code TEXT NOT NULL DEFAULT '',
    code_sha256 TEXT NOT NULL DEFAULT '',
    results_json TEXT NOT NULL DEFAULT '[]',        -- [{ok, output, error, timeout}] по тестах (обрізано)
    passed INTEGER NOT NULL CHECK (passed IN (0, 1)),
    origin TEXT NOT NULL DEFAULT 'check' CHECK (origin IN ('check', 'legacy')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_attempts_user ON attempts(user_id, id);

-- Лише для старих баз: раніше сюди писали виконані завдання. Тепер не пишеться (див. init_db, legacy)
CREATE TABLE IF NOT EXISTS task_done (
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    task_id INTEGER NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
    done_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, task_id)
);

CREATE TABLE IF NOT EXISTS chat_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    topic_id INTEGER REFERENCES topics(id) ON DELETE SET NULL,
    task_id INTEGER REFERENCES tasks(id) ON DELETE SET NULL,
    user_message TEXT NOT NULL,
    tutor_response TEXT NOT NULL,
    xai_json TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Призначення завдань учителем (R-T, WP8): дія вчителя, а не похідне значення; скасування лишається в журналі
CREATE TABLE IF NOT EXISTS overrides (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    task_id INTEGER NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
    teacher_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    cancelled_at TEXT,
    cancelled_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
    -- Водяні знаки (F3): id останньої спроби учня на момент призначення / скасування. Порядок «спроба — дія вчителя»
    -- визначають id, а не CURRENT_TIMESTAMP із точністю до секунди (рев’ю WP8, M2)
    after_attempt_id INTEGER,
    cancelled_after_attempt_id INTEGER
);
CREATE INDEX IF NOT EXISTS idx_overrides_student ON overrides(student_id, id);
"""

SEED_CLASSES = ["9-А", "9-Б"]

SEED_TEACHER = "teacher"  # власник сід-класів

SEED_USERS = [
    ("admin", "admin123", "admin", None),
    ("teacher", "teacher123", "teacher", None),
    ("student", "student123", "student", "9-А"),
]

def _add_column(conn, table, column, declaration):
    """Додає колонку до старої бази, створеної попередньою версією застосунку.

    Повертає True, якщо колонку щойно додано.
    """
    columns = [row["name"] for row in conn.execute(f"PRAGMA table_info({table})")]
    if column not in columns:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {declaration}")
        return True
    return False


def _placeholders(items):
    return ", ".join("?" * len(items))


def _in_clause(column, ids):
    """Фрагмент SQL «column IN (...)» і параметри; порожній набір не дає жодного рядка."""
    ids = list(ids)
    if not ids:
        return "0", []
    return f"{column} IN ({_placeholders(ids)})", ids


def _assign_seed_classes(conn):
    """Сід-учитель стає вчителем сід-класів, які ще не мають учителя."""
    conn.execute(
        f"""
        UPDATE classes SET teacher_id = (
            SELECT id FROM users WHERE username = ? AND role = 'teacher'
        )
        WHERE teacher_id IS NULL AND name IN ({_placeholders(SEED_CLASSES)})
        """,
        (SEED_TEACHER, *SEED_CLASSES),
    )


def init_db():
    """Створює таблиці та тестові дані, якщо база порожня."""
    with get_db() as conn:
        conn.executescript(SCHEMA)
        _add_column(conn, "users", "class_id", "INTEGER REFERENCES classes(id)")
        _add_column(conn, "chat_history", "topic_id", "INTEGER REFERENCES topics(id)")
        _add_column(conn, "chat_history", "task_id", "INTEGER REFERENCES tasks(id)")
        teacher_column_added = _add_column(
            conn, "classes", "teacher_id", "INTEGER REFERENCES users(id) ON DELETE SET NULL"
        )
        # Зміст (WP2a): колонки тем і завдань для старих баз
        _add_column(conn, "topics", "slug", "TEXT")
        _add_column(conn, "topics", "position", "INTEGER NOT NULL DEFAULT 0")
        _add_column(conn, "tasks", "slug", "TEXT")
        _add_column(conn, "tasks", "concept_id", "TEXT REFERENCES concepts(id)")
        _add_column(conn, "tasks", "tests_json", "TEXT")
        _add_column(conn, "tasks", "hints_json", "TEXT NOT NULL DEFAULT '[]'")
        _add_column(conn, "tasks", "reference_solution", "TEXT")
        _add_column(conn, "users", "ai_notice_ack_at", "TEXT")      # WP8
        _add_column(conn, "overrides", "after_attempt_id", "INTEGER")              # рев’ю WP8, M2
        _add_column(conn, "overrides", "cancelled_after_attempt_id", "INTEGER")
        # Часткові унікальні індекси: slug унікальний, а NULL (теми й завдання вчителя) може повторюватися
        conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_topics_slug ON topics(slug) WHERE slug IS NOT NULL")
        conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_tasks_slug ON tasks(slug) WHERE slug IS NOT NULL")

        if conn.execute("SELECT COUNT(*) FROM classes").fetchone()[0] == 0:
            conn.executemany("INSERT INTO classes (name) VALUES (?)", [(c,) for c in SEED_CLASSES])

        if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
            for username, password, role, class_name in SEED_USERS:
                conn.execute(
                    "INSERT INTO users (username, password_hash, role, class_id) "
                    "VALUES (?, ?, ?, (SELECT id FROM classes WHERE name = ?))",
                    (username, generate_password_hash(password), role, class_name),
                )
            _assign_seed_classes(conn)
        elif teacher_column_added:
            # Стара база: без цього вчитель після оновлення втратив би доступ до учнів
            _assign_seed_classes(conn)

        # Зміст курсів — з файлу content/curriculum.json (він і є джерелом істини; див. content.sync_to_db)
        content.sync_to_db(conn, content.load_content())

        # Старий прогрес: один рядок attempts (origin='legacy') на кожен рядок task_done, один раз
        if conn.execute("SELECT COUNT(*) FROM attempts").fetchone()[0] == 0:
            conn.execute(
                "INSERT INTO attempts (user_id, task_id, code, code_sha256, results_json, passed, origin, created_at) "
                "SELECT user_id, task_id, '', ?, '[]', 1, 'legacy', done_at FROM task_done",
                (code_hash(""),),
            )


# ---------- Класи ----------

def list_classes(class_ids=None):
    """Класи з кількістю учнів і вчителем: усі (None) або лише з class_ids."""
    where, params = ("1", []) if class_ids is None else _in_clause("c.id", class_ids)
    with get_db() as conn:
        return conn.execute(
            f"""
            SELECT c.id, c.name, c.teacher_id, t.username AS teacher_name,
                   COUNT(u.id) AS students
            FROM classes c
            LEFT JOIN users u ON u.class_id = c.id AND u.role = 'student'
            LEFT JOIN users t ON t.id = c.teacher_id
            WHERE {where}
            GROUP BY c.id ORDER BY c.name
            """,
            params,
        ).fetchall()


def teacher_class_ids(teacher_id):
    """Id класів, якими опікується вчитель."""
    with get_db() as conn:
        rows = conn.execute("SELECT id FROM classes WHERE teacher_id = ?", (teacher_id,))
        return {row["id"] for row in rows}


def set_class_teacher(class_id, teacher_id):
    """Призначає вчителя класу (None — зняти)."""
    with get_db() as conn:
        conn.execute("UPDATE classes SET teacher_id = ? WHERE id = ?", (teacher_id, class_id))


def add_class(name):
    try:
        with get_db() as conn:
            conn.execute("INSERT INTO classes (name) VALUES (?)", (name,))
        return True
    except sqlite3.IntegrityError:
        return False


def delete_class(class_id):
    """Видаляє клас; його учні залишаються, але без класу."""
    with get_db() as conn:
        conn.execute("UPDATE users SET class_id = NULL WHERE class_id = ?", (class_id,))
        conn.execute("DELETE FROM classes WHERE id = ?", (class_id,))


def get_class(class_id):
    with get_db() as conn:
        return conn.execute("SELECT * FROM classes WHERE id = ?", (class_id,)).fetchone()


# ---------- Користувачі ----------

def get_user(user_id):
    with get_db() as conn:
        return conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


def get_user_by_username(username):
    with get_db() as conn:
        return conn.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()


def create_user(username, password, role="student", class_id=None):
    """Повертає True, якщо користувача створено, False — якщо логін зайнятий."""
    try:
        with get_db() as conn:
            conn.execute(
                "INSERT INTO users (username, password_hash, role, class_id) VALUES (?, ?, ?, ?)",
                (username, generate_password_hash(password), role, class_id),
            )
        return True
    except sqlite3.IntegrityError:
        return False


def update_user(user_id, username, role, class_id, password=None):
    """Оновлює дані користувача; пароль змінюється, лише якщо його передано."""
    try:
        with get_db() as conn:
            conn.execute(
                "UPDATE users SET username = ?, role = ?, class_id = ? WHERE id = ?",
                (username, role, class_id, user_id),
            )
            if password:
                conn.execute(
                    "UPDATE users SET password_hash = ? WHERE id = ?",
                    (generate_password_hash(password), user_id),
                )
        return True
    except sqlite3.IntegrityError:
        return False


def ack_ai_notice(user_id):
    """Фіксує момент підтвердження сповіщення про ШІ (перше підтвердження не перезаписується)."""
    with get_db() as conn:
        conn.execute("UPDATE users SET ai_notice_ack_at = CURRENT_TIMESTAMP "
                     "WHERE id = ? AND ai_notice_ack_at IS NULL", (user_id,))


def set_user_class(user_id, class_id):
    with get_db() as conn:
        conn.execute("UPDATE users SET class_id = ? WHERE id = ?", (class_id, user_id))


def list_users():
    with get_db() as conn:
        return conn.execute(
            """
            SELECT u.id, u.username, u.role, u.class_id, c.name AS class_name
            FROM users u LEFT JOIN classes c ON c.id = u.class_id
            ORDER BY u.id
            """
        ).fetchall()


def list_students(class_id=None, class_ids=None):
    """Учні: усі, з одного класу (class_id) та/або лише з дозволених класів (class_ids)."""
    sql = """
        SELECT u.id, u.username, u.class_id, c.name AS class_name
        FROM users u LEFT JOIN classes c ON c.id = u.class_id
        WHERE u.role = 'student'
    """
    params = []
    if class_id:
        sql += " AND u.class_id = ?"
        params.append(class_id)
    if class_ids is not None:  # None — без обмежень (адмін); порожній набір — нікого
        where, ids = _in_clause("u.class_id", class_ids)
        sql += f" AND {where}"
        params += ids
    with get_db() as conn:
        return conn.execute(sql + " ORDER BY c.name, u.username", params).fetchall()


def delete_user(user_id):
    with get_db() as conn:
        conn.execute("DELETE FROM users WHERE id = ?", (user_id,))


# ---------- Курси та завдання ----------

def list_topics():
    """Курси з кількістю завдань."""
    with get_db() as conn:
        return conn.execute(
            """
            SELECT t.*, (SELECT COUNT(*) FROM tasks k WHERE k.topic_id = t.id) AS task_count
            FROM topics t ORDER BY t.position, t.id
            """
        ).fetchall()


def get_topic(topic_id):
    with get_db() as conn:
        return conn.execute("SELECT * FROM topics WHERE id = ?", (topic_id,)).fetchone()


def add_topic(title, description):
    """Повертає True, якщо курс додано, False — якщо така назва вже існує."""
    try:
        with get_db() as conn:
            conn.execute(
                "INSERT INTO topics (title, description) VALUES (?, ?)",
                (title, description),
            )
        return True
    except sqlite3.IntegrityError:
        return False


def list_tasks(topic_id):
    """Завдання курсу: за позицією поняття, потім завдання; завдання вчителя (без поняття) — останні."""
    with get_db() as conn:
        return conn.execute(
            """
            SELECT k.* FROM tasks k LEFT JOIN concepts c ON c.id = k.concept_id
            WHERE k.topic_id = ?
            ORDER BY k.concept_id IS NULL, c.position, k.position, k.id
            """,
            (topic_id,),
        ).fetchall()


def list_all_tasks():
    """Усі завдання (зі змісту й учительські) — входи селектора; порядок: позиція, id."""
    with get_db() as conn:
        return conn.execute(
            "SELECT id, topic_id, concept_id, position, title, tests_json, expected_output FROM tasks "
            "ORDER BY position, id"
        ).fetchall()


def get_task(task_id):
    with get_db() as conn:
        return conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()


def add_task(topic_id, title, body, starter_code, expected_output, concept_id=None):
    """Завдання вчителя: один прихований тест (tests_json = NULL -> з expected_output), без підказок."""
    with get_db() as conn:
        conn.execute(
            """
            INSERT INTO tasks (topic_id, position, title, body, starter_code, expected_output, concept_id)
            VALUES (?, (SELECT COALESCE(MAX(position), 0) + 1 FROM tasks), ?, ?, ?, ?, ?)
            """,
            (topic_id, title, body, starter_code, expected_output, concept_id),
        )


def task_tests(task):
    """Тести завдання: з tests_json, а якщо його немає — один прихований тест з expected_output."""
    if task["tests_json"]:
        return json.loads(task["tests_json"])
    return [{"stdin": "", "expected": task["expected_output"], "visible": False}]


def task_hints(task):
    """Авторські підказки за рівнями: [{"level": 1, "text": ...}, ...]."""
    return json.loads(task["hints_json"] or "[]")


# ---------- Поняття ----------

def list_concepts():
    with get_db() as conn:
        return conn.execute("SELECT * FROM concepts ORDER BY position").fetchall()


def concept_prereqs():
    """{id поняття: [id передумов]}; є всі поняття (без передумов — порожній список)."""
    with get_db() as conn:
        result = {row["id"]: [] for row in conn.execute("SELECT id FROM concepts ORDER BY position")}
        for row in conn.execute("SELECT concept_id, prereq_id FROM concept_prereq ORDER BY prereq_id"):
            result[row["concept_id"]].append(row["prereq_id"])
    return result


# ---------- Спроби та прогрес ----------

MAX_STORED_OUTPUT = 2000   # скільки символів виводу й помилки одного тесту зберігаємо у спробі


def code_hash(code):
    """sha256 коду без пробілів наприкінці рядків і порожніх рядків у кінці (щоб відрізняти повтор від правки)."""
    lines = [line.rstrip() for line in code.splitlines()]
    while lines and not lines[-1]:
        lines.pop()
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


def stored_results(results):
    """Результати тестів у тому вигляді, в якому їх зберігає спроба (вивід і помилка обрізані до MAX_STORED_OUTPUT).

    Єдине місце обрізання: /api/check діагностує (E4) саме цей вигляд, тож відтворення зі збереженої спроби дає той
    самий діагноз, який бачив учень (R1-025).
    """
    return [
        {"ok": r["ok"], "output": r["output"][:MAX_STORED_OUTPUT], "error": r["error"][:MAX_STORED_OUTPUT],
         "timeout": r["timeout"]}
        for r in results
    ]


def add_attempt(user_id, task_id, code, results, passed, origin="check"):
    """Записує спробу (код і результати кожного тесту, обрізані через stored_results) і повертає її id."""
    stored = stored_results(results)
    with get_db() as conn:
        cur = conn.execute(
            "INSERT INTO attempts (user_id, task_id, code, code_sha256, results_json, passed, origin) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (user_id, task_id, code, code_hash(code), json.dumps(stored, ensure_ascii=False),
             1 if passed else 0, origin),
        )
        return cur.lastrowid


_ATTEMPTS_SELECT = """
    SELECT a.*, k.concept_id FROM attempts a JOIN tasks k ON k.id = a.task_id
"""


def list_attempts(user_id):
    """Усі спроби учня у хронологічному порядку (з concept_id завдання)."""
    with get_db() as conn:
        return conn.execute(_ATTEMPTS_SELECT + " WHERE a.user_id = ? ORDER BY a.id", (user_id,)).fetchall()


def list_attempts_for(user_ids):
    """{user_id: [спроби]} для набору учнів (кожен id є в результаті, навіть без спроб)."""
    result = {uid: [] for uid in user_ids}
    where, params = _in_clause("a.user_id", result)
    with get_db() as conn:
        for row in conn.execute(_ATTEMPTS_SELECT + f" WHERE {where} ORDER BY a.id", params):
            result[row["user_id"]].append(row)
    return result


def done_task_ids(user_id):
    """Завдання, які учень виконав: похідне від спроб (хоч раз passed = 1)."""
    with get_db() as conn:
        rows = conn.execute(
            "SELECT DISTINCT task_id FROM attempts WHERE user_id = ? AND passed = 1", (user_id,))
        return {row["task_id"] for row in rows}


def _percent(done, total):
    return round(done * 100 / total) if total else 0


def get_progress(user_id):
    """Усі курси з кількістю виконаних завдань і відсотком для одного учня (виконані — зі спроб)."""
    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT t.id, t.title, t.description,
                   COUNT(DISTINCT k.id) AS total,
                   COUNT(DISTINCT a.task_id) AS done
            FROM topics t
            LEFT JOIN tasks k ON k.topic_id = t.id
            LEFT JOIN attempts a ON a.task_id = k.id AND a.user_id = ? AND a.passed = 1
            GROUP BY t.id ORDER BY t.position, t.id
            """,
            (user_id,),
        ).fetchall()
    return [dict(row, score=_percent(row["done"], row["total"])) for row in rows]


def progress_table(student_ids=None):
    """Для вчителя: {student_id: {topic_id: відсоток}} — усі учні (None) або лише student_ids."""
    where, params = ("1", []) if student_ids is None else _in_clause("a.user_id", student_ids)
    with get_db() as conn:
        totals = dict(conn.execute(
            "SELECT topic_id, COUNT(*) FROM tasks GROUP BY topic_id"
        ).fetchall())
        rows = conn.execute(
            f"""
            SELECT a.user_id, k.topic_id, COUNT(DISTINCT a.task_id) AS done
            FROM attempts a JOIN tasks k ON k.id = a.task_id
            WHERE a.passed = 1 AND {where}
            GROUP BY a.user_id, k.topic_id
            """,
            params,
        ).fetchall()
    table = {}
    for row in rows:
        score = _percent(row["done"], totals.get(row["topic_id"], 0))
        table.setdefault(row["user_id"], {})[row["topic_id"]] = score
    return table


# ---------- Призначення завдань учителем (WP8) ----------

# id останньої спроби учня (0 — спроб немає): записується в тій самій транзакції, що й дія вчителя
_WATERMARK = "(SELECT COALESCE(MAX(id), 0) FROM attempts WHERE user_id = ?)"


def add_override(student_id, task_id, teacher_id, note):
    """Призначає завдання учневі й повертає id. Попереднє активне призначення скасовується (з записом у журнал)."""
    with get_db() as conn:
        conn.execute("BEGIN IMMEDIATE")          # водяний знак і обидва записи — одна транзакція
        conn.execute(f"UPDATE overrides SET cancelled_at = CURRENT_TIMESTAMP, cancelled_by = ?, "
                     f"cancelled_after_attempt_id = {_WATERMARK} WHERE student_id = ? AND cancelled_at IS NULL",
                     (teacher_id, student_id, student_id))
        cur = conn.execute(f"INSERT INTO overrides (student_id, task_id, teacher_id, note, after_attempt_id) "
                           f"VALUES (?, ?, ?, ?, {_WATERMARK})", (student_id, task_id, teacher_id, note, student_id))
        return cur.lastrowid


def get_override(override_id):
    with get_db() as conn:
        return conn.execute("SELECT * FROM overrides WHERE id = ?", (override_id,)).fetchone()


def active_override(student_id):
    """Чинне (нескасоване) призначення учня або None; чи воно ще потрібне, вирішує селектор (завдання не розв’язане)."""
    with get_db() as conn:
        return conn.execute("SELECT * FROM overrides WHERE student_id = ? AND cancelled_at IS NULL "
                            "ORDER BY id DESC LIMIT 1", (student_id,)).fetchone()


def override_as_of(student_id, attempt_id, moment):
    """Призначення, що діяло на спробі attempt_id: для відтворення рішення на цій спробі (F3).

    Діяло, якщо його створено ДО спроби (after_attempt_id < attempt_id) і не скасовано до неї
    (cancelled_after_attempt_id >= attempt_id). Рядки старої бази без водяних знаків порівнюються за часом
    `moment` ('РРРР-ММ-ДД ГГ:ХХ:СС') — колишнє правило з точністю до секунди.
    """
    with get_db() as conn:
        return conn.execute(
            "SELECT * FROM overrides WHERE student_id = ? "
            "AND (CASE WHEN after_attempt_id IS NULL THEN created_at <= ? ELSE after_attempt_id < ? END) "
            "AND (cancelled_at IS NULL OR CASE WHEN cancelled_after_attempt_id IS NULL THEN cancelled_at > ? "
            "ELSE cancelled_after_attempt_id >= ? END) ORDER BY id DESC LIMIT 1",
            (student_id, moment, attempt_id, moment, attempt_id)).fetchone()


def list_overrides(student_id):
    """Усі призначення учня, найновіші першими (разом зі скасованими), з назвою завдання й логіном вчителя."""
    with get_db() as conn:
        return conn.execute(
            "SELECT o.*, k.title AS task_title, t.username AS teacher_name FROM overrides o "
            "JOIN tasks k ON k.id = o.task_id LEFT JOIN users t ON t.id = o.teacher_id "
            "WHERE o.student_id = ? ORDER BY o.id DESC", (student_id,)).fetchall()


def cancel_override(override_id, teacher_id):
    """Скасовує призначення (рядок лишається в журналі); False, якщо його немає або воно вже скасоване."""
    with get_db() as conn:
        cur = conn.execute(f"UPDATE overrides SET cancelled_at = CURRENT_TIMESTAMP, cancelled_by = ?, "
                           f"cancelled_after_attempt_id = (SELECT COALESCE(MAX(a.id), 0) FROM attempts a "
                           f"WHERE a.user_id = overrides.student_id) "
                           f"WHERE id = ? AND cancelled_at IS NULL", (teacher_id, override_id))
        return cur.rowcount > 0


# ---------- Історія чату та XAI ----------

def save_chat(user_id, user_message, xai, topic_id=None, task_id=None):
    """Зберігає повідомлення учня та повну XAI-відповідь тьютора (dict)."""
    with get_db() as conn:
        conn.execute(
            "INSERT INTO chat_history (user_id, topic_id, task_id, user_message, tutor_response, xai_json) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, topic_id, task_id, user_message, xai["reply"],
             json.dumps(xai, ensure_ascii=False)),
        )


# Заглушка повідомлення, для якого тьютор ще відповідає: її рахує ліміт, але не показує історія (рев’ю WP8, M3)
PENDING_XAI = '{"schema": "pending"}'


def reserve_chat(user_id, limit, seconds, user_message, topic_id=None, task_id=None):
    """Атомарно: якщо за останні `seconds` секунд у користувача менше `limit` повідомлень, вставляє заглушку й
    повертає її id; інакше None. BEGIN IMMEDIATE серіалізує одночасні запити, тож ліміт не обійти паралельністю."""
    with get_db() as conn:
        conn.execute("BEGIN IMMEDIATE")
        used = conn.execute(
            "SELECT COUNT(*) FROM chat_history WHERE user_id = ? AND created_at >= datetime('now', ?)",
            (user_id, f"-{int(seconds)} seconds")).fetchone()[0]
        if used >= limit:
            return None
        cur = conn.execute(
            "INSERT INTO chat_history (user_id, topic_id, task_id, user_message, tutor_response, xai_json) "
            "VALUES (?, ?, ?, ?, '', ?)", (user_id, topic_id, task_id, user_message, PENDING_XAI))
        return cur.lastrowid


def complete_chat(chat_id, xai):
    """Замінює заглушку відповіддю тьютора (повний XAI-запис)."""
    with get_db() as conn:
        conn.execute("UPDATE chat_history SET tutor_response = ?, xai_json = ? WHERE id = ?",
                     (xai["reply"], json.dumps(xai, ensure_ascii=False), chat_id))


def drop_chat(chat_id):
    """Прибирає заглушку, якщо відповісти не вдалося (запит не зараховується до ліміту)."""
    with get_db() as conn:
        conn.execute("DELETE FROM chat_history WHERE id = ? AND xai_json = ?", (chat_id, PENDING_XAI))


def chat_count_since(user_id, seconds):
    """Скільки повідомлень чату користувач надіслав за останні `seconds` секунд (ліміт запитів, S-20)."""
    with get_db() as conn:
        return conn.execute(
            "SELECT COUNT(*) FROM chat_history WHERE user_id = ? AND created_at >= datetime('now', ?)",
            (user_id, f"-{int(seconds)} seconds")).fetchone()[0]


def get_chat_history(user_id, limit=50, topic_id=None):
    """Останні повідомлення учня (усі або лише з одного курсу) у хронологічному порядку."""
    sql = """
        SELECT c.*, t.title AS course_title, k.title AS task_title
        FROM chat_history c
        LEFT JOIN topics t ON t.id = c.topic_id
        LEFT JOIN tasks k ON k.id = c.task_id
        WHERE c.user_id = ? AND c.xai_json != ?
    """
    params = [user_id, PENDING_XAI]
    if topic_id:
        sql += " AND c.topic_id = ?"
        params.append(topic_id)
    with get_db() as conn:
        rows = conn.execute(sql + " ORDER BY c.id DESC LIMIT ?", params + [limit]).fetchall()
    history = []
    for row in reversed(rows):
        item = dict(row)
        item["xai"] = json.loads(row["xai_json"])
        history.append(item)
    return history


def stats():
    """Базова статистика для адміна."""
    with get_db() as conn:
        users_by_role = dict(
            conn.execute("SELECT role, COUNT(*) FROM users GROUP BY role").fetchall()
        )
        count = lambda table: conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        return {
            "users": sum(users_by_role.values()),
            "users_by_role": users_by_role,
            "classes": count("classes"),
            "topics": count("topics"),
            "tasks": count("tasks"),
            "tasks_done": conn.execute(
                "SELECT COUNT(*) FROM (SELECT DISTINCT user_id, task_id FROM attempts WHERE passed = 1)"
            ).fetchone()[0],
            "ai_requests": count("chat_history"),
        }
