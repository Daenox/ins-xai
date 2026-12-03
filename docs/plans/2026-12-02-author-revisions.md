# Author revisions (D51) and the end of Review R1: implementation plan

> Planner: Plan agent, claude-opus-5-5, effort max (2026-12-02), read-only run. Saved by the main session.
> State file: `docs/state/author-revisions.md` (task list ticked per task). Paths are relative to the repo root.
> This plan replaces Tasks 22–24 of `docs/plans/2026-12-01-delphi-reporting-and-final-sections.md`; Task 24's final-build steps continue in T12.
>
> **Rules.**
> - Every script change is TDD.
> - Agents never commit and never record approvals. They build only in scratch copies of `my_thesis/`, edit TeX only with Edit/Write, keep every `% src:` and `% TT:` marker, and log their own AI-use line.
> - One owner per file (§2).
> - No `\stub` anywhere: a writer reports a gap in its state file instead.
> - Commit messages carry no Claude attribution (CLAUDE.md). Delphi commit subjects stay neutral.
>
> Every TeX idea below is verified in T1 before it reaches the real sty.

**Standard verification (V1–V6):**
- **V1** `PYTHONUTF8=1 python -m pytest scripts/tests -q -m "not network"`: all pass.
- **V2** `PYTHONUTF8=1 python scripts/thesis/build_thesis.py`. Main session only; agents run `latexmk -lualatex` in a scratch copy with `D:\texlive\2026\bin\windows` on PATH.
- **V3** `PYTHONUTF8=1 python scripts/thesis/check_thesis.py --mode draft --no-build`: 0 fail. Agents add `--section <id>`.
- **V4** `PYTHONUTF8=1 python scripts/thesis/layout_audit.py --pdf my_thesis/build/main.pdf --md docs/state/layout-audit.md` (exists after T3), plus `python scripts/thesis/page_map.py`.
- **V5** `python scripts/git/git_guard.py`: `git_guard: OK`. Run before every commit. Run V1 too whenever `scripts/` or `generated/` changed.
- **V6** `report_tables.py --check`; `report_app.py --check --key <key>` (main session only); `git diff --exit-code materials/delphi/analysis`.

## 0. Findings that shape the plan (checked 2026-12-02)

1. **Item 21: cause found in the build.** needspace v1.3f places `\penalty-100` with `\dimen@` of stretch before each longtable. Longtable rows have no stretch, so every break inside the table counts as "deplorable", and TeX breaks at the −100 point instead. The page overflows only inside the table, while `\output` is already `\LT@output`; that routine ships the page and puts `\LT@head` («Продовж. табл.») at the top of the next page, before the first head with the caption. Evidence: PDF p. 124→125 (В.3) and p. 128→129 (Г.2). `\kdpuneedspace` (sty l. 57–61) already avoids this −100 trap for headings. The generated Delphi longtables have no needspace at all.
2. **Item 24: cause of the missing indents.** `\codefile` is defined twice, identically (`app-explanations.tex` l. 22, `app-code.tex` l. 18); both call `\captionof` outside any group (log: «\setcaptiontype outside box or environment», app-code.tex). From appendix Ж onwards every paragraph starts flush left. Baseline gaps over 140 pt not preceding a new structural part: pp. 52, 117, 124, 128, 167 (И.7 alone on a float page), 189, 211, 219.
3. **Lists.** Under `\DocumentMetadata`, latex-lab-testphase-block marks enumitem as loaded and loads `latex-lab-enumitem` (`\setlist`, nosep, noitemsep, label). Do not load enumitem.
4. **Floats.** 53 floats; 22 tables lack `\centering` (16 hand-written in 10 files, plus generated ta-proposals, sim_tables ×2, sim_tables_extra ×2, test_summary). Table 3.4 is td4-consensus `[htbp]` on float page 81. К.1 (float) prints after К.2 (longtable): R1-039. latex-lab ships a first-aid file for the float package.
5. **Equation numbers.** Only kdpu-master.sty l. 256 adds the dot. No check enforces «(3.1.)».
6. **Private hashes (item 17).** s3-2.tex:29 (844da06); app-delphi.tex:98 (lead-in to К.6) and :123 (DEV-09 row, 51a899f); commit column of generated `ta-hashes.tex` (report_app.py). `ecaa2ede` in app-explanations.tex:124 is the app's configuration hash (D27), not a commit: keep it.
7. **Locators.** 36 «анотація» postnotes (25 keys), 93 «розд.» postnotes (29 keys). Six keys have no stored PDF, so their section titles stay: bastani2025, kmu1556r2020, owasp2025, pyodide2024, python2026, flask2026. khajah2016 and piech2015 switch to their published versions first (R1-037). No check compares locators with the notes.
8. **Bibliography.** All 116 entries have a DOI or URL. Nine non-web entries have only a URL (4 inproceedings, 2 reports, 1 book, 1 incollection, 1 article).
9. **Item 4.** Section refs only in intro.tex:24 (`sec:1-4`), intro.tex:77 (`sec:1-1`, `sec:2-1`, `sec:3-1`), conclusions.tex:47 (`sec:3-3`) and generated ai_use_intro (`sec:3-2`). The Вступ's appendix refs (А, Б, В) fix the appendix letters (C08, REG-59) and stay.
10. **Item 8 and the law.** Закон № 4742-IX ст. 8 ч. 5 requires naming others who worked on the thesis and the nature of their contribution: keep one clause on the supervisor inside «Особистий внесок здобувача» (Gate R1).
11. **Done, not committed (at planning time):** items 1, 10, 19, 20 (KDPU URL), 23; D51, D52. AI-use log: 58 of 323 entries unapproved, 32 packages.

## 1. Item map

| # | Task | # | Task | # | Task |
|---|---|---|---|---|---|
| 1 | done (T0) | 9 | Q4, T6a, T5, T12 | 17 | T6b, T9b, Gate R1 (R1-006) |
| 2 | T4, T10 | 10 | done (T0) | 18 | Q2, T5–T7 |
| 3 | T4, T10 | 11 | T5–T7 | 19 | done (T0) |
| 4 | T6a, T9a | 12 | T5 | 20 | T0 (KDPU URL), T8 |
| 5 | Q1, T9a, T9c | 13 | Q3, T5–T7 | 21 | T5 (checked by T3) |
| 6 | T9a, T9m | 14 | T9c | 22 | T6a, T12 |
| 7 | T9a, T9b, T9m | 15 | T5 | 23 | done; other «описово» labels stay (descriptive statistics) |
| 8 | T9a, Gate R1 | 16 | T5 | 24 | T3, T5, T9c, T11 |

R1 «fix» items: T6 — R1-023, R1-033; T8 — R1-012, R1-035–R1-038; T7 — R1-039; T10 — R1-034, R1-043; T9 — the rest.

## 2. Sequence and ownership

1. **T0**, then in parallel: **T1**, **T3**, **T4**, **T8**; **Gate R1 + Sitting A** (main + author); the R1 code lane (`Project/**`: R1-010, R1-025, R1-026) and the D52 real-model run.
2. **T2** as soon as T1 reports (Q4 may go in Gate R1's second call so T6a can start earlier).
3. **T5**, **T6**, **T7**: T6a first; T6b's code after T2, its regeneration after T5's commit; T7 applies after T5's commit (both touch app-explanations.tex). One full build if T6b and T7 finish together.
4. **T9a/b/c, T9m** after Gate R1 and T7's commit; T9m's C04 edit waits for T5's commit (`structure.py`).
5. **T10** after T8 and T9, then **T11**, then **T12**.

| Owner (task) | Files, exclusive while the task runs |
|---|---|
| style-sty (T1, T5) | kdpu-master.sty; shared setup block (`\codefile`, fallback fonts) in app-code.tex and app-explanations.tex; checks/structure.py (C07); checks/text_checks.py (C03); their tests in test_checkers.py; new test_kdpu_style.py + fixture; style-guide §4; REG-49 note |
| layout-audit (T3) | scripts/thesis/layout_audit.py + test |
| cite-locators (T4, T10) | scripts/lit/cite_locators.py + test; docs/state/cite-locators.csv; in T10 every `\cite` postnote and the «Сторінка» cell of every notes.md |
| bib-r1 (T8) | materials/sources/*/meta.json; my_thesis/bib/*.bib (only via make_bib.py); scripts/lit/make_bib.py + test; notes of khajah2016, piech2015 |
| gen-style (T6) | gen_appendices.py, report_tables.py, report_app.py, gen_test_summary.py, scripts/sim/sim_output.py, and their tests |
| table-style (T7) | scripts/thesis/table_style.py + test; table and figure blocks of chapters/** and appendices/** |
| writers (T9a/b/c) | files listed under T9 |
| main | every commit; regeneration of generated/**; sections.yaml; C04 + fixture; docs/specs/*; make_claims.py; decisions.md; run-log.md; approvals |

## 3. Tasks

**T0: Checkpoint (main).** Commit items already done (thesisdata.tex, intro.tex:88, meta.json of kobylnyk2022, semenikhina2018, kdpu-ai2026, ua-sci/norm-ua bib, app-artefacts.tex Ж.4, decisions D51/D52). Save this plan, log its AI-use line (`--actor plan-author-revisions --model claude-opus-5-5 --effort max --kind plan`), commit.

**T1: TeX spike (agent `style-sty`, opus/high).** Scratch folder only; state `docs/state/style-sty.md`. Minimal documents with `\DocumentMetadata{pdfstandard=a-2b, lang=uk-UA}` and a copy of the sty; report pass/fail per check with the exact working lines.
- **S1 math font:** clean with `\tracinglostchars=3`; Latin letters, digits, `\min`, `\arg\max` in Times New Roman (PyMuPDF spans); `\theta \kappa \rho \chi \Delta \pm \geq \rightarrow` render; icomma with `$0,95$` and `$f(x, y)$`; veraPDF 2b passes.
- **S2:** `\setlist{nosep}` and `[label=\arabic*)]` leave no space around or between items.
- **S3:** `[H]` under latex-lab keeps kdpudot/kdputable caption formats, numbering, hyperref targets.
- **S4:** `\thd` in p-, c- and `\multicolumn` cells, in `\endfirsthead` and `\endhead`; long heads wrap centred; last cell still ends its row with `\\`.
- **S5 (item 21):** 12 sections with k = 1…12 filler lines + `\needspace{6\baselineskip}` + longtable reproduce «Продовж. табл. X» above «Таблиця X.»; with the fix, 0 cases; choose `\kdpultneed` 6–8 `\baselineskip`.
- **S6 (item 24):** reproduce flush paragraph after `\captionof` outside a group; with the group, indent 1.25 cm.
- **S7 (item 13):** render tab:content-lines with `\tabcolsep` 6, 3, 2, 1.2 pt to PNGs for Q3.
- **S8 (item 15):** «(2.1)» in display and `\eqref`.

Candidate sty block (verify in T1, use in T5):

```latex
\RequirePackage{amsmath}                    % amssymb removed (unicode-math covers it)
\RequirePackage{unicode-math}
\setmathfont{TeX Gyre Termes Math}
\setmathfont{Times New Roman}[range={up/{Latin,latin,num}}]
\setmathfont{Times New Roman Italic}[range={it/{Latin,latin}}]
\RequirePackage{icomma}                     % after unicode-math; drop it if S1 fails (math uses {,})
\setlist{nosep}                             % latex-lab enumitem emulation; no \RequirePackage{enumitem}
\RequirePackage{float}                      % [H] (Q2)
\setlength{\tabcolsep}{<Q3>}
\newcommand{\thd}[1]{\centering\arraybackslash\bfseries\hspace{0pt}#1}   % head cell; no \boldmath
\renewcommand*{\needspace}[1]{\kdpuneedspace{#1}}        % item 21: no -100 break point
\newcommand{\kdpultneed}{7\baselineskip}                 % S5 sets the value
\AddToHook{env/longtable/before}{\kdpuneedspace{\kdpultneed}}
\def\tagform@#1{\maketag@@@{(\ignorespaces#1\unskip\@@italiccorr)}}       % item 15
\newcommand{\kdpuaipending}[1]{\ifkdpufinal\PackageError{kdpu-master}%
  {#1 AI-use entries not approved by the author}{python scripts/logs/author_review.py status}\fi}
```

**T2: Style batch (main + author).** Ask §4.1 when T1 reports; record answers as the next free D.

**T3: Layout audit (agent `layout-audit`, sonnet/high; parallel with T1).** `scripts/thesis/layout_audit.py` + `scripts/tests/test_layout_audit.py` (synthetic PDFs via PyMuPDF). Checks: **G** bottom gap > 6 lines unless the next page starts a structural part (> ⅓ page = error); **I** paragraph first line at the left margin (previous line short and ends a sentence; 14 pt; not caption, list item, code, «де» line, «Примітки»); **T1** «Продовж. табл. X» above «Таблиця X.» on the same page; **T2** continuation head with no body row; **F** float-only page. Tests first (one per check + negatives). Baseline → `docs/state/layout-audit-baseline.md`, must find §0.1–0.2 cases.

**T4: Locator tooling and proposals (agent `cite-locators`, opus/high; read-only on `my_thesis/`).** `scripts/lit/cite_locators.py` + test; proposals `docs/state/cite-locators.csv`.
- `scan`: every `\cite[post]{keys}` with its `% src: key#row`; classify postnote (annotation, section, page, legal part, box/table).
- `locate`: find the notes row's quote in the stored PDF (normalised, fuzzy ≥ 0.85); map PDF page → printed page (header/footer number, else meta.json `pages` offset, else PDF page marked «PDF»); high/low confidence; keys without PDF keep section titles; junger2017 «Box 3, п. n» and liao2020 «табл. 1» get the page added.
- `apply --csv`: approved rows only; annotation postnote → none; update notes.md «Сторінка»; keep `% src:`.
- Tests first. Low-confidence rows checked against page text. khajah2016, piech2015 wait for T8.

**T5: Style in the sty, and checks (agent `style-sty`, after T2).** Apply the verified block. Move the shared `\codefile` block into the sty with the whole body in `\begingroup…\endgroup`; delete it from app-code.tex l. 11–31 and app-explanations.tex l. 15–33. Update style-guide §4 and add a REG-49 departure note (D51). Tests first: C07 `expected` for a figure without `\centering`, a `\begin{table}` float, a non-Q2 figure placement, a head cell without `\thd`; new `test_kdpu_style.py` (LuaLaTeX fixture; skip if absent): no «Продовж. табл.» above its caption in the S5 loop, paragraph after `\codefile` indented 1.25 cm, tag «(1.1)», math letters in Times New Roman. The `\stub`-is-error flip and the C03 change land with T6a. Verify V1–V4 (T1 and I classes gone).

**T6: Generators (agent `gen-style`, opus/high; main regenerates).**
- **T6a first (needs Q4).** AI-use texts print no `\stub`, no human_review breakdown, no pending counts; all approved → Q4 wording, else omit the approval sentence and emit `\kdpuaipending{n}` (main adds the macro and flips `\stub` to an error in the same commit). ai_use_intro drops «(підрозділ~\ref{sec:3-2})». R1-023: map kinds delphi-inputs, delphi-revisions, notes, text-edit. Tests first (replace stub tests at test_gen_appendices.py l. 440–511).
- **T6b.** `\thd` head cells; floats → longtables with `\tablecontinued` heads (report_tables `table()`, report_app ta-proposals, four sim_output tables, gen_test_summary); figures `[H]` + `\centering`; drop local `\tabcolsep`; ta-hashes without the commit column and «коміти» (item 17); R1-033 if in sim_output.py. Update tests first.
- **Main after T6b:** regenerate everything (gen_appendices, report_tables, report_app `--key`, simulate_learners, gen_test_summary, gen_macros); V6; run-log entry «Reporting tooling: format-only changes (D51)»; V1–V5; commit.

**T7: Hand-written tables and figures (agent `table-style`, sonnet/high).** `scripts/thesis/table_style.py` + test; chapters/** and appendices/** blocks only. `table` float with `tabular` → longtable (caption + label in first head, head row repeated in `\endhead` with `\tablecontinued{n}`, notes after); `\thd` head cells (wrapping text in `\multicolumn`); drop local `\tabcolsep`; figures Q2 placement + `\centering`. Flag `\cline`/two-row heads, the И.7 worksheet, tables with no head row. Tests first incl. idempotence. Main reviews the dry-run diff, diffs `\newlabel` lines of main.aux, runs V2–V4.

**T8: Bibliography (agent `bib-r1`, opus/high; parallel from T0).** Item 20: DOIs for the 9 URL-only non-web entries (Crossref title search, metadata checked); every URL points to the work itself. R1-012 (arXiv year, stray comma), R1-035 (initials «O. Ye.»), R1-036 (article numbers as pages), R1-037 (NeurIPS and EDM versions; re-verify notes rows and pages), R1-038 (other ДСТУ issues). Never set CROSSREF_MAILTO, never send an e-mail address; record changes in `how_obtained`; `verify_bib.py --key …` per changed key. Verify C02 clean, no biber warnings.

**T9: Text revisions (after Gate R1 and T7's commit).**
- **T9a `writer-summaries` (opus/xhigh):** intro.tex, conclusions.tex, the three chapter conclusions, abstract-uk/en.tex. Item 6: paragraphs «\textbf{Мета дослідження}~– …», «\textbf{Завдання дослідження}:» + list, «\textbf{Об’єкт дослідження}~– …», «\textbf{Предмет дослідження}~– …». Item 7: «\textbf{Гіпотеза дослідження.}»; conclusions.tex:34, :41 «робоче припущення» → «гіпотеза». Item 8: delete the paragraph (supervisor clause per Gate R1). Item 4: drop section refs (keep «У кожному місці використання наведено покликання…» and the А, Б, В refs). Item 5 per Q1. R1-001, 002, 004, 005, 006, 008, 013, 014, 015, 017, 029, 040, summary parts of 041. Анотація and abstract one page each.
- **T9b `writer-ch3` (opus/high):** s3-1–s3-3, app-delphi.tex, app-delphi-results.tex, app-lessons.tex. Item 17: s3-2:29 without hash (R1-006 wording); К.6 lead-in refers to input hashes; DEV-09 row «зафіксовані до партії; хеш-суми~– у табл.~К.6». Item 7: s3-3:41. R1-003 (D52 real-model run, descriptive), 006, 011, 016 (s3-1 part), 024, 028, 042.
- **T9c `writer-ch12` (opus/high):** s1-1–s1-4, s2-1–s2-6, app-explanations, app-errors, app-publications, app-curriculum, app-artefacts, app-traceability. Item 14: NIST lists at s2-2:113 and s1-3:63 numbered (Q1). Item 5: other numbered lists. Item 24: blank line before s1-3:70 and app-artefacts:20. R1-007 (only with verified new sources), 009, 010, 016, 018–022, 025–027, 030–032, ch. 1–2 parts of 041. Regenerate printed examples with `scripts/examples/*` after R1 code-lane changes.
- **T9m (main, after T5 committed structure.py):** sections.yaml intro components → Мета/Завдання/Об’єкт/Предмет/Гіпотеза дослідження; drop «Внесок інших осіб»; invert FP-24 (warn on «робоче припущення»); add an FP failing on «коміт». C04 test first (count tasks after «Завдання дослідження», accept the old lead). Specs: thesis-framing §2, §3.5 (G1-2 superseded by D51), glossary, style-guide FP-24, `make_claims.py` if pre-registration wording changes → `check_claims.py`.
- Verify: word diffs, V2, V3 (C04, C13, C17), V4, `check_thesis_paths.py`. One commit per batch with item and register IDs.

**T10: Apply the locators (`cite-locators`, after T8 and T9).** `apply` file by file; re-verify rows whose sentence changed; check R1-043 (s1-1:12 «с. 1») and R1-034. Add the C02 rule (test first): «анотація»/«abstract» postnote; «розд.» postnote for a key with a stored PDF. Main spot-checks 10 random rows.

**T11: Layout QA (agent `layout-qa`, opus/high; main builds).** V2, `layout_audit.py --strict`; fix gaps > ¼ page by moving a figure after the next paragraph (never rewording); fix every I and T case; only the sty owner changes `\kdpultneed`. `page_map.py`, C12; widen budgets only for layout growth (note under the style D); tell the author the main-text total if > 77 pages. Render 15 sample pages and every baseline-flagged page.

**T12: Sittings, freeze and final build (main).** §4.3, then: regenerate (gen_test_summary, gen_macros, gen_appendices, `simulate_learners --check`, `analyze --track A --check`, report_tex, `report_tables --check`, `report_app --check --key …`); `build_thesis.py --final --validate` (exit 0, veraPDF 2b PASS, round trip OK); `check_thesis.py --mode final` (only C16 warns; C12 per D44/D48); `verify_all.py --e2e` + visual QA; V5; commit «Thesis: v1 final build (PDF/A)»; Gate M1: tag `v1-submittable`, push. After M1: Gate REPO (D45–D47).

## 4. Author decisions

### 4.1 Style batch (one AskUserQuestion after T1; attach S7 PNG paths)
1. **Numbered lists (item 5):** a) «1. Проаналізувати … .» everywhere (recommended); b) «1) проаналізувати …;» for fragment lists, «1.» for sentence lists. Both NIST lists become numbered (item 14).
2. **Figures in the text (item 18):** a) `[H]`, gaps fixed by moving the source after the next paragraph (recommended); b) `[htb]`. Tables become in-text longtables either way.
3. **Cell padding (item 13):** 1.2 pt (0.2×), 2 pt, 3 pt, or 6 pt; recommend the smallest with no text touching a rule in S7.
4. **AI-use statements without stubs (items 9, 22):** a) Вступ «… (записів~– N); усі записи автор перевірив і схвалив.»; appendix «Усі N записів журналу автор перевірив і схвалив (схвалення кожного запису разом із контрольною сумою SHA-256~– у файлі docs/logs/ai-use-approvals.jsonl).»; no human_review breakdown; until all approved the sentence is omitted and the final build and C14 fail (recommended); b) as a) plus the breakdown.

### 4.2 Gate R1 (`docs/reviews/register.csv`; two calls)
- **R1-001 + item 8:** «Особистий внесок здобувача»: (i) the split of work on the two articles; (ii) the author's own contribution to this thesis from the SUP-01 template clauses, confirmed or edited by the author; (iii) «Науковий керівник … консультував з питань змісту й методології дослідження» (ст. 8 ч. 5).
- **R1-006 + item 17:** a) «заздалегідь зафіксований протокол» everywhere (recommended), wording: «Протокол зафіксовано 27.11.2026, до запуску будь-якого учасника, а поправку A1~– 30.11.2026, до першого раунду; ці версії й хеш-суми SHA-256 входів кожного раунду оприлюднено в репозиторії \thesisrepo. Зовнішнього реєстру з незалежною позначкою часу немає, тож дати фіксації підтверджують лише записи автора.»; b) keep «попередня реєстрація», qualified «внутрішня, без зовнішнього реєстру»; c) a) + an archival Zenodo deposit now (DOI, not a pre-registration).
- **R1-002 + R1-014:** reword clause (б) «відхилятиме відповіді, усі посилання яких відсутні в пакеті доказів, а відповіді з частково непідтвердженими посиланнями позначатиме»; add one sentence: (а), (б) are software properties checked by tests and simulation; (в) is a judgement of the simulated panel. Alternative: tighten the guard in code.
- **R1-005, R1-007, R1-024:** per the register's recommendations.
- **R1-003:** per D52; confirm the scope of the real-model report.

### 4.3 AI-log sittings and the freeze
- The thesis never prints counts or stubs; C14 (final) and `\kdpuaipending` (final build) fail on any unapproved entry.
- **Sitting A (with Gate R1):** `author_review.py digest --out docs/reviews/ai-use-digest.md`; agent `ai-review-guide` (opus/high) writes `docs/reviews/ai-use-author-review-final.md` (per theme: what to check, PDF pages, diffs; themes: Delphi reporting tooling and checks; final-sections text and edits; bibliography, simulation and the public copy; hostile reviews and plans); one AskUserQuestion for ≤ 4 themes («Approve all», «Approve except …», «Show me … first», «Not approved: changes needed»); `author_review.py approve --package <P> … --basis "«<answer>», <date>"`.
- **Sitting B (after T11):** every line from T1–T11, same procedure.
- **Closing sitting = freeze** (next free D): log the last line «final regeneration and v1 build (scripted)» first; show `status`, approve the remaining k lines in one question; regenerate and build; any later content change adds a line and reopens the question.
- **Gate AD:** re-confirm the declaration date (D35: 30.11.2026, earlier than later AI use).

## 5. Risks
1. Page budgets (C12): run V4 every task; T11 widens budgets only for layout growth; анотація and abstract one page each.
2. unicode-math (glyphs, operator fonts, PDF/A): S1 with veraPDF and `\tracinglostchars=3`.
3. icomma conflicts: drop icomma; math already uses `{,}`.
4. `[H]` gaps: audit check G, move-only fixes, Q2 b fallback.
5. Longtable conversion (labels, notes, numbering): aux label diff, C07, C08, visual check.
6. Regeneration drift (AI-use counts, test counts, Delphi analysis byte-identical, run-log entries for tool changes).
7. Locator errors (integrity risk): accept only matched pages; low confidence keeps section title, flagged; spot-checks.
8. Shared files: structure.py (T5 then T9m); the sty (T5 then T6a); app-explanations.tex (T5, T7, T9c). Keep §2 order.
9. Item 8 vs ст. 8 ч. 5, item 15 vs REG-49: author decisions (D51 + Gate R1).
10. Usage limits: state file per agent, small commits, resume agents via SendMessage.
