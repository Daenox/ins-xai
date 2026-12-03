# T9c brief, draft by main (finalise after the code-lane report)

Agent: writer-ch12-t9c, opus/high, state `docs/state/writer-ch12.md`; no commit; no attribution; never print `.env`.

## Owned files
- `my_thesis/chapters/ch1/s1-*.tex`, `my_thesis/chapters/ch2/s2-*.tex`, `my_thesis/chapters/ch2/conclusions.tex` (only the
  test/skip sentence and items touched by the findings).
- Appendices: app-explanations, app-errors, app-publications, app-curriculum, app-artefacts, app-traceability, app-code.

## Author items
- Item 14: the NIST principles become a numbered list in the D56 style (s2-2 ≈ l.113, s1-3 ≈ l.63).
- Item 5: all lists follow D56. Fragment lists: «1) …;», lower case, full stop after the last item. Lists of full
  sentences: «1. …».
- Item 24: prose layout I errors at s1-3 ≈ l.70 and app-artefacts ≈ l.20 (blank line / paragraph break; see
  `docs/state/layout-audit.md`).

## Real-model run passages (D52, D55, D58; macros `\LlmRun*`, `\LlmFirstRun*`, `\LlmReplay*`)
- s2-4 ≈ l.34 is outdated; s2-4 ≈ l.35.
- tab:guards rows:
  - `code:L<n>` → «рядок N»;
  - unfenced code and inline «;» code are now counted (G-1 tightened, gap F-C).
- app-code ≈ l.49–51.
- A real E5 example in app-explanations (≈ l.216 says «Реальних відповідей LLM у роботі немає», R1-003):
  - take it from `materials/data/llm-samples/2026-12-02-run.jsonl`, run 2, lines 27/35/30;
  - not line 40 (pii);
  - quote it verbatim, with model, date and the label.

## R1 items (register rows; reports `docs/reviews/hostile-r1-*.md`)
- R1-003: s2-4:34, app-explanations:216.
- R1-009: s2-3:68, s2-6:32, s2-2 F4. Reword: F4 evidence = the cited reason disappears, and the unperturbed reasons go
  in the note (code-lane macro).
- R1-016: s2-1:69-70, s2-3:45-47. One forward sentence each.
- R1-018: s2-4:32,38, s2-1:38. Make the sentences self-contained; the legend goes into the table note.
- R1-019: app-publications:7,9. Use «Публікації здобувача, результати яких використано в роботі».
- R1-020: s1-1:56-61, s2-2:73. Justify P-4 by Miller only.
- R1-021: s2-6:14, ch2/conclusions:19. Use the new e2e macros from the code lane.
- R1-022: ch1–2. Full qualifier once per section, short forms elsewhere.
- R1-027: s2-4:48, tab:guards. «заявлений моделлю рівень підказки»; limitations row.
- R1-030: s2-6:9. F1–F4 define faithfulness, not explanation quality.
- R1-031: s2-6:25-44. Two sentences with the new sim macros.
- R1-032: tab:explanation-model, s2-2:117. Uniform faithfulness wording per explanation type.
- R1-034: s1-3:43, s1-1:70, s2-3:90, s2-3:85. Replacement texts are in the report; T10 re-verifies those rows.
- R1-041 (ch1–2 parts): s1-4:49,52.
- R1-043: s1-1:12. Multi-source cite without «с. 1».
- R1-007: no change.

## From the code lane (fill in)
- R1-010: s2-3:68 (all missing prerequisites now named).
- R1-025: s2-2:58-59 (same truncated text).
- R1-026: tab:audience-rules.
- Changed example outputs → app-explanations.
- Changed sim numbers.

## Constraints
- Numbers only from macros.
- No «коміт».
- No net growth (main text 79 pp.).
- Keep the T7 table formats.
- Verify:
  - build, C17/C15/C12;
  - word counts;
  - AI-log line (actor writer-ch12-t9c).
