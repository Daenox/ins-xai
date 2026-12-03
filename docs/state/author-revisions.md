# State — author revisions (24 items, 2026-12-02) + R1 review completion

**Status:** IN PROGRESS (main session)

## Goal
Apply the author's 24 required changes (`docs/reviews/author-revisions-2026-12-02.md`), finish Task 22 (hostile review R1:
register, Gate R1, fixes), Task 23 (AI-log approvals; no [ЗАГЛУШКА] anywhere), Task 24 (final build, M1).

## Session events
- 2026-12-02: new account login → checkpoint commit 13d3e28 pushed.
- The 3 hostile reviewers had died on the old account's weekly limit; resumed via SendMessage (told to skip the author's items).
  - supervisor DONE → docs/reviews/hostile-r1-supervisor.md (1 blocker SUP-01 author contribution, 7 major, 12 minor).
  - xai-delphi DONE → docs/reviews/hostile-r1-xai-delphi.md (0 blocker, 5 major, 10 minor; all numbers recomputed MATCH).
  - recenzent: running.
- Plan agent (opus/max) spawned for the execution plan → to be saved as docs/plans/2026-12-02-author-revisions.md.

## Items
| # | Status | Notes |
|---|---|---|
| 1 | done | front/thesisdata.tex \thesisspecialtyA = «А4.09 Середня освіта» |
| 10 | done | intro.tex:88 «з них основного тексту» |
| 19 | done | meta.json titles (kobylnyk2022, semenikhina2018) sentence case; make_bib ua-sci regenerated |
| 20 | partial | kdpu-ai2026 url (author-provided) + urldate 2026-12-02; norm-ua.bib regenerated; full DOI/URL sweep pending |
| 23 | done | app-artefacts.tex Ж.4 heading without «(описово)» (text already says descriptive) |
| 21 | diagnosed | longtable starting at page bottom → \endhead (Продовж.) printed above \endfirsthead on next page (pp. 125 В.3, 129 Г.2). Fix: needspace before longtable |
| 15 | note | REG-49 example is «(3.1.)»; user instruction wins → decision D51 + update check |
| others | pending | see plan |

## R1 findings needing the author (Gate R1 candidates)
- SUP-01 blocker: own contribution paragraph (author writes from facts; template in report).
- SUP-02/XD-03: clause (б) wording vs code (reword, or tighten guard in code).
- SUP-03: no real LLM reply ever — (a) real-model run (needs GEMINI key + author OK) or (b) qualify 3 sentences.
- SUP-04: practical significance vs deployment conditions (reword).
- SUP-05: novelty — add methodology, move Delphi item (author approves text).
- SUP-06/XD-05: «попередньо зареєстрований» → wording without hashes (or publish protocol history).
- SUP-07: domestic literature search (new work) or state search found nothing.
- SUP-20: tutor switch (code) vs further work.
- XD-02: name all missing prerequisites (code) vs text qualification.
- XD-04: self-preference row in limitations.
- AI-log: 57 unapproved (status 2026-12-02), more will be added.

## Real-LLM run (D52; user 2026-12-02: «Fix issues if any; indicate the results obtained with the real key in the thesis»)
- Key moved to Project/.env (never printed), key.txt deleted; GEMINI_MODELS=gemini-2.5-flash,gemini-2.5-flash-lite.
- Agent llm-real-run (opus/high) running: live opt-in tests Project/tests/live, scripts/llm/real_tutor_run.py,
  materials/data/llm-samples/, LLM macros, KINDS "llm-samples"; fixes defects with TDD.
- Thesis passages to update with real results when it reports: s2-4.tex:34; s2-6.tex:23,45; ch2/conclusions.tex:20;
  conclusions.tex:34,53; app-explanations.tex:41,216-217 (add a real E5 example); front/abstract-uk.tex:22 (+ abstract-en);
  s3-1.tex:8; ch3/conclusions.tex:10; conclusions.tex:37; intro clause (б) (with R1-002 wording).

## Plan (docs/plans/2026-12-02-author-revisions.md) — task status
- [x] T0 checkpoint: 663a293 (items 1,10,19,23 + KDPU URL), 71b1e60 (plan), 306f33e (session-start checkpoint, LLM WIP); pushed.
- [x] T1 TeX spike (style-sty, opus/high) — state docs/state/style-sty.md
- [x] T2 style batch: Q1 «1)» for fragments, Q2 [htb] → D56; Q4 → D54; Q3 2pt → D57
- [x] T3 layout audit (layout-audit, sonnet/high) — baseline docs/state/layout-audit-baseline.md
- [x] T4 locator tooling (cite-locators, opus/high) — 18 review rows → keep sections (D57)
- [~] T5 sty + checks (style-sty resumed)
- [~] T6a/T6b generators (gen-style)
- [~] T7 hand-written tables (table-style, phase 1 tool + dry run)
- [ ] T8 bibliography (bib-r1, opus/high)
- [~] T9a writer-summaries spawned (opus/xhigh; LLM passages wait for run 2); T9b/c after T7; T9m after T5
- [ ] T10 locators applied
- [ ] T11 layout QA
- [ ] T12 sittings, freeze, final build, tag
- [x] Gate R1 answered → D54 (R1-001 all 4 clauses; item 8 delete, no mention; R1-006 keep «попередня реєстрація» qualified «внутрішня, без зовнішнього реєстру»; R1-002 reword; R1-005 accept; R1-007 no change; R1-024 further work; Q4 a)
- [ ] Sitting A (AI-log approvals)

## Session 2026-12-02 (after limit reset, ~20:30)
- Real run #1 finished: 24 replies, 19 shown (gemini-3.5-flash-lite), 5 api_error (all models failed); 0 replaced.
  Run #0 (2.5 models) 24/24 404 NOT_FOUND. D53 records the model change; Project/.env GEMINI_MODELS now
  gemini-3.5-flash,gemini-3.5-flash-lite. Agent llm-real-run resumed (review replies, ai_log, suites, report).
- Thesis rebuild (draft) started in background by main.

## Next
- When the build finishes: report to the user; spawn T3 (needs the fresh PDF).
- Spawn T1, T4, T8 now (parallel, disjoint files).
- Gate R1 + Q4 via AskUserQuestion.

- Real run #1 reviewed (llm-real-run report): no leaks/PII; guard gaps F-A (bare code lines) and F-B (code:L ids shown, unchecked) → D55: fix TDD + repeat run (agent resumed). .env models now gemini-3.5-flash-lite,gemini-3.5-flash.
- Spawned: style-sty (T1), bib-r1 (T8), cite-locators (T4), layout-audit (T3).
- Build 8a54f05: 221 pp., 0 problems.
- Spawned ai-review-guide (opus/high) for Sitting A (61 unapproved).

## Session 2026-12-02 ~21:00 (new account login)
- ai-review-guide DONE → docs/reviews/ai-use-author-review-final.md (themes A–D; 23 packages/44 entries ready,
  sim-policy-report needs a look, 8 theme-B text packages + llm-real-run held for Sitting B).
- Six agents died on the old account's 5-hour limit (bib-r1, layout-audit, llm-real-run, cite-locators, style-sty,
  writer-summaries). Checkpoint 07d4e19 pushed (key scan 0 hits; cProfile dump `prof` moved out of the repo root);
  all six resumed via SendMessage.
- Pending for main: TT-9 pointer in docs/specs/delphi-thesis-statements.csv (explain.py:817 → new line) after phase 2;
  also run gen_code_listings.py (guards__invalid_line_refs.py differs from code) after phase 2.
- Sitting A done: 46 entries approved (3 approve calls, basis = the author's answers); 21 open (8 held theme-B text
  packages, llm-real-run 4, new T1/T3/T4/guide lines) → Sitting B. Commit ad9bae4.
- T1 DONE (style-sty), T3 DONE (layout-audit; baseline 19 errors/68 warnings), T4 DONE (cite-locators; 158 proposals).
- Q3 + AAM locator question → D57: \tabcolsep 2pt; 18 AAM cites keep «розд.» (fallback_postnote). \kdpultneed 6.
- Spawned/resumed: style-sty T5 (resumed), gen-style T6 (opus/high, new), table-style T7 phase 1 (sonnet/high, new;
  apply only after main's go, after T5 commit). bib-r1 T8 near end. writer-summaries T9a, llm-real-run phase 2 running.
- Next: T5 report → verify, commit; then table-style phase 2 go; gen-style report → main regenerates after T5 commit.
- llm-real-run phase 2 DONE (run 2: 24 replies, 22 shown, 1 labelled, 1 replaced, 0 errors; gap F-C found) → commit
  b132e5d with T8 DONE (bib-r1) and the moved evidence pointers (explain.py:838, guards.py:53/186/260) + guard listing.
- D58 (F-C: tighten + offline replay, no run 3; kobylnyk2022 sort «Пайтон»; linstone2002 editors; piech2015 pages from
  OpenAlex/S2 only → tell the author) + gen_macros (\LlmRun*) → commit dcb9eb1.
- llm-real-run resumed for phase 3 (F-C fix, replay script → \LlmReplay* proposal). writer-summaries got the run-2
  facts and macro names.
- llm-real-run phase 3 DONE: F-C fixed (G-1), replay (run 1: 19 replayed, 1 now blocked; run 2: 24, 1 now blocked;
  0 other changes) → main added \LlmFirstRun*/\LlmReplay* to gen_macros (TDD) → commit 92ff7ba (with T7 phase-1 tool).
- T9a DONE → commit 07f3719. Open from its report: ВИСНОВКИ 4 pp vs budget 3 (main text 78 pp) → widen in T9m and tell
  the author; clause (б) does not name no_refs (labelled, D54 wording) → ask the author in Sitting B; Вступ says the
  repository is «оприлюднено» → true only once Gate REPO runs, so the public repo must exist before the final upload.
- T7 phase 1 DONE (55 blocks/20 files in dry run; flagged: tab:xai-taxonomy and tab:guards [cline], И.7 worksheet [p]).
  Phase 2 waits for the T5 commit.
- For T10: s1-2.tex:34 `\cite[розд.~1.1]{piech2015}` must become `розд.~3.1` (or с. 508); re-run locate without
  --skip for khajah2016/piech2015 (now VoR); bibliography item numbers shift (Piech, Khajah, Linstone, Gracht, Python).

## Session 2026-12-02 (new account login, after the 2am-limit stop)
- style-sty (T5) and gen-style (T6) died on the limit; checkpoint 1c88e52 (whole tree incl. their WIP) pushed;
  key scan 0 hits, git_guard OK. Both resumed via SendMessage (T5: V2–V4 + before/after layout counts;
  T6: sim byte-identity check + full pytest).
- Next: T5 report → verify V1–V4, commit → table-style phase 2 go; T6 report → main regenerates after T5 commit.
- T6 DONE (gen-style): 1454 passed (its run); sim results.json/sim_macros.tex byte-identical; Delphi analysis
  unchanged. Regeneration order (after T5 commit): gen_appendices → report_tables → report_app --key →
  simulate_learners --seed 42 --learners 200 --out materials/data/sim/ (~11 min) → gen_test_summary → gen_macros
  → V6. Real log will print \kdpuaipending{23}. For T9b: app-delphi.tex:98 «Коміти входів, …» lead-in to
  tab:delphi-hashes (no commit column now). Author to review R1-023 kind descriptions and R1-033 note wording.
- T5 DONE (style-sty): build 220 pp., latexmk 0; V3 fails only via C05 (regeneration drift, main's job);
  C07 warn 165 (expected until T6b regen + T7); V4 vs baseline: G 2e/6w→1e/3w, I 13e/52w→2e/8w, T1 2→0,
  T2 2→0, F 10w→6w; main text 77 pp. (>70 guide: tell the author). New overfull 163 pt at app-delphi.tex:44
  (four \texttt script paths; not caused by T5) → T9b. style-guide §10 contradicts §4 → T9m.
- PAUSED by the user (restart to enable advisor). V1 full suite was started but not seen to finish.

## EXACT NEXT STEPS (resume here)
1. V1: `PYTHONUTF8=1 python -m pytest scripts/tests -q -m "not network" -p no:cacheprovider` → expect all pass.
2. Commit "T5 + T6 done" (state files, ai-use lines style-sty/gen-style, thesis-checks.md, build) after keyscan +
   git_guard.
3. Regenerate (T6 order): gen_appendices → report_tables → report_app --key materials/delphi/bank/sentinels.private.json
   (main only) → simulate_learners --seed 42 --learners 200 --out materials/data/sim/ (~11 min) →
   gen_test_summary → gen_macros; V6 (report_tables --check, report_app --check --key …,
   git diff --exit-code materials/delphi/analysis); run-log entry «Reporting tooling: format-only changes (D51)»;
   flip \stub to error + C03 change; V2–V4; commit.
4. table-style (ae1675b4588fb143f) phase 2 go (see T7 notes above), then T9m, T9b, T9c.

## Session 2026-12-02 ~22:00 Kyiv (restart to enable advisor)
- V1 1456 passed. \stub flip (TDD): C03 \stub → "fail" in draft too; sty \stub = PackageError in both modes;
  tests test_stub_fails_in_draft_mode_too, test_stub_stops_a_draft_build; style-guide (4 places), build_thesis
  docstring, CLAUDE.md AI-use sentence updated.
- Regenerated gen_appendices (342 entries, \kdpuaipending{31}; Gemini model now named from the log),
  report_tables, report_app --key; V6 OK (analysis unchanged, both --check exit 0); run-log A-38 (CRLF-form
  hashes, as earlier entries). simulate_learners running (bg).
- Next: gen_test_summary (runs both suites) → gen_macros → V2 build, V3, V4 → AI-log line → commit →
  table-style phase 2 go.
- Sitting B1 (user asked about the 31 open entries; answer «17 now, 14 after T9»): guide
  docs/reviews/ai-use-author-review-b1.md; answers «Approve all 5» (theme 1), «Approve; keep pages» (theme 2,
  piech2015 keeps 505–513), «Approve all 6» (theme 3), «Approve all 3» (theme 4) → 17 approved; 14 text entries
  open until T9 is done (main:84,86,87,89,90,91, editor-ch2-final, writer-abstracts, writer-app-delphi,
  writer-ch3-concl, writer-ch3-fixes, writer-conclusions, writer-s3-3, writer-summaries).
- simulate_learners done (byte-identical results; only sim_tables*.tex changed). gen_test_summary running (bg).
- Regeneration DONE: test summary (Project 534 passed/6 skipped = 2 e2e + 4 live; scripts 1457 passed) → s2-6:14
  and ch2/conclusions:19 now name both skip kinds; gen_macros; td6 ΔIQR columns 1.3 cm (overfull 2 pt fixed; A-38
  hash updated). Final build 222 pp., only overfull = app-delphi:44 (T9b). V3 exit 0 (C05 pass; C07 warn 101).
  V4: 3 errors / 18 warnings (G 1e/5w, I 2e/7w, F 6w). Main text 77 pp. (> 70, tell the author).
- Next: commit → table-style phase 2 go → T9m (main) while T7 runs? (T9m touches specs/sections.yaml/checks only).
- Commit dec58bd pushed. table-style (ae1675b4588fb143f) phase 2 GO sent (real tree + 3 hand conversions; V2–V4,
  aux \newlabel diff; no commit).
- T9m specs part DONE (uncommitted): style-guide §10 aligned with §4 (formula «(2.1)», [htb], longtables, 2 pt,
  ruling); FP-24 row inverted; FP-27 «коміт» (expected); thesis-framing §2 rows 2–4, 12, notes, §3.5, §3.13,
  G1-2/G1-11 rows; glossary rows; make_claims.py C11 qualifier (D54 (3)) → claims-ledger regenerated, check OK.
- T9m checks part WAITS for T7's report (its V1/V3 runs must not see my check changes):
  (1) tests first: C04 counts tasks after «Завдання дослідження» (old lead accepted) — FOUND: the intro task
  count silently checks nothing now (old lead gone); FP level "expected" (warn draft / fail final) in
  text_checks.py (map at l.214); (2) sections.yaml: intro components Мета/Завдання/Об’єкт/Предмет/Гіпотеза
  дослідження, drop «Внесок інших осіб», content line on «Гіпотеза», FP-24 → 'робоч\w*\s+припущен\w*' warn,
  FP-27 'коміт\w*' expected, ВИСНОВКИ budget 4 pp.
- T7 phase 2 DONE (table-style): 55 blocks/20 files + 3 by hand (tab:xai-taxonomy, tab:guards, И.7 in-text
  group with \captionof); labels 93=93, src/TT 402=402, cites 551=551; aux: 141=141 labels, no number changed;
  build 225 pp., only overfull = app-delphi:44; C07 0 (was 101); layout 3e/17w (G 1e/6w p.221; I 2e pp.31, 154;
  F 5w); pytest 1457 passed. New warnings: C12 ch2-concl 3 pp. (p.68 has 3 lines; main text 79 pp.) → T11;
  C15 A-38 not disclosed in app:delphi → T9b.
- Commit 0bc7658 (T7 + T9m specs) pushed.
- T9m checks part DONE: tests first (test_stub..., test_intro_tasks_counted_after_the_new_lead,
  test_forbidden_expected_level_warns_in_draft_and_fails_in_final); C04 lead «Завдання дослідження» (old lead
  accepted); C17 level "expected"; sections.yaml (intro components, FP-24 inverted, FP-27, n12 removed,
  ВИСНОВКИ 3–4 pp.). gen_appendices + gen_macros re-run; V1 1459 passed. V3 draft: C04 pass; C17 warns FP-27
  s3-2:28 and FP-24 s3-3:41 (→ T9b).
- NEXT: commit T9m checks → spawn in parallel the code lane (docs/state/r1-code-lane.md: R1-010, R1-025, R1-026,
  R1-021 e2e macros) and T9b writer-ch3 (docs/state/writer-ch3.md). T9c after the code lane reports.
- Commit c46f12a (T9m checks) pushed. Spawned (2026-12-02, opus/high, background, no commit):
  code lane → docs/state/r1-code-lane.md (R1-010, R1-025, R1-026, R1-021 e2e macros; examples, evidence
  pointers, code listings; may re-run sim); T9b writer-ch3 → docs/state/writer-ch3.md (items 17, 7; R1-003,
  005, 008, 011, 016, 022, 024, 028, 040, 041, 042; C15 A-38; overfull app-delphi:44).
- While they run: main prepares T9c brief (waits for the code lane report) and the T10 locator work list.
- T9b DONE (writer-ch3, report verified by main: diff read; «синтетичні учні» per llm-samples/README; packets by
  claude-opus-5-5 per delphi-items/delphi-a1-fixes logs; N_valid ≥ 9 per protocol §11; Opus tiers highest 4–5 share
  in td10). Build 225 pp., 0 overfull; C15, C17 pass. Ch3 4518 → 4492 words. Committed T9b files only (code lane
  still running; macros regen after it).
- Optional follow-ups noted: CREDES row 5 (app-delphi:197) «одного постачальника» → «тієї самої моделі»; retest
  conformity counts have no macro (index dropped from 3.3); «анотація» locators in s3-2/s3-3 → T10.
- Author (2026-12-02): «Yes, I want that sentence back» (retest panelists' conformity index in 3.3). Done by main:
  report_tex.py + test → \delphiAnalysisATrackConformityRetestChanges 3, …RetestPairs 152 (analysis unchanged; 2 lines
  appended to delphi_macros.tex); run-log A-39; app-delphi A-39 row + range A-01…A-39; s3-3:30 sentence restored
  («а в тих самих учасників повторного оцінювання за R1→R2~– 1,00 (3 із 152)»). Build + draft checks running (bg).
- A-39 verified: build exit 0 (226 pp.; the only overfull 11,2 pt is the code lane's explain_mastery listing, sent to it); draft checks C15, C17 pass; C05 fails only on AiLog counts (regen after code lane). PDF p.83 shows the restored sentence. Committed A-39 files only.
- Code lane DONE (report in docs/state/r1-code-lane.md): R1-010 (selector sorts missing; _locked_text names all),
  R1-025 (db.stored_results single truncation; /api/check diagnoses stored form), R1-026 (_k_condition,
  POOL_SHORT_*), R1-021 (gen_test_summary runs INS_E2E=1, fails loudly; \TestsProjectBrowser*, \TestsProjectSkippedLive),
  R1-009 note + \SimUnperturbed* macros, R1-031 \SimPairs*/\SimAdaptiveEndRThree* macros. Sim re-run: all metrics
  identical, one new field. Tests: Project 552 passed/4 skipped (live), scripts 1468. Main read the code diff (OK);
  main verification running (bg): Project + scripts suites + simulate_learners --check.
- T9c writer-ch12 SPAWNED (opus/high, docs/state/writer-ch12.md) with the final brief (draft in t9c-brief-draft.md).
- NEXT: when verification passes → gen_macros + gen_appendices → commit code lane; when T9c reports → verify,
  commit; then T10 (locators), register statuses, T11, Sitting B2.
- Main verification PASSED: Project 550 passed/6 skipped; scripts 1468 passed; simulate_learners --check OK. gen_appendices + gen_macros re-run. Register statuses updated (only status/commit columns; 23 fixed, R1-007 closed, rest in progress / open: T9c). Committed the code-lane work (T9c files excluded).
- T9c DONE (writer-ch12; report verified by main: s2-4 run passage vs D55/D58 + replay json (2 now blocked =
  guard:code_too_long); Д.5 example = run 2 line 35 verbatim; s2-6/s2-3/s2-2/s2-1/ch2-concl diffs read). Main
  follow-ups: conclusions.tex:36 F4 qualifier; tab:limitations clauses (declared hint level; R-3 in the first
  topic); sections.yaml app:publications title; notes rows radakovic2024#9 (p.57) and jacovi2020#14 (p.4199),
  both checked in the stored PDFs, src markers updated. Build 227 pp., 0 overfull; draft checks exit 0 (warn C12:
  ch3 19 pp > 18, main text 80 pp.; C14; C16); layout 1 error (G p.223 gap) / 13 warnings → T11.
- D59 (user 2026-12-03 «Pages 505, 508»; main for khajah2016 printed pages). T10 CSV prepared in scratch
  (t10_csv.py): 18 D57 rows keep sections, khajah 2 + piech 2 pages.
- NEXT: commit T9c → T10 apply (dry-run, apply, build, checks) → register statuses → commit → T11 → Sitting B2.
- T10 DONE (see docs/state/cite-locators.md): 50 locators applied (37 «анотація» dropped, 13 exact pages), C02 rule
  added (3 tests). Register: all R1 rows fixed except R1-007 (closed, D54 (6)). Verification running (bg): build,
  scripts suite, draft checks, layout audit. NEXT: commit T10 → T11 layout QA (G p.223 gap; ch3 19 pp; main 80 pp)
  → Sitting B2 (all open AI-log entries).
- T10 committed + pushed (a072a13). Session 2026-12-03 (after compaction): SPAWNED in parallel
  (1) T11 layout-qa-t11 (opus/high, state docs/state/layout-qa.md; it alone builds; no rewording; no sty edits);
  (2) ai-review-guide-b2 (opus/high, state docs/state/ai-review-guide-b2.md → docs/reviews/ai-use-author-review-b2.md;
  covers the 29 open AI-log entries; approves nothing; does not touch my_thesis/).
  NEXT: verify both reports → commit → main adds the T11 AI-log entry to B2 → Sitting B2 with the author
  (AskUserQuestion, author_review.py approve --basis) → T12 final build (PDF/A, veraPDF, check --mode final) →
  tag v1-submittable, push → Gate REPO (D45–D47).
- Sitting B2 DONE (2026-12-03): guide docs/reviews/ai-use-author-review-b2.md (agent DONE, verified by main: clause (б)
  vs ai_tutor.py:416-430 checked). main:108 logged (register statuses; jacovi2020 row omitted from main:106).
  Author round 1 → D60: (1) clause (б) + «або без посилань» in intro.tex, conclusions.tex item 5, ch2/conclusions.tex;
  (2) intro (б) status sentence → «а пункт (б)~– ще й описово ілюструє прогін тьютора зі справжньою LLM»;
  (3) анотація: skipped tests named via macro (keep 1 page); app. К: «внутрішня реєстрація, без зовнішнього реєстру»
  once near the top; «оприлюднено» stays (repo before upload); (4) accept 80 pp.; widen ch3 budget to 19 if T11 can't.
  Round 2: all 31 open entries approved (themes 1–6). Status 359/360; open: layout-qa-t11 (agent still running).
  NEXT: wait for T11 → verify/commit → apply D60 text edits (log line) → closing sitting (freeze) → T12.
- T11 DONE (layout-qa-t11, verified: s2-3.tex fig:selector-decision pure move; labels byte-identical). Main follow-ups:
  G error p.223 fixed in the generator (report_tables.py MAX_FIGURE_HEIGHT 17,0; test-first; fd2-items 4 parts;
  run-log A-40 + app-delphi row, range A-01…A-40; pointer sentence in app-delphi-results). D60 text edits applied
  (intro (б) + status sentence, conclusions item 5, ch2 conclusions, abstract-uk «(…пропущено)», app-delphi qualifier);
  sections.yaml ch3 13–19. Two main AI-log lines (open; with layout-qa-t11: 3 open of 362).
  Build 227 pp, exit 0, 0 overfull; layout 0 errors / 11 warnings (unfixable by placement, see layout-qa.md);
  page map ch3 19 ok, main 80 (warn); анотація 1 page; renders pp. 3, 211–216, 224–227 OK. scripts 1472 passed;
  report_tables/report_app --check 0; analysis unchanged. Draft checks running (bg).
  NEXT: commit → closing sitting (3 open lines + declaration date, Gate AD) → T12 final build.
- Committed 874724c (T11 + Sitting B2), pushed. Closing sitting (D61): «Approve all 4» (layout-qa-t11:1, main:109–111);
  declaration date kept 30.11.2026. Status 363/363 approved. NEXT: T12 regeneration → build --final --validate →
  check --mode final → verify_all → commit «Thesis: v1 final build (PDF/A)» → tag v1-submittable, push → Gate REPO.
- T12 regeneration: verify_bib (network) 137 verified / 0 failed; simulate_learners --check OK; analyze --check,
  report_tex (no diff), report_tables --check, report_app --check --key all 0; gen_test_summary: Project 556/552
  passed/4 skipped/0 failed, scripts 1472/1472 (only TestsScripts* changed); gen_appendices + gen_macros (no
  \kdpuaipending call left). verify_all.py --e2e --sentinel-key running (bg) → final build + final checks.
- T12 DONE: verify_all --e2e --sentinel-key exit 0 (project, scripts, delphi, simulation, build --final --validate,
  check --mode final, git-guard; bibliography run separately with network: 137/0). report.json: final, pdfa true
  (veraPDF 2b), text layer true, 227 pp., 0 overfull. check --mode final exit 0: warn only C12 (main text 80 pp., D60)
  and C16 (not implemented). Visual QA pp. 1, 2, 3, 5, 15, 56, 88, 92, 129, 212, 214 OK. AI log 363/363 approved.
  NEXT: commit «Thesis: v1 final build (PDF/A)» → tag v1-submittable → push → Gate REPO (D45–D47).
- v1 committed afff4cf, tag v1-submittable pushed (M1). Gate REPO prep: dry run at v1 found the old draft's file name
  readable in 4 included files (D47 (3) not implemented) → policy rule old_draft_name (redact, \u-escaped regex;
  test-first). Two main log lines (policy fix; Gate REPO publication + v1.1 rebuild) → 365 entries, 2 open; texts
  regenerated with \kdpuaipending{2}. NEXT: commit → public copy from that commit → file list doc → author: go-ahead +
  approve 2 lines → regen + final build + verify_all → commit, tag v1.1-submittable → copy from v1.1 → gh repo create
  Daenox/ins-xai (fresh single commit) → invite ssemerikov Admin → repeat dry run + key scan on the published commit.
- Session after re-login (2026-12-03): tree clean at a5512b8 (pushed), no checkpoint needed. Public copy at a5512b8:
  1789 included (95.82 MB) / 1324 excluded; old_draft_name 3 redactions, draft name in 0 files; e-mail 20 redacted (raw
  searches only); phones 27 = synthetic test number; no AI-log line changed. check_thesis_paths: 201 paths, 0 missing.
  docs/reviews/public-copy-file-list.md written; log line main:114. NEXT: ask the author (go-ahead + approve main:112–114).
- Author (D62): «Go ahead» (public repo) + «Approve all 3» (main:112–114) → 366/366 approved. v1.1 regen:
  gen_test_summary (Project 556/552/4/0; scripts 1473), gen_appendices («записів~– 366», no pending), gen_macros;
  build --final --validate: pdfa true, text layer true, 227 pp., 0 overfull; layout 0 errors. gh: logged in as
  Daenox (repo scope); Daenox/ins-xai does not exist yet. check --mode final running (bg).
  NEXT: commit «Thesis: v1.1 final build (PDF/A)» + tag v1.1-submittable + push → make_public_copy --ref
  v1.1-submittable → keyscan_dir + git_guard in the copy → git init (author Daenox <<email>>,
  never the private e-mail) → gh repo create Daenox/ins-xai --public --source --push → invite ssemerikov admin →
  clone + compare with manifest + keyscan.
