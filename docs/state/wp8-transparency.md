# wp8-transparency (agent state) — DONE
Goal: implement WP8 per docs/specs/software-spec.md §WP8 (+ xai-design §8, §5.8, §5.5, D20(4)), plus (1) /about-ai pupil note on E5 "not guaranteed", (2) ai_tutor.rule_reply gains E3 "що далі" line. Files: Project/** only. No commits/git add (main session committed checkpoint 3930d90; keep editing working tree). TDD. Report <=300 words via SubagentHandback. AI-use log: docs/logs/ai-use/wp8-transparency.jsonl (actor wp8-transparency, model claude-sonnet-5-5, effort high). Fake API keys in tests must start with xxx/your_/</$/changeme.
Baseline: 419 tests passed.
## Status (resumed after limit reset)
- [x] read code (app.py, db.py, explain.py, selector.py, student_model.py, ai_tutor.py, conftest, templates). NO code written yet.
## Design decisions (so far)
- app.live_config() currently lacks llm/ai_tutor constants; extend it (read module attrs at call time: student_model.K_TRIES etc). compute_state hashes live_config() -> hash changes if config changes (intended, T-3).
- Caveat to report: student_model functions bind defaults (k_tries=K_TRIES) at def time, so monkeypatching the constant changes the page, not the computation.
- explain.about_ai(config, audience) pure (no imports of other modules); audiences student/teacher (+ "parents" = public page = teacher-level numbers? spec: pupil default + "для вчителів і батьків" detail => 2 levels only).
- Tables: overrides already specced in software-spec SDD-2 (id, student_id, task_id, teacher_id, note, created_at, cancelled_at); users.ai_notice_ack_at via _add_column. conftest template pre-acknowledges seed users.
- Override active while task unresolved & not cancelled (selector already handles R-T given selector.Override; app.compute_state accepts override={id,task_id,note}; build_state must read db.active_override).
- rule_reply E3 line: ai_tutor can't import explain -> build text from packet `level` item (label, solved_tasks_needed [+ add tries_per_task, pool_short via build_packet mastery dict]); add part id "level", kind "next"; test equality with explain.explain_next_step text.
## Next
write tests/test_transparency.py (15 named + about-ai E5 note + rule_reply E3) -> see fail -> implement db, explain.about_ai, app routes/templates, conftest ack.
## Findings
- [x] tests/test_transparency.py written (all tests) — not yet run/seen failing. Section ids expected from explain.about_ai: about, mastery, attempts, selection, misconceptions, tutor, limits, data; each {"id","title","paragraphs":[],"items":[]}. Also needs explain.ai_notice(config)->list[str], ai_tutor.MASTERED_LABEL, db.cancel_override/cancelled_by col, conftest login() acks user + template pre-ack, /teacher/export.csv (;-delimited, utf-8-sig, columns клас;учень;поняття;рівень;оцінка;хеш), 429 chat, 403 JSON for /api when not acked.
- [x] db.py done (ack_ai_notice, overrides table+cancelled_by col [deviation from spec table], add/get/active/as_of/list/cancel_override, chat_count_since)
- [x] explain.py: about_ai/ai_notice appended (config keys used: bkt theta k_tries almost_k k_cap stuck_n rules tie_break catalogue{title,error_class,priority,sources} llm_enabled models hint_levels packet_fields never_sent chat_rate max_* history_limit invariants{c2,c4})
- [x] ai_tutor.py: next_step_line + MASTERED_LABEL + level item tries_per_task/pool_short; app.tutor_inputs passes k_tries/pool_short; rule_reply e3 tests pass
- [x] app.py routes/live_config/override_for/export/rate, templates (about_ai, ai_notice, base, teacher, teacher_student), conftest (template pre-ack, login(ack=True)) written; NEXT: run tests, fix, full suite
- [x] tests/test_transparency.py: 31 pass. NEXT: full suite, extra checks (teacher-task override w/ concept None, chat >6 in existing tests), AI-use log, final report

## DONE
Full suite: 451 passed (419 + 32 in tests/test_transparency.py). AI-use log written. Remaining: main session review + commit; final report sent via SubagentHandback.
Deviations: overrides.cancelled_by column added (spec table lacks it); login() helper in conftest acks users (ack=False to disable) besides template pre-ack; export CSV ;-delimited UTF-8 BOM; /api/* when notice not acked -> 403 JSON; E3 line in rule_reply built in ai_tutor from packet (level item gained tries_per_task/pool_short, sent to LLM too).
Findings: student_model binds K_TRIES etc. as default args at def time -> monkeypatching shows on page but not in computation (live_config docstring). Override replay uses created_at second resolution.
