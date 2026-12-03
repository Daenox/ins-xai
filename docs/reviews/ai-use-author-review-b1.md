# AI-use log: review guide for the 17 finished code and tooling entries (Sitting B1, 2026-12-02)

Prepared by the main session (claude-opus-5-5, xhigh) for Харченко О. Є., at the author's request of 2026-12-02
(«17 now, 14 after T9»). The guide only helps you check the entries; it approves nothing. Approvals are recorded only
by the main session, only from your own answers, with
`python scripts/logs/author_review.py approve --package <ID> | --entry <ID> … --basis "«<your answer>», <date>"`.

**State when written:** 342 entries in the log, 311 approved, **31 open**
(`PYTHONUTF8=1 python scripts/logs/author_review.py status`). This guide covers the **17** finished code, tooling and
record entries (§1–§4). The other **14** are thesis text that tasks T9b/T9c will still change; they wait until T9 is
done (§5).

**What an approval means** (as in Sitting A): the log line says correctly what the AI produced and from which inputs;
you checked the artefact as described below; you take responsibility for it as it is used in the thesis (KDPU AI
policy п. 1.7, 6.6). An approval is tied to the sha256 of the log line, not to the current file: a later change gets
its own new line, so this approval stays valid.

**Verdicts:** **Ready** — nothing open; **Your look at …** — one point only you can judge (you may still approve).

---

## 1. Thesis layout and checks (5 entries)

| Entry | What the AI produced | How it was verified | Verdict |
|---|---|---|---|
| `style-sty:1` (analysis, opus/high) | TeX experiments S1–S8 on scratch copies (`docs/state/style-sty.md`): maths font, list spacing, figure placement, bold centred table heads `\thd`, the fix for «Продовж. табл.» printed above the caption (item 21), indent after code listings (item 24), formula number «(2.1)» (item 15). Its results were the options you chose in D56/D57. No thesis file changed. | Each experiment compiled and read back from the PDF text layer. | Ready |
| `style-sty:2` (code, opus/high) | `my_thesis/kdpu-master.sty`: Times New Roman in formulas (unicode-math), no space around list items, `[htb]` figures, cell padding 2 pt (D57), `\thd`, space reserved before every long table, «(2.1)» without a dot, `\codefile` moved into the style file, `\kdpuaipending`. New format check C07 (figure without `\centering`, table floats, other placements, head cells without `\thd`). | 13 checker tests written first; a new LuaLaTeX test compiles the real style file (54 cases of a table starting near a page bottom: 0 bad); thesis build 220 pp. with 0 problems. Layout audit before → after: bottom gaps 2 errors/6 warnings → 1/3; unindented paragraphs 13/52 → 2/8; «Продовж.» above the caption 2 → 0; head without a body row 2 → 0. | **Your look at** the formula numbers: «(2.1)» departs from the regulation's example «(3.1.)» (REG-49). This was your instruction (item 15), recorded in D51 and as a note under REG-49. |
| `layout-audit:1` (code, sonnet/high) | `scripts/thesis/layout_audit.py`: reads the PDF and finds large gaps at a page bottom, paragraphs without an indent, misplaced continuation heads and pages with only floats. Baseline in `docs/state/layout-audit-baseline.md`. A read-only tool: no thesis file changed. | 29 tests on synthetic PDFs; it found the cases you reported (pp. 125, 129 of the old build). | Ready |
| `table-style:1` (code, sonnet/high) | Phase 1 only: `scripts/thesis/table_style.py` converts hand-written tables to in-text long tables in the D51 form. Dry run on a copy: 55 tables in 20 files; 3 left for conversion by hand (`tab:xai-taxonomy`, `tab:guards`, the И.7 worksheet). **No thesis file changed yet**; phase 2, the real conversion, will get its own log line. | 43 tests, including running it twice with no further change. | Ready |
| `gen-style:1` (code, opus/high) | The five generators of the generated tables and texts: bold centred heads, in-text long tables with «Продовж. табл. …» on the next page, notes after the table, `[htb]` figures; AI-use texts without the «[ЗАГЛУШКА]» box and without counts (your D54 wording once everything is approved); the hash table without the commit column (item 17); the sensitivity table lists the two invalid parameter values (R1-033). | Tests written first (126 → 138 in its files); full suite 1456 passed; the simulation re-run with the same seed gave byte-identical results; Delphi analysis files unchanged; recorded in the run log as A-38. | **Your look at** two new Ukrainian wordings (below). |

**Wordings to read for `gen-style:1`:**

1. Four new rows of the AI-use table (appendix with the AI-use declaration, `app:ai-use`; R1-023), as «what — stage — type of use»:
   - delphi-inputs: «вхідні матеріали раундів симульованої експертизи (пакети, інструменти, запити)» — «симульована експертиза (метод дослідження)» — «генерування»;
   - delphi-revisions: «зміни специфікацій і пакетів за відгуками симульованої панелі» — «симульована експертиза (метод дослідження)» — «редагування»;
   - notes: «нотатки до джерел і покликання в тексті» — «опрацювання літератури» — «генерування»;
   - text-edit: «скорочення й редагування тексту роботи» — «написання тексту» — «редагування».
2. Table `tab:sim-sensitivity` (section 2.6 / its appendix): the values P(L₀) = 0,10 and P(T) = 0,20 are printed
   «(недопустиме: $P(L_0) \le L^{*}$)», with the note «Примітка. Недопустиме значення порушує обмеження моделі, які
   застосунок перевіряє під час запуску (за $P(L_0) \le L^{*}$ неправильна відповідь могла б підвищити оцінку), тому
   для нього $k(P(L_0))$ і початок смуги не обчислено.» The P(T) row names P(L₀) because L* grows with P(T): at
   P(T) = 0,20 the default P(L₀) falls below L*. The rule is the app's own check C-4 (`Project/student_model.py`).

## 2. Bibliography and citation page numbers (3 entries)

| Entry | What the AI produced | How it was verified | Verdict |
|---|---|---|---|
| `bib-r1:1` (literature, opus/high) | The published versions of khajah2016 (EDM 2016) and piech2015 (NeurIPS 2015) stored, with the arXiv preprints kept as `preprint-arxiv.pdf`; `meta.json` of 9 keys corrected (R1-012, R1-035–R1-038); 21 keys re-verified. | `verify_bib` log `docs/logs/verify_bib-2026-12-02.json`; recorded in D58 (2). | **Your look at** piech2015 pages 505–513: they come from OpenAlex and Semantic Scholar only; the NeurIPS proceedings page gives no page numbers. Keep them, or drop the pages from the entry. Also in D58: kobylnyk2022 sorts under «П» (sort-only title «Пайтон …»; the printed title is unchanged); linstone2002 lists Linstone and Turoff as editors; 9 web-only entries stay without DOI (no DOI matches the stored work). |
| `bib-r1:2` (code, opus/high) | `scripts/lit/make_bib.py`: arXiv papers as `@misc`, editors, sort names and titles, place, page totals, issue ranges, initials of Ukrainian digraphs («O. Ye.»). | 8 new tests (26 in the file); C02 clean; no biber warnings in the build. | Ready |
| `cite-locators:1` (code, opus/high) | `scripts/lit/cite_locators.py` and 158 proposals in `docs/state/cite-locators.csv` for page numbers in citations (items 2, 3): 91 keep, 44 approved, 18 for the accepted-manuscript copies (they keep «розд. …», your answer in D57), 5 skipped. **Nothing applied to the thesis yet**: task T10 applies them, and that change gets its own log line. | 22 tests; low-confidence rows checked against the page text. | Ready |

## 3. Real Gemini runs and tutor guard fixes (6 entries)

All runs used **synthetic pupils** sending 24 fixed messages on 3 tasks (`scripts/llm/real_tutor_run.py`); no real pupil
took part. The raw Gemini replies are data stored in `materials/data/llm-samples/` (summary: its `README.md`); the thesis
quotes only counts (macros `\LlmRun…`, `\LlmReplay…`) and selected replies.

| Entry | What the AI produced | Verdict |
|---|---|---|
| `llm-real-run:1` (Gemini replies, gemini-3.5-flash-lite) | Run 1: 24 replies, 19 shown, 5 API errors (quota or service unavailable), 0 replaced. It exposed two gaps in the server checks: code without a fence was not counted (F-A); line ids `code:L2` reached the pupil unchecked (F-B). | Ready |
| `llm-real-run:2` (code, opus/high) | Live tests that run only on request (`INS_LIVE_LLM=1`; normal tests never call the network), the run script, its summary, the `\LlmRun…` macros. | Ready |
| `llm-real-run:3` (code, opus/high) | Fixes F-A and F-B (D55) in `Project/guards.py`, `explain.py`, `ai_tutor.py`: unfenced code lines are counted; line ids are checked and shown to the pupil as «рядок N». Specs updated. Tests first. | Ready |
| `llm-real-run:4` (Gemini replies) | Run 2 after the fixes: 24 replies, 22 shown, 1 labelled (an evidence id `hint:4` that is not in the packet), 1 replaced (the model declared hint level 4 where 3 was allowed), 0 API errors; no reference solution, hidden output or personal data leaked. It exposed gap F-C: a whole program on one line joined by «;» inside prose (line 45). | **Your look at** two points (below). |
| `llm-real-run:5` (code, opus/high) | Fix F-C (D58): such one-line programs in prose now count as code. Offline replay of both runs through the final checks: run 1 — 1 reply now blocked (line 44), run 2 — 1 now blocked (line 45), no other reply changed. | Ready |
| `main:96` (code, main session) | `scripts/thesis/gen_macros.py`: the macros for run 1 and the replay (`\LlmFirstRun…`, `\LlmReplay…`); updated line pointers in `docs/specs/delphi-thesis-statements.csv` after the guard fixes moved code lines. | Ready |

Verification: app tests 534 passed, 6 skipped (live tests skipped); replay is deterministic; macro tests 18 passed;
keys never printed or committed (key scan 0 hits on every commit).

**Points for your look (`llm-real-run:4`):**

1. The model declares its own hint level (R1-027): the server compares the declared level with the allowed one and
   runs the solution guard, but it does not judge how much a reply actually reveals. The thesis states this limit.
2. Run 2, line 31 reads awkwardly: «рядку коду рядок 2» (the F-B rewrite of `code:L2` inside the model's own words).
   Cosmetic; it can be fixed in the app later or left as observed.

## 4. Records and the Sitting A guide (3 entries)

| Entry | What the AI produced | Verdict |
|---|---|---|
| `main:94` (text-edit, main session; commit 663a293) | Your items 1, 10, 19, 20, 23: specialty «А4.09 Середня освіта» (`front/thesisdata.tex`); «з них основного тексту» (Вступ); sentence-case titles of kobylnyk2022 and semenikhina2018; the KDPU AI regulation URL you gave, with the access date; Ж.4 heading without «(описово)». | Ready |
| `main:95` (docs, main session; commit dcb9eb1) | Decisions D51–D58 in `docs/logs/decisions.md`: your answers to Gate R1, the style batch, cell padding and the accepted-manuscript page numbers, plus the agents' results. Read D51–D58 to confirm they record your answers correctly. | Ready |
| `ai-review-guide:1` (review, opus/high) | The Sitting A guide `docs/reviews/ai-use-author-review-final.md` and the digest `docs/reviews/ai-use-digest.md`; you used them in Sitting A. | Ready |

## 5. Waiting until T9 is done (14 text entries)

Thesis text that the chapter edits T9b (chapter 3 and its appendices) and T9c (chapters 1–2 and their appendices) will
still change, plus the Вступ / ВИСНОВКИ / abstracts packages held in Sitting A: `main:84`, `main:86`, `main:87`,
`main:89`, `main:90`, `main:91`, `editor-ch2-final:1`, `writer-abstracts:1`, `writer-app-delphi:1`,
`writer-ch3-concl:1`, `writer-ch3-fixes:1`, `writer-conclusions:1`, `writer-s3-3:1`, `writer-summaries:1`. They will be
reviewed together with the T9 lines, on the text in its final form.

## 6. Coverage

17 entries in §1–§4 + 14 in §5 = 31 = all open entries at the time of writing. Entries logged after this guide (this
session's main lines, T7 phase 2, T9, T10, T11) come in the next sitting.
