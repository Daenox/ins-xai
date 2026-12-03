"""E2E-перевірка в справжньому браузері (WP10, WP «should»): запускається лише з INS_E2E=1.

Потрібні Playwright із браузерами (PLAYWRIGHT_BROWSERS_PATH, за замовчуванням D:\\ms-playwright) і мережа
(Pyodide завантажується з CDN). Без INS_E2E=1 або без браузерів тести пропускаються, тож звичайний
`python -m pytest -q` не сповільнюється:

    set INS_E2E=1 && python -m pytest tests/e2e -q

Застосунок і демо-БД запускаються окремими процесами (застосунок із реальним змістом, не з тестовою фікстурою).
"""
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
SCREENS = ROOT / "scripts" / "screens"

pytestmark = pytest.mark.skipif(os.environ.get("INS_E2E") != "1", reason="E2E: задайте INS_E2E=1")

os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", r"D:\ms-playwright")
playwright_sync = pytest.importorskip("playwright.sync_api")
sys.path.insert(0, str(SCREENS))
capture_screens = pytest.importorskip("capture_screens")


@pytest.fixture(scope="module")
def demo_db(tmp_path_factory):
    path = tmp_path_factory.mktemp("e2e") / "demo.db"
    subprocess.run([sys.executable, str(SCREENS / "demo_seed.py"), "--db", str(path), "--seed", "7"],
                   check=True, env=dict(os.environ, PYTHONUTF8="1"), stdout=subprocess.DEVNULL)
    return str(path)


@pytest.fixture(scope="module")
def base_url(demo_db):
    with capture_screens.running_app(demo_db) as base:
        yield base


@pytest.fixture
def page(base_url):
    with playwright_sync.sync_playwright() as pw:
        try:
            browser, page = capture_screens.new_page(pw)
        except Exception as exc:                  # браузерів немає
            pytest.skip(f"Chromium недоступний: {exc}")
        yield page
        browser.close()


def test_student_flow_shows_explanations(page, base_url, demo_db):
    capture_screens.login(page, base_url, capture_screens.PUPIL, capture_screens.demo_seed.DEMO_PASSWORD)
    capture_screens.open_task_and_check(page, base_url, demo_db)
    panel = page.locator("#xaiPanel").inner_text()
    assert "Що не так" in panel                   # E4: діагноз
    assert "range" in panel
    assert "Чому це завдання?" in panel           # E2: пояснення вибору
    assert "Тема «" in panel                      # E1/E3: рівень і «що далі»


def test_teacher_trace_view(page, base_url, demo_db):
    capture_screens.login(page, base_url, "teacher", "teacher123")
    pupil_id = capture_screens.query(demo_db, "SELECT id FROM users WHERE username = ?", capture_screens.PUPIL)
    page.goto(f"{base_url}/teacher/student/{pupil_id}")
    text = page.inner_text("body")
    assert "Трасування: " + capture_screens.PUPIL in text
    assert "Поточне рішення" in text
    assert "Модель учня за поняттями" in text
    assert "Усі спроби" in text
