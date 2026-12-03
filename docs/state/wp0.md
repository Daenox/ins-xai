# WP0 — pytest-харнес і characterization-тести для Project/

Статус: DONE (не закомічено; комітить головна сесія)

## Зроблено
- Project/db.py: DB_PATH з env INS_DB_PATH, дефолт поруч із db.py.
- Project/app.py: init_db() прибрано з імпорту; `flask --app app init-db` + виклик у __main__.
- Project/pytest.ini, Project/requirements-dev.txt.
- Project/tests/conftest.py (шаблонна БД на сесію + копія на тест, no_network autouse, client, login, student_client/admin_client).
- Project/tests/test_baseline.py: 60 тестів, усі зелені (`cd Project && python -m pytest -q`, ~20 с).
- `python -c "import app"` не змінює Project/ins.db (mtime той самий).
- CLAUDE.md: секція Project оновлена. AI-лог записано (actor wp0).

## Знахідки (слабкі місця, не виправлено; пінуються тестами)
GET /logout; нема CSRF; ok через bool() ("false" => успіх); message null => "None";
довжина повідомлення чату не обмежена; _parse("[1,2]") кидає AttributeError;
tasks засіваються лише при порожній таблиці; /api/check ігнорує клас/доступність завдання.
