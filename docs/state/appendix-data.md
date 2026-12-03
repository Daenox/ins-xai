# appendix-data (subagent) — state

## Goal
Write four appendices: app:errors, app:traceability, app:ai-use, app:artefacts
(my_thesis/appendices/app-*.tex). One generator scripts/thesis/gen_appendices.py (TDD, tests in
scripts/tests/test_gen_appendices.py) writes my_thesis/generated/app_errors.tex, app_traceability.tex,
app_ai_use.tex. Build in scratch copy; check_thesis per section + C08/C09; AI-use log lines (code, text).
No commits. Don't edit whitelist, abbreviations, main.tex, sty, other appendices, chapters, macros.tex.

## Done
- (start) state file created
- reading done (style guide, sty, content.py, misconceptions.py, traceability.csv, ledger item 5, AI policy Додаток 1 text, logs, check_thesis C08/C09/C14, screens)

## In progress
- tests written: scripts/tests/test_gen_appendices.py; RED seen (ModuleNotFoundError gen_appendices, collection error)
- (resumed after usage reset; checkpoint commit a1dd201 by main) -> implementing scripts/thesis/gen_appendices.py
- GREEN: 28 passed. Generator run: wrote my_thesis/generated/app_errors.tex, app_traceability.tex, ai_use_appendix.tex
- traceability.csv now has C1–C9 verified (main updated it); 2 labels undefined (tab:delphi-consensus, tab:delphi-revisions) -> «*»
- AI log counts now 169/59 vs \AiLogEntries 164 (macros.tex stale; main must rerun gen_macros.py)
- 4 appendix .tex written (app-errors, app-traceability, app-ai-use, app-artefacts); figures: fig:screen-dashboard, fig:screen-about-ai-chat
- scratch build (other agents' in-progress appendices reset to HEAD in scratch: their app-code/app-explanations use ✗ U+2717 missing in Times New Roman -> fatal) EXIT 0, 0 undefined, 0 overfull from my pages (1 overfull in app-lessons HEAD, not mine); pages rendered & viewed
- section checks: 0 fail (warn: artefacts stub URL; «демо» unknown word)
- AI log lines appended (code, text)
- global check --no-build: C08 pass; C09 4 warnings none from my files (ALMOST, BY, SQL, STUCK); C14 only ai_use_intro.tex missing (not mine); C05 fail = macros.tex stale (AiLog counts) -> main reruns gen_macros.py
- full scripts suite: 990 passed, 11 skipped, 5 deselected
- regenerated after my log lines; gen_appendices.py --check -> stale: none

## STATUS: DONE (2026-12-01). Open items for main: rerun gen_macros.py; whitelist «демо»; ai_use_appendix.tex goes stale whenever logs grow (rerun generator before final build); stub: repo URL (artefacts), declaration date (ai-use).

## Next steps
1. Write tests (RED), then scripts/thesis/gen_appendices.py (GREEN)
2. Write appendix .tex (4 files), build scratch, render, check
3. ai_log (code, text); final report

## Design decisions
- C14 reads sections.yaml `generated:` for app:ai-use = my_thesis/generated/ai_use_appendix.tex -> generator writes THAT name (not app_ai_use.tex); report deviation.
- errors: one longtable (field | value), per rule a header row; fields: class+priority, description (teacher_note),
  detector rule (first paragraph of detector docstring, citekey refs stripped, CAPS emphasis lowercased), evidence
  (returned dict keys parsed by ast from detector source, with UA gloss), topics, Standard codes (union of concepts'
  curriculum_refs; empty concepts -> всі поняття), student hint, sources (\cite only verified meta.json; % src rows from
  SRC_ROWS dict copied from tab:detectors in s2-3.tex / D-RS lit-novice.md), design_assumption.
- traceability: longtable; features column omitted (English text in CSV) — report; labels rendered by prefix, labels not
  defined in my_thesis/*.tex shown as texttt with dagger «ще не написано».
- ai-use: Додаток 1 form text + 3 tables (model×effort; artefact kind→stage/character; output areas) + review status counts.
  No inputs/outputs text printed (only path areas). Author name via \thesisauthor, title via \thesistitle.
- Screens not in 2.5: dashboard.png, about-ai.png, chat-labels.png.
- No Project/README.md exists; run commands from CLAUDE.md.

## Findings
- C09: uppercase tokens outside \texttt count as abbreviations -> keep identifiers in \texttt.
