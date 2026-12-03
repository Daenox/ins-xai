"""WP2a: завантаження, перевірка й синхронізація content/curriculum.json (SDD-3, SDD-5 WP2a)."""
import copy
import json
import os
import subprocess
import sys

import pytest

import content
import db
import misconceptions
from conftest import FIXTURE_PATH

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REAL_PATH = os.path.join(PROJECT_DIR, "content", "curriculum.json")


def fixture_data():
    with open(FIXTURE_PATH, encoding="utf-8") as f:
        return json.load(f)


def problems_of(data, **kw):
    return content.validate_content(data, **kw)


def has_problem(problems, *needles):
    return any(all(n in p for n in needles) for p in problems)


def task_of(data, slug="for-range-01"):
    return next(t for t in data["tasks"] if t["id"] == slug)


def concept_of(data, slug):
    return next(c for c in data["concepts"] if c["id"] == slug)


# ---------- Завантаження ----------

def test_load_fixture_is_valid():
    data = content.load_content(FIXTURE_PATH, detector_ids=misconceptions.DETECTORS)
    assert data["schema"] == "curriculum/1"
    assert data["meta"]["status"] == "fixture"
    assert (len(data["topics"]), len(data["concepts"]), len(data["tasks"])) == (5, 5, 12)
    assert problems_of(data, detector_ids=misconceptions.DETECTORS) == []


def test_content_path_reads_env_at_call_time(monkeypatch):
    monkeypatch.setenv("INS_CONTENT_PATH", "/x/y.json")
    assert content.content_path() == "/x/y.json"
    monkeypatch.delenv("INS_CONTENT_PATH")
    assert content.content_path() == REAL_PATH


def test_load_uses_env_path_by_default():
    # conftest вказує INS_CONTENT_PATH на фікстуру
    assert content.load_content()["meta"]["status"] == "fixture"


def test_load_collects_all_problems_in_content_error(tmp_path):
    data = fixture_data()
    data["topics"][1]["id"] = data["topics"][0]["id"]       # дубль
    task_of(data)["concept"] = "no-such-concept"            # зламане посилання
    path = tmp_path / "bad.json"
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(content.ContentError) as err:
        content.load_content(str(path))
    assert len(err.value.problems) >= 2
    assert isinstance(err.value, ValueError)


def test_load_rejects_non_json(tmp_path):
    path = tmp_path / "x.json"
    path.write_text("{oops", encoding="utf-8")
    with pytest.raises(content.ContentError):
        content.load_content(str(path))


def test_load_missing_file_is_content_error(tmp_path):
    with pytest.raises(content.ContentError):
        content.load_content(str(tmp_path / "немає.json"))


# ---------- V-C-01..V-C-14 ----------

@pytest.mark.parametrize("key", ["schema", "version", "topics", "concepts", "tasks", "misconceptions"])
def test_rejects_missing_top_level_key(key):
    data = fixture_data()
    del data[key]
    assert has_problem(problems_of(data), key)


def test_rejects_wrong_schema_value():
    data = fixture_data()
    data["schema"] = "curriculum/2"
    assert has_problem(problems_of(data), "schema")


def test_rejects_non_object_document():
    assert problems_of([1, 2]) != []


def test_rejects_duplicate_ids():
    data = fixture_data()
    data["concepts"][1]["id"] = data["concepts"][0]["id"]
    data["tasks"][1]["id"] = data["tasks"][0]["id"]
    data["misconceptions"][1]["id"] = data["misconceptions"][0]["id"]
    problems = problems_of(data)
    assert has_problem(problems, "V-C-02", "concept")
    assert has_problem(problems, "V-C-02", "task")
    assert has_problem(problems, "V-C-02", "misconception")


@pytest.mark.parametrize("bad", ["Loops", "a", "-x", "with space", "x" * 42, "цикли"])
def test_rejects_bad_slug(bad):
    data = fixture_data()
    data["topics"][0]["id"] = bad
    assert has_problem(problems_of(data), "V-C-02")


def test_rejects_bad_misconception_id():
    data = fixture_data()
    data["misconceptions"][0]["id"] = "M-1"
    assert has_problem(problems_of(data), "V-C-02")


def test_rejects_unknown_reference():
    data = fixture_data()
    task_of(data)["concept"] = "no-such"
    task_of(data, "for-range-02")["misconceptions"] = ["M-ZZZ-99"]
    concept_of(data, "for-range")["topic"] = "no-topic"
    concept_of(data, "list-iteration")["prereqs"] = ["ghost"]
    data["misconceptions"][0]["concepts"] = ["ghost-concept"]
    problems = problems_of(data)
    assert len([p for p in problems if "V-C-03" in p]) >= 5


def test_rejects_prereq_not_earlier():
    data = fixture_data()
    concept_of(data, "if-else")["prereqs"] = ["for-range"]   # позиція 3 > 2
    assert has_problem(problems_of(data), "V-C-04")


def test_rejects_self_prereq():
    data = fixture_data()
    concept_of(data, "if-else")["prereqs"] = ["if-else"]
    assert has_problem(problems_of(data), "V-C-04")


def test_rejects_duplicate_positions():
    data = fixture_data()
    data["topics"][1]["position"] = data["topics"][0]["position"]
    data["concepts"][1]["position"] = data["concepts"][0]["position"]
    task_of(data, "for-range-02")["position"] = task_of(data, "for-range-01")["position"]
    problems = problems_of(data)
    assert len([p for p in problems if "V-C-05" in p]) >= 3


def test_rejects_bad_curriculum_ref():
    data = fixture_data()
    concept_of(data, "for-range")["curriculum_refs"] = ["9 ІФО 5.1.1"]
    task_of(data)["curriculum_refs"] = ["8 ІФО 2.1.1"]
    problems = problems_of(data)
    assert len([p for p in problems if "V-C-10" in p]) == 2


def test_rejects_concept_without_refs():
    data = fixture_data()
    concept_of(data, "for-range")["curriculum_refs"] = []
    assert has_problem(problems_of(data), "V-C-10", "for-range")


def test_rejects_title_too_long():
    data = fixture_data()
    concept_of(data, "for-range")["title"] = "Один два три чотири п'ять шість"        # 6 слів > 5
    task_of(data)["title"] = "Один два три чотири п'ять шість сім"                   # 7 слів > 6
    data["topics"][0]["title"] = ""
    task_of(data, "for-range-02")["title"] = "Назва з «лапками»"
    problems = problems_of(data)
    assert len([p for p in problems if "V-C-06" in p]) == 4


def test_rejects_task_without_visible_test():
    data = fixture_data()
    for t in task_of(data)["tests"]:
        t["visible"] = False
    assert has_problem(problems_of(data), "V-C-07", "for-range-01")


def test_rejects_task_without_tests_or_empty_expected():
    data = fixture_data()
    task_of(data)["tests"] = []
    task_of(data, "for-range-02")["tests"][0]["expected"] = ""
    task_of(data, "for-range-03")["tests"][0]["stdin"] = 5
    task_of(data, "algorithms-01")["tests"][0]["visible"] = "yes"
    problems = problems_of(data)
    assert len([p for p in problems if "V-C-07" in p]) >= 4


def test_rejects_stdin_task_without_hidden_test():
    data = fixture_data()
    task = task_of(data, "if-else-01")                      # у фікстурі: видимий + прихований тест
    task["tests"] = [t for t in task["tests"] if t["visible"]]
    assert task["tests"][0]["stdin"] != ""
    assert has_problem(problems_of(data), "V-C-07", "if-else-01")


def test_rejects_hint_levels_out_of_order():
    data = fixture_data()
    task_of(data)["hints"] = [{"level": 2, "text": "б"}, {"level": 1, "text": "а"}]
    task_of(data, "for-range-02")["hints"] = [{"level": 1, "text": "а"}, {"level": 1, "text": "б"}]
    task_of(data, "for-range-03")["hints"] = [{"level": 1, "text": "а"}, {"level": 3, "text": "в"}]   # немає рівня 2
    task_of(data, "algorithms-01")["hints"] = [{"level": 1, "text": "а"}, {"level": 2, "text": " "}]
    task_of(data, "algorithms-02")["hints"] = [{"level": 1, "text": "а"}, {"level": 5, "text": "в"}]
    problems = problems_of(data)
    assert len([p for p in problems if "V-C-08" in p]) == 5


def test_rejects_missing_reference_solution():
    data = fixture_data()
    task_of(data)["reference_solution"] = "  "
    assert has_problem(problems_of(data), "V-C-09")


def test_min_tasks_enforced_only_for_final():
    data = fixture_data()                                    # status = fixture, у поняттях по 2-3 завдання
    assert not has_problem(problems_of(data), "V-C-11")
    data["meta"]["status"] = "final"
    assert has_problem(problems_of(data), "V-C-11")
    assert content.MIN_TASKS_PER_CONCEPT == 4


def test_rejects_bad_misconception_fields():
    data = fixture_data()
    m = data["misconceptions"]
    m[0]["error_class"] = "oops"
    m[1]["priority"] = "10"
    m[2]["sources"] = []
    m[3]["sources"] = ["bad key!"]
    m[4]["student_hint"] = ""
    m[5]["teacher_note"] = " "
    assert len([p for p in problems_of(data) if "V-C-12" in p]) == 6


def test_design_assumption_allows_empty_sources():
    # Розширення схеми WP5b: правило без прямого джерела має явну позначку проєктного припущення
    data = fixture_data()
    m = data["misconceptions"][0]
    m["sources"] = []
    assert has_problem(problems_of(data), "V-C-12", m["id"])
    m["design_assumption"] = "Прямого джерела немає: шаблон — проєктне припущення автора."
    assert problems_of(data) == []
    m["sources"] = ["kohn2019"]                      # джерела й позначка можуть бути разом
    assert problems_of(data) == []


@pytest.mark.parametrize("bad", ["", "  ", 5, ["текст"]])
def test_design_assumption_must_be_text(bad):
    data = fixture_data()
    data["misconceptions"][0]["design_assumption"] = bad
    assert has_problem(problems_of(data), "V-C-12", "design_assumption")


def test_catalogue_matches_detector_registry():
    data = fixture_data()
    cat = content.catalogue(data)
    assert set(cat) == set(misconceptions.DETECTORS)
    assert problems_of(data, detector_ids=misconceptions.DETECTORS) == []
    # зайве або відсутнє правило виявляється лише коли передано реєстр
    del data["misconceptions"][0]
    data["misconceptions"].append({**copy.deepcopy(data["misconceptions"][0]), "id": "M-XYZ-01"})
    assert problems_of(data) == []
    problems = problems_of(data, detector_ids=misconceptions.DETECTORS)
    assert has_problem(problems, "V-C-13", "M-XYZ-01")
    assert has_problem(problems, "V-C-13", "M-ASSIGN-01")


def test_catalogue_entries_feed_diagnose():
    cat = content.catalogue(fixture_data())
    assert cat["M-RANGE-01"]["error_class"] == "logic"
    assert isinstance(cat["M-RANGE-01"]["priority"], int)
    assert cat["M-SYN-01"]["sources"]


def test_rejects_size_caps():
    data = fixture_data()
    task_of(data)["statement"] = "я" * 601
    task_of(data, "for-range-02")["starter_code"] = "x" * 2001
    task_of(data, "for-range-03")["tests"][0]["expected"] = "y" * 2001
    assert len([p for p in problems_of(data) if "V-C-14" in p]) == 3


def test_validate_survives_garbage_types():
    data = fixture_data()
    data["tasks"][0] = "not a dict"
    data["concepts"][0]["prereqs"] = "x"
    data["misconceptions"][0] = None
    problems = problems_of(data)
    assert isinstance(problems, list) and problems


# ---------- Еталонні розв'язки (код виконується лише в тестах, у підпроцесі) ----------

def reference_runs(data):
    """Трійки (завдання, тест, завершений підпроцес еталонного розв'язку)."""
    for task in data["tasks"]:
        for test in task["tests"]:
            proc = subprocess.run(
                [sys.executable, "-I", "-X", "utf8", "-c", task["reference_solution"]],
                input=test["stdin"], capture_output=True, text=True, encoding="utf-8",
                timeout=20,
            )
            yield task, test, proc


def test_reference_solutions_produce_expected_output():
    for path in (FIXTURE_PATH, REAL_PATH):
        data = content.load_content(path)
        for task, test, proc in reference_runs(data):
            assert proc.returncode == 0, (task["id"], proc.stderr)
            assert misconceptions.normalize_output(proc.stdout) == misconceptions.normalize_output(test["expected"]), \
                task["id"]


def test_hints_do_not_repeat_reference_solution_lines():
    # Підказки не розкривають розв'язок: жоден довгий рядок еталона не повторюється в тексті підказки
    for task in fixture_data()["tasks"] + content.load_content(REAL_PATH)["tasks"]:
        solution_lines = [ln.strip() for ln in task["reference_solution"].splitlines() if len(ln.strip()) > 12]
        for hint in task["hints"]:
            for line in solution_lines:
                assert line not in hint["text"], (task["id"], line)


# ---------- Синхронізація з БД ----------

def counts(conn):
    return {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
            for t in ("topics", "concepts", "tasks", "concept_prereq")}


def dump(conn):
    out = {}
    for table, order in (("topics", "id"), ("concepts", "id"), ("tasks", "id"),
                         ("concept_prereq", "concept_id, prereq_id")):
        out[table] = [tuple(r) for r in conn.execute(f"SELECT * FROM {table} ORDER BY {order}")]
    return out


def test_init_db_syncs_fixture_counts(temp_db):
    with db.get_db() as conn:
        assert counts(conn) == {"topics": 5, "concepts": 5, "tasks": 12, "concept_prereq": 5}
        row = conn.execute("SELECT * FROM tasks WHERE slug = 'for-range-01'").fetchone()
        assert row["concept_id"] == "for-range"
        assert json.loads(row["tests_json"])[0]["expected"] == "1\n2\n3\n4\n5"
        assert row["reference_solution"].strip().startswith("for")
        assert [h["level"] for h in json.loads(row["hints_json"])] == [1, 2]


def test_sync_is_idempotent(temp_db):
    with db.get_db() as conn:
        before = dump(conn)
        data = content.load_content()
        content.sync_to_db(conn, data)
        content.sync_to_db(conn, data)
        assert dump(conn) == before
    db.init_db()
    db.init_db()
    with db.get_db() as conn:
        assert dump(conn) == before


def test_sync_returns_counts(temp_db):
    with db.get_db() as conn:
        assert content.sync_to_db(conn, content.load_content()) == {"topics": 5, "concepts": 5, "tasks": 12}


def test_sync_restores_deleted_content_task(temp_db):
    # Замінює baseline test_init_db_does_not_reseed_deleted_task: файл контенту — джерело істини
    with db.get_db() as conn:
        conn.execute("DELETE FROM tasks WHERE title = 'Факторіал'")
        assert conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0] == 11
    db.init_db()
    with db.get_db() as conn:
        assert conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0] == 12
        assert conn.execute("SELECT COUNT(*) FROM tasks WHERE title = 'Факторіал'").fetchone()[0] == 1


def test_sync_keeps_teacher_tasks(temp_db):
    topic = db.list_topics()[0]
    db.add_task(topic["id"], "Моє завдання", "умова", "", "42")
    db.add_topic("Мій курс", "")
    db.init_db()
    with db.get_db() as conn:
        mine = conn.execute("SELECT * FROM tasks WHERE title = 'Моє завдання'").fetchall()
        assert len(mine) == 1 and mine[0]["slug"] is None and mine[0]["concept_id"] is None
        assert conn.execute("SELECT COUNT(*) FROM topics WHERE title = 'Мій курс'").fetchone()[0] == 1
        assert conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0] == 13


def test_sync_updates_changed_fields_and_never_deletes(temp_db):
    data = fixture_data()
    task_of(data)["title"] = "Нова назва"
    task_of(data)["tests"][0]["expected"] = "1\n2\n3\n4\n5\n6"
    task_of(data)["hints"].append({"level": 3, "text": "третя"})
    data["tasks"] = [t for t in data["tasks"] if t["id"] != "algorithms-02"]      # зник із файлу
    concept_of(data, "algorithms")["prereqs"] = ["output-and-vars"]
    with db.get_db() as conn:
        content.sync_to_db(conn, data)
        row = conn.execute("SELECT * FROM tasks WHERE slug = 'for-range-01'").fetchone()
        assert row["title"] == "Нова назва"
        assert json.loads(row["tests_json"])[0]["expected"].endswith("6")
        assert len(json.loads(row["hints_json"])) == 3
        # рядок, якого більше немає у файлі, не видаляється
        assert conn.execute("SELECT COUNT(*) FROM tasks WHERE slug = 'algorithms-02'").fetchone()[0] == 1
        prereqs = [r["prereq_id"] for r in conn.execute(
            "SELECT prereq_id FROM concept_prereq WHERE concept_id = 'algorithms'")]
        assert prereqs == ["output-and-vars"]


def test_sync_logs_warning_for_rows_missing_from_file(temp_db, caplog):
    data = fixture_data()
    data["tasks"] = [t for t in data["tasks"] if t["id"] != "algorithms-02"]
    with caplog.at_level("WARNING"):
        with db.get_db() as conn:
            content.sync_to_db(conn, data)
    assert any("algorithms-02" in r.getMessage() for r in caplog.records)


def test_sync_adopts_existing_unslugged_topics_with_same_title(tmp_path, monkeypatch):
    """Стара БД із сід-курсами без slug: синхронізація не падає на UNIQUE(title), а «усиновлює» курс."""
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "old.db"))
    with db.get_db() as conn:
        conn.executescript("""
            CREATE TABLE topics (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT UNIQUE NOT NULL,
                                 description TEXT NOT NULL DEFAULT '');
            CREATE TABLE tasks (id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic_id INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
                position INTEGER NOT NULL DEFAULT 0, title TEXT NOT NULL, body TEXT NOT NULL DEFAULT '',
                starter_code TEXT NOT NULL DEFAULT '', expected_output TEXT NOT NULL DEFAULT '');
            INSERT INTO topics (title, description) VALUES ('Цикли', 'старий опис');
            INSERT INTO tasks (topic_id, position, title, expected_output) VALUES (1, 0, 'Від 1 до 5', '1');
        """)
    db.init_db()
    with db.get_db() as conn:
        topics = conn.execute("SELECT * FROM topics WHERE title = 'Цикли'").fetchall()
        assert len(topics) == 1 and topics[0]["id"] == 1 and topics[0]["slug"] == "loops"
        assert topics[0]["description"] != "старий опис"
        assert conn.execute("SELECT COUNT(*) FROM topics").fetchone()[0] == 5
        # старе завдання лишилося як завдання вчителя (без slug і поняття), нове створено поряд
        old = conn.execute("SELECT * FROM tasks WHERE id = 1").fetchone()
        assert old["slug"] is None and old["concept_id"] is None
        assert conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0] == 13


def test_new_database_has_new_columns_and_indexes(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "new.db"))
    db.init_db()
    with db.get_db() as conn:
        for table, column in (("topics", "slug"), ("topics", "position"), ("tasks", "slug"),
                              ("tasks", "concept_id"), ("tasks", "tests_json"), ("tasks", "hints_json"),
                              ("tasks", "reference_solution")):
            assert column in [r["name"] for r in conn.execute(f"PRAGMA table_info({table})")], (table, column)
        names = {r["name"] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='index'")}
        assert {"idx_topics_slug", "idx_tasks_slug", "idx_attempts_user"} <= names


def test_slugs_are_unique_but_null_slugs_may_repeat(temp_db):
    with db.get_db() as conn:
        with pytest.raises(Exception):
            conn.execute("INSERT INTO topics (title, description, slug) VALUES ('Інший', '', 'loops')")
    topic_id = db.list_topics()[0]["id"]
    db.add_task(topic_id, "Т", "", "", "x")
    db.add_task(topic_id, "Т", "", "", "x")      # без slug — дублікати дозволені


def test_list_topics_ordered_by_position(temp_db):
    with db.get_db() as conn:
        conn.execute("UPDATE topics SET position = 99 WHERE slug = 'python-basics'")
    assert db.list_topics()[-1]["slug"] == "python-basics"


def test_list_tasks_ordered_by_concept_then_task_position_teacher_last(temp_db):
    topic = db.list_topics()[0]
    db.add_task(topic["id"], "Моє", "", "", "")
    titles = [t["title"] for t in db.list_tasks(topic["id"])]
    assert titles == ["Привіт, світе", "Сума змінних", "Довжина рядка", "Моє"]


def test_list_concepts_and_prereqs(temp_db):
    concepts = db.list_concepts()
    assert [c["id"] for c in concepts] == ["output-and-vars", "if-else", "for-range", "list-iteration", "algorithms"]
    prereqs = db.concept_prereqs()
    assert prereqs["output-and-vars"] == []
    assert prereqs["for-range"] == ["if-else"]
    assert sorted(prereqs["algorithms"]) == ["for-range", "list-iteration"]


# ---------- Реальний файл ----------

def test_real_curriculum_json_is_valid():
    data = content.load_content(REAL_PATH, detector_ids=misconceptions.DETECTORS)
    assert data["meta"]["status"] == "final"               # WP2b: V-C-11 (мінімум завдань на поняття) діє
    assert problems_of(data, detector_ids=misconceptions.DETECTORS) == []


def test_importing_app_validates_content_against_registry(tmp_path):
    bad = fixture_data()
    del bad["misconceptions"][0]
    path = tmp_path / "bad.json"
    path.write_text(json.dumps(bad, ensure_ascii=False), encoding="utf-8")
    env = dict(os.environ, INS_CONTENT_PATH=str(path), INS_DB_PATH=str(tmp_path / "x.db"), PYTHONUTF8="1")
    proc = subprocess.run([sys.executable, "-c", "import app"], cwd=PROJECT_DIR, env=env,
                          capture_output=True, text=True, encoding="utf-8")
    assert proc.returncode != 0 and "V-C-13" in proc.stderr


# ---------- WP6: підказки для учня в межах правил тексту (xai-design §9.2, §9.3 E4) ----------

@pytest.mark.parametrize("path", [FIXTURE_PATH, REAL_PATH])
def test_student_hints_respect_limits(path):
    import explain

    data = content.load_content(path)
    problems = []
    for m in data["misconceptions"]:
        hint = m["student_hint"]
        problems += [(m["id"], v) for v in explain.check_student_text(hint)]
        if len(explain.split_sentences(hint)) > 1:          # E4 next: не більше одного речення
            problems.append((m["id"], "більше одного речення"))
    for t in data["tasks"]:
        for h in t["hints"]:
            problems += [(t["id"], h["level"], v) for v in explain.check_student_text(h["text"])]
    assert problems == []
