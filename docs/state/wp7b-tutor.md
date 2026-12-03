# State: wp7b-tutor (WP7b — LLM tutor grounding + chat integration, E5)

Status: DONE (2026-11-28) — 419 passed; awaiting main-session review and commit

## Task (as given)
WP7b per docs/specs/software-spec.md SDD-5 "WP7b" + SDD-7 baseline rewrites; docs/specs/xai-design.md §7 (E5),
§9.3/§9.4 E5 rendering. Files owned (S4): Project/ai_tutor.py, app.py, explain.py, templates/, .env.example,
tests/test_ai_tutor.py, related integration tests, tests/test_baseline.py rewrites. Use guards.py (WP7a) unchanged.
No commits. TDD; LLM mocked; models only from env GEMINI_MODELS. No identifiers to LLM. Never read Project/.env.
End: run `cd Project && python -m pytest -q`; AI log via scripts/logs/ai_log.py --actor wp7b-tutor.

## Done
- Read specs, guards.py, ai_tutor.py (old: hard-coded invented model ids MODELS — to remove), app.py.

## In progress / next
- Read explain.py, db.py (chat functions), templates course.html/teacher_student.html/teacher.html, tests baseline/conftest.
- Write tests/test_ai_tutor.py (red), rewrite baseline chat tests, then implement.

## Decisions / findings
- Read explain.py, db.py, course.html, teacher.html, teacher_student.html, test_baseline/test_security chat tests, conftest.

## Design (decided 2026-11-27, before tests)
- ai_tutor.py: no model ids in code; configured_models() from env GEMINI_MODELS (comma list, dedupe);
  llm_enabled = key and models; config_warnings(). build_packet -> packet/1 with ids task, concept, level, check,
  diag:<rule_id>, hint:<n> (n = 1-based index in task hints; only level <= allowed), example:<n>, code:L<n>, output.
  build_prompt -> (system_instruction str, contents list of plain {"role","text"} dicts; converted to genai types in
  _call_model). ask_tutor: redact pupil items/message/history (guards.redact_pii + known_names), llm disabled ->
  rule_reply(llm_disabled); models in env order; _parse -> dict|None; sanitise; V-1/V-2/V-3 (line refs + guard
  checked on reply AND explanation, both pupil-visible); reject -> rule_reply(rejected_refs) keeping blocked_reply;
  guard -> rule_reply("guard:<codes>") with blocked_reply. Catch-all -> rule_reply("internal_error") (deviation).
  Record tutor/2 + extra keys: packet (redacted, teacher-only), model_errors (class names), parts (rule replies).
  TEACHER_ONLY = confidence, blocked_reply, model, packet, model_errors (student_view strips; explain duplicates the
  tuple, a test asserts equality).
- explain.explain_tutor_reply(rec, audience) E5: LLM pupil = ai_text reply, label comps, evidence_list (readable
  names, packed into <=2 sentences <=25 words), ai_text «Пояснення від ШІ: …». Rules pupil = what (diag text),
  next (hint/generic), why «Підказку сформовано правилами системи: <names>.», why_not first-rules note.
  Labels: rules -> «Підказка системи (без ШІ)» (+ «Відповідь ШІ замінено підказкою системи» for rejected_refs/guard).
  Legacy 5-field rows -> «відповідь старого формату». Student record stripped of TEACHER_ONLY.
- app /api/chat: tutor_inputs() glue from build_state: mastery label+k, last attempt of task -> check + diagnoses,
  f = roles try+obs_incorrect on task, h = earlier chat rows for (user, task); guard_ctx reference_solution,
  hidden expected (hidden tests only), known_names [username]. Response {"tutor": student_view, "explanation": E5}.
  Course page history -> only E5 student dicts. Teacher pages -> E5 teacher.
- conftest: also delenv GEMINI_MODELS (determinism). test_security chat fakes need new signature (WP1 file; needed).

## Progress (tests written, RED confirmed 2026-11-27)
- Project/tests/test_ai_tutor.py (22 spec tests + test_response_schema_is_valid_gemini_schema, test_no_model_ids_in_code,
  test_chat_passes_hint_policy_and_guard_context). Fakes: fake_llm fixture installs FakeModels via ai_tutor._get_client;
  every LLM-path test asserts exact fallback_reason / source and that the fake was called.
- tests/conftest.py: no_network also delenv GEMINI_MODELS.
- tests/test_baseline.py chat/parse section rewritten (SDD-7): constants TUTOR_FIELDS/OK_RECORD; moved tests leave
  "переписано у WP7b" comments; _sanitize(data) is the response/2 cleaner; rule_reply(packet, reason, first=False).
- tests/test_security.py: test_chat_ids_of_wrong_type_are_ignored (new fake signature; packet evidence == []),
  test_parse_non_object_json_returns_fallback (-> _parse is None). OK_REPLY there stays 5-field (legacy path).
- NEXT: implement ai_tutor.py, explain.explain_tutor_reply, app.py glue, templates, .env.example.

## Progress 2026-11-28 (resumed after usage limit)
- ai_tutor.py rewritten (packet/1, build_prompt, _parse/_sanitize, rule_reply(first=), ask_tutor, student_view, TEACHER_ONLY incl. blocked_meta).
- explain.py: explain_tutor_reply + evidence_names + labels appended (E5).
- NOTE: this agent never ran git add / any index-changing command.
- NEXT: app.py glue (tutor_inputs, /api/chat, course history, teacher views, startup warning), templates, .env.example, run tests.
- app.py glue done (tutor_inputs, tutor_history, /api/chat new response, startup warning); templates/_tutor_reply.html (new, teacher E5), teacher.html, teacher_student.html, course.html updated; .env.example GEMINI_MODELS placeholder. NEXT: run tests, fix.
- 2026-11-28: .env.example done (GEMINI_MODELS=<model-id>,<model-id>; configured_models skips <...> placeholders). test_ai_tutor: 25 passed; full suite: 419 passed. NEXT: advisor review, mutation spot-checks, AI log, DONE.
- 2026-11-28: advisor review done; course.html: removed overclaim «(без твого імені)», added P7-§1.1 reminder «Не пиши в чаті прізвище, телефон чи адресу.»; explain teacher packet title says not sent when llm_disabled. Browser smoke (Edge headless, scratchpad smoke_chat.py): pupil chat labels visible outside details, history re-renders after reload, teacher trace + teacher page render E5. Mutation spot-checks on ai_tutor (guard off, student_view leak, V-3 off, no redaction, no history limit) all KILLED. Stale-consumer grep: none outside own files. NEXT: full suite, AI log, DONE.

## Final (for main session)
- Delphi status lines to update (materials/delphi/packet-src/R1/P3.md, P5.md, P7.md line 2 + P5-§1.*, P7-§1.1 parentheticals):
  P5 wired into chat and tested (§1.1-§1.9) except: rule tutor has no E3 «що далі» line (generic line only); pupil
  sees no note that the AI explanation may not reflect real reasons (planned for /about-ai, WP8).
  P3: E1-E4 (WP6) + E5 labels/§1.3/§1.7 now implemented and tested; E0 /about-ai still not (WP8).
  P7-§1.1: redaction wired + chat reminder; §1.4 teacher sees chats with blocked replies; §1.2/§1.3 (WP8) not.
- Deviations: see final report.
