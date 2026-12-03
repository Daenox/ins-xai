# wp8-fixes — state

**Status:** DONE (agent `wp8-fixes`, claude-opus-5-5, effort high, 2026-11-29)

## Task (as given)
Fix the findings of `docs/reviews/wp8-review.md` (M1–M3, m1–m4, m6; verify m5 resolved by wp2b/D27; trivial nits)
plus a detector-priority bug: an `IndexError` crash gets the logic diagnosis M-IDXVAL-01 ahead of the runtime class
(M-INDEX-01 / M-RUN-01); when the program crashed, the runtime diagnosis must win.
Method: TDD (failing test first). Ownership: `Project/**` + this file only. No git writes. Ukrainian strings/comments.
Full suite green at the end (last known 494 passed). AI-use log at the end:
`python scripts/logs/ai_log.py --actor wp8-fixes --model claude-opus-5-5 --effort high --kind code --inputs "docs/reviews/wp8-review.md" --outputs "<files>"`.
Final report <= 350 words via SubagentHandback.

## Checklist
- [x] M1 pupil E0 wording on solution guard
- [x] M2 override replay via attempt-id watermark
- [x] M3 chat rate limit atomic (BEGIN IMMEDIATE + pending row)
- [x] m1 assign resolved task: warn + derived «виконано учнем»
- [x] m2 class overview passes override
- [x] m3 pupil rules on /about-ai from selector.RULES/STUCK_N
- [x] m4 pupil catalogue with error classes
- [x] m5 verify (wp2b D27)
- [x] m6 test gaps
- [x] IDXVAL detector priority
- [x] nits (trivial only)
- [x] full suite, AI log

## Log
- Baseline suite: 494 passed (before any edit). Resumed after usage-limit reset at HEAD 66d04e4 (only this file existed).
- m5: VERIFIED resolved by wp2b/D27 (student_model/selector read K_TRIES/ALMOST_K/STUCK_N at call time;
  tests test_explain.py::test_compute_state_follows_*; test_student_model.py::*_read_at_call_time). No code change.
- Decisions (costly to rediscover):
  - IDXVAL: keep sort contract (priority, rule_id) of xai-design §6.1; change catalogue priority of M-IDXVAL-01
    32 -> 85 (between M-RUN-01 80 and M-OUT-01 90) in content/curriculum.json, tests/fixtures/curriculum_test.json
    and the CATALOGUE in tests/test_misconceptions.py. Crash -> runtime top, IDXVAL stays a secondary diagnosis
    (teacher sees all). Changes the config hash (catalogue priority is hashed) -> materials/data/sim/results.json
    hash 68d595f4 stale; report. Residual: other logic detectors on a different (non-crashed) test can still beat
    M-RUN-01 when another test crashed — report, not fixed.
  - m3: add selector.PUPIL_RULES {rule_id: pupil text with {stuck_n}}; live_config()["pupil_rules"] (NOT in
    DECISION_KEYS); explain.about_ai renders from config. R-3 pupil: «Якщо невдалих спроб поспіль у темі стає
    {stuck_n}, система радить повторити попередню тему або звернутися до вчителя.»
  - M1 new wording: «Перед показом система перевіряє, чи не схожа відповідь на готовий розв’язок. Ця перевірка
    зменшує ризик, але може щось пропустити.»
  - M2: overrides.after_attempt_id + cancelled_after_attempt_id (MAX(attempts.id) of the pupil, same txn);
    applies to anchor a iff after < a.id and (cancelled_after IS NULL or cancelled_after >= a.id).
  - M3: BEGIN IMMEDIATE count+insert pending row (xai_json '{"schema":"pending"}'), then UPDATE or DELETE;
    history readers skip pending.
- Tests written first (all in Project/tests/test_transparency.py, appended section «виправлення за рев’ю WP8»);
  17 failed for the right reasons before fixes. Strengthened existing: test_about_ai_pupil_texts_within_limits (lists +
  broken invariants), test_e0_statements_backed_by_invariants (4)/(5), test_csv_export_neutralises_formula_cells,
  test_rule_reply_e3_line_follows_diagnosis_and_hint.
- DONE M1 (explain.E0_GUARD_NOTE), m3 (selector.PUPIL_RULES, app.live_config pupil_rules), m4, nits 1,2,3,4
  (chr(0xFEFF); NOTE: the tools unescape "﻿" into a literal BOM, so use chr(0xFEFF)), 7 (login in
  AI_NOTICE_OPEN), 8. Files: explain.py, selector.py, app.py, templates/teacher.html.
- NOTE: bash heredocs here mangle backslash escapes (
 became a newline) — write test code with Write/Edit.
- DONE M2: db.py overrides.after_attempt_id/cancelled_after_attempt_id (SCHEMA + _add_column), add_override (BEGIN
  IMMEDIATE), cancel_override, override_as_of(student_id, attempt_id, moment) (time fallback for NULL legacy rows);
  app.override_for passes anchor id. Tests test_override_replay_{assign,cancel,reassign}_after_attempt_same_second,
  test_override_watermark_columns_added_to_old_db, test_teacher_at_view_shows_override_active_at_that_attempt.
- DONE M3: db.reserve_chat/complete_chat/drop_chat, PENDING_XAI hidden in get_chat_history; app.chat reserves
  atomically. Tests test_chat_rate_limit_holds_under_concurrent_requests, test_chat_pending_row_removed_on_tutor_error,
  test_pending_chat_rows_hidden_from_history.
- DONE m1 (app.RESOLVED, assign_task refuses, override table «виконано учнем»), m2 (class_overview override).
- DONE IDXVAL: priority 85; tests in test_misconceptions.py (positive test updated deliberately; new
  test_m_idxval_01_crash_with_len_bound_shows_specific_runtime_first, test_crashed_run_never_gets_logic_diagnosis_first).
  Config hash (real content) bb4d32c4 -> ecaa2ede.
- Not done (reported): nit 5 (ownership/PACKET_FIELDS docs), nit 6 (spec), nit 9 (task picker grouping).
- Final suite: 516 passed. AI-use log written.
