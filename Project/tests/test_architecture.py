"""Архітектурні тести (SDD-1.1, DS-9): напрямки імпортів перевіряються сканом AST.

Так вірність пояснень (F1/F2) забезпечено структурно: explain.py не може повторно обчислити рішення,
бо не бачить ні моделі учня, ні селектора, ні детекторів, ні бази даних.
"""
import ast
import os

import pytest

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUR_MODULES = {
    "app", "db", "content", "student_model", "selector", "misconceptions", "explain", "ai_tutor", "guards",
}
# Дозволені ребра «модуль -> наші модулі» (фактичні ребра мають бути підмножиною)
ALLOWED = {
    "app": {"db", "content", "student_model", "selector", "misconceptions", "explain", "ai_tutor", "guards"},
    "db": {"content"},
    "content": set(),
    "student_model": set(),
    "selector": set(),
    "misconceptions": set(),
    "explain": set(),
    "guards": set(),
    "ai_tutor": {"guards"},
}
PURE = ("student_model", "selector", "misconceptions", "guards", "explain")
FRAMEWORK = {"flask", "werkzeug", "sqlite3", "dotenv", "google"}


def imported_top_names(module):
    """Назви верхнього рівня всіх імпортів модуля (import x.y -> x; from x.y import z -> x)."""
    path = os.path.join(PROJECT, f"{module}.py")
    with open(path, encoding="utf-8") as f:
        tree = ast.parse(f.read(), filename=path)
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level:                       # відносний імпорт: у пласкому проєкті його бути не повинно
                names.add("<relative>")
            elif node.module:
                names.add(node.module.split(".")[0])
    return names


@pytest.mark.parametrize("module", sorted(ALLOWED))
def test_import_directions(module):
    imports = imported_top_names(module)
    assert "<relative>" not in imports
    ours = imports & OUR_MODULES
    assert ours <= ALLOWED[module], f"{module} імпортує заборонені модулі: {sorted(ours - ALLOWED[module])}"
    if module in PURE:
        assert not imports & FRAMEWORK, f"чистий модуль {module} імпортує {sorted(imports & FRAMEWORK)}"


def test_explain_imports_no_model_or_db():
    imports = imported_top_names("explain")
    forbidden = {"student_model", "selector", "misconceptions", "db", "flask", "content", "app", "ai_tutor",
                 "guards", "sqlite3"}
    assert not imports & forbidden
    # лише стандартна бібліотека
    import sys
    stdlib = set(sys.stdlib_module_names)
    assert imports <= stdlib, f"explain.py імпортує не зі стандартної бібліотеки: {sorted(imports - stdlib)}"
