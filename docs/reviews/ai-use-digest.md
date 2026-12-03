# Журнал використання ШІ: записи, які автор ще не схвалив

Записів у журналі: 326; не схвалено автором: 61; пакетів до перевірки: 33.

Пакет — завдання, яке створило ці результати (файл журналу; для main і delphi-panel — ще й вид). Нижче — лише поля журналу. Схвалення: `python scripts/logs/author_review.py approve --package <ID> --basis "…"`.

## bib-c02

- Записів до схвалення: 1
- Моделі / рівні зусиль: claude-opus-5-5 / high (1)
- Види: analysis (1)

Вхідні дані (inputs, без повторів):

- 23 uncited bib entries; materials/sources/*/notes.md; thesis .tex

Результати (outputs, без повторів):

- docs/state/bib-c02.md (cite-or-retire decision list)

Примітки перевірки (human_review, без повторів):

- pending

Записи: `bib-c02:1`

## delphi-report-a

- Записів до схвалення: 1
- Моделі / рівні зусиль: claude-opus-5-5 / high (1)
- Види: code (1)

Вхідні дані (inputs, без повторів):

- plan 2026-12-01-delphi-reporting-and-final-sections.md Task 3; run-log A-28..A-30 (2026-12-01T21:55Z); protocol §7.1, §11.7

Результати (outputs, без повторів):

- scripts/delphi/analyze.py (§11.7 c-d descriptives, track-<T>-descriptives.json); scripts/tests/test_delphi_analyze.py (9 new tests, fixture requested-panel.json, 2 file-list assertions updated)

Примітки перевірки (human_review, без повторів):

- pending

Записи: `delphi-report-a:1`

## delphi-report-b

- Записів до схвалення: 2
- Моделі / рівні зусиль: claude-opus-5-5 / high (2)
- Види: code (2)

Вхідні дані (inputs, без повторів):

- plan 2026-12-01-delphi-reporting-and-final-sections.md Task 4; run-log entry «Reporting pre-specification» (A-28…A-33, macro and object lists); protocol §11, §13.7, §15
- docs/state/review-delphi-report.md (M1, m4, m9, m10, m11, m13); coordinator follow-up; run-log A-35

Результати (outputs, без повторів):

- scripts/delphi/report_tex.py; scripts/delphi/report_tables.py; scripts/tests/test_delphi_report_tex.py; scripts/tests/test_delphi_report_tables.py; scripts/tests/fixtures/delphi_report/
- scripts/delphi/report_tex.py; scripts/delphi/report_tables.py; scripts/tests/test_delphi_report_tex.py; scripts/tests/test_delphi_report_tables.py

Примітки перевірки (human_review, без повторів):

- pending

Записи: `delphi-report-b:1`, `delphi-report-b:2`

## delphi-report-c

- Записів до схвалення: 2
- Моделі / рівні зусиль: claude-opus-5-5 / high (2)
- Види: code (2)

Вхідні дані (inputs, без повторів):

- docs/plans/2026-12-01-delphi-reporting-and-final-sections.md Task 5 (A-31, A-33; run-log 'Reporting pre-specification')
- docs/state/review-delphi-report.md m8; plan Task 5

Результати (outputs, без повторів):

- scripts/delphi/report_app.py; scripts/tests/test_delphi_report_app.py; scripts/tests/fixtures/delphi_report_app/sentinel-key.fixture.json
- scripts/delphi/report_app.py (not_fielded_note); scripts/tests/test_delphi_report_app.py (2 tests)

Примітки перевірки (human_review, без повторів):

- pending

Записи: `delphi-report-c:1`, `delphi-report-c:2`

## delphi-tt-map

- Записів до схвалення: 3
- Моделі / рівні зусиль: claude-opus-5-5 / high (3)
- Види: code (1); text (2)

Вхідні дані (inputs, без повторів):

- plan 2026-12-01-delphi-reporting-and-final-sections Task 6, A-32; docs/state/delphi-r3-qual.md; docs/state/delphi-r3-close.md; materials/delphi/revisions/R2-dispositions.csv, R3-dispositions.csv; decisions D36, D41; Project/ code (read-only)
- plan 2026-12-01-delphi-reporting-and-final-sections Task 6; Project/student_model.py, Project/content.py, Project/content/curriculum.json (read-only)
- docs/state/review-delphi-report.md (m5, m6, appendix targets); docs/specs/topic-criteria.md §3 K5, §7.2; Project/content.py, Project/content/curriculum.json (read-only)

Результати (outputs, без повторів):

- docs/specs/delphi-thesis-statements.csv
- scripts/examples/s3_3_tt13_threshold_demo.py; materials/data/examples/s3-3-tt13.txt; scripts/tests/test_delphi_thesis_statements.py; scripts/tests/test_examples_tt13.py
- docs/specs/delphi-thesis-statements.csv (TT-5, TT-6, TT-7, TT-13, TT-20); scripts/tests/test_delphi_thesis_statements.py

Примітки перевірки (human_review, без повторів):

- pending

Записи: `delphi-tt-map:1`, `delphi-tt-map:2`, `delphi-tt-map:3`

## editor-ch2-final

- Записів до схвалення: 1
- Моделі / рівні зусиль: claude-opus-5-5 / high (1)
- Види: text (1)

Вхідні дані (inputs, без повторів):

- plan 2026-12-01-delphi-reporting-and-final-sections Task 15; writer brief final sections; delphi-thesis-statements.csv (TT-5, TT-6, TT-14, TT-23, F-P2-1); topic-criteria.md §3 K5, §7; curriculum-survey.md §5; mp-bondarenko text.md; decisions D36, D41, D44; software-spec.md l.47, l.108; Project/app.p … [скорочено; усього 406 знаків; шляхи далі в тексті: Project/app.py, Project/student_model.py, scripts/sim/sim_metrics.py, generated/delphi_macros.tex]

Результати (outputs, без повторів):

- my_thesis/chapters/ch2/s2-1.tex, s2-3.tex, s2-5.tex, s2-6.tex (statements, TT markers, sim-table placement); my_thesis/appendices/app-curriculum.tex (TT-6 marker only)

Примітки перевірки (human_review, без повторів):

- pending

Записи: `editor-ch2-final:1`

## hostile-r1-recenzent

- Записів до схвалення: 1
- Моделі / рівні зусиль: claude-opus-5-5 / xhigh (1)
- Види: review (1)

Вхідні дані (inputs, без повторів):

- my_thesis/build/main.pdf (221 pp.; text via scripts/docs/pdf_text.py, pages rendered via render_pdf.py); my_thesis/ sources (front, chapters, appendices, bib, generated macros); materials/sources/*/notes.md, meta.json and stored copies for 30 citation spot-checks; materials/delphi/analysis/track-A-s … [скорочено; усього 387 знаків; шляхи далі в тексті: materials/delphi/analysis/track-A-summary.json, docs/specs/regulation-requirements.md, docs/logs/decisions.md]

Результати (outputs, без повторів):

- docs/reviews/hostile-r1-recenzent.md

Примітки перевірки (human_review, без повторів):

- pending

Записи: `hostile-r1-recenzent:1`

## hostile-r1-supervisor

- Записів до схвалення: 1
- Моделі / рівні зусиль: claude-opus-5-5 / xhigh (1)
- Види: review (1)

Вхідні дані (inputs, без повторів):

- my_thesis/build/main.pdf (text layer, pp.125 and 209 rendered); my_thesis/chapters/intro.tex, ch1/*, ch2/*, ch3/*, conclusions.tex; appendices app-explanations.tex, app-publications.tex, app-delphi.tex; generated delphi_macros.tex, macros.tex; page_map.py output; docs/specs/thesis-framing.md, regula … [скорочено; усього 530 знаків; шляхи далі в тексті: docs/logs/decisions.md, materials/regulations/kdpu-ai-policy/text.md, Project/ai_tutor.py, Project/tests/e2e/test_smoke.py, docs/state/wp10-screens.md]

Результати (outputs, без повторів):

- docs/reviews/hostile-r1-supervisor.md

Примітки перевірки (human_review, без повторів):

- pending

Записи: `hostile-r1-supervisor:1`

## hostile-r1-xai-delphi

- Записів до схвалення: 1
- Моделі / рівні зусиль: claude-opus-5-5 / xhigh (1)
- Види: review (1)

Вхідні дані (inputs, без повторів):

- my_thesis/build/main.pdf; my_thesis/chapters (intro, s1-3, s2-2..s2-6, s3-2, s3-3, conclusions), front/abstract-*, appendices app-explanations/app-delphi, generated/*macros*, sim_tables*, delphi/*; Project/{student_model,selector,explain,ai_tutor,guards,misconceptions,app,db}.py and tests; docs/spec … [скорочено; усього 568 знаків; шляхи далі в тексті: docs/specs/, materials/delphi, R1-R3/R1-RT, analysis/*.json, materials/data/sim/results.json, scripts/sim/*, docs/logs/ai-use]

Результати (outputs, без повторів):

- docs/reviews/hostile-r1-xai-delphi.md

Примітки перевірки (human_review, без повторів):

- pending

Записи: `hostile-r1-xai-delphi:1`

## layout-floats

- Записів до схвалення: 1
- Моделі / рівні зусиль: claude-opus-5-5 / high (1)
- Види: text (1)

Вхідні дані (inputs, без повторів):

- D48 (docs/logs/decisions.md); my_thesis/chapters/ch2/s2-1.tex, s2-3.tex, s2-4.tex, s2-5.tex; my_thesis/chapters/ch3/s3-2.tex, s3-3.tex

Результати (outputs, без повторів):

- floats moved unchanged to my_thesis/appendices/app-curriculum.tex, app-errors.tex, app-explanations.tex, app-code.tex, app-delphi.tex, app-delphi-results.tex; 8 one-sentence leads (one as a minimal fix of an existing sentence in app-errors.tex); A-37 row in tab:delphi-interpretations; A-01…A-37 rang … [скорочено; усього 302 знаків]

Примітки перевірки (human_review, без повторів):

- pending

Записи: `layout-floats:1`

## llm-real-run

- Записів до схвалення: 2
- Моделі / рівні зусиль: claude-opus-5-5 / high (1); gemini-3.5-flash-lite / n/a (1)
- Види: code (1); llm-samples (1)

Вхідні дані (inputs, без повторів):

- scripts/llm/real_tutor_run.py scenarios (24 fixed messages, 3 tasks, synthetic pupils; GEMINI_MODELS=gemini-3.5-flash,gemini-3.5-flash-lite)
- R1-003 task: live LLM tests, sampling run, macros, AI-log kind

Результати (outputs, без повторів):

- materials/data/llm-samples/2026-12-02-run.jsonl; materials/data/llm-samples/summary.json; materials/data/llm-samples/README.md
- Project/tests/live/test_live_llm.py; Project/tests/conftest.py; Project/tests/test_ai_tutor.py; scripts/llm/real_tutor_run.py; scripts/llm/llm_summary.py; scripts/tests/test_llm_summary.py; scripts/tests/fixtures/llm/run.jsonl; scripts/thesis/gen_macros.py; scripts/tests/test_gen_macros.py; scripts/ … [скорочено; усього 437 знаків; шляхи далі в тексті: scripts/thesis/gen_appendices.py, scripts/tests/test_gen_appendices.py, scripts/check_gemini_models.py, scripts/tests/test_check_gemini_models.py]

Примітки перевірки (human_review, без повторів):

- pending

Записи: `llm-real-run:1`, `llm-real-run:2`

## main/analysis

- Записів до схвалення: 1
- Моделі / рівні зусиль: claude-opus-5-5 / xhigh (1)
- Види: analysis (1)

Вхідні дані (inputs, без повторів):

- materials/delphi (Track A records, sentinel key); scripts/delphi/analyze.py, report_tex.py, report_tables.py, report_app.py

Результати (outputs, без повторів):

- materials/delphi/analysis/track-A-descriptives.json; my_thesis/generated/delphi_macros.tex; my_thesis/generated/delphi/*.tex; materials/delphi/run-log.md (Reporting tooling in force; Descriptive analyses)

Примітки перевірки (human_review, без повторів):

- scripted; --check reproduces

Записи: `main:76`

## main/code

- Записів до схвалення: 5
- Моделі / рівні зусиль: claude-opus-5-5 / xhigh (5)
- Види: code (5)

Вхідні дані (inputs, без повторів):

- Task 9 compile check of the generated Delphi objects; docs/specs/style-guide.md §3
- docs/state/writer-app-delphi.md (report items 1-2); materials/delphi/run-log.md A-27; materials/delphi/analysis/R*-risk-codes.csv
- plan Task 21 (claims C10, C11 after the Delphi; D43 P8 not rated); e2e run 2 passed
- scripts/sim/sim_output.py; scripts/sim/sim_generator.py; Project/selector.py (R-3, R-END texts)
- docs/reviews/final-summaries-review.md (C12 did not catch the two-page анотація)

Результати (outputs, без повторів):

- scripts/delphi/report_app.py (feedback-budget header, en dash, ragged-right titles); scripts/delphi/report_tables.py (percent sign, appendix targets, omitted-rows note, version note wording); scripts/tests/test_delphi_report_app.py; scripts/tests/test_delphi_report_tables.py
- scripts/delphi/report_tables.py (td3 straight-lining note, td9b coder note); scripts/tests/test_delphi_report_tables.py (2 tests); my_thesis/generated/delphi/td3-r1..r3.tex, td9b-risk-codes.tex; materials/delphi/run-log.md entry 2026-12-02T04:20Z
- scripts/spec/make_claims.py; docs/specs/traceability.csv; docs/specs/claims-ledger.md; my_thesis/appendices/app-traceability.tex l.5; generated/app_traceability.tex
- scripts/sim/sim_output.py; scripts/sim/sim_generator.py; scripts/tests/test_simulate_learners.py; my_thesis/generated/sim_tables_extra.tex
- scripts/thesis/page_map.py (front-matter spans); scripts/thesis/checks/structure.py (C12 front units); scripts/tests/test_checkers.py (test_front_matter_unit_over_its_page_limit); my_thesis/kdpu-master.sty (\label{sec:toc}); my_thesis/specs/sections.yaml (toc, abbreviations budgets)

Примітки перевірки (human_review, без повторів):

- pending
- test-first (2 failed, then 23 passed); report_tables --check exit 0
- main: policy-table caption and row labels corrected (R-3 advises a prerequisite or the teacher; visits include returns to unfinished tasks); test assertion updated deliberately; 20 sim tests pass, --check OK

Записи: `main:77`, `main:80`, `main:85`, `main:88`, `main:92`

## main/delphi-procedure

- Записів до схвалення: 3
- Моделі / рівні зусиль: claude-opus-5-5 / xhigh (3)
- Види: delphi-procedure (3)

Вхідні дані (inputs, без повторів):

- user answers 2026-12-01 (Gate TB: «Skip for v1»; Gate PB: «Accept about 75 pages»); plan final-sections Interpretations A-28..A-33
- delphi-tt-map report; Project/templates/base.html, student.html; R2/R3 dispositions CHG-R2-P3-02, CHG-R3-P3-05, -07
- review-delphi-report m7; analyze.py descriptives choices (delphi-report-a report)

Результати (outputs, без повторів):

- docs/logs/decisions.md D43, D44; materials/delphi/deviations.md DEV-11; materials/delphi/run-log.md (Track B decision; reporting pre-specification); my_thesis/specs/sections.yaml (chapter budgets per D44)
- docs/specs/delphi-thesis-statements.csv (TT-9 statement corrected); materials/delphi/run-log.md (A-34)
- materials/delphi/run-log.md (A-35, before the real-data run); review findings routed to the owners

Примітки перевірки (human_review, без повторів):

- pending

Записи: `main:70`, `main:72`, `main:74`

## main/docs

- Записів до схвалення: 3
- Моделі / рівні зусиль: claude-opus-5-5 / xhigh (3)
- Види: docs (3)

Вхідні дані (inputs, без повторів):

- user answers 2026-12-01 (AI-use review themes 1–12, Gate C entries, Q1.1–Q7.2)
- user answers 2026-12-02 (supervisor name; prompt.txt private; do not show the old draft; create the repository at the end)
- docs/plans/2026-12-01-delphi-reporting-and-final-sections.md Task 11; delphi-protocol.md §0.2, §11.8, §14; style-guide.md §8; delphi_macros.tex; delphi-thesis-statements.csv; run-log; decisions D43–D47

Результати (outputs, без повторів):

- docs/logs/decisions.md D40, D42; source notes mon-ai2025, conati2021 and materials/searches/2026-11-27-gap.md (author confirmations recorded)
- docs/logs/decisions.md D47; scripts/git/public_copy_overlay/README.md and my_thesis/appendices/app-artefacts.tex (old draft no longer mentioned)
- docs/plans/2026-12-01-writer-brief-final-sections.md

Примітки перевірки (human_review, без повторів):

- pending

Записи: `main:67`, `main:75`, `main:78`

## main/review

- Записів до схвалення: 1
- Моделі / рівні зусиль: claude-opus-5-5 / xhigh (1)
- Види: review (1)

Вхідні дані (inputs, без повторів):

- docs/reviews/hostile-r1-{supervisor,recenzent,xai-delphi}.md

Результати (outputs, без повторів):

- docs/reviews/register.csv (R1-001..R1-043: merged, deduplicated, triaged fix/author)

Примітки перевірки (human_review, без повторів):

- pending

Записи: `main:93`

## main/text

- Записів до схвалення: 6
- Моделі / рівні зусиль: claude-opus-5-5 / xhigh (6)
- Види: text (6)

Вхідні дані (inputs, без повторів):

- review-final-sections findings F-01..F-08, F-10, F-11, F-14..F-16
- docs/state/bib-c02.md decision list (agent bib-c02); main accepted 4 of 7 CITE proposals, retired 19
- my_thesis/chapters/ch3/conclusions.tex (writer-ch3-concl draft); my_thesis/chapters/ch3/s3-3.tex
- my_thesis/appendices/app-artefacts.tex; my_thesis/chapters/ch2/s2-6.tex (sim-policy-report draft); Project/selector.py
- writer-abstracts and writer-conclusions reports; my_thesis/chapters/ch3/s3-3.tex (clause (в)); docs/logs/decisions.md D49
- docs/reviews/final-summaries-review.md (F1-F10); user answer D50

Результати (outputs, без повторів):

- my_thesis/appendices/app-delphi.tex (A-36 row, A-01…A-36, «симульованої експертизи»); app-delphi-results.tex (TT-14/A-36, sentinel sentence, retest panels); chapters/ch3/s3-3.tex (clause (в), TT-2/TT-7 facts, DEV-08 wording, nobrega2025 wording, Kendall, two redundancies); ch2/s2-1.tex (Bondarenko l … [скорочено; усього 333 знаків; шляхи далі в тексті: ch2/s2-3.tex]
- my_thesis/chapters/ch1/s1-4.tex (ec2026, bull2010); ch2/s2-4.tex (hines2024); ch3/s3-1.tex (black1998); materials/sources/{19 keys}/meta.json cluster retired with reasons; my_thesis/bib/*.bib regenerated; generated/macros.tex
- my_thesis/chapters/ch3/conclusions.tex
- my_thesis/appendices/app-artefacts.tex; my_thesis/chapters/ch2/s2-6.tex
- my_thesis/front/abstract-uk.tex (methods line: «аналіз джерел»); my_thesis/chapters/conclusions.tex (item 8: P4.N1 wording aligned with 3.3)
- my_thesis/front/thesisdata.tex (\thesistitleen); abstract-en.tex (title macro); chapters/ch1/conclusions.tex («учням», F9); applied F1-F10 replacements

Примітки перевірки (human_review, без повторів):

- pending
- main: conformity-index sentence reworded so the index reads as panel-wide (s3-3 l.31), not item-specific
- main: «передає рішення вчителеві» replaced by the selector's actual stop behaviour (R-3/R-END), fixed-order returns stated

Записи: `main:84`, `main:86`, `main:87`, `main:89`, `main:90`, `main:91`

## main/text-edit

- Записів до схвалення: 8
- Моделі / рівні зусиль: claude-opus-5-5 / xhigh (8)
- Види: text-edit (8)

Вхідні дані (inputs, без повторів):

- thesis-fixes-1 report (defect 3 diagnosis, scratchpad/kern evidence)
- plan final-sections Task 0 (FS-12); check_thesis C08
- user answers 2026-12-01 (public copy: name «ІНС з XAI» everywhere; thesis not published; repo Daenox/ins-xai; login kept; key published; AI records public; abstracts stripped; licence holders author + supervisor)
- D45 (2): every printed path must be in the public repo; check_thesis_paths.py result (12 problems)
- docs/state/writer-ch3-fixes.md; materials/delphi/manifest.json
- docs/state/writer-app-delphi.md (Needs)
- docs/state/editor-ch2-final.md (Bondarenko gap); materials/curriculum/mp-bondarenko/text.md PDF pp. 9, 10, 22
- docs/state/editor-ch2-final.md finding 3; scripts/sim/sim_metrics.py sensitivity_cell

Результати (outputs, без повторів):

- my_thesis/kdpu-master.sty (main font RawFeature={-spacekern}); review of thesis-fixes-1 changes; scratch build + PyMuPDF text-layer check
- my_thesis/main.tex (appendix order), my_thesis/specs/sections.yaml (intro refs, appendix list), docs/state/final-sections.md
- docs/logs/decisions.md D45; rename «Поясни» -> «ІНС з XAI» in my_thesis (intro, s2-2, s2-4, s2-5, s3-1, app-code, app-explanations, tikz comments), docs/specs (glossary, style-guide, thesis-framing, lesson-methodology), 6 source notes; my_thesis/front/thesisdata.tex (\thesisrepo); intro.tex reposito … [скорочено; усього 364 знаків; шляхи далі в тексті: Project/tests/test_guards.py]
- my_thesis/appendices/app-artefacts.tex (rewritten for the public repository); scripts/thesis/gen_appendices.py + test (thesis areas without paths); docs/specs/traceability.csv (C10, C11 module paths); my_thesis/generated/ai_use_appendix.tex, app_traceability.tex; scripts/git/public_copy_overlay/READ … [скорочено; усього 323 знаків; шляхи далі в тексті: scripts/git/public_copy_overlay/README.md]
- my_thesis/front/abbreviations.tex (CREDES); my_thesis/chapters/ch3/s3-2.tex (model IDs in all rounds)
- my_thesis/front/abbreviations.tex (ID); my_thesis/spell-whitelist.txt (Спірмена, міжквартильн*)
- my_thesis/appendices/app-curriculum.tex (tab:curr-stage2-why rows Повторення and списки: Bondarenko placement + cite); materials/sources/bondarenko2023/notes.md rows 6-8; docs/specs/topic-criteria.md T-c/T-d placement + correction note
- docs/specs/delphi-thesis-statements.csv TT-14 wording; materials/delphi/run-log.md A-36; my_thesis/generated/delphi/td9c-statements.tex

Примітки перевірки (human_review, без повторів):

- pending
- main checked model IDs per round in the manifest
- main checked ID uses in td9c headers and app-delphi
- main read the quoted lines in text.md (grade 7 = lines 203-747, grade 9 from 1284)
- main read sensitivity_cell/sensitivity_grid; test_delphi_thesis_statements 6 passed; report_tables --check 0

Записи: `main:68`, `main:69`, `main:71`, `main:73`, `main:79`, `main:81`, `main:82`, `main:83`

## plan-author-revisions

- Записів до схвалення: 1
- Моделі / рівні зусиль: claude-opus-5-5 / max (1)
- Види: plan (1)

Вхідні дані (inputs, без повторів):

- docs/reviews/author-revisions-2026-12-02.md (24 items); docs/reviews/register.csv (R1); build log and PDF

Результати (outputs, без повторів):

- docs/plans/2026-12-02-author-revisions.md

Примітки перевірки (human_review, без повторів):

- pending

Записи: `plan-author-revisions:1`

## plan-final

- Записів до схвалення: 1
- Моделі / рівні зусиль: claude-opus-5-5 / max (1)
- Види: plan (1)

Вхідні дані (inputs, без повторів):

- CLAUDE.md; delphi-protocol; amendment-A1; run-log; deviations; sections.yaml; decisions D15-D42; state files

Результати (outputs, без повторів):

- docs/plans/2026-12-01-delphi-reporting-and-final-sections.md

Примітки перевірки (human_review, без повторів):

- pending

Записи: `plan-final:1`

## public-copy

- Записів до схвалення: 2
- Моделі / рівні зусиль: claude-opus-5-5 / high (2)
- Види: code (2)

Вхідні дані (inputs, без повторів):

- D42 Q3.1 (public copy: code MIT, texts/data CC BY 4.0); task brief from main session; git ls-tree of HEAD d32ec8d; scripts/git/git_guard.py patterns; CC BY 4.0 legalcode.txt (creativecommons.org, 2026-12-01)
- D45 (decisions.md row); coordinator round-2 brief; HEAD a486159; thesis .tex working tree; author name my_thesis/front/thesisdata.tex:4; supervisor full name materials/legacy/draft-accepted.txt:9; paper metadata materials/sources/kharchenko2026*/meta.json

Результати (outputs, без повторів):

- scripts/git/make_public_copy.py; scripts/git/public_copy_policy.json; scripts/git/public_copy_overlay/{LICENSE,LICENSE-CC-BY-4.0,README.md}; scripts/tests/test_make_public_copy.py; docs/reviews/public-copy-review.md; dry-run copy in scratchpad (not published)
- scripts/git/make_public_copy.py (json_drop_keys transforms, expected_absent); scripts/git/public_copy_policy.json (D45); scripts/git/public_copy_overlay/{LICENSE,LICENSE-CC-BY-4.0,README.md}; scripts/git/check_thesis_paths.py; scripts/tests/test_make_public_copy.py; scripts/tests/test_check_thesis_p … [скорочено; усього 412 знаків; шляхи далі в тексті: scripts/tests/test_check_thesis_paths.py, docs/reviews/public-copy-review.md]

Примітки перевірки (human_review, без повторів):

- pending

Записи: `public-copy:1`, `public-copy:2`

## review-delphi-report

- Записів до схвалення: 1
- Моделі / рівні зусиль: claude-opus-5-5 / high (1)
- Види: review (1)

Вхідні дані (inputs, без повторів):

- reporting plan Tasks 3-7 diffs vs 182c3d5: analyze.py, report_tex.py, report_tables.py, report_app.py, delphi-thesis-statements.csv, s3_3_tt13_threshold_demo.py, meta.py, structure.py, page_map.py, verify_all.py and tests; run log A-28..A-34; protocol 11.7, 13.7, 15

Результати (outputs, без повторів):

- docs/state/review-delphi-report.md

Примітки перевірки (human_review, без повторів):

- pending

Записи: `review-delphi-report:1`

## review-final-sections

- Записів до схвалення: 1
- Моделі / рівні зусиль: claude-opus-5-5 / high (1)
- Види: analysis (1)

Вхідні дані (inputs, без повторів):

- plan Task 16; 3.3, К, Л, 3.1, 3.2, delphi-design.tex, ch2 s2-1/3/5/6, app-curriculum, abbreviations; Delphi records

Результати (outputs, без повторів):

- docs/state/review-final-sections.md (16 findings: 3 major, 7 minor, 6 nit)

Примітки перевірки (human_review, без повторів):

- pending

Записи: `review-final-sections:1`

## review-final-summaries

- Записів до схвалення: 1
- Моделі / рівні зусиль: claude-opus-5-5 / high (1)
- Види: review (1)

Вхідні дані (inputs, без повторів):

- my_thesis/front/abstract-uk.tex; my_thesis/front/abstract-en.tex; my_thesis/chapters/conclusions.tex; my_thesis/chapters/ch1-ch3/conclusions.tex; my_thesis/chapters/intro.tex; my_thesis/chapters/ch3/s3-3.tex; generated macros; docs/specs (framing, style guide, claims ledger, delphi protocol)

Результати (outputs, без повторів):

- docs/reviews/final-summaries-review.md (F1-F11 with tested replacements); replacement texts applied by main to abstract-uk.tex, abstract-en.tex, conclusions.tex, ch3/conclusions.tex

Примітки перевірки (human_review, без повторів):

- pending

Записи: `review-final-summaries:1`

## sim-policy-report

- Записів до схвалення: 2
- Моделі / рівні зусиль: claude-opus-5-5 / high (2)
- Види: code (1); text (1)

Вхідні дані (inputs, без повторів):

- main-session brief (end-of-session reasons for the synthetic task-order comparison); scripts/sim/*.py; Project/selector.py
- main-session brief; materials/data/sim/results.json (end_reasons R-3 132, R-END 68; one concept 145 of 200); s2-3 rule wording

Результати (outputs, без повторів):

- scripts/sim/sim_generator.py (end_reason), scripts/sim/sim_metrics.py (policy_summary: end_reasons, learners_one_concept_only), scripts/sim/sim_output.py (tab:sim-policies rows and caption, tab:sim-sensitivity caption), scripts/tests/test_simulate_learners.py (3 tests), regenerated materials/data/si … [скорочено; усього 359 знаків; шляхи далі в тексті: materials/data/sim/results.json, my_thesis/generated/sim_tables_extra.tex]
- my_thesis/appendices/app-artefacts.tex (section «Додаткові результати моделювання (описово)», 5 sentences + input of generated/sim_tables_extra); my_thesis/chapters/ch2/s2-6.tex (table reference in the TT-14 sentence + 2 sentences in «Межі технічної валідації»)

Примітки перевірки (human_review, без повторів):

- pending: main session verifies tests, --check and JSON identity; author approval required
- pending: author must check the interpretation (comparison describes hand-over rules and pool size, not selection quality)

Записи: `sim-policy-report:1`, `sim-policy-report:2`

## thesis-checks-final

- Записів до схвалення: 2
- Моделі / рівні зусиль: claude-opus-5-5 / high (2)
- Види: code (2)

Вхідні дані (inputs, без повторів):

- docs/plans/2026-12-01-delphi-reporting-and-final-sections.md Task 7 (checks and helpers); scripts/thesis/check_thesis.py, checks/*.py; my_thesis/specs/sections.yaml
- docs/state/review-delphi-report.md items M2, m1, m2, m3, m12 (coordinator follow-up to plan 2026-12-01 Task 7)

Результати (outputs, без повторів):

- scripts/thesis/checks/meta.py (C05 generated/delphi drift, C15 TT markers and DEV/A disclosure); scripts/thesis/checks/structure.py (C04 keyword count 5-8, C12 via page_map.compute); scripts/thesis/page_map.py; scripts/verify_all.py; scripts/tests/test_checkers.py (4 tests), scripts/tests/test_page_ … [скорочено; усього 398 знаків; шляхи далі в тексті: scripts/tests/test_page_map.py, scripts/tests/test_verify_all.py, scripts/tests/fixtures/thesis/producers/fake_producer.py]
- scripts/thesis/checks/meta.py (C15 marker in every target incl. app: labels; DEV/A ranges need both prefixes; Cyrillic homoglyph hints; C05 sentinel key only via ctx.sentinel_key); scripts/thesis/check_thesis.py (--sentinel-key); scripts/thesis/checks/structure.py (keyword parser); scripts/verify_al … [скорочено; усього 422 знаків; шляхи далі в тексті: scripts/verify_all.py, scripts/tests/test_checkers.py, scripts/tests/test_verify_all.py]

Примітки перевірки (human_review, без повторів):

- pending

Записи: `thesis-checks-final:1`, `thesis-checks-final:2`

## thesis-fixes-1

- Записів до схвалення: 1
- Моделі / рівні зусиль: claude-opus-5-5 / high (1)
- Види: text-edit (1)

Вхідні дані (inputs, без повторів):

- docs/reviews/ai-use-author-review.md §3 (defects G-1 test counts, G-3 legal bib dates, Acanonical, 3.2 tool wording); materials/sources/*/meta.json (legal); materials/delphi/run-log.md; docs/specs/delphi-protocol.md §8; scripts/delphi/audit_transcripts.py

Результати (outputs, без повторів):

- scripts/thesis/gen_macros.py (TestCount from test_macros.tex); scripts/tests/test_gen_macros.py; scripts/lit/make_bib.py (_legal: type/date/number for @legal); scripts/tests/test_lit_make_bib.py; my_thesis/bib/norm-ua.bib, reg-intl.bib; my_thesis/generated/{test_macros,test_summary,macros}.tex; my_t … [скорочено; усього 463 знаків; шляхи далі в тексті: my_thesis/chapters/ch2/, my_thesis/chapters/ch3/s3-2.tex]

Примітки перевірки (human_review, без повторів):

- pending

Записи: `thesis-fixes-1:1`

## writer-abstracts

- Записів до схвалення: 1
- Моделі / рівні зусиль: claude-opus-5-5 / high (1)
- Види: text (1)

Вхідні дані (inputs, без повторів):

- docs/plans/2026-12-01-writer-brief-final-sections.md; docs/specs/thesis-framing.md §3.16; docs/specs/style-guide.md §3-§12; docs/specs/delphi-protocol.md §0.2, §14.2; docs/specs/claims-ledger.md (C1-C11); my_thesis/specs/sections.yaml (abstract-uk, abstract-en); docs/logs/decisions.md (D2, D43-D47); … [скорочено; усього 450 знаків; шляхи далі в тексті: my_thesis/chapters/intro.tex, my_thesis/chapters/ch1-ch3/conclusions.tex, my_thesis/generated/*macros.tex, materials/sources/kharchenko2026/meta.json]

Результати (outputs, без повторів):

- my_thesis/front/abstract-uk.tex; my_thesis/front/abstract-en.tex

Примітки перевірки (human_review, без повторів):

- pending

Записи: `writer-abstracts:1`

## writer-app-delphi

- Записів до схвалення: 1
- Моделі / рівні зусиль: claude-opus-5-5 / high (1)
- Види: text (1)

Вхідні дані (inputs, без повторів):

- docs/plans/2026-12-01-writer-brief-final-sections.md; docs/plans/2026-12-01-delphi-reporting-and-final-sections.md (Task 13, FS-7..FS-9, A-31); docs/specs/delphi-protocol.md; docs/specs/delphi/amendment-A1.md; materials/delphi/deviations.md; materials/delphi/run-log.md; docs/logs/decisions.md; mater … [скорочено; усього 456 знаків; шляхи далі в тексті: materials/sources/junger2017/notes.md, my_thesis/generated/delphi/*.tex, my_thesis/generated/delphi_macros.tex, docs/specs/style-guide.md, docs/specs/glossary.md]

Результати (outputs, без повторів):

- my_thesis/appendices/app-delphi.tex; my_thesis/appendices/app-delphi-results.tex

Примітки перевірки (human_review, без повторів):

- pending

Записи: `writer-app-delphi:1`

## writer-ch3-concl

- Записів до схвалення: 1
- Моделі / рівні зусиль: claude-opus-5-5 / high (1)
- Види: text (1)

Вхідні дані (inputs, без повторів):

- plan Task 17; writer brief; 3.1–3.3; Вступ tasks 7–8

Результати (outputs, без повторів):

- my_thesis/chapters/ch3/conclusions.tex

Примітки перевірки (human_review, без повторів):

- pending

Записи: `writer-ch3-concl:1`

## writer-ch3-fixes

- Записів до схвалення: 1
- Моделі / рівні зусиль: claude-opus-5-5 / high (1)
- Види: text (1)

Вхідні дані (inputs, без повторів):

- docs/plans/2026-12-01-delphi-reporting-and-final-sections.md (Task 14); docs/plans/2026-12-01-writer-brief-final-sections.md; docs/specs/delphi-protocol.md §0.2, §3.4, §11.7-11.8; docs/specs/style-guide.md §8; materials/delphi/deviations.md (DEV-07, DEV-11); docs/logs/decisions.md (D43, D44); materi … [скорочено; усього 548 знаків; шляхи далі в тексті: materials/delphi/run-log.md, my_thesis/generated/delphi_macros.tex, my_thesis/generated/delphi/ta-items.tex, docs/specs/delphi-thesis-statements.csv, materials/delphi/revisions/R2-dispositions.csv]

Результати (outputs, без повторів):

- my_thesis/chapters/ch3/s3-1.tex; my_thesis/chapters/ch3/s3-2.tex; my_thesis/figures/tikz/delphi-design.tex; my_thesis/appendices/app-lessons.tex (TT-20 marker only)

Примітки перевірки (human_review, без повторів):

- pending

Записи: `writer-ch3-fixes:1`

## writer-conclusions

- Записів до схвалення: 1
- Моделі / рівні зусиль: claude-opus-5-5 / xhigh (1)
- Види: text (1)

Вхідні дані (inputs, без повторів):

- docs/plans/2026-12-01-writer-brief-final-sections.md; docs/plans/2026-11-30-writer-brief-ch2-ch3.md §2-5; docs/plans/2026-12-01-delphi-reporting-and-final-sections.md Task 18; docs/specs/style-guide.md; docs/specs/delphi-protocol.md §0.2, §11.8, §14; docs/specs/claims-ledger.md; docs/specs/thesis-fr … [скорочено; усього 663 знаків; шляхи далі в тексті: docs/specs/thesis-framing.md, docs/specs/delphi-thesis-statements.csv, my_thesis/specs/sections.yaml, docs/logs/decisions.md, my_thesis/chapters/intro.tex, my_thesis/chapters/ch1-ch3, my_thesis/chapters/ch3/s3-3.tex, my_thesis/appendices/app-delphi.tex, my_thesis/generated/macros.tex]

Результати (outputs, без повторів):

- my_thesis/chapters/conclusions.tex

Примітки перевірки (human_review, без повторів):

- pending

Записи: `writer-conclusions:1`

## writer-s3-3

- Записів до схвалення: 1
- Моделі / рівні зусиль: claude-opus-5-5 / xhigh (1)
- Види: text (1)

Вхідні дані (inputs, без повторів):

- plan 2026-12-01 Task 12; writer briefs 2026-12-01, 2026-11-30 §2-5; style-guide; glossary §7; delphi-protocol §0.2, §11, §14; run-log (Track A complete, A-21, A-23, A-34, descriptives); deviations DEV-01..11; decisions D28-D47; delphi-thesis-statements.csv; generated/delphi_macros.tex, td4/fd2/td9/t … [скорочено; усього 451 знаків; шляхи далі в тексті: td4/fd2/td9/td9b/td9c, materials/data/examples/s3-3-tt13.txt]

Результати (outputs, без повторів):

- my_thesis/chapters/ch3/s3-3.tex

Примітки перевірки (human_review, без повторів):

- pending

Записи: `writer-s3-3:1`
