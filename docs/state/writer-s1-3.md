# writer-s1-3 — state

Status: DONE (2026-11-29) — reported to main session

## Task
Write section 1.3 «Концепції пояснюваного штучного інтелекту та підходи до оцінювання пояснень»
(`my_thesis/chapters/ch1/s1-3.tex`, id s1-3) + TikZ figure `my_thesis/figures/tikz/faithfulness.tex`.
1170–1400 words, ≥15 unique cites; required keys: doshi-velez2017, lipton2018, miller2019, wachter2018,
rudin2019, barredoarrieta2020, jacovi2020, turpin2023, liao2020, lim2009, phillips2021, hoffman2023
(D25: why/why-not list → lim2009a; NIST principles official wording phillips2021 pp. 2–3).
Labels: sec:1-3, tab:xai-taxonomy, tab:xai-evaluation, fig:faithfulness. Task 3; claims C1, C5.
Ownership: only s1-3.tex, figures/tikz/faithfulness.tex, this file, AI-use log line. No git writes.

## Done
- state file created
- read: style-guide (all), glossary (all), sections.yaml s1-3 + global FP list, framing §3.2–3.8,
  xai-design §1–3, §8–9, §11, decisions D25, claims ledger C1/C5, all 18 xai-core notes.
- all 18 xai-core keys are verified:true and present in bib/xai-core.bib.

## Findings (costly to rediscover)
- TikZ is NOT loaded in the preamble (kdpu-master.sty / main.tex; owned by main session).
  Plan: write figure in TikZ, include from s1-3 behind `\ifdefined\tikzpicture` guard (else \stub),
  verify by building a scratchpad copy with `\RequirePackage{tikz}` added; report to main.
- Tables: grid style (`|p{}|` + \hline) like generated/sim_tables.tex; table text 12 pt (class).
- miller2019: section locators only (arXiv v3; VoR not read). lipton2018: named-section locators (HTML VoR).
  rudin2019, barredoarrieta2020, liao2020, lim2009(a), turpin2023, nauta2023: section locators (no pages).
- lipton1990: abstract-only → do NOT cite. fact/foil terms via miller2019 розд. 2.3 (row 6), passive wording.
- hoffman2023 swaps contrastive/counterfactual → do not use it for that distinction.
- agarwal2024#5: counter-position (education: plausibility > faithfulness) → cite honestly, author's reasoning on decisions about the pupil.
- `% src:` check not yet implemented in check_thesis (C02), but follow style guide §9 anyway.

- Advisor (2026-11-28) applied: guard = `\IfPackageLoadedTF{tikz}{\input{figures/tikz/faithfulness}}{\stub{...}}`
  inside a figure env that always has \caption+\label; TikZ library-free. `build/tikz.sty` does NOT exist
  (false reading of a grep). `% src:` comments need a SPACE before `%` (else sentences glue).
  FP-14 regex has no word boundary: never «вірн… пояснен… LLM/тьютор/великих мовних моделей» (also «невірність пояснень LLM»);
  write «вірність самопояснень». lim2009 rows 7, 9 only (no row-6 numbers). Synthesis criteria unnumbered, no RQ ids.
- 2026-11-29: resumed after usage reset (main checkpoint 3cd18e8; my files unchanged).

## Outline (planned)
Intro (link to 1.2, task 3) →
\subsection Основні поняття та типи пояснень: explainability/interpretability; intrinsic/post-hoc; local/global;
  contrastive/counterfactual; question-driven (lim2009a list, lim2009 demand, liao2020 bank) → tab:xai-taxonomy
\subsection Вірність і правдоподібність пояснень: jacovi2020; lipton2018; phillips2021#8; LLM self-explanations
  (turpin2023, madsen2024, agarwal2024) → fig:faithfulness
\subsection Принципи та рівні оцінювання пояснень: NIST 4 principles (translated, pp. 2–3), doshi-velez levels,
  hoffman measures, nauta Co-12 → tab:xai-evaluation
Synthesis: criteria for ITS 7–9 picked up in Ch. 2 (author's reasoning, no system claims).

## Progress 2026-11-29
- DRAFTED my_thesis/chapters/ch1/s1-3.tex (4 titled пункти, 2 tables, figure via IfPackageLoadedTF guard).
- DRAFTED my_thesis/figures/tikz/faithfulness.tex (library-free TikZ).
- Build 1 OK (42 pp, no undefined refs). check_thesis s1-3: 0 fail; warn: C03 stub (tikz guard), C06 12× «decimal point» = false positives on «розд.~2.1» locators + «Claude~1.0»; C10 16 unknown words.
- Draft 1 too long: prose 1709 words, tables 299, section spans ~8 pp (budget 5–6). REWRITING compressed (target prose ~1300, tables ~230).
- Draft 2 written: prose 1289 words, tables 256, caption 13; 16 unique cites (all 12 required + lim2009a, madsen2024, nauta2023, agarwal2024). Build 2 OK.
- Scratch build with tikz (scratchpad/tz, kdpu-master.sty + \RequirePackage{tikz}): figure renders, no errors; hyphenation in nodes disabled via execute at begin node={\hyphenpenalty=10000\relax}. Section spans p. 15 (top, after 1.2 stub) to p. 21 (~6.5 pp with figure; ~6 pp without).
- Accuracy fixes applied after sentence-by-sentence check (lim2009#9 'may even be detrimental', turpin#5 'явно', nauta locator, Barredo 'поширеним').
- Final build OK (41 pp). check_thesis --section s1-3 draft: 0 fail. Full check (report to scratchpad): C12 does not flag s1-3 (≈6 pp from labels; ~7 with real TikZ figure). Glue check: no glued sentences (PyMuPDF '].A.' is an extraction artefact, spaces visible).
- Audit table below.
- 2026-11-29 (2nd reset): resumed; checkpoint 098c5b6 contains my files unchanged. Advisor final check done. Final counts: prose 1293 words, tables 256, caption 13; 16 unique cites. AI-use log line appended (docs/logs/ai-use/writer-s1-3.jsonl, kind text, review pending). DONE.
- Hand-over items for main: add \RequirePackage{tikz} to kdpu-master.sty (tested after needspace); C06 DECIMAL_CONTEXT needs «розд.» and version context («Claude~1.0»); abbreviations XAI, LLM, ІНС, NIST; spell whitelist: англ, апостеріорно, валідовано, контрфактична, контрфактичне, напр, пояснюваність, самопояснення, самопояснень, табл, ін, інтерпретованості, інтерпретованість; miller2019 locators from arXiv v3 (check vs VoR); NIST quotes in own translation (Q-5); glossary §12.4 renderings now fixed in text; audit table below seeds docs/reviews/author-verification-s1-3.md (not written: outside ownership).

## Next steps
1. advisor check of plan; 2. draft s1-3.tex; 3. faithfulness.tex; 4. build + check; 5. scratch build with tikz;
6. word count; 7. cite→notes audit table here; 8. AI log; 9. DONE

## Cite → notes audit (s1-3.tex line: `% src:` rows; each sentence re-read against the row's claim, locator = row «Сторінка»)
| Line | Rows | Locator(s) in \cite | Note |
|---|---|---|---|
| 9 | doshi-velez2017#3; lipton2018#1 | с. 1; розд. «Introduction» | ok |
| 10 | barredoarrieta2020#1, #2, #3 | розд. 2.1 | ok |
| 11 | barredoarrieta2020#4; doshi-velez2017#1; miller2019#12; nauta2023#10 | розд. 2.1; с. 2; розд. 2.1.5; розд. 1.1 | ok |
| 12 | barredoarrieta2020#9, #8 | розд. 2.2 | ok (adopted definition) |
| 14 | barredoarrieta2020#10; lipton2018#3 | розд. 2.5; розд. «The Transparency Notion…» | «прозорі моделі» rendered as «інтерпретовані за побудовою» (glossary clash avoided) |
| 15 | rudin2019#1, #3, #4 | розд. 1, 2 | «рішення з високими ставками» from the paper title |
| 16 | jacovi2020#8 | с. 4200 | ok; line 17 = author's inference (no cite) |
| 19 | doshi-velez2017#12 | с. 7 | ok |
| 20 | miller2019#1, #5, #6, #7, #8 | розд. 1.2, 2.3; 2.6.2 | foil via miller only (lipton1990 not cited) |
| 21 | wachter2018#1, #5, #9 | с. 848; с. 843, 845 | ok |
| 24 | lim2009a#1, #3 | розд. «Intelligibility»; анотація | population «дорослі» from notes header |
| 25 | lim2009#7, #9 | розд. «Discussion», «Design Recommendations» | no row-6 numbers |
| 26 | liao2020#2, #9, #8 | табл. 1; «Conclusion»; «Why, Why not–local prediction» | ok |
| 33–38 | table tab:xai-taxonomy rows | as rows | ok |
| 43–45 | jacovi2020#1, #3–#6; lipton2018#8; miller2019#13 | с. 4199, 4198, 4200; «Text explanations»; 2.1.5 | ok |
| 47–50 | madsen2024#2, #3; turpin2023#1–#5, #9 | с. 295; анотація; розд. 2; розд. 6 | models GPT-3.5/Claude 1.0 from row 3 |
| 51–52 | agarwal2024#5; wachter2018#9 | с. 6; с. 843 | counter-position + author's reasoning (marked «На думку автора») |
| 54, 59 | rudin2019#1; jacovi2020#1, #3; turpin2023#6 | розд. 1; с. 4199; розд. 1 | fig paragraph + caption |
| 66–69 | phillips2021#1–#4 | с. 2; с. 3 ×3 | own translation, marked «(переклад наш – О. Х.)» |
| 71–72 | phillips2021#7, #8, #10 | с. 4; с. 4; с. 5 | «відповідає вимозі вірності» marked as author's view |
| 74–77 | doshi-velez2017#4, #9, #11; hoffman2023#1, #4; nauta2023#1, #2, #5 | с. 2; с. 5; с. 9; с. 1, 3; анотація; розд. 2.3 | ok |
| 84–89 | table tab:xai-evaluation rows | as rows | ok |
| 94 | hoffman2023#9 | с. 2 | synthesis list = author's reasoning, no cites |
