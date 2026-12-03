# writer-ch12-t9c — state

Status: DONE (2026-12-03)

## Task
T9c: chapters 1–2 + owned appendices revisions (author items 5, 14, 24; real-model run passages D52/D55/D58; code-lane changes R1-009/010/021/025/026/031; R1-003, -016, -018, -019, -020, -022, -027, -030, -032, -034, -041, -043). Full brief: as given by main (see docs/state/t9c-brief-draft.md for the draft).
Owned files: my_thesis/chapters/ch1/*.tex, ch2/*.tex, conclusions.tex (test-count sentence only), appendices app-explanations, app-errors, app-publications, app-curriculum, app-artefacts, app-traceability, app-code.
No commits. No Claude attribution.

## Word counts before (wc -w)
ch1: ch1 25, conclusions 309, s1-1 1488, s1-2 981, s1-3 1655, s1-4 2032
ch2: ch2 24, conclusions 372, s2-1 1181, s2-2 1857, s2-3 1105, s2-4 752, s2-5 787, s2-6 653
conclusions.tex 1024; app-explanations 2525, app-errors 466, app-publications 749, app-curriculum 4770,
app-artefacts 1001, app-traceability 143, app-code 519

## Findings (reading done)
- Actual line numbers differ from brief: s2-3 F4 sentence l.71, Delphi l.48-50, kohn l.88, altadmri l.93; s1-1 radakovic l.76; s1-3 jacovi l.46; s2-1 legend l.41, Delphi l.72-73.
- Hattie in s1-4 already = 3.1 («Куди я йду?», «Як я просуваюся?», «Що далі?»): no change needed.
- F-P2-1 must stay in sec:2-1 (D36, delphi-thesis-statements.csv target; C-check marker) -> keep disclosure, compact, no Delphi results.
- Only changed printed example: E1 why_not (app-explanations l.57; s2-2 tab:audience-rules row). Other sysout texts verified against regenerated examples.txt/json (script in scratchpad cmp_sysout.py).
- Real E5 example: run 2 line 35 (T2-hint, for-range-01 «Від 1 до n», hint 2/2, refs code:L2, diag:M-RANGE-01, hint:2; no ref solution «range(1, n + 1)», no hidden outputs; unchanged in replay).
- jacovi2020 «worst-case» context verified in PDF p.4199 (recidivism/legal). radakovic2024 ranking p.53 Fig.9 / p.57 (incorrect syntax first, loop logic second) verified in PDF; notes.md has no row for p.57 ranking (report to T10). kohn2019 «sample size is very small» verified p.529 (pdf p.6). altadmri2015 McCall & Kölling at p.522 verified.
- sections.yaml app:publications title still old (spec, not mine) -> report.

## Progress
- [x] s1-3: NIST list -> enumerate label=rabic*) + blank line after it (item 14, item 24 l.73); criteria list -> rabic*) (item 5); jacovi l.46 legal context (R1-034).
- [x] s1-1: l.12 multi-source cite without pages (R1-043); l.76 radakovic «однією з двох найпоширеніших категорій», postnote с. 47, 50, 54, 57 (R1-034).
- [x] s2-2: l.73 P-4 by Miller only (R1-020); F-list -> enumerate label=Frabic*, F4 «усуває названу причину або дає названий у твердженні результат» (R1-009); tab:explanation-model guarantee column uniform (R1-032); tab:audience-rules «Чому не» new E1 text (R1-026); NIST list numbered + «точність пояснення» item uniform (item 14, R1-032). R1-025: no gap qualifier existed in s2-2 -> nothing to remove.
- [x] s2-3: Delphi block l.48-50 -> one forward sentence (R1-016, R1-022); l.71 F4 sentence -> lock names all missing prerequisites (R1-010) + perturbation removes that reason (R1-009); kohn «(на невеликій вибірці)»; altadmri McCall & Kölling attribution (R1-034).
- [x] s2-1: l.41 legend removed (R1-018) -> note added after tab:topic-scores in app-curriculum; l.72 Delphi -> forward sentence, F-P2-1 disclosure kept short (R1-016, R1-022, D36).
- [x] s2-4: header comment; l.32 guards sentence self-contained (R1-018, R1-027); G-1 description; real runs paragraph (run 1, F-A/F-B, run 2, F-C, fix, replay; D52/D55/D58, R1-003); l.38 rule tutor sentence self-contained (R1-018); l.48 «заявлений моделлю рівень підказки» + content-vs-level limitation (R1-027).

- [x] s2-6: l.9-10 F1–F4 = definition of faithfulness, not quality; validated-class condition not met (R1-030, doshi-velez2017#10 added); l.14 tests: network qualifier, browser e2e passed macros, skipped = live LLM (R1-021); l.32 F4 qualifier with \SimUnperturbed*/\SimReasonsSeen/\SimExclusionsSeen (R1-009); l.34 label stability + \SimPairs* (R1-031); limitations: \SimAdaptiveEndRThree/First, \SimPolicyLearners, \SimAdaptiveOneConcept (R1-031); LLM path sentence updated (real runs) + self-declared hint level (R1-027).
- [x] ch2/conclusions: l.19 skipped = live LLM, e2e passed macros (R1-021); l.20 contrastive qualifier (R1-009); l.22-23 merged (R1-022).
- [x] conclusions.tex l.35 test-count sentence (R1-021).
- [x] app-explanations: comments (-I -X utf8, E5 source line), intro sentence, l.21 command (R1-026), l.57 E1 why_not (R1-026), tab:guards rows (code:L/«рядок N», self-declared level, G-1 inline), new section + tab:expl-llm with real E5 example run 2 line 35 (R1-003).
- [x] app-code l.50-52 (V-2 code:L, declared level, inline code, real replies).
- [x] app-artefacts: list -> rabic*), blank line after it (item 24), blank lines after verbatim (layout I warnings), tests/e2e + tests/live + real run/replay commands (R1-021, R1-003).
- [x] app-publications title + l.9 (R1-019); enumerate label=rabic*.
- [x] app-curriculum: note after tab:topic-scores (R1-018).

- [x] Build 1: exit 0, 228 pp, 0 problems; ch2 grew 27->28 pp -> trimmed s2-4 run paragraph and s2-6.
- [x] Build 2: exit 0, 227 pp, no errors/undefined refs/cites, overfull>1pt 0. Page map: ch1 19–41 (23 pp, = HEAD), ch2 42–68 (27 pp, = HEAD); ch3 69–87 (19 pp; HEAD aux 18 pp; ch3 not mine). Main text 80 pp.

## Cited sentences changed (for T10)
1. s1-3.tex l.46 jacovi2020 [с. 4199] — legal-context clause added (verified PDF p.4199; notes row 4 has no legal context).
2. s1-1.tex l.12 six programmes — page postnotes removed, multi-source \cite (R1-043).
3. s1-1.tex l.76 radakovic2024 — «однією з двох найпоширеніших категорій», postnote с. 47, 50, 54, 57 (p.53/57 ranking verified in PDF; notes.md has NO row for the p.57 ranking).
4. s2-2.tex l.73 miller2019 [розд. 1.2] — age-feature clause removed.
5. s2-3.tex l.88 kohn2019 [с. 529] — «(на невеликій вибірці)» (verified p.529 «sample size is very small»).
6. s2-3.tex l.93 altadmri2015 [с. 522] — McCall & Kölling attribution (verified p.522).
7. s2-6.tex l.9 doshi-velez2017 [с. 5] ×2 — restructured; second cite = notes row 10.
8. s2-6.tex l.10 doshi-velez2017 [с. 9] — wording of the conclusion changed.

## Final results
- Build 3 (final): exit 0, 227 pp, 0 errors, 0 undefined refs/cites, overfull>1pt 0. ch1 23 pp, ch2 27 pp (both = HEAD); ch3 19 pp (not mine); main text 80 pp.
- Checks (draft, --no-build): all pass except C12 warn (ch3 19 pp > 18; main 80 pp), C14 warn (26 of 354 AI-log entries unapproved), C16 warn (not implemented). C05, C06, C07, C08, C17 pass.
- Word counts after: s1-3 1662, s2-1 1130, s2-2 1888, s2-3 1087, s2-4 1007, s2-6 749, ch2/conclusions 386, conclusions 1036, app-explanations ~2860, app-artefacts 1078, app-code 545, app-curriculum 4793, app-publications 753; others unchanged.
- AI log: docs/logs/ai-use/writer-ch12-t9c.jsonl (1 line).

## For main (outside my files)
- conclusions.tex l.36 still «контрастивні причини – у \SimContrastiveOk\%» without the R1-009 qualifier.
- tab:limitations (s3-3): XD-08 (self-declared hint level) and XD-13 (R-3 in first concept leads only to the teacher) rows recommended.
- sections.yaml app:publications title still «…за темою дослідження».
- radakovic2024 notes.md: add a row for the p.53/57 ranking (incorrect syntax first, loop logic second).
- ch3 grew to 19 pp vs HEAD aux 18 pp (no ch3 edits by me).

## Next steps
None (DONE).
