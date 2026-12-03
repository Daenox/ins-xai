# wp6-explain — state

Status: DONE (2026-11-27; not committed — main session reviews, runs git_guard, commits)

## Task
WP6: `Project/explain.py` (E0–E4 renderers per audience; E5 is WP7b) + XAI integration in app
(course panel, student open-learner-model dashboard, teacher trace view) per docs/specs/software-spec.md
SDD-5 WP6 and docs/specs/xai-design.md. TDD; no commits; AI-use log line at end.
Owned files: Project/explain.py, app.py, db.py, templates/, tests/test_explain.py,
tests/test_xai_integration.py, tests/test_architecture.py (+ test_baseline/conftest only where SDD-7 requires;
test_content.py gets test_student_hints_respect_limits per spec).

## Done
- Read specs + student_model/selector/misconceptions/app/db/templates/tests (2026-11-27).

## Plan / decisions (costly to rediscover)
- explain.py: pure, stdlib only. Component/Explanation dataclasses (+ from_dict for roundtrip), plural_uk,
  check_student_text (P-1..P-5; P-3 on text with «…» removed; P-4 on full text; P-5 = no raw level codes),
  explain_mastery(E1), explain_next_step(E3), explain_decision(E2, foils), explain_diagnoses(E4),
  reason_text()/task_reasons() helpers for tab tooltips, fmt_num() (decimal comma, 2 dp; Jinja filter).
- All E2 exclusion reason texts are ONE sentence so «Чому не «X»? <reason>» stays <= 2 sentences.
  resolved_incorrect text has no K_TRIES number (decision record does not carry K_TRIES) -> deviation.
  concept_locked names only the first missing prereq (P-2 safety; teacher sees all).
- Glue (app.py): live_config(), config_hash() (WP8 will extend), build_state(user_id, anchor_attempt_id),
  diagnoses_for(submission) attaching misconceptions.student_text as "student_text"; mastery records get
  k_tries, almost_k, first_task_id, anchor_attempt_id added by glue. Default foils chosen in glue.
- /api/check response keys: passed, message, progress, attempt_id, explanations{e4,e1,e3,e2}, next.
  e4 = null when passed; e1/e3 = null for tasks without concept.
- Teacher page: KEEP course % table (test_attempts::test_teacher_progress_table_uses_attempts asserts "33%"),
  ADD concept level matrix + flags + «Типові помилки (за правилами каталогу)» (replaces LLM gaps; db.top_gaps removed),
  link «Трасування» -> GET /teacher/student/<id> (new teacher_student.html; ?at=<attempt_id> replays decision).
- Student page: no % / decimals in visible text; Chart removed from student page.

- Tests written (red: ModuleNotFoundError explain): Project/tests/test_explain.py, test_architecture.py,
  test_xai_integration.py; test_content.py::test_student_hints_respect_limits appended.
  Tests use app.compute_state(attempts, concepts, tasks, override=, config_hash_value=) (pure glue core) and
  app.default_foils(state, viewing_task_id), app.build_state, app.live_config, app.config_hash, app.CATALOGUE.
  Trace view rows must render `id="attempt-N" data-role="ROLE"`; tabs `title="<reason>"`; teacher matrix
  cells `title="P(L) = 0,xx"`.

- Implemented: Project/explain.py; app.py glue (live_config, config_hash, compute_state, content_structure,
  build_state, default_foils, make_submission, diagnoses_for, attempt_diagnoses, class_overview,
  hidden_tests_note), /api/check final response, /student OLM, /course tabs+panel, /teacher matrix+typical errors,
  GET /teacher/student/<id>[?at=]; db.list_all_tasks (db.top_gaps removed); templates student.html, course.html,
  teacher.html, teacher_student.html (new). Baseline test renamed -> test_check_response_has_exactly_six_keys.
- Full suite: 396 passed (2026-11-27).

- Browser smoke OK (scratchpad smoke/serve.py + drive.py, fixture content, temp DB, no Gemini key): dashboard
  labels/Чому?/Що далі?, course check panel (E4 M-RANGE-01, E1 «Ще не розпочато», E3, E2 + foil), tab «?» reason,
  pass -> «Ще вчуся ↑», teacher matrix + typical errors (M-RANGE-01: 1), trace view (roles, P(L) 0,58, footnote ✓).

- After advisor review: E2 `why` component data carries `task_reasons` (str keys) so course.html refreshes tab
  tooltips after a check from the SAME record (test asserts equality with replay); hidden-tests note reworded
  (stdin of hidden tests is in page source; only expected outputs are hidden).
- TDD evidence: new tests first went red via ModuleNotFoundError only; then throwaway mutations (reverted):
  swapped direction verbs -> KILLED; compute_state ignoring anchor -> KILLED; «%» on student page -> KILLED;
  decimal in a reason text -> KILLED; consistent extra record field -> survived (not a fault).
- Final: `cd Project && python -m pytest -q` -> 396 passed (44 WP6 tests). AI log: docs/logs/ai-use/wp6-explain.jsonl.

## Deviations / open items (for main session)
- All exclusion reasons are one sentence (so «Чому не «X»? …» <= 2 sentences); resolved_incorrect has no K_TRIES
  number (decision record lacks it); concept_locked names only the first missing prereq; not_started «why» reworded
  («У цій темі ще немає врахованих завдань.»); resolved_correct gender-neutral; E1/E2 have extra `what` components.
- P-5 checked narrowly (no raw level codes). /course opens the recommended task by default. E1/E3/E4 null for
  tasks without concept (D20). db.top_gaps removed (LLM gaps chart replaced by «Типові помилки»).
- Replay limitation: stored outputs truncated to 2000 chars -> replayed diagnosis can differ from live one.
- WP8: student_model binds K_TRIES/ALMOST_K as def-time defaults (monkeypatch would desync text vs computation);
  /about-ai link omitted (no endpoint yet); live_config()/config_hash() exist in app.py, WP8 extends.
- WP7b: `confidence` still in /api/chat JSON and in course.html `chatHistory | tojson` (display removed for pupils;
  teacher label «Самооцінка ШІ (некалібрована)»).
- Spec docs reference `test_check_response_has_exactly_three_keys` (software-spec 465/876/1152); test is now
  `test_check_response_has_exactly_six_keys`. CLAUDE.md stale (Chart.js on student page removed, top_gaps, task_done).
