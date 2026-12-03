"""Знімки екрана для розділу 3 (WP10): демо-БД -> застосунок на вільному порту -> headless Chromium (Playwright).

Усі дані синтетичні (scripts/screens/demo_seed.py). Тьютор працює за правилами: ключів Gemini немає, тому
знімок чату показує відповідь «сформовано правилами», а не відповідь мовної моделі.
Сторінка курсу виконує код учня в браузері через Pyodide з CDN, тож потрібен доступ до мережі.

Використання:  python scripts/screens/capture_screens.py [--out my_thesis/figures/screens] [--seed 7]
"""
import argparse
import contextlib
import json
import os
import secrets
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / "Project"
sys.path.insert(0, str(Path(__file__).resolve().parent))

import demo_seed  # noqa: E402

os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", r"D:\ms-playwright")

VIEWPORT = {"width": 1280, "height": 800}
PUPIL = "Учень 7"            # слабший профіль: завдання циклів ще попереду
BUGGY_CODE = "n = int(input())\nfor i in range(1, n):\n    print(i)\n"      # M-RANGE-01: n замість n + 1
TASK_SLUG = "for-range-01"
CHAT_MESSAGE = "Не розумію, чому мій цикл виводить не всі числа."
DISCLAIMER = "Синтетичні демонстраційні дані (вигадані учні «Учень 1…», без реальних осіб)."

CAPTIONS = {
    "dashboard": "Рис. 3.1. Сторінка учня («Учень 2»): рекомендоване завдання, рівні засвоєння понять і відкрите "
                 "пояснення «Чому?». " + DISCLAIMER,
    "course-check-e4": ("Рис. 3.2. Пояснення після невдалої перевірки: діагноз помилки (межі range) "
                        "і зміна рівня засвоєння. " + DISCLAIMER),
    "why-task-e2": ("Рис. 3.3. Пояснення вибору наступного завдання («Чому це завдання?») з порівнянням "
                    "з іншим завданням. " + DISCLAIMER),
    "teacher-trace": ("Рис. 3.4. Трасування учня для вчителя (верхня частина сторінки): поточне рішення з "
                      "перевіреними правилами та модель учня за поняттями з повною трасою спроб. " + DISCLAIMER),
    "about-ai": ("Рис. 3.5. Сторінка «Як працює ШІ», розділ про ШІ-тьютора: що він бачить і чого не бачить "
                 "(у демонстраційних налаштуваннях ШІ вимкнено, працює тьютор на правилах). " + DISCLAIMER),
    "chat-labels": ("Рис. 3.6. Відповідь тьютора з позначкою «Підказка системи (без ШІ)» і приміткою «Підказку "
                    "сформовано правилами системи»: ключів мовної моделі не було, тож це відповідь "
                    "правилового тьютора, а не згенерована ШІ. " + DISCLAIMER),
}


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@contextlib.contextmanager
def running_app(db_path):
    """Запускає Flask на вільному порту як фоновий процес і зупиняє його наприкінці."""
    port = free_port()
    env = dict(os.environ, INS_DB_PATH=str(db_path), SECRET_KEY=secrets.token_hex(16), PYTHONUTF8="1",
               GEMINI_API_KEY="", GEMINI_MODELS="")          # порожні значення: load_dotenv не підставить .env
    for key in ("INS_CONTENT_PATH", "INS_DEBUG", "INS_DEMO"):
        env.pop(key, None)
    proc = subprocess.Popen([sys.executable, "-m", "flask", "--app", "app", "run", "--port", str(port)],
                            cwd=PROJECT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = f"http://127.0.0.1:{port}"
    try:
        for _ in range(100):
            try:
                urllib.request.urlopen(base + "/login", timeout=1).close()
                break
            except OSError:
                if proc.poll() is not None:
                    raise RuntimeError("Застосунок не запустився")
                time.sleep(0.3)
        else:
            raise RuntimeError("Застосунок не відповідає")
        yield base
    finally:
        proc.terminate()
        try:
            proc.wait(10)
        except subprocess.TimeoutExpired:
            proc.kill()


def login(page, base, username, password):
    page.goto(base + "/login")
    page.fill("input[name=username]", username)
    page.fill("input[name=password]", password)
    page.click("button:has-text('Увійти')")
    page.wait_for_load_state()
    if "/ai-notice" in page.url:                          # справжній екран сповіщення про ШІ
        page.click("button:has-text('Зрозуміло')")
        page.wait_for_load_state()


def logout(page):
    page.evaluate("""() => fetch('/logout', {method: 'POST',
        headers: {'X-CSRF-Token': document.querySelector('input[name=csrf_token]')?.value || ''}})""")
    page.context.clear_cookies()


def query(db_path, sql, *params):
    conn = sqlite3.connect(db_path)
    try:
        return conn.execute(sql, params).fetchone()[0]
    finally:
        conn.close()


def new_page(playwright):
    browser = playwright.chromium.launch()
    context = browser.new_context(viewport=VIEWPORT, device_scale_factor=2, locale="uk-UA")
    return browser, context.new_page()


def open_task_and_check(page, base, db_path, code=BUGGY_CODE, timeout=180000):
    """Відкриває завдання, чекає на Pyodide, вводить код, натискає «Перевірити» й чекає на панель пояснень."""
    task_id = query(db_path, "SELECT id FROM tasks WHERE slug = ?", TASK_SLUG)
    topic_id = query(db_path, "SELECT topic_id FROM tasks WHERE slug = ?", TASK_SLUG)
    page.goto(f"{base}/course/{topic_id}?task={task_id}")
    page.wait_for_function("!document.getElementById('runBtn').disabled", timeout=timeout)   # Pyodide готовий
    page.fill("#code", code)
    page.click("#checkBtn")
    page.wait_for_function("!document.getElementById('xaiPanel').classList.contains('hidden')"
                           " && document.getElementById('xaiPanel').textContent.length > 0", timeout=timeout)
    return task_id


def capture(out_dir, seed=7):
    from playwright.sync_api import sync_playwright

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="ins-demo-"))
    db_path = tmp / "demo.db"
    try:
        demo_seed.seed(db_path, seed=seed)
        pupil_id = query(db_path, "SELECT id FROM users WHERE username = ?", PUPIL)
        with running_app(db_path) as base, sync_playwright() as pw:
            browser, page = new_page(pw)
            try:
                # about-ai відкрита без входу
                page.goto(base + "/about-ai")
                page.locator("section, div.bg-white", has=page.locator("h2:has-text('ШІ-тьютор')")).last.screenshot(
                    path=str(out_dir / "about-ai.png"))

                # учень: панель керування
                login(page, base, "Учень 2", demo_seed.DEMO_PASSWORD)
                page.goto(base + "/student")
                page.locator("details:has(summary:has-text('Чому?')) summary").first.click()
                page.screenshot(path=str(out_dir / "dashboard.png"), full_page=True)

                # учень: невдала перевірка в курсі, E4, E2, чат
                logout(page)
                login(page, base, PUPIL, demo_seed.DEMO_PASSWORD)
                open_task_and_check(page, base, db_path)
                card = page.locator("section.shadow", has=page.locator("#xaiPanel")).last
                card.screenshot(path=str(out_dir / "course-check-e4.png"))
                page.locator("#xaiPanel details summary:has-text('Чому це завдання?')").click()
                page.locator("#xaiPanel").screenshot(path=str(out_dir / "why-task-e2.png"))
                page.fill("#message", CHAT_MESSAGE)
                page.click("#sendBtn")
                page.wait_for_function("document.getElementById('chat').textContent.includes('сформовано правилами')",
                                       timeout=30000)
                page.evaluate("window.scrollTo(0, 0)")          # координати рамки — сторінкові
                box = page.locator("section.shadow", has=page.locator("#chat")).last.bounding_box()
                page.screenshot(path=str(out_dir / "chat-labels.png"), full_page=True,
                                clip={"x": box["x"], "y": box["y"], "width": box["width"], "height": 580})

                # учитель: трасування учня
                logout(page)
                login(page, base, "teacher", "teacher123")
                page.goto(f"{base}/teacher/student/{pupil_id}")
                page.screenshot(path=str(out_dir / "teacher-trace.png"), full_page=True,
                                clip={"x": 0, "y": 0, "width": VIEWPORT["width"], "height": 1750})
            finally:
                browser.close()
    finally:
        for f in tmp.glob("*"):
            with contextlib.suppress(OSError):
                f.unlink()
        with contextlib.suppress(OSError):
            tmp.rmdir()
    (out_dir / "captions.json").write_text(json.dumps(CAPTIONS, ensure_ascii=False, indent=2) + "\n",
                                           encoding="utf-8")
    return out_dir


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=str(ROOT / "my_thesis" / "figures" / "screens"))
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(capture(args.out, args.seed))


if __name__ == "__main__":
    main()
