"""Tests for scripts/screens/demo_seed.py (WP10): synthetic demo database, deterministic, no real names."""
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "screens"))

import demo_seed  # noqa: E402


def _dump(path):
    """Content of the demo DB without salted hashes and timestamps."""
    conn = sqlite3.connect(path)
    try:
        users = conn.execute("SELECT username, role, class_id FROM users ORDER BY id").fetchall()
        attempts = conn.execute(
            "SELECT u.username, a.task_id, a.code, a.results_json, a.passed "
            "FROM attempts a JOIN users u ON u.id = a.user_id ORDER BY a.id").fetchall()
        chats = conn.execute("SELECT user_id, user_message FROM chat_history ORDER BY id").fetchall()
        return users, attempts, chats
    finally:
        conn.close()


def test_demo_seed_is_deterministic(tmp_path):
    a, b, c = (str(tmp_path / n) for n in ("a.db", "b.db", "c.db"))
    demo_seed.seed(a, seed=7)
    demo_seed.seed(b, seed=7)
    demo_seed.seed(c, seed=8)
    assert _dump(a) == _dump(b)
    assert _dump(a)[1], "no attempts generated"
    assert _dump(a) != _dump(c)


def test_demo_seed_uses_no_real_names(tmp_path):
    path = str(tmp_path / "demo.db")
    demo_seed.seed(path, seed=7)
    users, _, _ = _dump(path)
    names = [u[0] for u in users]
    assert {"admin", "teacher", "student"} <= set(names)
    pupils = [n for n in names if n not in ("admin", "teacher", "student")]
    assert len(pupils) >= 6
    for n in pupils:
        assert re.fullmatch(r"Учень \d+", n), n


def test_demo_seed_pupils_are_in_teachers_class(tmp_path):
    path = str(tmp_path / "demo.db")
    demo_seed.seed(path, seed=7)
    conn = sqlite3.connect(path)
    try:
        rows = conn.execute(
            "SELECT DISTINCT c.teacher_id, t.username FROM users u JOIN classes c ON c.id = u.class_id "
            "JOIN users t ON t.id = c.teacher_id WHERE u.username LIKE 'Учень %'").fetchall()
    finally:
        conn.close()
    assert [r[1] for r in rows] == ["teacher"]
