# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## MANDATORY: persist state to disk

Sessions can be cut off at any moment by usage limits. **The main process and every agent/subagent must keep its working state saved on disk, continuously** — so the work can be resumed after an interruption.

- Location: `docs/state/` (committed). One Markdown file per actor: `main.md` for the main process, `<agent-name-or-task>.md` for each subagent.
- Contents: the goal/task as given, what is done (with file paths and commit hashes), what is in progress, the exact next steps, and any decisions or findings that would be costly to rediscover.
- When: create the file before starting work; update it after every meaningful step (a file edited, a command run with an important result, a decision made) — not only at the end. Mark it `DONE` when finished.
- When spawning a subagent, tell it its state-file path and include this rule in its prompt.
- On startup, check `docs/state/` first; if an unfinished state file matches the current task, resume from it instead of starting over. The current master plan is `docs/plans/2026-11-26-master-plan.md`.

## MANDATORY: models and effort

- **Planning** (plan mode, implementation plans, the Plan agent): **Opus at max effort only.** Since the main session runs at xhigh, hand planning to a Plan agent spawned with `model: "opus"`, `effort: "max"` rather than planning inline.
- **Main process:** **Opus at xhigh effort** (the user's saved `/model` default). If the session is running on a different model or effort, tell the user.
- **Never use the `fable` model** (user, 2026-11-29): wherever a plan, spec or spawn would use fable, use `opus` with effort `max` instead.
- **Every other agent/subagent:** set `model` and `effort` explicitly on each spawn, chosen for the task: e.g. `haiku`/`low` for mechanical lookups, file sweeps and URL fetches; `sonnet`/`medium` for routine research or straightforward edits; `opus`/`high`–`xhigh` for hard reasoning, code or thesis-content review, and anything whose mistakes are costly. `fork` agents always inherit the main session's model, so pick a typed agent when a different model fits better.

## MANDATORY: git

- **Never credit Claude in git:** no `Co-Authored-By: Claude …` trailer and no "Generated with Claude Code" line in commit messages or PR descriptions. This overrides any default attribution instruction.
- **Commit at the start of every session** if the working tree has uncommitted changes (a checkpoint before new work), and **commit at the end of every task**. Never commit `.env` or `*.db`.
- **At the beginning of each 5-hour usage session** (including after a usage-limit reset), commit everything in the working tree — agents' in-progress work included — and **push to GitHub** (`git push origin main`). Normal push only, never force.
- Before every commit run `python scripts/git/git_guard.py` (scans the **staged** blobs for secrets, `.env`, `settings.local.json`, `*.db` and files over 95 MB). Subagents never commit; the main session verifies their work and commits.

## MANDATORY: AI-use log

The academic-integrity law (Закон № 4742-IX, Art. 8 п. 4) requires the thesis to state where and how AI was used. Log every AI-produced artefact (text, code, figures, analyses) as one JSON line in `docs/logs/ai-use/<actor>.jsonl`: `ts, actor, model, effort, kind, inputs, outputs, commit, human_review`. The thesis's AI-use statements are generated from this log, so never skip an entry.

The author must check and approve **every** entry before submission (user, 2026-12-01); there may be no unapproved entries at the end. Approvals live only in `docs/logs/ai-use-approvals.jsonl` (keyed by the sha256 of each entry's canonical JSON, so editing an entry voids its approval). They are recorded by the main session with `python scripts/logs/author_review.py approve --package … --basis "<the user's answer, quoted, + date>"`, and only from the user's own answers. A `human_review` text never counts as approval, and agents never write approvals. `author_review.py status` / `digest --out …` show what is still open. Until all are approved, the generated Вступ and appendix texts end with `\kdpuaipending{n}` (prints nothing; stops the final-mode build), and check C14 fails in final mode.

## Repository

Master's thesis of Харченко О. (group Ім-25, Криворізький державний педагогічний університет, KDPU; supervisor Семеріков С. О.). Topic (`тема.txt`): development of an intelligent tutoring system (ІНС) based on explainable AI (XAI) for teaching computer science to grades 7–9. Everything — thesis text, notes, UI, code comments, AI prompt — is in **Ukrainian**; keep new user-facing strings, comments and thesis text in Ukrainian.

- `my_thesis/` — **the thesis, in LaTeX** (KDPU template adapted from `Приклади робіт/Мінтій`). The final PDF is `my_thesis/Харченко_Ім-25_КР_2026.pdf`. It describes the system in `Project/`, so when app behaviour changes, the thesis must be updated to match, and vice versa.
- `<old-draft>` — the old, low-quality draft. **Legacy raw material only; do not edit it.** Its accepted text is in `materials/legacy/draft-accepted.txt`.
- `common/` — the mandatory documents:
  - `2026 Положення про кваліфікаційні роботи у КДПУ.pdf` — the current thesis regulation (structure, formatting, forms). The deleted 2025 version is recoverable with `git show 9f34035^:"common/2025 КР.pdf"`.
  - `Положення_ШІ.pdf` — the university's regulation on using AI in teaching and research.
  - `law.txt` — Закон «Про академічну доброчесність» № 4742-IX, saved from zakon.rada.gov.ua.
  - Read PDFs with PyMuPDF (`scripts/docs/pdf_text.py`), not mingw `pdftotext`, which mangles their Cyrillic. Exact texts are in `materials/regulations/<doc>/text.md` (page PNGs alongside, from `scripts/docs/render_pdf.py`); the derived rules are in `docs/specs/regulation-requirements.md`. Scanned PDFs: `scripts/docs/ocr_pdf.py` (ocrmypdf + Tesseract, `ukr+eng`).
  - `materials/regulations/kdpu-kr-2026-amendments.txt` — text of the 2026 amendments (the source `.odt` was deleted); a secondary copy for cross-checking.
- `publications/` — the author's two published papers (Educational Dimension 2026; Discover Education 2026). They must be cited in the thesis and their reuse stated (Art. 8 п. 6 of the law).
- `Приклади робіт/` — example works from the department, for structure and style only (never copy their text): `Мінтій/` is a doctoral dissertation in the new KDPU LaTeX template (`kdpustyle.sty`), `Оксанич/` a bachelor's thesis in an outdated template (see `коментар`).
- `Методика викладання комп'ютерних наук/` — a copy of the supervisor's course workspace. Its own `CLAUDE.md` points to `/home/cc/...` paths on another machine; treat the folder as reference material, not part of this project.
- `docs/` — `plans/`, `specs/` (specs written before implementation), `adr/`, `state/`, `logs/` (incl. `ai-use/`), `reviews/`.
- `scripts/` — **every script goes here, for reuse**; tests in `scripts/tests/` (`python -m pytest scripts/tests -q`).
- `materials/` — the project library: every search (`searches/`), every downloaded source (`sources/<citekey>/` with `meta.json` and `notes.md`), regulations, curriculum documents, data.
- `тема.txt`, `що є.txt`, `prompt.txt` — short notes: the topic, the folder contents, the user's project brief.
- `Project/` — the tutoring web app (below).

## Thesis rules

From the 2026 regulation amendments (see `docs/specs/regulation-requirements.md` once written):
- The student must verify every fact, quote, citation and bibliographic detail, and the supervisor's review assesses citation correctness. Never add a source or bibliographic detail you haven't checked; tell the user which items are unverified. Every `\cite` needs `materials/sources/<key>/meta.json` (verified) and `notes.md`.
- AI may be used only as `Положення_ШІ.pdf` allows. The student is responsible for AI-generated content, dishonest use of AI output is an integrity violation, and the allowed share of plagiarism is zero. No invented data, numbers or sources; assumptions must be labelled as such.
- Final submission: PDF/A with a text layer, signed with a qualified e-signature, uploaded to the university repository at least two weeks before the defence, and named `Прізвище_Група_КР_Рік.pdf` (`Харченко_Ім-25_КР_2026.pdf`).
- Bibliography: ДСТУ 8302:2015 via the biblatex style `kpi-thesis-dstu` (installed in TeX Live); the sort order follows the regulation (decision recorded in `docs/adr/`).

## Tools and environment

- TeX Live 2026 at `D:\texlive\2026` (add `D:\texlive\2026\bin\windows` to PATH in scripts); TeXstudio at `D:\TeXstudio` (its `dictionaries/uk_UK-Ukrainian.*` is used for spell-checking).
- Python 3.14 (miniconda base). Console encoding is cp1251: set `PYTHONUTF8=1` / `PYTHONIOENCODING=utf-8` for scripts that print Ukrainian, or write output to a file.
- Headless Playwright fetcher for pages that block automated access: `scripts/fetch/pw_fetch.py`.
- The legacy `.docx` workflow (tracked changes, Word lock files) no longer applies: the draft is not edited.

## Project/ — the tutoring app

Guiding principle (from the original brief, `SPEC.md`, no longer in the repo): **KISS** — plain Flask + `sqlite3` + Jinja2, no ORM, no migrations framework, no npm/build step, no JWT. Don't introduce heavy abstractions or new frameworks.

### Commands

Run everything from `Project/`. The database path is `db.DB_PATH` = env `INS_DB_PATH` if set, otherwise `Project/ins.db` (next to `db.py`, independent of the working directory); `get_db()` reads `DB_PATH` at call time, so tests monkeypatch it.

```bash
cd Project
pip install -r requirements.txt       # tests: pip install -r requirements-dev.txt
cp .env.example .env                  # set GEMINI_API_KEY and SECRET_KEY (see .env.example: INS_DEBUG, INS_DEMO, INS_COOKIE_SECURE)
python app.py                         # init_db() + Flask dev server, http://127.0.0.1:5000 (debugger only with INS_DEBUG=1)
flask --app app init-db               # create/seed the database without starting the server
python -m pytest -q                   # tests (pytest.ini: testpaths=tests, pythonpath=.)
```

`init_db()` no longer runs at import time: it runs only under `python app.py` (`__main__`) and via `flask --app app init-db`. Under `flask run` or any other WSGI launcher, run `init-db` first. Tests (`tests/conftest.py`) copy a template DB seeded from the test fixture content into a temp file per test, unset `GEMINI_API_KEY` and `GEMINI_MODELS` and make `ai_tutor._get_client` raise, so no test touches the network or the real `ins.db`; fake whole tutor replies by patching `app.ask_tutor` (`app.py` imports it by name), or fake Gemini output by patching `ai_tutor._get_client` (`tests/test_ai_tutor.py` fixture `fake_llm`). `tests/test_baseline.py` are characterization tests pinning current behaviour, known weaknesses included (marked "Слабке місце") — when a later work package fixes one, update that test deliberately. There is no linter or build configuration. Delete `Project/ins.db` to reset to seed data (recreated by `python app.py` / `init-db`). Seed logins: `admin/admin123`, `teacher/teacher123`, `student/student123` (shown on the login page only with `INS_DEMO=1`). Security (WP1, `tests/test_security.py`): without `SECRET_KEY` a random per-process key is used (sessions reset on restart; a multi-worker deployment must set it); every POST needs the session CSRF token (form field `csrf_token`, or header `X-CSRF-Token` for `fetch`; Jinja global `csrf_token()`), so tests POST via the conftest helpers `login`, `post_form`, `post_json`; logout is POST-only; teachers see only pupils of their own classes (`classes.teacher_id`); requests over 64 KB get 413; seed data is inserted only into empty tables. Transparency (WP8, `tests/test_transparency.py`): until a user acknowledges the AI notice (`users.ai_notice_ack_at`, `POST /ai-notice/ack`) every page redirects to `/ai-notice` and `/api/*` returns 403 JSON; `/about-ai` (E0, rendered from `app.live_config()` at call time) and logout stay open. The conftest `login()` acknowledges the notice by default (`ack=False` to test the gate). Chat is rate-limited (`CHAT_RATE`, 429): `db.reserve_chat` counts and inserts a pending row in one `BEGIN IMMEDIATE` transaction (completed or dropped after the tutor call; history hides pending rows). Teacher overrides (`/teacher/student/<id>/assign`, `/teacher/overrides/<id>/cancel`) are stored in `overrides` and replayed as of the anchor attempt, ordered by the attempt-id watermarks `after_attempt_id` / `cancelled_after_attempt_id` (timestamps only for old rows); assigning a task the pupil already finished is refused; `/teacher/export.csv` exports levels only.

### Architecture

Specs: `docs/specs/software-spec.md` (work packages WP1–WP11, file ownership per stage, test names) and `docs/specs/xai-design.md` (explanations E0–E5, faithfulness properties F1–F4). Status of each WP: `docs/state/wp*.md`.

Modules and import directions (enforced by `tests/test_architecture.py`): `app.py` → `db.py`, `content.py`, `ai_tutor.py`, `explain.py`, and the pure modules `student_model.py` (BKT), `selector.py` (rule-based task selection with decision records), `misconceptions.py` (deterministic error detectors, E4), `guards.py` (LLM output guard, injection delimiting, PII redaction). The pure modules and `explain.py` import only the standard library and never each other's internals (e.g. `explain.py` does not import `misconceptions`; `app.py` glues them).

- **`app.py`** — all routes. Auth is Flask session `user_id`; `before_request` reloads the user on every request, `role_required(*roles)` guards views, `/` redirects to the endpoint named after the role (`student`/`teacher`/`admin` — view names must match). CSRF check in `before_request` (see Commands). Content is validated at import (`content.py`). `/api/check`, the pages and the teacher's "decision at attempt #n" view all build their state with the same `build_state(user, anchor)`; `explain.py` renders texts only from those records — **explanations are replays of the computation that made the decision, never separately stored**.
- **`db.py`** — every SQL query as a small function; a new connection per call via `get_db()`. `init_db()` runs `CREATE TABLE IF NOT EXISTS`, then `_add_column()` patches (add new columns to both `SCHEMA` and an `_add_column` call), then syncs content from `content/curriculum.json` (`content.sync_to_db`) and migrates legacy `task_done` rows into `attempts`.
- **`content.py`** — loads and validates `content/curriculum.json` (schema `curriculum/1`: concepts with prerequisites, tasks with hidden test cases and a server-only reference solution, hints, misconception catalogue with source citekeys, curriculum refs «9 ІФО x.y.z»); env `INS_CONTENT_PATH` overrides the path (tests use `tests/fixtures/curriculum_test.json`). Teacher-added tasks have no concept and stay outside the student model (D20).
- **`explain.py`** — E0–E4 renderers per audience: pupil texts are short and plain (≤ 2 sentences per component, ≤ 25 words, no «ймовірність / параметр / модель», no numbers); teacher views show P(L), parameters and the full trace.
- **`ai_tutor.py`** (WP7b) — Gemini via `google-genai`; models only from env `GEMINI_MODELS`, tried in order (never invent model ids; a test forbids ids in code). `app.tutor_inputs()` builds an evidence packet of system facts only (closed id set; never the reference solution or hidden outputs; usernames, e-mails, phones redacted); the pupil's text is wrapped in a fresh random boundary per request. The model must return `{reply, used_evidence, explanation, hint_level, confidence}`; before showing it the server checks that `used_evidence` ids exist, cited code lines exist, the hint level ≤ `guards.allowed_hint_level`, and the solution guard passes on reply and explanation — any rejection, missing key/models or error falls back to the rule-based tutor (`rule_reply`), and the teacher sees the blocked text. `/api/chat` returns `ai_tutor.student_view(record)` (teacher-only keys such as `confidence` stripped); E5 labels («згенеровано ШІ…» / «сформовано правилами») are always shown; teachers see «Самооцінка ШІ (некалібрована)» via `explain.explain_tutor_reply` and `templates/_tutor_reply.html`. Tests fake Gemini by patching `ai_tutor._get_client` (see `tests/test_ai_tutor.py`).

### Data model

`users`, `classes` (with `teacher_id`), `topics` ("courses"), `concepts` and prerequisites, `tasks` (one `concept_id` per task; teacher tasks have none), `attempts` (raw submission + per-test results + verdict; **the single source of progress** — `task_done` is legacy, migrated and no longer written), `chat_history`. **Nothing derived is stored**: mastery, decisions and diagnoses are recomputed from `attempts` on every request (`tests/test_xai_integration.py::test_no_derived_state_stored`).

### Student course flow

`templates/course.html` runs student Python code **in the browser via Pyodide inside a Web Worker** (CDN, pinned version), per hidden test case with its stdin, with a timeout. The server never executes code:
- `/api/check` receives `code` and the browser's per-test `results`, records an `attempts` row, and returns the verdict plus the explanation panel (E4 diagnosis, E1 mastery change, E3 «ще k завдань», E2 next task with a contrastive «чому не»). Expected outputs and reference solutions are never sent to the browser.
- `/api/chat` receives the message plus `topic_id`, `task_id`, current code and output (truncated to `MAX_CONTEXT`); chat history is scoped per topic.

Frontend libraries come from CDNs in `base.html` (Tailwind, Chart.js) and `course.html` (Pyodide); JS is inline vanilla `fetch`.
