"""Зміст курсу: завантаження, перевірка й синхронізація з БД файлу content/curriculum.json (схема curriculum/1).

Файл — джерело істини для тем, понять, завдань (тести, підказки, еталонні розв'язки) і каталогу хибних уявлень.
Запис каталогу має непорожні `sources` (перевірені ключі джерел) і/або позначку `design_assumption` (текст: яку
частину правила автор не підтверджує прямим джерелом). Порожні `sources` дозволено лише з такою позначкою (WP5b).
Модуль нічого не виконує з вмісту файлу: еталонні розв'язки запускаються лише в тестах (у підпроцесі).
Залежить лише від стандартної бібліотеки; `db.py` викликає `sync_to_db`, `app.py` — `load_content`.
"""
import json
import logging
import os
import re
from typing import Mapping

log = logging.getLogger(__name__)

SCHEMA_ID = "curriculum/1"
MIN_TASKS_PER_CONCEPT = 4          # A-CNT-1: випливає з k(P(L0)) = 3 (xai-design)
CURRICULUM_REF = re.compile(r"^9 ІФО [1-4]\.[1-5]\.[0-9]+(-[0-9]+)?$")
SLUG = re.compile(r"^[a-z0-9][a-z0-9-]{1,40}$")
MISCONCEPTION_ID = re.compile(r"^M-[A-Z]+-[0-9]{2}$")
CITEKEY = re.compile(r"^[A-Za-z][A-Za-z0-9_:-]*$")
ERROR_CLASSES = ("syntax", "runtime", "logic")
TOP_KEYS = ("schema", "version", "topics", "concepts", "tasks", "misconceptions")
MAX_CONCEPT_TITLE_WORDS = 5
MAX_TASK_TITLE_WORDS = 6
MAX_STATEMENT = 600
MAX_STARTER = 2000
MAX_EXPECTED = 2000


class ContentError(ValueError):
    """Файл змісту не пройшов перевірку; `problems` — усі знайдені проблеми."""

    def __init__(self, problems):
        self.problems = list(problems)
        super().__init__("\n".join(self.problems))


def content_path():
    """Шлях до файлу змісту: env INS_CONTENT_PATH (тести), інакше content/curriculum.json поруч із модулем."""
    return os.getenv("INS_CONTENT_PATH") or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "content", "curriculum.json")


def load_content(path=None, detector_ids=None):
    """Читає й перевіряє файл змісту; за будь-яких проблем кидає ContentError (з усіма проблемами одразу)."""
    path = path or content_path()
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        raise ContentError([f"V-C-01: не вдалося прочитати {path}: {e}"]) from e
    problems = validate_content(data, detector_ids)
    if problems:
        raise ContentError(problems)
    return data


# ---------- Перевірка ----------

def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def validate_content(data, detector_ids=None):
    """Повертає список проблем (порожній — зміст коректний). Правила V-C-01..V-C-14 (software-spec SDD-3.2)."""
    problems = []

    def add(rule, message):
        problems.append(f"{rule}: {message}")

    if not isinstance(data, Mapping):
        return ["V-C-01: документ має бути JSON-об'єктом"]

    # V-C-01: ключі верхнього рівня
    for key in TOP_KEYS:
        if key not in data:
            add("V-C-01", f"немає обов'язкового ключа `{key}`")
    if "schema" in data and data["schema"] != SCHEMA_ID:
        add("V-C-01", f"`schema` має дорівнювати `{SCHEMA_ID}`")

    def items(key):
        """Елементи колекції, що є об'єктами; решту відзначаємо як проблему й пропускаємо."""
        value = data.get(key)
        if value is None:
            return []
        if not isinstance(value, list):
            add("V-C-01", f"`{key}` має бути списком")
            return []
        good = []
        for n, item in enumerate(value):
            if isinstance(item, Mapping):
                good.append(item)
            else:
                add("V-C-01", f"`{key}[{n}]` має бути об'єктом")
        return good

    topics, concepts = items("topics"), items("concepts")
    tasks, miscs = items("tasks"), items("misconceptions")

    # V-C-02: унікальні id і формат
    def ids_of(kind, collection, pattern):
        seen = set()
        for item in collection:
            item_id = item.get("id")
            if not isinstance(item_id, str) or not pattern.fullmatch(item_id):
                add("V-C-02", f"{kind}: некоректний id {item_id!r}")
            elif item_id in seen:
                add("V-C-02", f"{kind}: повторюваний id `{item_id}`")
            else:
                seen.add(item_id)
        return seen

    topic_ids = ids_of("topic", topics, SLUG)
    concept_ids = ids_of("concept", concepts, SLUG)
    task_ids = ids_of("task", tasks, SLUG)
    misc_ids = ids_of("misconception", miscs, MISCONCEPTION_ID)

    def label(item):
        return f"`{item.get('id')}`"

    def str_list(item, key, kind):
        """Поле-список рядків (відсутнє = порожній); помилка типу — проблема V-C-03/інше за викликом."""
        value = item.get(key, [])
        if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
            add("V-C-01", f"{kind} {label(item)}: `{key}` має бути списком рядків")
            return []
        return value

    # V-C-03: посилання
    for c in concepts:
        if c.get("topic") not in topic_ids:
            add("V-C-03", f"concept {label(c)}: невідома тема {c.get('topic')!r}")
        for p in str_list(c, "prereqs", "concept"):
            if p not in concept_ids:
                add("V-C-03", f"concept {label(c)}: невідома передумова {p!r}")
    for t in tasks:
        if t.get("concept") not in concept_ids:
            add("V-C-03", f"task {label(t)}: невідоме поняття {t.get('concept')!r}")
        for m in str_list(t, "misconceptions", "task"):
            if m not in misc_ids:
                add("V-C-03", f"task {label(t)}: невідоме хибне уявлення {m!r}")
    for m in miscs:
        for c in str_list(m, "concepts", "misconception"):
            if c not in concept_ids:
                add("V-C-03", f"misconception {label(m)}: невідоме поняття {c!r}")

    # V-C-05: позиції (цілі; теми й поняття — унікальні глобально, завдання — у межах поняття)
    def check_positions(kind, collection, group=lambda item: None):
        seen = {}
        for item in collection:
            pos = item.get("position")
            if not _is_int(pos):
                add("V-C-05", f"{kind} {label(item)}: `position` має бути цілим числом")
                continue
            key = (group(item), pos)
            if key in seen:
                add("V-C-05", f"{kind} {label(item)}: позиція {pos} уже зайнята `{seen[key]}`")
            else:
                seen[key] = item.get("id")

    check_positions("topic", topics)
    check_positions("concept", concepts)
    check_positions("task", tasks, group=lambda t: t.get("concept"))

    # V-C-04: передумова має меншу позицію (топологічний порядок => немає циклів)
    position = {c.get("id"): c.get("position") for c in concepts if _is_int(c.get("position"))}
    for c in concepts:
        for p in c.get("prereqs", []) if isinstance(c.get("prereqs"), list) else []:
            if p in position and c.get("id") in position and position[p] >= position[c["id"]]:
                add("V-C-04", f"concept {label(c)}: передумова `{p}` має стояти раніше (менша позиція)")

    # V-C-06: назви
    def check_title(kind, item, max_words=None):
        title = item.get("title")
        if not _text(title):
            add("V-C-06", f"{kind} {label(item)}: порожня назва")
            return
        if "«" in title or "»" in title:
            add("V-C-06", f"{kind} {label(item)}: назва не має містити « або »")
        if max_words is not None and len(title.split()) > max_words:
            add("V-C-06", f"{kind} {label(item)}: назва довша за {max_words} слів")

    for t in topics:
        check_title("topic", t)
    for c in concepts:
        check_title("concept", c, MAX_CONCEPT_TITLE_WORDS)
    for t in tasks:
        check_title("task", t, MAX_TASK_TITLE_WORDS)
    for m in miscs:
        check_title("misconception", m)

    # V-C-07: тести; V-C-14: обмеження розміру
    for t in tasks:
        check_tests(t, add, label(t))
        statement, starter = t.get("statement"), t.get("starter_code", "")
        if not _text(statement):
            add("V-C-14", f"task {label(t)}: порожня умова (`statement`)")
        elif len(statement) > MAX_STATEMENT:
            add("V-C-14", f"task {label(t)}: умова довша за {MAX_STATEMENT} символів")
        if not isinstance(starter, str):
            add("V-C-14", f"task {label(t)}: `starter_code` має бути рядком")
        elif len(starter) > MAX_STARTER:
            add("V-C-14", f"task {label(t)}: стартовий код довший за {MAX_STARTER} символів")

    # V-C-08: підказки; V-C-09: еталонний розв'язок
    for t in tasks:
        reasons = hint_problems(t.get("hints"))
        if reasons:
            add("V-C-08", f"task {label(t)}: " + "; ".join(reasons))
        if not _text(t.get("reference_solution")):
            add("V-C-09", f"task {label(t)}: порожній `reference_solution`")

    # V-C-10: коди програми
    def check_refs(kind, item, required):
        refs = item.get("curriculum_refs", [])
        if not isinstance(refs, list):
            add("V-C-10", f"{kind} {label(item)}: `curriculum_refs` має бути списком")
            return
        if required and not refs:
            add("V-C-10", f"{kind} {label(item)}: потрібен хоча б один код `curriculum_refs`")
        for ref in refs:
            if not isinstance(ref, str) or not CURRICULUM_REF.fullmatch(ref):
                add("V-C-10", f"{kind} {label(item)}: некоректний код програми {ref!r}")

    for c in concepts:
        check_refs("concept", c, required=True)
    for t in tasks:
        check_refs("task", t, required=False)

    # V-C-11: мінімум завдань на поняття — лише для фінального змісту
    meta = data.get("meta")
    if isinstance(meta, Mapping) and meta.get("status") == "final":
        per_concept = {}
        for t in tasks:
            per_concept[t.get("concept")] = per_concept.get(t.get("concept"), 0) + 1
        for c in concepts:
            have = per_concept.get(c.get("id"), 0)
            if have < MIN_TASKS_PER_CONCEPT:
                add("V-C-11", f"concept {label(c)}: завдань {have}, потрібно щонайменше {MIN_TASKS_PER_CONCEPT}")

    # V-C-12: хибні уявлення
    for m in miscs:
        if m.get("error_class") not in ERROR_CLASSES:
            add("V-C-12", f"misconception {label(m)}: `error_class` має бути одним із {ERROR_CLASSES}")
        if not _is_int(m.get("priority")):
            add("V-C-12", f"misconception {label(m)}: `priority` має бути цілим числом")
        sources = m.get("sources")
        assumption = m.get("design_assumption")
        if "design_assumption" in m and not _text(assumption):
            add("V-C-12", f"misconception {label(m)}: `design_assumption` має бути непорожнім текстом")
        if not isinstance(sources, list) or (not sources and not _text(assumption)):
            add("V-C-12", f"misconception {label(m)}: потрібен непорожній список `sources` "
                          "(або позначка `design_assumption`, якщо прямого джерела немає)")
        else:
            for s in sources:
                if not isinstance(s, str) or not CITEKEY.fullmatch(s):
                    add("V-C-12", f"misconception {label(m)}: некоректний ключ джерела {s!r}")
        for field in ("student_hint", "teacher_note"):
            if not _text(m.get(field)):
                add("V-C-12", f"misconception {label(m)}: порожнє поле `{field}`")

    # V-C-13: каталог збігається з реєстром детекторів (лише коли реєстр передано)
    if detector_ids is not None:
        registry = set(detector_ids)
        for m_id in sorted(misc_ids - registry):
            add("V-C-13", f"misconception `{m_id}` немає в реєстрі детекторів")
        for m_id in sorted(registry - misc_ids):
            add("V-C-13", f"детектор `{m_id}` немає в каталозі хибних уявлень")

    return problems


def check_tests(task, add, label):
    """V-C-07 і V-C-14 для тестів одного завдання."""
    tests = task.get("tests")
    if not isinstance(tests, list) or not tests:
        add("V-C-07", f"task {label}: потрібен хоча б один тест")
        return
    visible = hidden = 0
    has_stdin = False
    for n, test in enumerate(tests):
        where = f"task {label}, тест {n + 1}"
        if not isinstance(test, Mapping):
            add("V-C-07", f"{where}: має бути об'єктом")
            continue
        stdin, expected, vis = test.get("stdin"), test.get("expected"), test.get("visible")
        if not isinstance(stdin, str):
            add("V-C-07", f"{where}: `stdin` має бути рядком")
        elif stdin:
            has_stdin = True
        if not _text(expected):
            add("V-C-07", f"{where}: `expected` має бути непорожнім рядком")
        elif len(expected) > MAX_EXPECTED:
            add("V-C-14", f"{where}: `expected` довший за {MAX_EXPECTED} символів")
        if not isinstance(vis, bool):
            add("V-C-07", f"{where}: `visible` має бути true або false")
        elif vis:
            visible += 1
        else:
            hidden += 1
    if visible == 0:
        add("V-C-07", f"task {label}: потрібен хоча б один видимий тест")
    if has_stdin and hidden == 0:
        add("V-C-07", f"task {label}: є вхідні дані, тож потрібен хоча б один прихований тест")


def hint_problems(hints):
    """Причини, чому підказки некоректні (V-C-08); порожній список — усе гаразд."""
    if not isinstance(hints, list):
        return ["`hints` має бути списком"]
    reasons, levels = [], []
    for hint in hints:
        if not isinstance(hint, Mapping):
            reasons.append("підказка має бути об'єктом")
            continue
        level = hint.get("level")
        if not _is_int(level) or not 1 <= level <= 4:
            reasons.append(f"рівень {level!r} поза межами 1..4")
        else:
            levels.append(level)
        if not _text(hint.get("text")):
            reasons.append("порожній текст підказки")
    if any(b <= a for a, b in zip(levels, levels[1:])):
        reasons.append("рівні мають бути унікальними й зростати")
    for needed in (1, 2):
        if needed not in levels:
            reasons.append(f"немає підказки рівня {needed}")
    return reasons


# ---------- Каталог хибних уявлень ----------

def catalogue(data):
    """{id хибного уявлення: запис каталогу} — у формі, яку читає misconceptions.diagnose."""
    return {m["id"]: dict(m) for m in data["misconceptions"]}


# ---------- Синхронізація з БД ----------

def _dumps(value):
    return json.dumps(value, ensure_ascii=False)


def sync_to_db(conn, data):
    """Додає/оновлює теми, поняття, завдання й передумови за slug; нічого не видаляє.

    Рядки без slug (теми й завдання вчителя) не змінюються, окрім теми зі збіжною назвою:
    така «усиновлюється» (їй призначається slug), бо назва теми унікальна.
    Повертає кількість оброблених рядків: {"topics": n, "concepts": n, "tasks": n}.
    """
    topic_db_id = {}
    for t in data["topics"]:
        row = conn.execute("SELECT id FROM topics WHERE slug = ?", (t["id"],)).fetchone()
        if row is None:
            row = conn.execute(
                "SELECT id FROM topics WHERE slug IS NULL AND title = ?", (t["title"],)).fetchone()
        if row is None:
            cur = conn.execute(
                "INSERT INTO topics (slug, title, description, position) VALUES (?, ?, ?, ?)",
                (t["id"], t["title"], t.get("description", ""), t["position"]))
            topic_db_id[t["id"]] = cur.lastrowid
        else:
            conn.execute(
                "UPDATE topics SET slug = ?, title = ?, description = ?, position = ? WHERE id = ?",
                (t["id"], t["title"], t.get("description", ""), t["position"], row[0]))
            topic_db_id[t["id"]] = row[0]

    concept_topic = {}
    for c in data["concepts"]:
        concept_topic[c["id"]] = topic_db_id[c["topic"]]
        conn.execute(
            """
            INSERT INTO concepts (id, topic_id, position, title, description, curriculum_refs)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET topic_id = excluded.topic_id, position = excluded.position,
                title = excluded.title, description = excluded.description,
                curriculum_refs = excluded.curriculum_refs
            """,
            (c["id"], topic_db_id[c["topic"]], c["position"], c["title"], c.get("description", ""),
             _dumps(c.get("curriculum_refs", []))))
    for c in data["concepts"]:                       # передумови: після того, як усі поняття вже існують
        conn.execute("DELETE FROM concept_prereq WHERE concept_id = ?", (c["id"],))
        conn.executemany("INSERT INTO concept_prereq (concept_id, prereq_id) VALUES (?, ?)",
                         [(c["id"], p) for p in c.get("prereqs", [])])

    for t in data["tasks"]:
        values = (concept_topic[t["concept"]], t["position"], t["title"], t["statement"],
                  t.get("starter_code", ""), t["concept"], _dumps(t["tests"]), _dumps(t["hints"]),
                  t["reference_solution"])
        row = conn.execute("SELECT id FROM tasks WHERE slug = ?", (t["id"],)).fetchone()
        if row is None:
            conn.execute(
                """
                INSERT INTO tasks (topic_id, position, title, body, starter_code, expected_output,
                                   concept_id, tests_json, hints_json, reference_solution, slug)
                VALUES (?, ?, ?, ?, ?, '', ?, ?, ?, ?, ?)
                """, values + (t["id"],))
        else:
            conn.execute(
                """
                UPDATE tasks SET topic_id = ?, position = ?, title = ?, body = ?, starter_code = ?,
                    expected_output = '', concept_id = ?, tests_json = ?, hints_json = ?,
                    reference_solution = ? WHERE id = ?
                """, values + (row[0],))

    _warn_about_missing(conn, "topics", {t["id"] for t in data["topics"]})
    _warn_about_missing(conn, "concepts", {c["id"] for c in data["concepts"]}, column="id")
    _warn_about_missing(conn, "tasks", {t["id"] for t in data["tasks"]})
    return {"topics": len(data["topics"]), "concepts": len(data["concepts"]), "tasks": len(data["tasks"])}


def _warn_about_missing(conn, table, known, column="slug"):
    """Рядки змісту, яких уже немає у файлі, лишаються в БД (нічого не видаляємо), але про це попереджаємо."""
    for (slug,) in conn.execute(f"SELECT {column} FROM {table} WHERE {column} IS NOT NULL").fetchall():
        if slug not in known:
            log.warning("У БД є %s `%s`, якого немає у файлі змісту; рядок залишено без змін.", table, slug)
