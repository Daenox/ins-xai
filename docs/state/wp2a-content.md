# WP2a — Content model, loader, attempts log, test cases (agent wp2a-content)

Статус: DONE

## Завдання
SDD-5 WP2a: content.py (curriculum/1, validate, sync, catalogue), content/curriculum.json (draft = копія фікстури),
tests/fixtures/curriculum_test.json (status fixture, відтворює сід 5 тем -> 5 понять -> 12 завдань), db.py (нові таблиці,
_add_column, sync у init_db, legacy task_done -> attempts, add_attempt/list_attempts/...), app.py (/api/check новий контракт),
course.html (worker {code, stdin}, results), teacher.html, conftest (INS_CONTENT_PATH), test_content.py, test_attempts.py,
baseline-тести за SDD-7. НЕ чіпати student_model/selector/guards/misconceptions.

## Рішення
- (advisor) Сід-теми/завдання з SEED_* прибрати повністю; sync «усиновлює» старі теми без slug за title (UNIQUE title!). Старі завдання лишаються як вчительські.
- (advisor) test_security.py: адаптувати S-12 (seed_topics_only_when_empty) і S-13 (5050) мінімально + вказівник; S-09 тести лишаються (результатів немає = 400/404).
- (advisor) list_tasks ORDER BY concept.position, task.position, id; вчительські (concept NULL) останні. progress_table і stats().tasks_done — з attempts.
- (advisor) клієнт: у worker slice output/error; MAX_CODE/MAX_OUTPUT передати в course.html; hidden: stdin іде клієнту, expected — ні; reference_solution ніде.
- D20(2): завдання вчителя поза моделлю -> у teacher.html селекта поняття НЕ додаю (db.add_task має concept_id=None, застосунок його не передає).
- test_security.py (WP1) містить тести старого /api/check і task_done, а S-13 (5050) — мінімально адаптую (потрібно за новим контрактом).

## Зроблено
- content.py (validate/load/sync/catalogue), content/curriculum.json (draft = копія фікстури), tests/fixtures/curriculum_test.json (генератор у scratchpad видалено: два JSON-файли — тепер джерело, їх редагують напряму), conftest FIXTURE_PATH+INS_CONTENT_PATH.
- db.py: SCHEMA/_add_column/індекси, sync у init_db, legacy->attempts, add_attempt/list_attempts(_for)/done_task_ids/get_progress/progress_table/stats з attempts, task_tests/task_hints/list_concepts/concept_prereqs, add_task(concept_id=None), list_tasks/list_topics порядок. SEED_TOPICS/TASKS видалено.
- app.py: імпорт перевіряє контент (detector_ids), новий /api/check (MAX_CODE/MAX_OUTPUT, misconceptions.is_passed), course() передає test_inputs/examples.
- templates/course.html: worker {code, stdin}, перевірка всіх тестів, приклади, вікно «Вхідні дані».
- tests/test_content.py, tests/test_attempts.py: зелені (98 passed).

## Завершено
- test_baseline.py (SDD-7) і test_security.py (S-09 новий контракт, S-12, S-13, lastText) переписано; повна сюїта 350 passed.
- Smoke у браузері (Playwright + Pyodide): stdin на тест, cheat відхиляється, тайм-аут, вільний запуск — працює.
- Перевірено оновлення копії реального ins.db: теми усиновлено, legacy task_done -> attempts, FK ок.
- teacher.html не змінено (D20: без селекта поняття).
