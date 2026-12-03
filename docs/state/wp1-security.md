# WP1 — Security hardening (agent wp1-security)

Статус: DONE (не закомічено; комітить головна сесія)

## Завдання
SDD-4 S-01..S-18 + SDD-5 WP1 + SDD-7 (переписати 6 baseline-тестів «Слабке місце», усі POST-тести — через CSRF-хелпери).

## Зроблено (файли)
- Project/ai_tutor.py — лише guard у `_parse`: не-dict JSON → `_fallback("ШІ повернув некоректний JSON")`.
- Project/db.py — `classes.teacher_id` (SCHEMA + `_add_column`, що тепер повертає bool); `_assign_seed_classes` (сід-учитель отримує сід-класи при сіді та одноразово, коли колонку щойно додано до старої БД); `teacher_class_ids`, `set_class_teacher`; scope-параметри у `list_classes(class_ids)`, `list_students(class_id, class_ids)`, `progress_table(student_ids)`, `top_gaps(limit, student_ids)` (`_in_clause`: порожній набір = нікого, None = усі); курси засіваються лише в порожню таблицю.
- Project/app.py — випадковий SECRET_KEY + warning; `debug_enabled()` (INS_DEBUG); cookie SameSite=Lax, HttpOnly, Secure з INS_COOKIE_SECURE; MAX_CONTENT_LENGTH 64 KB; `csrf_token()` (Jinja global), `check_csrf()` (before_request, hmac.compare_digest над bytes); заголовки nosniff/DENY/same-origin; JSON-помилки 400/404/405/413 під /api/; `scoped_class_ids`, `can_view_student`; `json_body`, `json_int`; валідація /api/chat (рядок, ≤1000, code/output — рядки) і /api/check (task_id int, ok bool, output str); POST /logout; POST /admin/classes/<id>/teacher; пароль ≥ 8; демо-акаунти лише за INS_DEMO=1.
- Project/templates — csrf-поле в усіх POST-формах, `<meta name="csrf-token">`, вихід — форма, `POST_HEADERS` з X-CSRF-Token у двох fetch, прибрано «Очікуваний вивід», демо-блок за `demo`, в admin.html select учителя класу.
- Project/.env.example — INS_DEBUG, INS_DEMO, INS_COOKIE_SECURE, коментар про SECRET_KEY.
- Project/tests/conftest.py — TEST_CSRF, seed_csrf, login (seed→post→re-seed), post_form, post_json.
- Project/tests/test_security.py — нове: 41 тест-функція (71 тест з параметризацією), усі S-01..S-18 назви зі spec + додаткові (зокрема: course.html шле X-CSRF-Token; кожна POST-форма має csrf_token).
- Регресію виправлено: course.html обрізає code/output у fetch чату до MAX_CONTEXT (константа з app.MAX_CONTEXT), інакше великий вивід дав би 413. /api/check не обрізається (WP2a замінить payload): вивід > ~64 KB там дасть 413.
- Project/tests/test_baseline.py — 6 тестів прибрано з коментарем-вказівником на заміну; POST-тести через хелпери; локальний post_json прибрано.
- Повна сюїта: 254 passed (останній прогін; раніше 245) (`cd Project && python -m pytest -q`). Попередній прогін мав 48 падінь у test_misconceptions.py (чужий файл, агент ще працював) — при повторному прогоні зелено.

## Рішення (KISS, де spec мовчить)
- Тест S-01 у підпроцесі ставить SECRET_KEY="" (порожній = не задано): інакше load_dotenv() підтягне ключ із Project/.env.
- Учитель може перевести свого учня «без класу» (лише зменшує його доступ); цільовий клас має бути своїм; чужий учень → 404.
- Фільтр ?class_id= чужого класу → порожній список (не 404).
- top_gaps теж обмежено учнями вчителя («every teacher query is scoped»).
- Учні без класу видимі лише адміну.
- /api/chat, /api/check: тіло не-об'єкт = {}; topic_id/task_id лише int (bool/str/float → None; check → 404). Нерядкове message → 400 «Повідомлення має бути текстом.»; null → «Порожнє повідомлення».
- Помилка CSRF: 400 з описом українською (HTML для форм, JSON для /api/).

## Для головної сесії (поза моїми файлами)
- Випадковий ключ на процес ламає багатопроцесний WSGI: у реальному розгортанні SECRET_KEY обов'язковий (рядок в обмеження).
- CLAUDE.md застарів: `app.run(debug=True)` → INS_DEBUG; тестові акаунти на сторінці входу → лише INS_DEMO=1; вихід POST; CSRF (тести: хелпери conftest); classes.teacher_id і scoping вчителя; seed topics лише в порожню таблицю.
- Опис застосунку в тезі (якщо згадує ці деталі) треба синхронізувати.
