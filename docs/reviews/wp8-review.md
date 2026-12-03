# WP8 review: transparency and oversight (committed code)

- **Reviewer:** agent `wp8-review` (claude-opus-5-5, effort high), 2026-11-28. Read-only.
- **Scope:** `git diff 79058c7 a42a12a -- Project/`, i.e. `app.py`, `db.py`, `explain.py`, `ai_tutor.py`, `templates/{about_ai,ai_notice,base,teacher,teacher_student}.html`, `tests/{conftest,test_transparency}.py`. The working tree was not reviewed.
- **Reference documents:** software-spec WP8 and S-20, xai-design §5.2, §5.8, §7.6, §8 and §9.2, claims C6 and C7, and the CLAUDE.md Project rules. The config-hash scope (§8.3 (c), D27) was out of scope.
- **Method:** I read the code and extracted `Project/` at a42a12a into the scratchpad with `git archive`. There I ran the committed suite (**451 passed**) and three probe scripts:
  - `check_texts.py` runs `explain.check_student_text` on every pupil-level E0 text, including `lists`, and on the AI notice, with the LLM enabled and disabled and with the invariants holding and broken;
  - `race.py` sends concurrent `/api/chat` requests;
  - `tie.py` reproduces a same-second override replay.

  All line numbers refer to a42a12a.

**Counts:** 0 blockers · 3 major · 6 minor · 9 nits.

---

## Major

### M1. The pupil-level E0 overclaims the solution guard
- **Where:** `Project/explain.py:795`.
- **Failure:** the pupil text of `/about-ai`, section «ШІ-тьютор…», says «Перед показом система перевіряє відповідь: готового розв’язку тьютор не дає.» This is an unconditional guarantee. xai-design §7.6 says the opposite: the guard is heuristic, a solution paraphrased in words or an equivalent but different program can pass G-2, and "the thesis says the guard *reduces* the risk, never that complete solutions are impossible."
- **Concrete case:** the LLM explains the full algorithm in prose, with no code block, so G-1 and G-2 do not fire. The pupil then has a complete solution, and the page they were shown said this cannot happen.
- **Why it matters:** E0 is meant to be the faithful self-description (C6, §8.3 (b): "each qualitative statement is tied to an invariant or a test"). No test can back this statement.
- **Fix:** make it a statement about the check, not about the outcome, e.g. «Перед показом система перевіряє відповідь, щоб тьютор не дав готового розв’язку.» or «…перевіряє, чи не схожа відповідь на готовий розв’язок.» Re-run `check_student_text` on the new wording. The teacher-level text (`explain.py:874–876`, «…не схожа на готовий розв’язок…») is already accurate.

### M2. Override replay depends on second-resolution timestamps, so replay (F3) can disagree with the decision the pupil was shown
- **Where:**
  - `Project/db.py:597–603` (`override_as_of`: `created_at <= ? AND (cancelled_at IS NULL OR cancelled_at > ?)`);
  - `Project/app.py:369–376` (`override_for`);
  - `Project/db.py:575–582` (`add_override` cancels the old row and inserts the new one with the same `CURRENT_TIMESTAMP`).
- **Failure:** `attempts.created_at` and `overrides.created_at`/`cancelled_at` are `CURRENT_TIMESTAMP`, which has one-second resolution. Three cases go wrong:
  1. **Assign in the same second, after the attempt.** Reproduced (`tie.py`): the attempt and the override were both stamped `2026-11-28 20:24:13`. `/api/check` returned E2 with `rule_id = R-1`, while `build_state(student, attempt_id)` (the teacher's `?at=` view) replays `R-T`.
  2. **Cancel in the same second, after the attempt.** The pupil saw R-T, but the replay drops the override because `cancelled_at > moment` is strict.
  3. **Reassign (A → B) in the same second, after the attempt.** A's `cancelled_at == T` excludes A, and B's `created_at == T` includes B, so the replay shows task B where the pupil was shown task A.

  §5.7 requires the replayed record to be "equal field by field". An override is the one decision input that is not derived from `attempts`, so it needs its own ordering against attempts.
- **Test gap:** `test_override_replay_uses_override_active_at_the_anchor` (`test_transparency.py:380–388`) puts the attempt and the override an hour apart and never tests the cancellation boundary, so it cannot catch this.
- **Fix (KISS):** on assign and on cancel, store an attempt-id watermark, e.g. `after_attempt_id = (SELECT COALESCE(MAX(id), 0) FROM attempts WHERE user_id = ?)` and `cancelled_after_attempt_id`, written in the same transaction. At replay, the override applies to anchor attempt `a` iff `after_attempt_id < a.id` and (`cancelled_after_attempt_id IS NULL` or `cancelled_after_attempt_id >= a.id`). Compare ids, not clocks: millisecond timestamps only shrink the window. Add tests for the three cases above.

### M3. The chat rate limit (S-20) is bypassed by concurrent requests, while `/about-ai` states it as a fact
- **Where:** `Project/app.py:557–588`: the count at 559, the tutor call at 587, the insert at 588. Also `Project/db.py:636–641`.
- **Failure:** this is a check-then-act race. The count reads `chat_history`, then the request spends seconds in `ask_tutor` (Gemini), and only then inserts its row. Reproduced (`race.py`): 15 parallel `/api/chat` requests from one pupil, with a tutor that takes 1 s, all returned **200**, and `chat_count_since(...)` read 15, against a limit of 6. The Flask dev server is threaded, and so is any WSGI deployment, so one browser tab running `Promise.all` is enough.
- **Why it matters:**
  - the limit exists to cap LLM cost and abuse;
  - the teacher level of `/about-ai` (`explain.py:873`) states «Ліміт чату: 6 запитів за 60 с»;
  - C7 lists the rate limit as a (desirable) security measure.
- **Fix (KISS, still derived from `chat_history`):** in one `BEGIN IMMEDIATE` transaction, count the rows and, if under the limit, insert a placeholder row, e.g. `xai_json='{"schema":"pending"}'`. Then call the tutor and `UPDATE` that row with the record, or delete it on an exception. `tutor_history` must skip pending rows. A simpler alternative is a process-local lock per user plus the DB count, but it does not hold across processes; if you choose it, state the limitation on `/about-ai`. Add a threaded test with a slow fake `ask_tutor`.

---

## Minor

### m1. Assigning an already-resolved task silently replaces a working override with one that never fires
- **Where:**
  - `Project/app.py:828–843` (`assign_task`);
  - `Project/db.py:575–582`;
  - `Project/templates/teacher_student.html:72–85`.
- **Failure:**
  1. The teacher assigns «Факторіал», which the pupil already solved, while an override for an unsolved task is active.
  2. `add_override` cancels the active override and inserts the new one.
  3. The selector records `override_task_resolved`, so R-T never applies.
  4. The teacher still sees the flash «Завдання … призначено» and the state «чинне».
- **The display problem also occurs without reassigning:** after the pupil solves the assigned task, the table still shows «чинне». §5.8 defines active as "unresolved and not cancelled", so a resolved override should not be shown as active.
- **Fix:** before assigning, compute `build_state(user_id)["status"]`. Either refuse a resolved task or flash a warning that it is already resolved and will not change the recommendation. In the table, show a derived (not stored) state, «виконано учнем», from the same status.

### m2. The class overview ignores overrides, so its decision flags can come from a decision the pupil never gets
- **Where:** `Project/app.py:772` (`class_overview` → `compute_state(rows, concepts, tasks)` with no override).
- **Failure:** pupil s has an active R-T override and 5 trailing failures. `/teacher` shows the flag `stuck` from an R-3 decision. The pupil's real decision (`/student`, `/api/check`) is R-T with `flags = []`.
- **Fix:** pass `override=override_for(s["id"], rows, None)`, which costs one query per pupil. Alternatively, keep the flags from the override-free decision but label them «без урахування призначення вчителя». The CSV export (`app.py:877`) is unaffected, because overrides never change estimates.

### m3. The pupil-level rules on `/about-ai` are hard-coded, not rendered from `selector.RULES`/`STUCK_N`
- **Where:** `Project/explain.py:720–726` (`_PUPIL_RULES`) and `:810`.
- **Failure:** §8.2 and §8.3 (a) require the selection list to come from `RULES` and `STUCK_N`. The pupil level prints fixed texts per rule id, and R-3 says «кілька спроб» whatever `STUCK_N` is. If `STUCK_N` is monkeypatched to 7, the pupil level does not change. `test_about_ai_lists_rules_and_catalogue` (`test_transparency.py:169–170`) only shows that the teacher level is live («сягає 7»).
- **Fix:** put the integer into the pupil R-3 text («Якщо {stuck_n} спроб поспіль у темі невдалі…»; integers are allowed by P-4) and test the pupil level after patching `STUCK_N`. Alternatively, move the pupil texts next to `selector.RULES` as a third tuple field, so the rule and its texts change together.

### m4. The pupil-level catalogue omits error classes; §8.2 asks for "catalogue titles and classes"
- **Where:** `Project/explain.py:813`.
- **Fix:** render `f"{title} ({CLASS_LABELS[error_class]})"` and check it with `check_student_text`.

### m5. A test passes the page's live-value check while the computation still uses the old value (K_TRIES, ALMOST_K)
- **Where:**
  - `Project/app.py:233–239` (docstring admits it);
  - `Project/app.py:301–303` (`traces`, `task_status` and `observations` are called without `k_tries`);
  - `student_model.level`/`observations` defaults, which are bound at import.
- **Failure:** `test_about_ai_renders_live_k_tries` patches `sm.K_TRIES = 4`, and the page then says «не більше ніж за 4 спроби». The observation rules still use 3. Worse, `compute_state` writes `k_tries=student_model.K_TRIES` (4) into the mastery record, so E3 tells the pupil «кожне — не більше ніж за 4 спроби» while counting with 3. This is not a production bug, because constants change only by editing the code and restarting. But the test gives false assurance for §8.3 (a) "the page changes" combined with E0 faithfulness. θ is passed explicitly and is fine.
- **Fix:** pass `k_tries=student_model.K_TRIES` and `almost_k=student_model.ALMOST_K` explicitly in `compute_state`. Extend the test so that, after the patch, one replayed decision uses the new K_TRIES.

### m6. Test gaps and weak assertions in `tests/test_transparency.py`
- **:244–247**, invariant test (5) «можна відкрити будь-яке завдання»: this test is vacuous. `course()` falls back to the recommended or first task when `?task=` misses (`app.py:527–532`), so the 200 proves nothing. Assert that the rendered page is for «Факторіал», e.g. its title or `task_id` in the page.
- **:241–243**, invariant test (4): this test is tautological. `config["rules"]` is built from `selector.RULES` and then compared with `selector.RULES`.
- **:195–202**, `test_about_ai_pupil_texts_within_limits`: it skips `section["lists"]` (packet fields and never-sent fields) and the broken-invariant branch. My probe found 0 violations there, so this is a coverage gap only.
- **:434–438**, formula neutralisation: only `=` is tested. Add `+`, `-`, `@` and a class name.
- **Missing cases:**
  - CSRF on `/teacher/overrides/<id>/cancel`;
  - the AI-notice gate on a POST form, e.g. an admin form while unacknowledged;
  - concurrent chat (M3);
  - the replay boundaries of M2;
  - the teacher's `?at=` page showing R-T for an attempt made while an override was active.
- **:506**, `test_rule_reply_e3_line_follows_diagnosis_and_hint`: the name promises a check of the diagnosis and the hint, and of their order, but the test only asserts the E3 line.

---

## Nits

1. **Retention wording**, `Project/explain.py:823`: «Вони зберігаються, доки адміністратор їх не видалить.» The only deletion path is deleting the whole account (FK cascade). The per-pupil attempt and chat deletion tool of D20 (3) does not exist. Say «…доки адміністратор не видалить обліковий запис», or build D20 (3).
2. **Overrides missing from the teacher text**, `Project/explain.py:830`: «Кожне рішення й пояснення відтворюється зі збережених спроб…» Decisions now also depend on the teacher overrides log. Add «і призначень учителя».
3. **CSV description**, `Project/explain.py:886` and `templates/teacher.html:85`: «Експорт CSV містить лише мітки рівнів і оцінку» omits that it also contains the class and the login. Say so, since this is a statement about personal data.
4. **Invisible BOM**, `Project/app.py:874`: the BOM is a literal invisible character in the source. Write `"﻿"`.
5. **File ownership**, `Project/ai_tutor.py` (`next_step_line`, `MASTERED_LABEL`, `tries_per_task`/`pool_short` in the packet): this file is outside the WP8 file list (spec WP8 "Files") and was taken over from WP7b. Record it in the WP7b/WP8 state or the spec. `PACKET_FIELDS` (`ai_tutor.py:33`, «скільки завдань лишилося розв’язати») does not mention the new `tries_per_task`/`pool_short` fields that are now sent; they are harmless but undocumented.
6. **Schema drift**, `Project/db.py` `overrides`: the code adds `cancelled_by` and `idx_overrides_student`, which SDD-2.1 lacks. Update the spec.
7. **Notice gate blocks account switching**, `Project/app.py:118–125`: an unacknowledged logged-in user's POST `/login` (switching account on a shared PC) is redirected to `/ai-notice`, and whoever clicks «Зрозуміло» acknowledges for the previous user. Add `"login"` to `AI_NOTICE_OPEN`.
8. **Pupil wording on failures**, `Project/explain.py:805`: «…інакше — невдачею» simplifies too much. A task with one failed try that the pupil then abandons counts as nothing, not as a failure. «…а після {k_tries} невдалих спроб — невдачею» stays within the limits.
9. **Unhelpful task picker**, `templates/teacher_student.html:58–60`: the override dropdown lists all tasks of all topics, sorted by `position`, so topics are interleaved and solved tasks are not marked. Group by topic and mark the pupil's solved tasks. This also helps with m1. A related nit: `test_about_ai_public_without_login` checks «no personal data» only via `"student123" not in`, which holds trivially.

---

## Verified OK
- **CSRF:** all new POSTs (`/ai-notice/ack`, `assign`, `cancel`) go through the global `check_csrf`. The forms carry `csrf_token`. There are tests for `ack` and `assign`.
- **Scoping:** `assign` and `cancel` check `can_view_student` on the target pupil (via `override["student_id"]` for cancel), which returns 404 otherwise and also rejects non-student ids. The export uses `scoped_class_ids`: a teacher with no classes gets nobody, and an admin gets everybody. `test_csv_export_scoped` covers both teachers and the admin.
- **Export contents:** no code and no chat text. The export has a BOM, a `;` delimiter, CRLF and `text/csv; charset=utf-8`. Fields with `;` are quoted by `csv.writer`. Formula prefixes `= + - @ \t \r` are neutralised.
- **AI-notice gate:**
  - `/api/*` returns 403 JSON, which `course.html` shows via `data.error`;
  - there is no redirect loop: `ai_notice`, `ai_notice_ack`, `about_ai`, `logout` and `None` (404) stay open;
  - anonymous users are unaffected;
  - the first acknowledgement is not overwritten;
  - existing users get NULL through `_add_column`, so they see the notice once.
- **Overrides change decisions only:** they never change estimates (tested). Cancellation is logged (`cancelled_at`, `cancelled_by`). A second cancel returns False. A deleted task or pupil cascades (`PRAGMA foreign_keys = ON`). A teacher task without a concept can be assigned and resolves through `task_status`.
- **Teacher note:** it is autoescaped in Jinja and never goes through `innerHTML` (the only `innerHTML` uses clear the panel). It is not in the LLM packet, consistent with `NEVER_SENT`. Its length is capped server-side at 200 after `strip()`.
- **E0 is rendered per request from `live_config()`:**
  - θ, ALMOST_K, the BKT parameters, `HINT_LEVELS`, `PACKET_FIELDS`, `NEVER_SENT`, the limits, `llm_enabled` and the models are read at call time;
  - the API key is never rendered;
  - model ids appear only at the teacher level, as §8.2 allows.
- **Mastery statement:** the pupil sentence about raising and lowering the estimate is gated on C-2 and C-4 (`_invariants`). The monotonicity it relies on holds for m ≥ P(L0) > L*, and the broken-invariant branch is tested.
- **Pupil-text rules:** 0 violations of P-1 to P-5 in every pupil-level E0 text (including `lists`) and in the notice (4 sentences, no «модел…»), with the LLM enabled and disabled.
- **`rule_reply` «що далі» line:** it matches `explain_next_step` for the pupil in the learning, mastered and `pool_short` cases (the k = None case maps to `pool_short`, as in `student_model:141`). Plural forms are correct. When the level data are missing, the generic line is kept.
- **Spec coverage:** all 15 test names listed in the spec for WP8 exist. All WP8 *must* items are present: the notice with acknowledgement, `/about-ai` with the hash, and the nav and footer link. All *should* items are present: R-T, CSV and the rate limit. The committed suite passes (451).
