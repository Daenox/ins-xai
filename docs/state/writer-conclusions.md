# writer-conclusions — state (DONE, 2026-12-02)

Task 18 of `docs/plans/2026-12-01-delphi-reporting-and-final-sections.md`: write the ВИСНОВКИ
(`my_thesis/chapters/conclusions.tex`, the only file owned). One `enumerate` with 8 items (item n
answers task n with the Вступ wording), then a limitations paragraph and a recommendations
paragraph. Caps 710–780 words, ≤ 3 pp, numbers only via macros. Item 8: co-primary results (R1 +
final round), §8.2 sentence, clause (в) vs R1 and final round, P8 per D43. No commit, no git add.
Resumed 2026-12-02 after a usage-limit cut (main checkpoint commit c58c41f).

## Status
- [x] 1 reading done (brief, ch2-ch3 brief §2–5, style guide, protocol §0.2/§11.8/§14, sections.yaml entry + globals, D43–D47, task 18)
- [x] 2 sources read (intro, ch1/2/3 conclusions, s3-3, claims ledger C1–C11, К row 15, macros.tex, sim_macros, test_macros, delphi_macros)
- [x] 3 draft written (lead line «Відповідно до завдань дослідження одержано такі результати:» + 8 items + limitations ¶ +
      recommendations ¶). First draft 1166 words → trimmed.
- [x] 4 scratch build (scratchpad th-conclusions) exit 0; 0 overfull, 0 undefined refs, no missing characters; pp. 93–95
      (3 pp, one line of slack on p. 95). Words: 730 (whitespace tokens of the detexed body, comments/heading/macros
      stripped; scratchpad wc_ws.py, which gives 256 for ch2-concl = that writer's count); 737 with ranges such as «7–9»
      split into two tokens. check_thesis --section conclusions: all pass, exit 0. Full draft run (--no-build
      --no-producers, report to scratchpad): C04 pass (top_items = 8), C05 pass, C17 pass. check_thesis_paths.py exit 0.
- [x] 5 AI-use log line: docs/logs/ai-use/writer-conclusions.jsonl (2026-12-02T09:06:27Z, review pending).

## Findings / decisions
- К row 15 (tab:delphi-credes) promises both «досягнуто консенсусу доцільності за попередньо зареєстрованими критеріями»
  and «попередня перевірка правдоподібності проєктних рішень, а не думка людей-експертів і не доказ навчального ефекту»:
  both are in item 8 (the first literally, the second inflected) → no mismatch.
- Item 8 judges clause (в) as not met for P4.2, P4.4 (stable no consensus) and P4.N1 (unstable after three rounds,
  though it had consensus in both its rounds), per the Task 18 prompt; 3.3 says «не справдилося» only for P4.2 and P4.4
  → flag for the Task 20 review.
- Item IDs with a digit after a dot are named by content (C05). Macros used: \GapSources, \ContentConcepts/Topics/Tasks/
  Misconceptions, \TestCount, \TestsProjectPassed/Skipped/Failed, \SimReplayEq, \SimCfAccuracy, \SimContrastiveOk,
  \delphiRecordsPanelSize, \delphiAnalysisATrack{ProposalCount, RoundOneConsensus, RoundOneItemCount,
  FinalRoundConsensus, FinalItems, ConformityIndex, ConformityControlIndex}. No stubs, no \cite, no paths.
- C12 in a --no-build full run reads the stale my_thesis/build (stub): «conclusions about 1 page» — not this text.
