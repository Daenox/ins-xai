# writer-s3-2 — state: DONE (2026-12-01)

## Task
Write section 3.2 «Організація симульованої дельфійської експертизи» (`my_thesis/chapters/ch3/s3-2.tex`)
plus TikZ figure `my_thesis/figures/tikz/delphi-design.tex` (fig:delphi-design), tables tab:panel,
tab:delphi-criteria; ref app:delphi. 820–1030 words, 4–5 pages, ≥ 12 unique cites. No Delphi results.
Never open files with `private` in the name. Scratch builds only. No commits.

## Reading list (all DONE)
- CLAUDE.md, writer brief 2026-11-30, sections.yaml s3-2 + global FP-01..26
- delphi-protocol.md (full), deviations.md (DEV-01..06), amendment-A1.md (public part; no sentinel IDs used),
  agent template, run-log (only procedure entries: S0..R1 batch, R2 pre-spec; R1 analysis entry NOT read)
- style-guide.md, glossary.md §1, §7; abbreviations.tex; s1-3.tex, s2-2.tex (tone, tables, figure)
- notes of 14 required keys + scheibe2002, sharma2024, sclar2024, wang2025, cohen1968, hyndman1996,
  okoli2004, kendall1939 (not read → not cited), schmidt1997, nobrega2025, dalkey1963; law4742, kdpu-ai2026

## Key facts used
- G3 protocol commit 844da06 (27.11.2026). A1 = commit de62556 «Delphi R1: inputs frozen», 30.11.2026 11:02 +0200
  (A1 file header says «A1 date: 2026-11-29» → mismatch reported). A2 not yet made → stub for its date.
- Panel 12 = 4 arms × 3 groups; DEV-01 (fourth arm → opus max, before panel data). Observed IDs (R1 audit, run-log):
  claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5; Claude Code 2.1.332.
- Track A R1: 41 substantive + 3 sentinels; Track B P8: 7 items. Retest P01, P06, P11, P08.

## Done
- 2026-12-01 (after usage-limit reset; checkpoint 4a2aeca): wrote `my_thesis/figures/tikz/delphi-design.tex`
  and `my_thesis/chapters/ch3/s3-2.tex`; draft 1 had 1493 words → trimmed to 1027 prose words
  (counter: scratchpad/wc_s32.py; tables, figure, comments, cite/ref arguments excluded).
- 21 unique cites (all 14 required + okoli2004 is required too; extra: scheibe2002, sharma2024, wang2025,
  hyndman1996, cohen1968, law4742, kdpu-ai2026).
- Scratch build (scratchpad/th-s3-2): exit 0, no undefined refs/cites, no overfull boxes from 3.2
  (panel table narrowed to fit); underfull only (badness ≤ 2726). Section spans pp. 68–72 (3.3 starts p. 73).
  Pages rendered (PyMuPDF, 70–80 dpi) and inspected; figure layout fixed (track titles no longer overlap boxes).
- check_thesis --mode draft --section s3-2 --no-verapdf: 0 fail; warnings: 1 stub (A2 date), 6 unknown words
  (дельфі, кендалла, коміт, підпопуляцій, самоперевага, співпервинні).
- AI-use log line appended (actor writer-s3-2).

## Open items for the main session
- Stub: date of amendment A2 (fill when A2 is committed).
- Whitelist candidates: Дельфі, Кендалла, коміт, підпопуляцій, самоперевага, співпервинні.
- Abbreviation candidates: CREDES (expanded once here; 3.3 will likely reuse), RAND (proper name, all caps).
  Identifier families to consider for the перелік: round codes S0, R0, R1, R1-RT, R2, R3, R0-B…R3-B; A1/A2;
  panelist codes P01–P12 (distinct from proposals P1–P8).
- Macro candidates (\Delphi…): panel size 12, items 41 + 3 (Track A), 7 (Track B), retest 4.
- Mismatches: A1 header date 29.11 vs A1 commit 30.11; R1 transcripts show SubagentHandback as a third tool
  (agent definition: Read, Write) — text says «визначення дозволяє лише читання й запис файлів»;
  protocol stability threshold «≤ 0,15» (inclusive) vs Scheibe et al. «менше 15 %» (stated in tab:delphi-criteria);
  sections 2.1, 2.3, 3.1 use «симульованої (на основі LLM) дельфійської експертизи» before 3.2, while protocol §0.2
  wants the full form «(на основі великих мовних моделей)» at the first mention in the thesis.
- F-D1 in protocol §15.1 asks for retries/missing per round in fig:delphi-design: omitted in 3.2 (results).
