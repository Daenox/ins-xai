# layout-qa-t11 — state

## Task (T11 of docs/plans/2026-12-02-author-revisions.md)
Fix layout-audit G gaps (> 1/4 page), I cases, reduce F float-only pages, by moving floats / placement only (no rewording, no sty, no generated/*). Check page budgets (page_map.py, C12); ch. 3 is 19 pp vs 13–18. Render pages to scratch, verify. Build, layout_audit, check_thesis draft (bg). Compare main.aux labels. AI-use log line. Do not commit.

## Status: DONE (2026-12-03)

## Done
- (start) state file created.

## Next steps
1. Save baseline main.aux copy to scratch; locate source of each flagged page.
- Fresh baseline build (HEAD a072a13 + clean tree): exit 0, 227 pp; audit identical to docs/state/layout-audit.md (G 1e/5w, I 2w, F 7w). Copies: scratchpad/main-before.{aux,pdf}, audit-before.md, pagemap-before.txt.
- Page map before: ch1 23 (19–41), ch2 27 (42–68), ch3 19 (69–87, OVER 13–18), main text 80, total 227.

## Findings per issue (before)
- I p54: FALSE POSITIVE — the row "Δtrt = (1 −pt) T. Сума…" is the 2nd line of a paragraph; superscripts ev/tr form a small-font row the audit classifies as "table". Nothing to fix (no rewording).
- I p56: fig 2.3 (fig:selector-decision) at top of p56 splits the paragraph «Для синтетичного подання… Нерозпізнане…» -> continuation lines flush left after caption. FIX: moved figure source in chapters/ch2/s2-3.tex from after the «Для причин із визначеним збуренням…» paragraph (end of 2.3.3) to after the «Для синтетичного подання…» paragraph (end of 2.3.4, before \subsection{Вірність…}). No figure between -> number unchanged.
- G p223 (error) + F p227 (+ float pages 224–226): figures Л.2/Л.3 (generated/delphi/fd2-items, one \input with 3 figures) are ~0.90/0.93 \textheight (visible content 658/676 pt of 729), > \topfraction 0.9, and [htb] has no p, so they wait until the \clearpage at the appendix end, blocking Л.4–Л.6 too. Not fixable by moving \input (one file, 3 figures; moving changes nothing). Experiment (scratch copy, \topfraction 0.95): Л.2 moves to p211 but creates T1/T2 errors (Продовж. табл. Л.6 above Таблиця Л.6), Л.3 still deferred, G p224 error remains -> NOT a good style fix. Recommendation: generator (scripts/delphi/report_tables.py, fd2-items) should split into parts ≤ ~0.8 \textheight (e.g. 4 parts) or tighten the row pitch.
- G p120, p218, p221: tall unbreakable longtable rows (Б.4 «Комп’ютер; Програмне забезпечення…», Л.11 rows TT-…); not fixable by float moves.
- G p126: B.2 (generated ai_use_appendix) pushed by \kdpultneed (room ≈147 pt < 6\baselineskip + \LTpre); by design.
- G p172 / F p173: И.7 print form (one block) does not fit after И.5 text; at subsection end; not fixable.
- F p39 (табл. 1.8), p111 (рис. А.2), p124 (Б.7): last object of a section/appendix, after its only mention in the last paragraph; next page starts a structural part. Not fixable without reordering text.
- F p122 (Б.5+Б.6), p160 (Ж.1+Ж.2): two consecutive tables, no text between; not fixable.
- Ch3 19 pp: p87 holds ~7 lines of ch3 conclusions. Table 3.5 (tab:limitations, last object of 3.3) loses 3.3 lines on p84 and 3.6 on p85 to unbreakable rows («Обсяг оцінювання», «Методика і нагляд») = the overflow. Word count of ch3 sources barely changed (4996 @3b50748 -> 5046 @HEAD). Trying float moves of fig 3.1 / 3.2 in scratch copies to shift ~3 lines.
- Ch3 experiments (scratchpad v1: fig 3.1 after next paragraph; v2: fig 3.2 after next paragraph; v3: both): ch3 stays 19 pp (69–87), per-page gaps identical on 84/85 (3.3/3.6 lines). Float moves cannot win the page; NOT applied to the repo.
- Repo build after the I fix (build_thesis.py): exit 0, 227 pp, no errors / undefined refs / cites, no overfull > 1 pt. Audit: G 1e/5w (unchanged), I 1w (p54 false positive only), F 7w (unchanged). --strict exit 1 (G p223 error). docs/state/layout-audit.md rewritten.
- Only PDF page 56 text changed vs before; main.aux \newlabel lines byte-identical (142), no number or page change. Page map identical (ch1 23, ch2 27, ch3 19, main text 80, total 227).
- Renders checked (scratchpad/after, before): pp. 54–57 before/after, 38–40, 110–112, 119–127, 159–161, 171–174, 203–227, 68–88, samples 3, 12, 20, 28, 34, 46, 62, 66, 92, 100, 135, 145, 180, 190, 200: no text over margins, captions with floats, «Продовж. табл.» heads correct, no orphan headings.
- check_thesis.py --mode draft --no-build started in background (output scratchpad/check.txt).

- check_thesis.py --mode draft --no-build: exit 1. Only fail: C05 (generated/macros.tex out of date: AiLogActors/AiLogEntries), caused by new AI-use log files (layout-qa-t11.jsonl, ai-review-guide-b2.jsonl, main.jsonl edits), not by layout. C12 warn: ch3 19 pp > 13–18, main text 80 pp. C14, C16 warn (pre-existing). All other checks pass.
- AI-use log line appended: docs/logs/ai-use/layout-qa-t11.jsonl.

## Next steps (for main)
1. Run gen_macros.py / gen_appendices.py after the AI-log changes, rebuild, re-run layout_audit (app. В pages may shift).
2. Decide on fd2-items split (generator) for G p223 / F p224–227; decide on ch3 page (text or table 3.5 rows).
