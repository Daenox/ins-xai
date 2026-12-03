# writer-s3-3 — state

Status: DONE (started and finished 2026-12-02)

## Task
Task 12 of `docs/plans/2026-12-01-delphi-reporting-and-final-sections.md`: write
`my_thesis/chapters/ch3/s3-3.tex` (results of the simulated Delphi, revisions,
discussion, `tab:limitations` with TT markers, future work). Brief:
`docs/plans/2026-12-01-writer-brief-final-sections.md`. Entry `s3-3` in
`my_thesis/specs/sections.yaml`. Owns only `s3-3.tex`. No commits, no git add.

## Reading list
- [x] CLAUDE.md (in context)
- [x] writer brief final sections
- [x] plan header, Global Constraints, §0.1, Task 12
- [x] earlier brief 2026-11-30 §2–§5
- [x] style guide, glossary §7
- [x] protocol §0.2, §11.2–11.8, §14
- [x] sections.yaml s3-3 + forbidden phrases (FP-09 require_near on «експерт» noun, paragraph context, scope sec:3-3)
- [x] run-log (R1..Track A complete, A-28..A-35, reporting tooling, descriptives), deviations DEV-01..11, decisions D28–D47
- [x] TT CSV (sec:3-3: TT-2,3,4,7,9,10,11,12,13,15,16,17,18,19,21,22,24,25 + F-P2-1)
- [x] generated macros + td4/fd2/td9 (all read; captions/labels inside)
- [x] notes.md of the cited sources (vondergracht2012 #1-4 abstract only; diamond2014 #1-6 abstract; panickssery2024 #1-9; dillion2023 #1-12; junger2017 #1-19 Box 3 locators; schmidt1997 not useful; kendall1939 NO rows -> cannot cite; sclar2024 #1-8; nobrega2025 #1-6; also sharma2024, wang2025, zheng2023, hsu2007, scheibe2002, okoli2004). All meta verified: True; all in bib/delphi.bib.
- [x] materials/data/examples/s3-3-tt13.txt (k=3, 2 tasks left, pool_short; pupil UI string explain.py:297 «Завдань у цій темі може не вистачити. Попроси вчителя про додаткові.»)
- [x] TT evidence spot-checks in Project/ (course.html:168 Pyodide CDN; app.py:304-305 live params; explain.py:221/241; base.html:52 footer; student.html:80; student_model.py:19,43-45; selector.py:15 STUCK_N=5; guards.py:52,157,218; ai_tutor.py:69 «доброзичливий») — all consistent with CSV.

## Outline (decided)
Intro (1 sentence, first-mention wording) →
\subsection Консенсус і якість симульованих оцінок: N valid/retries/missing; §14.2 allowed sentence with R1 + final macros; junger2017#15 (per-round results in Л); R1 no-consensus P4.2/P4.4/P6.3; final statuses (stable none, P4.N1 unstable, P6.3v2 «консенсус після зворотного зв’язку»); RV-02 new items; supported 6/7 (додатковий аналіз); P8 per D43 → [td4, fd2] → stability, W (+ceiling), κ next to exact/±1, sentinels (floor, A-21, D28 + «аналіз чутливості не знадобився (позначених учасників немає)»), conformity vs control, R2→R3 A-23 label, scheibe2002#12; tiers confounded.
\subsection Зміни між раундами та названі ризики: CH-R1-01…07, CH-R2-01, thesis-only adoptions → tab:limitations, risk-code summary (top codes by total from td9b: P4-K01, P2-K01, P3-K02, P6-K01) → [td9]
\subsection Межі висновків і обмеження дослідження: §14.2 allowed sentence; clause (в); junger2017#10; diamond2014#4; vondergracht2012#1; once-phrase; cannot-conclude list; panickssery2024#2, dillion2023#9; pointer to tab:limitations + app:delphi deviations → [tab:limitations] → future work dillion2023#11,#12.
tab:limitations: ~5 threat rows (T1–T13 condensed; sclar2024#1, nobrega2025#5) + study-wide row + 6 TT rows + F-P2-1 row.

## Done
- Draft 1 written to my_thesis/chapters/ch3/s3-3.tex (938 words by my counter → too long); build 1 in
  scratchpad th-s3-3: exit 0, s3-3 pp. 82–87 (6 pp), tab:limitations float «too large» by 364 pt;
  td4 (≈0.65 textheight) always lands on its own float page (default \floatpagefraction 0.5, deferred).
- Draft 2: tab:limitations → longtable (flows, no float page); prose cut to 715 words (my counter,
  scratchpad tools33/wc.py; counts macros/maths as words). Build 2 running.

- Build 2 (draft 2): exit 0; s3-3 pp. 82–87 (6 pp by page_map; last table row spills onto p. 88 with
  ch3-concl); longtable split badly (caption + 1 row at bottom of p. 86); overfull 9.4 pt at «Подальшим
  кроком… людьми-експертами» (fixed: wording changed to «за участю людей-експертів»).
- Draft 3: compact longtable (9 grouped rows, pointer to tab:delphi-statements for full TT wordings),
  scheibe2002 dropped, prose 696 words (my counter). Spelling fixes: «дод.» → «додатку», «непідтриманими»,
  «посильність» rephrased. TT check (meta.tt_findings via scratchpad tools33/tt_check.py): no sec:3-3 finding.
- RESUMED 2026-12-02 after usage-limit stop (main checkpoint a0830c8 holds the draft). Coordinator: Л now
  defines tab:delphi-* labels (may ref them); CREDES now in abbreviations; aim 3.3 ≈ 5–6 pp (D44); 3.1/3.2
  state P8 not rated and P6.3v2 + conformity 0,58 vs control 0,00 — keep consistent, don't repeat at length.

- Draft 4 (resumed): conformity labelled «додатковий аналіз» (protocol §11.7 b; 3.1 does the same) with
  ref fig:delphi-conformity, definition dropped (3.1 defines it); P8 sentence shortened (3.2 explains DEV-11),
  rendering-level no-support moved to table row «Обсяг оцінювання»; refs to tab:delphi-sentinels,
  tab:delphi-retest, tab:delphi-tiers, tab:delphi-statements; table facts restored at medium detail.
  Prose 676 (my counter). check_thesis --section s3-3: exit 0, 0 fail, 1 warn («підсумково» → fixed to
  «У підсумку»); check_thesis_paths exit 0; TT check clean. Build 3 running.

- Literal-digit scan (scratchpad tools33/digits.py): only item IDs, round names, scale points 4–5/±1,
  grades, diamond2014 figures (cited), TT-13 system values (P(G)=0,20, k=3) — no literal Delphi statistic.
- «цих самих учасників» → «учасників повторного оцінювання» (clarity).

- Build 3 and final build 4 (scratchpad th-s3-3, copy of my_thesis incl. finished Л): exit 0; 0 overfull
  boxes in the whole log; no undefined references; s3-3 pp. 82–87 (6 pp by page_map; coordinator: ≈5–6 pp OK);
  td4 on p. 83 with text, fd2 top of p. 84, td9 p. 85, longtable tab:limitations p. 86 bottom → p. 87 (≈1.1 p).
  Pages 82–87 rendered and inspected. Refs to Л (tab:delphi-retest/-sentinels/-tiers/-statements,
  fig:delphi-conformity) resolve.
- Final checks: check_thesis --mode draft --section s3-3 --no-verapdf → exit 0, 0 fail, 0 warn;
  check_thesis_paths.py → exit 0 (0 not in public copy); TT marker check → no sec:3-3/F-P2-1 finding.
- Prose 677 words (my counter, printed macro numbers counted as words). 7 unique citations.
- AI-use line appended: docs/logs/ai-use/writer-s3-3.jsonl (2026-12-02T07:38:53Z, review pending).

Status: DONE (2026-12-02). Report handed back to the main session.

## Next steps (none for this agent)
(done)

## Decisions / findings
- Noun agreement: put macros where the noun form does not depend on the number (e.g. «щодо \X пунктів із \Y»), or in parentheses.
- Refs to Л labels (tab:delphi-*) would be undefined until writer-app-delphi inputs them; refer to app:delphi-results by label only (the generated td9 note already refs tab:delphi-risk-codes → undefined until Л exists; report).
- kendall1939 has no notes rows → not cited. CREDES/IQR abbreviations avoided (not in перелік).
- Superseded: Л is finished, so 3.3 now refs Л labels directly (all resolve in build 4).
- Conformity R1→R2 is a §11.7 b secondary analysis → labelled «додатковий аналіз» (as 3.1 does).
- Page budget: ≤ 4 pp was infeasible (td4 + fd2 + td9 ≈ 1.6 pp, tab:limitations ≈ 1 p, ≥ 540 words);
  coordinator's resumed brief allows ≈ 5–6 pp. Longtable avoids float-page waste.
