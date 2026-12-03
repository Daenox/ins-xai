"""Тести прикладу TT-13 (план 2026-12-01, задача 6): S, F, F на трьох різних завданнях одного поняття.

Демо `scripts/examples/s3_3_tt13_threshold_demo.py` рахує через `Project/student_model.py` (ролі спостережень A-OBS-1,
K_TRIES). Тут k і P(L) перераховано незалежно — власними формулами (B1)–(B3), а кількість завдань — прямо з
`Project/content/curriculum.json`. `Project/` лише читається.
"""
import csv
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEMO = ROOT / "scripts" / "examples" / "s3_3_tt13_threshold_demo.py"
OUT = ROOT / "materials" / "data" / "examples" / "s3-3-tt13.txt"
CURRICULUM = ROOT / "Project" / "content" / "curriculum.json"
CSV_PATH = ROOT / "docs" / "specs" / "delphi-thesis-statements.csv"
CONCEPT = "if-else"

# припущення A-BKT-1..5, A-OBS-1 (docs/specs/xai-design.md §14); звіряються з Project/student_model.py нижче
P_L0, P_T, P_G, P_S, THETA, K_TRIES = 0.2, 0.1, 0.2, 0.1, 0.95, 3


def run_demo(tmp_path):
    out = tmp_path / "tt13.txt"
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    env.pop("INS_CONTENT_PATH", None)
    proc = subprocess.run([sys.executable, str(DEMO), "--out", str(out)], cwd=str(tmp_path), env=env,
                          capture_output=True, text=True, encoding="utf-8", timeout=120)
    assert proc.returncode == 0, proc.stderr
    return out.read_text(encoding="utf-8")


def field(text, name):
    m = re.search(rf"^{re.escape(name)}:\s*(.+)$", text, flags=re.M)
    assert m, f"у виводі немає рядка «{name}:»"
    return m.group(1).strip()


def update(m, correct):
    post = m * (1 - P_S) / (m * (1 - P_S) + (1 - m) * P_G) if correct else m * P_S / (m * P_S + (1 - m) * (1 - P_G))
    return post + (1 - post) * P_T


def independent():
    m, path = P_L0, []
    for ok in (True, False, False):
        m = update(m, ok)
        path.append(m)
    k = 0
    while m < THETA:
        m = update(m, True)
        k += 1
    return path, k


def test_tt13_demo_k_matches_independent_recomputation(tmp_path):
    sys.path.insert(0, str(ROOT / "Project"))
    try:
        import student_model
    finally:
        sys.path.pop(0)
    d = student_model.DEFAULT_PARAMS
    assert (d.p_l0, d.p_t, d.p_g, d.p_s) == (P_L0, P_T, P_G, P_S)
    assert (student_model.MASTERY_THRESHOLD, student_model.K_TRIES) == (THETA, K_TRIES)

    text = run_demo(tmp_path)
    path, k = independent()
    shown = [float(x) for x in re.findall(r"^obs \d+ .*P\(L\) = ([0-9.]+)$", text, flags=re.M)]
    assert len(shown) == 3
    for got, want in zip(shown, path):
        assert abs(got - want) < 5e-5
    assert field(text, "sequence") == "S F F"
    assert int(field(text, "k")) == k
    assert OUT.read_text(encoding="utf-8") == text, "materials/data/examples/s3-3-tt13.txt застарів: перезапустіть демо"


def test_tt13_demo_tasks_left(tmp_path):
    data = json.loads(CURRICULUM.read_text(encoding="utf-8"))
    own = [t["id"] for t in data["tasks"] if t["concept"] == CONCEPT]
    per_concept = {c["id"]: sum(1 for t in data["tasks"] if t["concept"] == c["id"]) for c in data["concepts"]}
    text = run_demo(tmp_path)
    assert field(text, "concept").split()[0] == CONCEPT
    assert int(field(text, "tasks_per_concept")) == len(own)
    assert field(text, "tasks_per_concept_all") == ", ".join(f"{c}={n}" for c, n in per_concept.items())
    used = re.findall(r"^obs \d+ task (\S+) ", text, flags=re.M)
    assert len(used) == len(set(used)) == 3 and set(used) <= set(own)          # три різні завдання поняття
    left = len(own) - 3
    assert int(field(text, "tasks_left")) == left
    _, k = independent()
    assert field(text, "pool_short") == str(k > left)
    # чернетка твердження TT-13 спирається саме на ці числа
    with CSV_PATH.open(encoding="utf-8", newline="") as f:
        tt13 = next(r for r in csv.DictReader(f) if r["tt_id"] == "TT-13")
    assert f"k = {k}" in tt13["statement_uk"] and f"{left} завдання" in tt13["statement_uk"]
