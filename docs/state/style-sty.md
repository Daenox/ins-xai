# style-sty — T1 TeX spike (plan docs/plans/2026-12-02-author-revisions.md, T1)

Status: DONE (2026-12-02; resumed once after a usage-limit cut-off; main checkpoint 07d4e19)

## Goal
Run checks S1–S8 of plan T1 in the scratch folder only
(`C:\Users\Daenox\AppData\Local\Temp\claude\b8c2531c7825f149\e11f8bfc-0872-47d7-bc0a-8a303ea28083\scratchpad\plan-tex\`,
below «plan-tex»), with a copy of `my_thesis/kdpu-master.sty`; report pass/fail, verified sty lines for T5,
chosen `\kdpultneed`, S7 PNG paths, risks. Nothing under `my_thesis/` edited, no real build, no commits.
Course correction from main (D56, mid-run): lists «1) …;» for fragments, «1.» for sentences; figures `[htb]`,
not [H] (drop float package; verify no float-only pages; report needed settings); Q3 pending S7.

## Scratch files (plan-tex)
`kdpu-master.sty` (real sty + candidate block, with float), `kdpu-master-nofloat.sty` (final candidate, no float
package), `kdpu-master-orig.sty` (untouched copy); tools `build.py` (lualatex runner), `spans.py`, `fontchars.py`,
`commagap.py`, `extract_math.py`, `baselines.py`, `render.py`, `s5gen.py` (+ `HARD=1`), `s5check.py`,
`s3bgen.py`, `floatpages.py`, `s7gen.py`, `rulegap.py`.

## Results
- **S1 PASS** (`s1.tex`, `mathall.tex` = all 190 math snippets of my_thesis): compiles with `\tracinglostchars=3`,
  no missing glyph; Latin letters, digits, `\min`, `\arg\max`, `\mathrm`, tags in TimesNewRomanPSMT / -ItalicMT;
  Greek (θ κ ρ χ Δ), ± ≥ ≤ → ∑ − ( ) = + , from TeXGyreTermesMath (needed: stretchy delimiters, symbols).
  icomma works after unicode-math: gap after comma in `$0,95$` 0 pt, in `$f(x, y)$` 2.39 pt. veraPDF 2b PASS.
  No amssymb-only commands in the sources.
- **S2 PASS** (`s2.tex`, control `s2b.tex`): latex-lab-enumitem emulation (enumitem.sty not loaded); with
  `\setlist{nosep}` every baseline step around/in itemize, `[label=\arabic*)]`, `[label=\arabic*.]`, nested
  `[label=\alph*)]` = 23.91 pt = \baselineskip; control with topsep/itemsep gives 31.9 pt. `\alph*` → «а)».
- **S3 PASS ([H], now moot by D56)** (`s3.tex`): float + latex-lab-firstaid-float; caption formats, shared
  numbering, hyperref anchors all fine.
- **S3b (D56, [htb])** (`s3b_default.tex`, `s3b_tuned.tex`, no float package): default parameters → 5 float-only
  pages; tuned parameters (lines below) → 3. Fixed: 0.8\textheight [htb] figure and a no-option 0.75\textheight
  figure now sit at the top of a text page (`s3b_tuned_p2.png`). Remaining 3 are floats still pending when the
  chapter's `\clearpage` flushes them (three 0.35 figures at chapter end; a 0.45 figure that does not fit on the
  chapter's last page): no parameter prevents this; fix by moving the float source earlier (T11, audit check F).
- **S4 PASS** (`s4.tex`, `s4-p1.png`, `s4-p2.png`): `\thd` in raggedright p-, c-, `\multicolumn{c}`,
  `\multicolumn{p}` cells, in `\endfirsthead` and `\endhead`; bold, centred, wraps centred; rows end with `\\`.
- **S5 PASS** (`s5gen.py`/`s5check.py`, 54 cases = 3 offsets × 18 filler counts, 25-row longtable):
  original sty + `\needspace{6\baselineskip}` → T1 = 34 («Продовж. табл. X» above «Таблиця X.»);
  candidate (`\needspace`→`\kdpuneedspace` + env/longtable/before hook) at 6/7/8: T1 = 0, T2 = 0;
  min body rows on start page 5/6/8, max bottom gap 5.7/6.7/7.7 lines. Without explicit \needspace (generated
  tables): original → min 1 row; hook 6/7/8 → as above. Hard tables (2-line caption, 2–3-line rows): T1 = T2 = 0
  for orig-bare/6/7/8; min rows 1/1/1/2; max gap 6.1/6.1/6.7/7.7 lines. **Chosen `\kdpultneed` = 6\baselineskip**
  (only value whose gaps stay within audit check G's 6-line limit except where the table itself forces it).
- **S6 PASS** (`s6.tex`): old `\codefile` → following paragraphs flush (x = 85.04) + warning «\setcaptiontype
  outside box or environment»; new body in `\begingroup…\endgroup` → indent 35.43 pt = 1.25 cm, no warning.
- **S7 done** (renders for Q3): `S7_tabcolsep_6pt.png`, `S7_tabcolsep_3pt.png`, `S7_tabcolsep_2pt.png`,
  `S7_tabcolsep_1_2pt.png` in plan-tex; min glyph-to-rule gap 6.17/3.18/2.19/1.39 pt; at 1.2 pt text visibly
  touches rules. Recommend 2 pt (smallest with visible clearance); 3 pt more comfortable. Line breaks unchanged
  (fixed p widths) — narrower padding only helps if T7 widens p columns.
- **S8 PASS** (`s8.tex`): tags «(2.1)», align «(2.2)», «(2.3)»; `\eqref` «(2.1)».
- veraPDF 2b PASS: s1, mathall, s2, s3, s3b_tuned, s4, s5fix6, s6, s7_2pt, s8. `\kdpuaipending{3}`: draft OK,
  final → «Package kdpu-master Error: 3 AI-use entries not approved by the author».

## Verified sty lines for T5 (see final report for the exact block)

## Next steps
None (T1 done). T5 applies the block after T2.

# T5 — style in the sty, and checks (go-ahead from main, 2026-12-02)

Status: DONE

Decisions: D56 ([htb], no float pkg, lists «1)»/«1.»), D57 (\tabcolsep 2pt), \kdpultneed 6\baselineskip.
Owned files: my_thesis/kdpu-master.sty; \codefile setup in app-code.tex (l.11–31) and app-explanations.tex
(l.15–33); scripts/thesis/checks/structure.py (C07), checks/text_checks.py (C03), scripts/tests/test_checkers.py;
new scripts/tests/test_kdpu_style.py + fixture; style-guide §4; REG-49 departure note.
Do not: flip \stub, change C03 stub handling, commit.

## T5 done
- C07 tests first (scripts/tests/test_checkers.py, after test_borrowed_figure_must_cite): figure without
  \centering, table float, placement ≠ [htb]/none (H, !htb, htbp, t), head cell without \thd (firsthead and
  head), \multicolumn{..}{\thd} passes, tabular head inside a table float, layout tabular outside tables ignored.
- Mini fixture s1-1.tex: figure [htb]; table → longtable with \thd heads, \endfirsthead, \tablecontinued, \endhead;
  spell fixture mini.dic + «параметр», «значення» (count 156→158).
- structure.py: `style_findings()` + helpers `_split_cells`, `_cell_ok`, `_head_rows`, `_table_bodies`
  (level expected). test_checkers.py: 143 passed.
- my_thesis/kdpu-master.sty: unicode-math block (amssymb dropped), \needspace→\kdpuneedspace (after its
  definition), \kdpultneed 6\baselineskip + env/longtable/before hook, \tabcolsep 2pt, \thd, float fractions +
  \fps@figure/\fps@table htb, \setlist{nosep}, \tagform@ «(2.1)», \codefile + DejaVu fallback fonts (body in
  \begingroup), \kdpuaipending (after \stub). \stub NOT changed.
- app-code.tex / app-explanations.tex: setup blocks (comment + \ifdefined…\fi) replaced by a one-line comment.
- style-guide §4: formula «(2.1)», maths font, new bullet «Lists, figures and tables (D51, D56, D57)».
  NOTE for main: §10 still says [!htb], «(2.1.)», table floats — contradicts; §4 says it overrides §10.
- regulation-requirements.md REG-49: departure note (D51 item 15).
- scripts/tests/test_kdpu_style.py + fixture scripts/tests/fixtures/thesis/kdpu_style/{style.tex,
  generated/code/demo.py}: 4 tests pass (~45 s, 2 LuaLaTeX passes, 54 S5 cases generated by the test).
  Mutation check (scratch plan-tex/mut): old needspace → T1 test fails; tag with dot → tag test fails;
  \codefile without group → indent test fails (85.04 vs 120.47).

## T5 in progress
- V1 running (bg). Before-build layout audit of current main.pdf (20:36) = baseline: G 2e/6w, I 13e/52w,
  T1 2e, T2 2e, F 10w (scratch plan-tex/layout-before.md). Next: V2 build, V3, V4 after.
- V1 result: 1445 passed, 4 failed: test_evidence_lines_exist (known) + 3 in test_delphi_report_tables.py
  (td9/td4/td10) — rerun alone: 25 passed; caused by gen-style's concurrent edits of report_tables.py and its
  test, not by T5. test_committed_listings_match_project_code passed.
- V2 first build (before cut-off): latexmk exit 0, 220 pages, 1 overfull 163 pt at app-delphi.tex:44 (long
  \texttt paths; in isolation the paragraph overflows by the same 163.13 pt with the OLD sty too → not a T5
  effect; owner of app-delphi.tex should allow breaks). Layout audit after: G 1e/3w, I 2e/8w, T1 0, T2 0, F 6w.
- Resumed after 2nd cut-off (main checkpoint 1c88e52): V2 re-run: exit 0, 220 pp, same 1 overfull (163 pt,
  app-delphi.tex:44). V4: G 1e/3w, I 2e/8w, T1 0, T2 0, F 6w (docs/state/layout-audit.md). Remaining I errors
  p.31 (s1-3:70) and p.150 (app-artefacts:20) = T9c items; I warnings p.150–154 follow verbatim in
  app-artefacts, not \codefile. page_map: all section budgets ok; main text 77 pp (OVER 70, as before).
  Recheck: test_delphi_thesis_statements + test_delphi_report_tables + test_checkers = 174 passed.
- V3 (draft, --no-build): exit 1 only from C05 (4 fails: generated/macros.tex AiLog counts 340→341; sim_tables
  drift; report_tables --check and report_app --check drift) = regeneration owed by main / gen-style T6b, not T5.
  C01 warn, C02 pass, C03 pass, C04 warn 4, C07 warn 165 (16 table floats, 14 placements, rest \thd/other — all
  `expected`, warnings in draft), C12 warn 1, C14/C16/C17 warn 1 each.
- AI-use line logged (kind code).

## T5 status: DONE (2026-12-02/03). Nothing committed.

## T5 next steps
1. Read C07 + tests; write failing tests (4 C07 cases; warn draft / error final).
2. Implement C07 rules.
3. Apply sty block; move \codefile into sty; delete blocks from the two appendices.
4. test_kdpu_style.py + fixture.
5. Style guide §4, REG-49 note.
6. V1–V4; AI log; report.
