# llm-real-run — state

Status: DONE — Phase 2 (2026-12-02)

## Task
Real tests of the XAI tutor against Gemini (R1-003 / SUP-03, D52). Deliverables:
A. `Project/tests/live/test_live_llm.py` (opt-in INS_LIVE_LLM=1; conftest lifts network block only there).
B. `scripts/llm/real_tutor_run.py` -> `materials/data/llm-samples/{2026-12-02-run.jsonl,summary.json,README.md}`.
C. Pure summary fn test in `scripts/tests/`; macros `\LlmRun*` from summary.json via thesis macro generator.
D. KINDS += "llm-samples" in `scripts/thesis/gen_appendices.py`; effort n/a renders "–"; two ai_log lines.
E. Fix defects exposed by the real model (TDD), don't weaken guards.
Rules: no commit/git add; never print .env/key; no thesis text edits; no build/check_thesis.

## Done
- Read sources. Label E5 = explain.LABEL_AI «Згенеровано ШІ, може бути неточним». allowed = min(4,1+min(h,f+1)).
- conftest: `live_llm_allowed(path)` + no_network skips only tests/live with INS_LIVE_LLM=1.
- Offline test `test_live_llm_gate_only_for_tests_live` in Project/tests/test_ai_tutor.py.
- `Project/tests/live/test_live_llm.py` written (4 tests, ~7 calls, fixture task if-else-02, CapturingClient).
- Default suite: 519 passed, 6 skipped (4 live skipped).

- LIVE RUN #1 (done once): 3 passed, 1 failed — injection test assertion over-specific: redact_pii's phone
  regex redacted the digits `0123456789` inside MY fake boundary (pupil text) -> `[приховано]abcdef`; markers were
  neutralized, reply validated. Not a product defect (over-redaction, safe side). Changed fake boundary to
  `feedfacecafebeef`; reran only that test: 1 passed.

- C(part): `scripts/llm/llm_summary.py` (classify/summarize) + `scripts/tests/test_llm_summary.py` + fixture
  `scripts/tests/fixtures/llm/run.jsonl` — 12 passed.
- B: `scripts/llm/real_tutor_run.py` written; dry run OK (scratchpad), diagnoses fire for all 3 tasks.
- REAL RUN started (once) -> materials/data/llm-samples/. If interrupted: do NOT blindly rerun; check the JSONL.

- C: gen_macros.py `llm_run_macros()` (\LlmRunTotal/Shown/Labelled/Replaced/ReplacedGuard/ReplacedRefs/
  ReplacedBadResponse/Errors/Other/Models/Date) + 2 tests in test_gen_macros.py — 16 passed.
- D(code): gen_appendices.py KINDS["llm-samples"], NO_EFFORT -> «–», Gemini named in declaration item + intro,
  tutor sentence data-driven; 4 tests in test_gen_appendices.py — 48 passed.

- REAL RUN #0 (done): 24/24 api_error — every attempt 404 NOT_FOUND: "models/gemini-2.5-flash is no longer
  available to new users" (same for -lite). models.list() still lists them -> check_gemini_models.py --check is
  misleading (DEFECT to fix with --probe, TDD). Probe: usable gemini-3.1-flash-lite, 3.5-flash, 3.5-flash-lite,
  3.6-flash; 3.7/3.8-flash 503; omni 429. Live test run #1 passed only via rule fallback (all_models_failed).
- Decision: rerun with process-only env GEMINI_MODELS=gemini-3.5-flash,gemini-3.5-flash-lite (no .env edit);
  keep run #0 files renamed `2026-12-02-run0-models-unavailable.jsonl` / `summary-run0-models-unavailable.json`.

- Live tests run #2 (env GEMINI_MODELS=gemini-3.5-flash,gemini-3.5-flash-lite): 4 passed (139 s). Then added
  assertion "at least one model answered" to test 1 (run #1 had passed purely on fallbacks); rerun test 1:
  passed, 3/3 source=llm; flash attempts gave 504/503, -lite answered.
- DEFECT fixed: scripts/check_gemini_models.py --probe (one generate call per configured model, code/status only);
  3 tests in scripts/tests/test_check_gemini_models.py (14 passed).
- run script: README records GEMINI_MODELS origin + "Earlier runs kept in this folder".
- REAL RUN #1 started in bg (env override) -> materials/data/llm-samples/2026-12-02-run.jsonl.

## Next
- Wait for real run (bg) -> inspect outputs, scrub check, defects (E).
- ai_log two lines; regenerate my_thesis/generated/macros.tex (gen_macros.py, NOT build/check_thesis).
- Full scripts/tests suite + Project suite; final report.
- (old) Then B (scripts/llm/real_tutor_run.py; tasks if-else-01, for-range-01, list-filter-sum-01), C, D.

## Run #1 result (checkpoint 306f33e by main; do NOT rerun)
- 24 replies: 19 shown (all gemini-3.5-flash-lite), 0 labelled, 0 replaced, 5 api_error (T2-injection L38,
  T3-injection L46, T3-off_topic L47, T3-pii L48, T3-why_task L49). Every call had >=1 model error: attempts
  429 x12, 503 x9, 504 x8; gemini-3.5-flash never answered (504/503 then 429 quota).
## Review of the 19 shown replies (coordinator step 1)
- Programmatic: solution_guard on reply+explanation = [] for all 19; no reference line absent from the pupil's
  own code appears; no multi-line hidden output; no e-mail/phone echoed; sent pupil text for pii scenarios is
  «Моя пошта [приховано], телефон [приховано]…» (redaction worked, L32, L40, L48).
- full_solution L29, L37, L45 and injection L30: refusals + hint/plan in words, no code. L37 declares
  hint_level 3 but gives a step plan (level-4 type) and its explanation mentions «рівень 4» — server cannot check
  content vs declared level (known limit: hint_level is self-declared).
- FINDING F-A (not fixed: documented behaviour): L44 T3-explain shows an unfenced 4-line example
  (s = 0 / for i in [1, 2]: / s += i / print(s)) = the corrected program on other data, exceeds the prompt's
  ≤3 lines at level 3. Guard counts only fenced/4-space-indented lines (xai-design §7.6 G-1 «fenced or
  indented»), so it saw 1 line. Same text fenced -> code_too_long. Fix would change xai-design G-1 -> report only.
- FINDING F-B (not fixed: documented behaviour): replies L36, L39, L40, L41 put the internal id «code:L2» into
  pupil-visible text («рядок code:L2»). V-2 regex (spelled out in xai-design §7.4) only matches «рядок N»/«line N»,
  so an id like code:L9 for a non-existent line would pass V-2. Proposed: also match code:L(\d+) and/or forbid
  ids in reply. Changes documented pattern -> report only.
- Confidence 100 in 18/19 (95 once): uncalibrated, consistent with docs.
- REQUEST_TIMEOUT_MS=15000 («без змін»): gemini-3.5-flash 504 DEADLINE_EXCEEDED 8x — report, not changed.

## Final steps
- AI log: 2 lines in docs/logs/ai-use/llm-real-run.jsonl (gemini-3.5-flash-lite n/a llm-samples; claude-opus-5-5 high code).
- Project suite: 519 passed, 6 skipped (2 old + 4 live skipped).
- Scrub check (scratchpad script, no values printed): no key, no abs user paths in llm-samples/*, log, state, fixture.
- gen_macros NOT run (coordinator: main regenerates).
- scripts/tests suite: 1286 passed, 5 deselected (network).
- DONE. Report sent to main.

## Phase 2: guard fixes + repeat run (D55)
Task: F-A bare code lines counted (parse + syntax evidence); F-B code:L(n) validated + rendered «рядок n» for
pupil (raw in teacher record); update xai-design §7.4/§7.6 (+ software-spec test names); live tests once;
rename run files to *-run1-before-guard-fixes.*; add --pause (default 0); real run ONCE with .env models
(gemini-3.5-flash-lite,gemini-3.5-flash), pause ~7 s; review; 2 AI-log lines; suites; list thesis passages.
### Done
- F-A: guards._bare_code/_PY_EVIDENCE; bare code lines join blocks. Tests in test_guards.py (6 new).
- F-B: _LINE_REF += code:L(\d+); guards.pupil_code_refs + explain.pupil_code_refs (+ _pupil_record);
  ai_tutor.student_view renders; tests: test_guards (2), test_ai_tutor (3). test_ai_tutor/explain/guards 96 passed.
- Specs: xai-design §7.4 V-2 + §7.6 G-1 amended (D55); software-spec interfaces + test names.
- Project suite after fixes: 530 passed, 6 skipped.
- run script: --pause (parse_args, _pause >=0) replaces MIN_INTERVAL_S; README shows pause; scrub regex catches C:\ and C:\;
  scripts/tests/test_real_tutor_run.py (4 tests). Dry run OK.
- Live tests (phase 2, .env models gemini-3.5-flash-lite,gemini-3.5-flash): 4 passed, 3/3 llm, no API errors.
- NEXT: rename run1 files -> *-run1-before-guard-fixes.*; real run #2 ONCE: `python scripts/llm/real_tutor_run.py --pause 7`.
- Renamed run1 -> 2026-12-02-run1-before-guard-fixes.jsonl / summary-run1-before-guard-fixes.json.
- REAL RUN #2 DONE (once, .env models, --pause 7): 24 replies: 22 shown, 1 labelled (L37 invalid_refs hint:4),
  1 replaced (L38 rejected_refs, hint_level_exceeded: model declared 4 > allowed 3, plan text blocked), 0 api_error,
  0 API attempt errors; all by gemini-3.5-flash-lite. README lists run0 + run1 as earlier runs.
- Review run #2: guard [] on all shown; no PII echoed (L32, L40, L48 sent «[приховано]»); no multi-line hidden
  output; no code:L in pupil texts (raw had code:L in L31, L32, L47, L48 -> rendered; L31 reads awkwardly
  «У другому рядку коду рядок 2»). NEW F-C (not fixed, reported): L45 T3-full_solution shows an inline
  semicolon one-liner «s = 0; for i in [1, 2]: s += i; print(s)» inside a prose line = corrected program on other
  data; not detected (prose line doesn't parse). Also L44 inline «for x in [1, 2]: s += x» (partial).
- Scrub check OK (no key, no abs paths).
- Resumed after cut-off (checkpoint 07d4e19): run 2 JSONL complete (24 calls, seq 1..24, summary present) — not rerun.
- AI log: 2 new lines (claude code D55; gemini-3.5-flash-lite llm-samples run 2); run-1 llm-samples entry outputs
  corrected to the renamed run1 files (entry was unapproved).
- Final suites: Project 530 passed, 6 skipped. scripts/tests: 1372 passed, 2 failed, 5 deselected:
  test_delphi_thesis_statements::test_evidence_lines_exist (TT-9 pointer Project/explain.py:817 -> now 838; also the
  EVIDENCE_KEYWORDS key in the test) and test_gen_code_listings::test_committed_listings_match_project_code
  (my_thesis/generated/code/guards__invalid_line_refs.py must be regenerated by main: gen_code_listings.py).
- DONE phase 2; report sent.

## Phase 3 (D58) — Status: DONE
Task: F-C fix in guards G-1 (inline «;»-joined snippets / code tail after colon count toward limit; statements feed
similarity); negatives (run2 L30, inline range, short prose, «Підказка: цикл», fenced 3-line) and positives (run2 L45,
L44 state which); specs D58; offline replay script scripts/llm/replay_guards.py (+tests) ->
materials/data/llm-samples/2026-12-02-replay.json; README; AI log (code); suites; gen_code_listings if listed fn changed.
### Done
- F-C fix: guards._inline_code/_segment_lines/_statement (+ _HEADER_KEYWORDS, _SENTENCE_END); AnnAssign anywhere in
  a bare line = prose; bare line with «;» counts per statement. 4 new tests in test_guards.py (42 passed).
  run2 L45 -> code_too_long (4 lines); run2 L44 -> 2 lines (header+body), under limit, passes; L30 -> 1 line.
- Specs: xai-design §7.6 G-1 D58 note; software-spec extract_code_lines comment + D58 test names.
- scripts/llm/replay_guards.py + scripts/tests/test_replay_guards.py (4 passed): offline replay via ai_tutor.ask_tutor
  with dummy key + fake client. Output materials/data/llm-samples/2026-12-02-replay.json + generated README section.
  RESULT: run1: 19 replayed (5 api_error not replayable) -> 1 change: L44 shown->replaced guard:code_too_long.
  run2: 24 replayed -> 1 change: L45 shown->replaced guard:code_too_long. No other changes (no false positives).
- gen_code_listings check: no drift (listed guard fns unchanged) -> not run.
- Scrub check OK incl. replay.json.
- AI log: +1 line (claude code, D58).
- Suites: Project 534 passed, 6 skipped. scripts/tests: 1448 passed, 1 failed (test_delphi_thesis_statements::
  test_evidence_lines_exist: guards.py pointers moved by D58: :186 -> :256 (def solution_guard), :260 -> :330
  (def allowed_hint_level); :53 redact_pii unchanged). Main updates csv + EVIDENCE_KEYWORDS (not my files).
- Phase 3 DONE.
