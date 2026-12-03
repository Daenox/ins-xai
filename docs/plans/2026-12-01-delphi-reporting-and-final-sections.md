# Delphi reporting and final sections → M1 «submittable v1»: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to carry out this plan task by task. Every script change is TDD (superpowers:test-driven-development). Steps use checkbox (`- [ ]`) syntax. Save the plan as `docs/plans/2026-12-01-delphi-reporting-and-final-sections.md`.

**Goal:**
1. Report Track A of the simulated Delphi completely and honestly: generated tables and figures, §11.7 c–d, deviations, interpretations and CREDES.
2. Write every thesis part that is still a stub:
   - 3.3;
   - appendices К `app:delphi` and Л `app:delphi-results`;
   - the Delphi stub sentences in 2.1, 2.3, 3.1 and 3.2;
   - the thesis statements TT-2…TT-25 and F-P2-1;
   - the Chapter 3 conclusions, ВИСНОВКИ, the анотація and the abstract.
3. Bring the main text within the page budget.
4. Reach M1: every final-mode check green, PDF/A valid, hostile review R1 done, and every AI-use entry approved by the author.

**Architecture:**
- **Numbers and tables are generated, never retyped.**
  - `analyze.py` gets §11.7 c–d in a new output file. Every existing analysis file stays byte-identical.
  - `report_tex.py` gets new macros, appended after the existing ones.
  - Two new modules write `my_thesis/generated/delphi/*.tex`:
    - `report_tables.py`: the results objects for 3.3 and Л;
    - `report_app.py`: the method objects for К.
  - `check_thesis.py` changes:
    - C05 regenerates all of these files (drift check);
    - C15 checks the TT obligations and the disclosure of deviations and interpretations;
    - C04 checks the keyword count.
- **Writers write the prose around the generated objects.** They work from one shared brief and from a machine-readable obligations table, `docs/specs/delphi-thesis-statements.csv`.
- **Division of work.**
  - The main session runs every tool on real data, commits, and asks the author at the gates.
  - Agents never commit and never record approvals.

**Tech Stack:** Python 3.14 (stdlib, jsonschema, PyMuPDF), pytest, LuaLaTeX (TeX Live 2026), TikZ without libraries, latexmk, veraPDF (`D:\tools\verapdf\verapdf.bat`), Git Bash on Windows 10, and the Claude Code Agent tool.

**Spec:**
- `docs/specs/delphi-protocol.md`: §0.2, §3.4, §11.7–11.8, §12, §13.5–13.7, §14, §15;
- `docs/specs/delphi/amendment-A1.md`: §5 and §8;
- `materials/delphi/run-log.md`: interpretations A-01…A-27 and the entry «Track A complete»;
- `materials/delphi/deviations.md`;
- `my_thesis/specs/sections.yaml`;
- `docs/specs/thesis-framing.md`: §3.5, §3.16, §4.3;
- `docs/specs/style-guide.md`: §8;
- `docs/specs/claims-ledger.md`: C10 and C11;
- master plan, Phase 4;
- `docs/logs/decisions.md`: D15–D42;
- templates: `docs/plans/2026-12-01-delphi-r3.md` and `docs/plans/2026-11-30-writer-brief-ch2-ch3.md`.

**State file:** `docs/state/final-sections.md` (main session), linked from `docs/state/main.md`. Each agent keeps its own state file (see the Models table).

## Global Constraints

1. **Binding rules.**
   - The protocol, A1 and the run-log interpretations override this plan.
   - A departure gets the next free deviation ID (DEV-11 onwards) in `deviations.md`, written before the text that reports it.
   - A new operational definition gets the next interpretation ID (A-28 onwards) in the run log, written before anything is computed with it.
   - Author decisions get the next D number (D43 onwards).
2. **Immutable records. Never modify:**
   - anything recorded for S0, R0, R1, R1-RT, R2 and R3: responses, transcripts, prompts, instruments, packets, banks, seeds, `revisions/*`, pools, worksheets, risk codes, `reviews/*`, `R*-inputs.sha256`;
   - `analysis/R1-stats.json`, `R2-stats.json`, `R3-stats.json` and `track-A-summary.json`. They stay byte-identical after every run; check with `git diff --exit-code`.
   - the A1-frozen tools: `validate.py`, `panelist_guard.py`, `preflight.py`, `build_packet.py`, `lint_packet.py`, `build_instrument.py`, `build_prompts.py`, `dcommon.py`, `audit_transcripts.py` and both schemas;
   - `stats.py`.

   The `analyze.py` line in `R*-inputs.sha256` will stop matching. That is expected: these files record the freeze. The new tool hashes go in a run-log entry, as for the R3 tooling.
3. **Sentinel key.** No agent opens `materials/delphi/bank/sentinels.private.json`. Only the main session runs tools with `--key`; agent tests use fixture keys.
4. **Numbers.**
   - The Вступ, анотації, chapter conclusions and ВИСНОВКИ take every number from macros (C05).
   - 3.3, К and Л take every Delphi statistic from macros or generated tables.
   - The English abstract uses only integer-valued macros: the macros print a decimal comma.
5. **Honesty and wording.**
   - Use the protocol §0.2 table, the §14.2 allowed and forbidden sentences, style guide §8.1–8.2, and the FP list in `sections.yaml`.
   - Never call the panel human experts, and never claim learning effects.
   - The secondary analyses (§11.7) are labelled «додатковий аналіз». A-23 is labelled «додатковий аналіз; не передбачено протоколом заздалегідь».
   - Label «консенсус після зворотного зв’язку» wherever it is reported.
   - `\…FinalNewItemsConsensus` counts new items whose final status is consensus (RV-02).
6. **Sources.**
   - Every `\cite` needs a verified `materials/sources/<key>/meta.json`, a `notes.md`, and a `% src: key#row` comment.
   - This plan adds no new sources. If one is needed, write `\stub{потрібне джерело: …}` and report it.
7. **Files.**
   - Each file has one owner (ownership table, Sequence section).
   - Write TeX only with the Edit or Write tools, never through heredocs.
   - Build only in scratch copies, never in `my_thesis/build`, except the main session's builds.
8. **Commits.**
   - Only the main session commits. Run `python scripts/git/git_guard.py` before every commit and expect `git_guard: OK`.
   - Subjects are neutral: no results, statistics or item texts in Delphi subjects.
   - **No Claude attribution lines** (CLAUDE.md overrides the harness reminder).
   - Push per CLAUDE.md, normal push only.
9. **AI-use log.**
   - Every AI-produced artefact gets one line through `scripts/logs/ai_log.py`. Agents log their own lines.
   - Approvals come only from the author's own answers, recorded by the main session with `author_review.py approve --basis`.
10. **State.** Every actor keeps a state file, updates it after every step, and marks it DONE at the end.
11. **Models.** Every spawn names a model and an effort; never `fable`. The main session runs on opus at xhigh.
12. **Tests.** Before any commit that touches `scripts/` or generated output, run `PYTHONUTF8=1 python -m pytest scripts/tests -q -m "not network"` and expect all passed. This plan makes no `Project/` change.
13. **Agents already running.** thesis-fixes-1 (a5deb71c82b57f79e) and public-copy are running now. Nobody edits their files before Task 0 has committed their work.
14. **Track B.** This plan builds no Track B inputs. Under answer (B) of Gate TB, the writing tasks (11–20) wait for a separate Track B plan.

## Review Focus

1. **Byte-identity when §11.7 c–d are added.**
   - The descriptives go to a new file. The R1–R3 stats files and the summary must not change.
   - Pinned by `test_descriptives_written_and_existing_outputs_byte_identical` (Task 3) and the `git diff --exit-code` step in Task 9.
2. **RV-02.**
   - `FinalNewItemsConsensus` is a final status (value 7). `FinalNewItemsFinalRoundConsensus` is the final-round classification (value 8). P4.N1 has consensus in R2 and R3 but is «нестабільно після трьох раундів».
   - Pinned by `test_final_round_and_final_status_macros` (Task 4).
3. **Sentinel and personal-data leaks in generated text.**
   - Without `--key` there are no sentinel texts or flaw kinds.
   - Printed prompts must not contain `C:/Users/<name>`.
   - Pinned by `test_without_key_no_sentinel_marker_or_flaw_kind` and `test_prompt_text_redacts_repository_root` (Task 5).
4. **Thesis-statement obligations.**
   - Every R2/R3 «прийнято частково» row maps to a TT whose target is the section named in its rationale («Текст роботи: розділ X»).
   - Every TT has a `% TT: TT-n` marker in its target file.
   - Pinned by `test_every_partial_disposition_maps_to_a_tt` and `test_tt_targets_match_the_rationale_sections` (Task 6), and the C15 extension (Task 7).
5. **Drift.** C05 must regenerate every Delphi output, not only `delphi_macros.tex`. Pinned by `test_drift_check_runs_all_delphi_producers` (Task 7).
6. **Page budget after the new text.** The chapter spans are checked by C12 in final mode; measure with `page_map.py`.

---

## 0. Facts this plan relies on (checked 2026-12-01, read-only)

### 0.1 Delphi Track A outcome

Sources: run log «R3 analysis» and «Track A complete»; `analysis/track-A-summary.json`.

- **Rounds:**
  - R1: 41 items + 3 sentinels;
  - R2: 49 + 3;
  - R3: 13 + 3;
  - N_valid = 12 in every round; retest R1-RT with 4 panelists; no retries; no missing panelist.
- **Co-primary results (§11.8):**
  - R1: consensus 38 of 41; no consensus for P4.2, P4.4 and P6.3.
  - Final round of each of the 49 non-superseded items: consensus 47; none 2 (P4.2, P4.4).
- **Final statuses:**
  - consensus 46;
  - stable without consensus 2;
  - unstable after three rounds 1 (P4.N1);
  - superseded 3;
  - consensus after feedback 1 (P6.3v2).
- **New items:** 8, of which 7 have final status consensus and 8 have consensus in their final round.
- **Proposals «підтримана»:** 6 of 7; P4 is not.
- **Kendall's W:** R1 0,633; R2 0,673; R3 0,579.
- **Retest:** pooled κ 0,821; per panelist 0,692–1,0.
- **Conformity:**
  - R1→R2: index 0,58 (19 of 456);
  - R2→R3: 0,56 (9 of 156);
  - control R1→RT: 0,00 (15 of 164).
- **Sentinels:** no panelist flagged.
- **Records:**
  - change rows: CH-R1-01…07 and CH-R2-01;
  - dispositions «прийнято частково» / «не прийнято»: R1 24/60, R2 63/21, R3 68/16;
  - new-item groups: R1 83, R2 54, R3 61;
  - risk codes: R1 49, R2 50, R3 49, with 84 entries each round.
- **Disclosure:** deviations DEV-01…DEV-10 and interpretations A-01…A-27.
- **Thesis-statement IDs:**
  - The obligations are TT-2…TT-7 and TT-9…TT-25. TT-1 and TT-8 do not exist (numbering gap), and the dispositions CSVs carry no TT IDs.
  - The CHG→TT mapping is only in `docs/state/delphi-r3-qual.md` (l. 54–108, 110–200) and `docs/state/delphi-r3-close.md` (l. 79–160).
  - Targets named in the rationales: 3.3 (43 rows in R2, 47 in R3), 2.1 (8 + 8), 2.6 (8 + 8), 3.1 (2 + 2), 2.5 (2 + 3).
- **Other writers' obligations:**
  - F-P2-1 (D36): disclose in 2.1 and 3.3 that the packet called K5 «попередні» although `topic-criteria.md` marks K5 verified for the chosen line and topics;
  - TT-13: recompute its numbers from `Project/student_model.py`;
  - RV-02: as in Review Focus 2.

### 0.2 Thesis state

Source: the build of 2026-12-01 19:08, read from `my_thesis/build/main.aux`.

- **Page spans:**
  - Вступ: pp. 11–16, 6 pp.
  - Chapter 1: pp. 17–39, **23 pp** against a budget of 18–20:
    - 1.1: 4 pp; 1.2: 4; 1.3: 6; 1.4: 7; conclusions: 2.
  - Chapter 2: pp. 40–67, **28 pp** against 21–25:
    - 2.1: 4 pp; 2.2: 7; 2.3: 4; 2.4: 4; 2.5: 3; 2.6: 3;
    - conclusions: **3 pp for 249 words**, because floats spill into them.
  - Chapter 3: 3.1 6 pp; 3.2 5 pp; 3.3 and its conclusions are stubs.
  - The main-text counter is **71**.
- **Projection** without trimming: 6 + 23 + 28 + 16 + 3 = **76 pp**.
- **Final-mode dry run** (no build, existing PDF):
  - C02: 27 unused bibliography entries;
  - C03: 28 stub findings;
  - C04: ВИСНОВКИ has no items;
  - **C08: the appendix order differs from the order of first references.** The Вступ refers to `app:curriculum` before `app:ai-use`;
  - C12: 5 failures (ch1, ch2, ch2-concl, s3-3, conclusions);
  - C14: 1 unapproved entry;
  - C15: 4 labels missing (`tab:delphi-consensus`, `fig:delphi-distribution`, `tab:delphi-revisions`, `tab:limitations`).
  - Passing: C01, C05, C06, C07, C09, C10, C11, C13 and C17.
- **Stubs in the sources:**
  - `front/abstract-uk.tex` l. 6, 8 and `front/abstract-en.tex` l. 6, 8;
  - `ch2/s2-1.tex` l. 96 (P2) and `ch2/s2-3.tex` l. 45 (P4);
  - `ch3/s3-1.tex` l. 110 (P6) and `ch3/s3-2.tex` l. 31 (A2 / Track B);
  - `ch3/s3-3.tex`, `ch3/conclusions.tex` and `chapters/conclusions.tex`;
  - `appendices/app-delphi.tex` and `app-delphi-results.tex`;
  - `appendices/app-artefacts.tex` l. 9 (public repository);
  - in the generated files `ai_use_intro.tex` and `ai_use_appendix.tex`. These two vanish when every entry is approved.
- **Places that name P8 or Track B:**
  - `s3-2.tex` l. 9, 28, 30, 31, 72;
  - `figures/tikz/delphi-design.tex` (Track B frame and nodes; literal counts 12, 41, 3, 4, 7);
  - `app-traceability.tex` l. 5 («P1–P8, які оцінювала…»);
  - `docs/specs/traceability.csv` and the claims ledger C11 («P1–P8»). The ledger's macro names `\DelphiConsensusFinal` and `\DelphiItemsTotal` do not exist.

### 0.3 Tooling gaps

- **G11:** §11.7 c–d are not implemented (`analyze.py` docstring: «NOT YET IMPLEMENTED»).
- **No generated objects yet.** T-D1b, T-D2…T-D10 and F-D2…F-D4 do not exist. `report_tex.py` is a stub for macros only.
- **Missing macros:**
  - the final-round counts (47/0/2) and the number of non-superseded items (49);
  - the final-round consensus of new items;
  - per-proposal values;
  - retest and control figures;
  - W on common items;
  - counts of the qualitative records;
  - `RoundXWPValue` prints `0{,}000`; a «p < 0,001» text macro is needed.
- **Checks.**
  - C05 checks only `delphi_macros.tex` for drift.
  - No check covers the TT obligations, the DEV/A disclosure or the keyword count (5–8).
  - Spelling (C10) skips `generated/` files. Typography (C06) checks only each unit's own file. Generated verbatim text can still reach C17 through `\input`; Task 9 verifies this.
  - `scripts/verify_all.sh` (master plan) does not exist, and there is no page-span helper.
- **F-D1** uses literal counts. **The English abstract** cannot use decimal-comma macros.

### 0.4 Corrections to the brief

- **The blocking questions are answered** (D42, 2026-12-01):
  - Q1.1–Q1.3 confirmed by the author;
  - Q7.2: the title is FINAL, without waiting for the rector's order. REG-08 still requires identity, so the author compares the title when the order is issued (post-M1 user step).
  - Q3.1: a cleaned public copy, code under MIT and texts and data under CC BY 4.0. The agent public-copy is preparing a dry run. Still open: the author's approval of the file list, the URL or interim wording in app Ж, and the name check Q6.1.
- **AI-use approvals:** 265 of 266; the only open entry is `main/docs`.
- **Track B.**
  - D21 Q6 says Track B runs once G2 is reached. G2 is reached (C1–C9 verified, WP10 screenshots). `build_p8_packet.py` does not exist and A2 is not made.
  - Not running Track B is therefore a deviation and needs the author's decision (Gate TB).
- **Appendix letters.** After the C08 fix, only `app:curriculum` and `app:ai-use` swap letters (Б ↔ В); К and Л stay. Always refer to appendices by label. No source file hard-codes an appendix letter (checked).

## Models and effort

| Actor | Spawned as | Model / effort | Tasks | State file | Owns |
|---|---|---|---|---|---|
| Main session | — | opus / xhigh | 0–2, 9, 11, 21, 23, 24 | `docs/state/final-sections.md` | specs, `main.tex`, `sections.yaml`, `kdpu-master.sty`, whitelist, abbreviations, `app-artefacts.tex` (stub only), `app-traceability.tex`, run log, deviations, decisions |
| delphi-report-a | general-purpose | opus / high | 3 | `docs/state/delphi-report-a.md` | `scripts/delphi/analyze.py`, `scripts/tests/test_delphi_analyze.py` |
| delphi-report-b | general-purpose | opus / high | 4 | `docs/state/delphi-report-b.md` | `report_tex.py`, new `report_tables.py`, `test_delphi_report_tex.py`, new `test_delphi_report_tables.py` |
| delphi-report-c | general-purpose | opus / high | 5 | `docs/state/delphi-report-c.md` | new `report_app.py`, new `test_delphi_report_app.py` |
| delphi-tt-map | general-purpose | opus / high | 6 | `docs/state/delphi-tt-map.md` | new `docs/specs/delphi-thesis-statements.csv`, `scripts/examples/s3_3_tt13_threshold_demo.py`, `materials/data/examples/s3-3-tt13.txt`, new `test_delphi_thesis_statements.py`, `test_examples_tt13.py` |
| thesis-checks-final | general-purpose | opus / high | 7 | `docs/state/thesis-checks-final.md` | `scripts/thesis/checks/meta.py`, `checks/structure.py`, new `scripts/thesis/page_map.py`, new `scripts/verify_all.py`, `test_checkers.py`, new `test_page_map.py`, `test_verify_all.py` |
| review-delphi-report | general-purpose, read-only | opus / high | 8 | `docs/state/review-delphi-report.md` | — |
| editor-ch1-final | general-purpose | opus / high | 10 | `docs/state/editor-ch1-final.md` | `chapters/ch1/*.tex`; `app-curriculum.tex` (receiving moved material only) |
| writer-s3-3 | general-purpose | opus / **xhigh** | 12 | `docs/state/writer-s3-3.md` | `chapters/ch3/s3-3.tex` |
| writer-app-delphi | general-purpose | opus / high | 13 | `docs/state/writer-app-delphi.md` | `appendices/app-delphi.tex`, `app-delphi-results.tex` |
| writer-ch3-fixes | general-purpose | opus / high | 14 | `docs/state/writer-ch3-fixes.md` | `chapters/ch3/s3-1.tex`, `s3-2.tex`, `figures/tikz/delphi-design.tex` |
| editor-ch2-final | general-purpose | opus / high | 15 | `docs/state/editor-ch2-final.md` | `chapters/ch2/*.tex`; `app-explanations.tex` (receiving moved material only); `app-artefacts.tex` (receiving moved material only, not l. 9) |
| review-final-sections | general-purpose, read-only | opus / high | 16 | `docs/state/review-final-sections.md` | — |
| writer-ch3-concl | general-purpose | opus / high | 17 | `docs/state/writer-ch3-concl.md` | `chapters/ch3/conclusions.tex` |
| writer-conclusions | general-purpose | opus / **xhigh** | 18 | `docs/state/writer-conclusions.md` | `chapters/conclusions.tex` |
| writer-abstracts | general-purpose | opus / high | 19 | `docs/state/writer-abstracts.md` | `front/abstract-uk.tex`, `front/abstract-en.tex` |
| review-final-summaries | general-purpose, read-only | opus / high | 20 | `docs/state/review-final-summaries.md` | — |
| hostile-r1-supervisor, hostile-r1-recenzent, hostile-r1-xai-delphi | general-purpose, read-only | opus / xhigh | 22 | `docs/state/hostile-r1-<role>.md` | `docs/reviews/hostile-r1-<role>.md` |
| fixer-r1 | general-purpose | opus / high | 22 | `docs/state/fixer-r1.md` | only the files named in its register batch |
| ai-review-guide-final | general-purpose | opus / high | 23 | `docs/state/ai-review-guide-final.md` | `docs/reviews/ai-use-author-review-final.md` |
| Track B Plan agent (only if Gate TB = B) | Plan | opus / max | 1 | — | returns a plan |

**Every spawn prompt includes:**
- its state-file path and the CLAUDE.md rules: state on disk, no commits, no attribution, the AI-use log line, `PYTHONUTF8=1`;
- its owned files;
- Global Constraints 2–7;
- «report back; do not commit».

At most five agents run at once. If a usage limit cuts an agent off, resume it with SendMessage from its state file.

## Decision register

| # | Question | Recommended default | Who | When |
|---|---|---|---|---|
| FS-1 | Track B (P8) before v1? | **(A)** not evaluated for v1: DEV-11, disclosed (§3.4 (b) outcome; claims ledger note). (C) = (A), then Track B after M1 if time allows. (B) run it now under its own plan: ≥ 1,5 days and 2–3 restarts. | author (Gate TB) | Task 1 |
| FS-2 | Page budget | **(a)** trim chapter 1 and chapter 2 by about 3 pp each, mainly by moving material to existing appendices and removing float spill. (b) accept ≈ 75 pp and widen the chapter budgets. (c) (a), and also allow chapter 3 17 pp with chapter 2 21–24. | author (Gate PB) | Task 1 |
| FS-3 | §11.7 c–d | implement (descriptive, small); C-6 only if Task 3 fails review twice | main | Task 2 |
| FS-4 | Where c–d go | the new file `analysis/track-A-descriptives.json`; all existing analysis files byte-identical (A-30) | main | Task 2 |
| FS-5 | F-D2 in 3.3 | aggregated per proposal in 3.3; per item in Л (A-31) | main | Task 2 |
| FS-6 | TT statements in a 3–4-page 3.3 | grouped rows of `tab:limitations` with markers; the full list generated in Л (A-32) | main; author approves with the text | Task 2 |
| FS-7 | Sentinel texts and flaw kinds in К | disclose them (Track A is complete; 3.2 promises disclosure; Track B has no sentinels); generated only with `--key` by the main session | main | Task 9 |
| FS-8 | Deviations and interpretations in Ukrainian in К | written by hand by writer-app-delphi; the reviewer checks them row by row against the English sources | main | Task 13 |
| FS-9 | CREDES check (§15.2) | a hand-written table of 16 rows in К from the `junger2017` notes, rows 5–16; used to check 3.3 | main | Tasks 13, 16 |
| FS-10 | Freezing the AI-use log | mechanical regeneration by scripts and values dictated by the author add no log line | author confirms (D) | Task 23 |
| FS-11 | Date of the AI-use declaration (D35: 30.11.2026) | must not predate the AI use it declares: the author sets the date of the final approval | author (Gate AD) | Task 23 |
| FS-12 | Appendix order (C08) | reorder `main.tex` (`app:curriculum` before `app:ai-use`) and update `sections.yaml`; the Вступ stays unchanged | main | Task 0 |

## Interpretations to pre-specify (Task 2, before any c–d value is computed)

| ID | Issue | Resolution |
|---|---|---|
| A-28 | §11.7 (c) definitions | **Rounds:** R1 is primary; R2 and R3 are descriptive; R1-RT is excluded.<br>**Per panelist:**<br>- mean rating and share of ratings in {4, 5}, over the substantive items of the round;<br>- the three sentinel ratings;<br>- item comments (non-empty `comment` after strip): count and mean length in characters;<br>- mean characters of `main_risk` and of `what_to_change`.<br>**Competence notes:** matches of `поза\s+межами\s+(?:моєї\s+)?(?:основної\s+)?(?:професійної\s+)?компетентн` (case-insensitive) in all open fields (comments, `main_risk`, `what_to_change`, `new_items[].text`, `new_items[].rationale`).<br>**Role self-references:** the number of sentences (split after `[.!?…]` plus whitespace) that contain both a first-person word and a word starting with a role stem.<br>- First-person words: я, мене, мені, мною, мій, моя, моє, мої, мого, моєї, моєму, моїй, моїм, моїх, моєю, ми, нас, нам, нами, наш, наша, наше, наші, нашого, нашої, нашому, нашій, нашим, наших, нашою.<br>- Role stems: учител, вчител, методист, викладач, дослідни, психолог, фахів, заступни, директор, інженер, розробни, педагог.<br>**Aggregation:** means of the panelist values (and sums of counts), per arm (haiku, sonnet, opus, opus-max, from `requested-panel.json`) and per group (§7.1). No tests, no p.<br>**Labels:** «додатковий аналіз; автоматичний підрахунок за шаблонами». |
| A-29 | §11.7 (d) definitions | **Position:** the 1-based index of the item in the personal instrument: proposal blocks by their `position`, then items by `position`, across all parts. Sentinels hold positions but are left out of ρ.<br>**ρ:** Spearman ρ = the Pearson correlation of average ranks (`stats.average_ranks`). It is null if either vector is constant or n < 3.<br>**Reported:** per panelist and round, plus the median, minimum, maximum and the number defined. No p. |
| A-30 | Output of c–d | `analyze.py` writes `analysis/track-A-descriptives.json`. `--check` diffs all five files. `R1/R2/R3-stats.json` and `track-A-summary.json` stay byte-identical. |
| A-31 | Reporting objects (§15.1), their form and place | **3.3:** T-D4 `tab:delphi-consensus`, T-D9 `tab:delphi-revisions`, F-D2 `fig:delphi-distribution` (per-proposal pooled distribution, R1 vs final round), T-D11 `tab:limitations` (hand-written).<br>**Л:** T-D3 (per round), T-D5, T-D6, T-D7, T-D8, T-D10, F-D2 per item, F-D3 (the conformity plot: toward / away / lateral for R1→R2, R2→R3, the control R1→RT and the retest subset), F-D4 (dot plot of the mean rating by arm, R1), risk codes with counts, dispositions, and the TT list.<br>**К:** an audit table completing T-D1 (observed model IDs and efforts per round), T-D2, every item version, the sentinel texts with flaw kinds, the persona cards, the agent template, the R1 instructions and the P01 R1 delegation prompt (repository root redacted), and the hashes per round.<br>T-D0 stays in 3.2. |
| A-32 | Thesis statements | TT-2…TT-7, TT-9…TT-25 and F-P2-1 are recorded in `docs/specs/delphi-thesis-statements.csv` with their CHG IDs and target sections. Each is marked in its target `.tex` file by `% TT: <ID>`. |
| A-33 | P8 | Per D43. Under (A) or (C): «не оцінювалася» (DEV-11); the P8 items frozen in A1 are listed in К as not fielded; F-D1 shows Track B as not run; the claims ledger records that the rendering claims have no simulated-Delphi support (§3.4 (b)). |

## Sequence

```
Task 0 (main): running agents return → commits → kerning and appendix-order fixes → baseline → plan commit
Task 1 (author): Gate TB + Gate PB ──► D43, D44 (+ DEV-11)
Task 2 (main): run-log A-28…A-33 → commit
 ├─ Task 3 delphi-report-a ┐
 ├─ Task 4 delphi-report-b │ (T-D10 and F-D4 use the A-30 JSON shape; fixture first)
 ├─ Task 5 delphi-report-c ├─► Task 8 review → fixes → Task 9 (main: real-data run, compile check, commits)
 ├─ Task 6 delphi-tt-map   │
 └─ Task 7 thesis-checks-final ┘
 Task 10 editor-ch1-final ── starts right after Task 1 (independent of the tooling)
Task 11 (main): writer brief
 ├─ Task 12 writer-s3-3 ─┐
 ├─ Task 13 writer-app-delphi ├─► Task 16 review → fixes → commits
 ├─ Task 14 writer-ch3-fixes │
 └─ Task 15 editor-ch2-final ┘
Task 17 writer-ch3-concl → Task 18 writer-conclusions → Task 19 writer-abstracts → Task 20 review → commits
Task 21 (main): claims ledger, page-budget pass, final-mode to-do list, Gate REPO
Task 22: hostile review R1 → register → fixes
Task 23: AI-use log freeze → Gate AF (approvals) → Gate AD (date)
Task 24: final regeneration, build, checks, verify_all → Gate M1 → tag v1-submittable
```

The rough elapsed time is about 2 working days plus 4–6 hours of the author's review sittings. No Delphi batch runs in this plan, so no quiet window is needed (unless Gate TB = B).

---

## Task 0: Pre-flight (main)

**Files:**
- Create `docs/state/final-sections.md`.
- Modify `docs/state/main.md` (one pointer line), `my_thesis/kdpu-master.sty`, `my_thesis/main.tex` and `my_thesis/specs/sections.yaml`.

- [ ] Wait for the notifications of thesis-fixes-1 and public-copy.
  - Review each from its state file: scripts suite, scratch build, word-diff.
  - Commit each with its own subject:
    - «Thesis: test counts from one run; dated normative references; 3.2 tool wording»;
    - «Public copy: cleaning script and policy (dry run)».
- [ ] **Kerning fix** proposed by thesis-fixes-1 (defect 3). In `kdpu-master.sty` l. 36, set `\setmainfont{Times New Roman}[Ligatures=TeX, RawFeature={-spacekern}]`.
  - Build in scratch.
  - With PyMuPDF, check that the text layer of p. 83 contains «A canonical» as two words.
  - Commit «Thesis: no space kerning in the main font (text layer)».
- [ ] **C08 appendix order.**
  - In `main.tex`, move `\input{appendices/app-curriculum}` before `app-ai-use`.
  - In `sections.yaml`:
    - put the appendices list in the order publications, curriculum, ai-use, …;
    - set `app:curriculum` `first_ref: sec:intro`;
    - add `app:curriculum` to the intro's `refs_appendices`;
    - update the intro `content` line «Only app:publications and app:ai-use…».
  - Run the tests, then `PYTHONUTF8=1 python scripts/thesis/build_thesis.py` (expect exit 0), then `PYTHONUTF8=1 python scripts/thesis/check_thesis.py --mode final --no-build --no-verapdf --no-producers`. Expect C08 pass.
  - Commit «Thesis: appendix order follows the first references (REG-59)».
- [ ] **Baseline.**
  - Record in the state file the failing checks (expected: C02, C03, C04, C12, C14, C15) and the page spans from the aux.
  - Run `PYTHONUTF8=1 python scripts/logs/author_review.py status` and record the result (expected: 1 unapproved, `main/docs`).
- [ ] **Commit the plan.**
  - Save this plan.
  - Log it: `python scripts/logs/ai_log.py --actor plan-final --model claude-opus-5-5 --effort max --kind plan --inputs "CLAUDE.md; protocol; run-log; sections.yaml; state files" --outputs "docs/plans/2026-12-01-delphi-reporting-and-final-sections.md" --review pending`.
  - Create the state file.
  - Commit «Plan: Delphi reporting and final sections».

## Task 1: Gates TB and PB (author; main asks)

- [ ] **One AskUserQuestion** with two questions (FS-1 and FS-2), each with its options and the recommendation.
  - Explain that P8 not evaluated means a deviation, and that the claims ledger will record that C1–C6 have no simulated-Delphi support at the rendering level.
  - Explain that trimming changes text the author has already approved, so it creates new entries for the author to review.
- [ ] Record D43 (TB) and D44 (PB) in `decisions.md`.
- [ ] **If TB is (A) or (C):**
  - add DEV-11 to `deviations.md`:
    - sections: §3.4, A1 §8, D21 Q6;
    - planned: Track B once G2 is reached;
    - actual: not run before v1;
    - reason: schedule, author decision D43;
    - impact: P8 and the rendering claims have no simulated-Delphi support;
    - decided by: user;
  - append the run-log entry «Track B decision (D43)»;
  - commit «Delphi: Track B decision recorded».
- [ ] **If TB is (B):**
  - spawn a Plan agent (opus/max) for «Delphi Track B»: `build_p8_packet.py`, A2, R0-B, R1-B…R3-B and its gates;
  - this plan continues with Tasks 2–10 only; Tasks 11–20 wait for Track B's analysis.

## Task 2: Reporting pre-specification (main; before Tasks 3–5 are spawned)

- [ ] Append the run-log entry «Reporting pre-specification (before any §11.7 c–d value is computed)». It holds:
  - A-28…A-33 verbatim from this plan;
  - the macro list of Task 4;
  - the object list of A-31.
- [ ] AI-use line (main, `delphi-procedure`). Commit «Delphi reporting: pre-specification recorded».
- [ ] Spawn Tasks 3–6 now. Spawn Task 7 once thesis-fixes-1 is committed, because it owns `scripts/thesis/` until then.

## Task 3: §11.7 c–d in `analyze.py` (delphi-report-a; TDD)

**Files:** Modify `scripts/delphi/analyze.py`. Test in `scripts/tests/test_delphi_analyze.py`.

**Interfaces (produces):**
- `ARM_ORDER = ("haiku", "sonnet", "opus", "opus-max")`;
- `arm_of(tier, effort) -> str` returns `"opus-max"` for opus at max, and the tier otherwise;
- `GROUPS = {"practice": ("P01", "P02", "P03", "P04"), "research": ("P05", …, "P08"), "governance": ("P09", …, "P12")}`;
- `COMPETENCE_RX`, `FIRST_PERSON` and `ROLE_STEMS`, as in A-28;
- `count_competence(text) -> int` and `count_role_refs(text) -> int`;
- `panelist_descriptives(responses, meta) -> {pid: {"n_items", "mean_rating", "share_45", "sentinel_ratings", "n_comments", "comment_chars_mean", "risk_chars_mean", "change_chars_mean", "competence_notes", "role_refs"}}`;
- `aggregate(per_panelist, mapping) -> {name: {...}}`;
- `spearman(x, y) -> float | None`;
- `load_positions(round_dir) -> {pid: {item_id: int}}`;
- `position_effect(ratings, positions, meta) -> {"panelists": {pid: {"n", "rho"}}, "summary": {"n_defined", "median", "min", "max"}}`;
- `descriptives(root, track="A") -> dict | None`, shaped `{"track", "definitions": {A-28/A-29 texts and regex sources}, "rounds": {R: {"panelists", "by_arm", "by_group", "position_effect"}}}`;
- `outputs()` adds `track-<T>-descriptives.json`, and `--check` covers it;
- the docstring drops «NOT YET IMPLEMENTED».

- [ ] **Step 1 — write the failing tests:**
  - `test_arm_of_maps_tiers_and_opus_max`;
  - `test_groups_match_protocol_section_7_1`: parses the bold IDs per row of the `delphi-protocol.md` §7.1 table;
  - `test_competence_notes_and_role_refs_follow_a28`:
    - «Як учитель, я вважаю…» counts 1 role reference;
    - «Учителі можуть…» counts 0;
    - «Наші учні…» counts 0;
    - «поза межами моєї основної компетентності» counts 1 competence note;
  - `test_panelist_descriptives_hand_computed`;
  - `test_aggregate_by_arm_and_group_hand_computed`;
  - `test_spearman_known_values`: perfect ±1, one hand-computed tie case, a constant vector gives None, n < 3 gives None;
  - `test_load_positions_merges_parts_in_reading_order`: a fixture with 2 parts;
  - `test_position_effect_excludes_sentinels_from_rho`;
  - `test_descriptives_written_and_existing_outputs_byte_identical`: on the fixture study, the bytes of the stats and summary files are unchanged, the new file exists, `--check` returns 0, and a corrupted descriptives file makes `--check` return 1.
- [ ] **Step 2:** `PYTHONUTF8=1 python -m pytest scripts/tests/test_delphi_analyze.py -q` — expect 9 failed.
- [ ] **Step 3:** Implement. **Do not run the new code on `materials/delphi`**; Task 9 does that after A-28/A-29 are committed.
- [ ] **Step 4:** Rerun — expect all passed. Then run the full suite — expect all passed.
- [ ] **Step 5:** AI-use line (`--actor delphi-report-a --kind code --review pending`). State file DONE.

## Task 4: Macros and results objects (delphi-report-b; TDD)

**Files:**
- Modify `scripts/delphi/report_tex.py`; create `scripts/delphi/report_tables.py`.
- Tests: extend `scripts/tests/test_delphi_report_tex.py`; create `scripts/tests/test_delphi_report_tables.py`.

**Interfaces (produces):**
- **`report_tex.render(result, records=None)`**
  - **Existing macros:** unchanged, in the same order.
  - **New macros** (prefix `\delphiAnalysisATrack`):
    - `FinalItems`; `FinalRoundConsensus`, `FinalRoundRejection`, `FinalRoundNone`;
    - `FinalNewItemsFinalRoundConsensus`;
    - `RetestPanelists`, `RetestKappaMin`, `RetestKappaMax`;
    - `ConformityPairs`, `ConformityControlIndex`, `ConformityControlChanges`, `ConformityControlPairs`, `ConformityRetestIndex`, `ConformitySecondToThirdPairs`;
    - `WCommonOneTwoFirst`, `WCommonOneTwoSecond`, `WCommonTwoThreeFirst`, `WCommonTwoThreeSecond`;
    - `Round{One,Two,Three}WPText`: `$p<0{,}001$` if p < 0,001, otherwise `$p=0{,}xxx$`;
    - `SentinelCount`;
    - `Proposal{One…Seven}{ItemsFirst,ConsensusFirst,ItemsFinal,ConsensusFinal,Supported}`.
  - **`load_records(root)`** reads `revisions/*-dispositions.csv`, `*-to-*.csv`, `*-new-item-groups.csv`, `analysis/*-risk-codebook.csv`, `*-risk-codes.csv`, `manifest.json` and `deviations.md`. It gives these macros (prefix `\delphiRecords`):
    - `DispositionsRound{One,Two,Three}{Adopted,Partial,NotAdopted,OutOfScope}`;
    - `ChangeRowsOneTwo`, `ChangeRowsTwoThree`, `RevisedItems`, `NewItemsFielded`;
    - `NewItemGroupsRound{…}`, `RiskCodesRound{…}`, `RiskEntriesRound{…}`;
    - `Retries`, `Missing`, `PanelSize`, `Deviations`.
  - The docstring states both new-item macros (RV-02).
- **`report_tables.render_all(result, desc, records, tt_rows=None) -> {name: tex}`**
  - CLI: `python scripts/delphi/report_tables.py [--root] [--out-dir my_thesis/generated/delphi] [--check] [--tracks A]`.
  - Every file starts «% ЗГЕНЕРОВАНО — НЕ РЕДАГУВАТИ ВРУЧНУ.» plus the command.
  - `--check` exits 1 on a changed, missing or extra file.
  - **Objects (file → label):**
    - `td4-consensus` → `tab:delphi-consensus`;
    - `td9-revisions` → `tab:delphi-revisions`;
    - `fd2-distribution` → `fig:delphi-distribution`;
    - `td3-r1`, `td3-r2`, `td3-r3` → `tab:delphi-items-r1` / `-r2` / `-r3` (longtable);
    - `td5-w` → `tab:delphi-w`;
    - `td6-stability` → `tab:delphi-stability`;
    - `td7-retest` → `tab:delphi-retest`;
    - `td8-sentinels` → `tab:delphi-sentinels` (IDs and ratings, no texts);
    - `td10-tiers` → `tab:delphi-tiers`;
    - `td9b-risk-codes` → `tab:delphi-risk-codes`;
    - `td9c-statements` → `tab:delphi-statements` (from the TT CSV if present);
    - `fd2-items` → `fig:delphi-distribution-items` (split into `-a` and `-b` if taller than a page);
    - `fd3-conformity` → `fig:delphi-conformity`;
    - `fd4-tiers` → `fig:delphi-tiers`.
  - **Behaviour without inputs:** without the descriptives, `td10` and `fd4` are skipped with a printed note; without the CSV, `td9c` is skipped.
  - **Form:**
    - captions in Ukrainian, each with «симульованої (на основі LLM)»;
    - «додатковий аналіз» in the captions of `td10`, `fd3` and `fd4`;
    - the R2→R3 conformity rows marked per A-23;
    - decimal comma, TeX special characters escaped;
    - table style as in `generated/sim_tables.tex`;
    - plain TikZ in grey levels with a legend.

- [ ] **Step 1 — write the failing tests:**
  - `test_existing_macros_unchanged_and_new_appended`;
  - `test_final_round_and_final_status_macros` (RV-02);
  - `test_p_value_text_macro`;
  - `test_proposal_macros_letters_only_and_values`;
  - `test_records_macros_from_fixture_csvs`;
  - `test_every_object_has_header_caption_label_and_balanced_braces`;
  - `test_td4_hand_computed_on_fixture`;
  - `test_td3_rows_equal_stats`;
  - `test_td6_td7_match_summary`;
  - `test_td8_has_no_sentinel_text_or_flaw_kind`;
  - `test_fd2_bars_sum_to_full_width`;
  - `test_td10_needs_descriptives_and_says_additional_analysis`;
  - `test_check_mode_detects_changed_missing_and_extra_files`;
  - `test_track_b_absent_renders_no_b_objects`;
  - `test_escape_special_characters`.
- [ ] **Step 2:** Run both test files — expect every new test to fail (the module is missing).
- [ ] **Step 3:** Implement on fixtures only.
- [ ] **Step 4:** Rerun — expect all passed. Then run the full suite.
- [ ] **Step 5:** AI-use line (`delphi-report-b`, code). State file DONE.

## Task 5: Method objects for К (delphi-report-c; TDD)

**Files:** Create `scripts/delphi/report_app.py` and `scripts/tests/test_delphi_report_app.py`.

**Interfaces (produces):**
- `render_app(root, key=None) -> {name: tex}`.
- CLI: `python scripts/delphi/report_app.py [--root] [--out-dir my_thesis/generated/delphi] [--key PATH] [--check]`.
- **Objects:**
  - `ta-panel-audit` → `tab:delphi-panel-audit`: per panelist the group, the arm, the requested tier and effort, and per round (R1, R1-RT, R2, R3) the observed model ID and effort from `R*/audit/audit.json`, the valid attempt, and the Claude Code version from the manifest;
  - `ta-proposals` → `tab:delphi-proposals` (T-D2);
  - `ta-items` → `tab:delphi-item-texts`: every item version from `bank/items.json` and `R2/items-R2.json`, with ID, origin, parent, the rounds it was rated in (empty for P8), and the verbatim escaped text;
  - `ta-sentinels` → `tab:delphi-sentinel-texts`: only with `--key`; IDs, texts and flaw kinds;
  - `ta-personas`: the persona cards from `materials/delphi/personas/P01–P12.md`, verbatim;
  - `ta-texts`: the agent template `docs/specs/delphi/delphi-panelist.agent.md`, `R1/packet/00-instructions.md` and `R1/prompts/P01.txt`, verbatim. The repository root is replaced by «<корінь репозиторію>», and Markdown is not interpreted;
  - `ta-hashes` → `tab:delphi-hashes`: for S0 run 5, R0, R1, R1-RT, R2 and R3, the inputs commit (short SHA), the packet sha256 (16 hex), the bank sha256 (16 hex), the `R*-inputs.sha256` sha256 (16 hex), the Claude Code version, the isolation mode and B.

- [ ] **Step 1 — write the failing tests:**
  - `test_items_table_lists_every_version_once_with_rounds`;
  - `test_without_key_no_sentinel_marker_or_flaw_kind`;
  - `test_with_key_sentinel_table_from_fixture_key`;
  - `test_persona_cards_verbatim_after_unescape`;
  - `test_prompt_text_redacts_repository_root`;
  - `test_hashes_table_matches_manifest_fixture`;
  - `test_panel_audit_from_fixture_audit`;
  - `test_check_mode`;
  - `test_escaping_of_markdown_specials`.
- [ ] **Step 2:** Run the file — expect 9 failed.
- [ ] **Step 3:** Implement on fixtures only. Never open the real key.
- [ ] **Step 4:** Rerun — expect all passed. Then run the full suite.
- [ ] **Step 5:** AI-use line (`delphi-report-c`, code). State file DONE.

## Task 6: Thesis-statement table and the TT-13 recomputation (delphi-tt-map; TDD)

**Files:**
- Create `docs/specs/delphi-thesis-statements.csv`, `scripts/examples/s3_3_tt13_threshold_demo.py` and its output `materials/data/examples/s3-3-tt13.txt`.
- Tests: create `scripts/tests/test_delphi_thesis_statements.py` and `scripts/tests/test_examples_tt13.py`.

**Interfaces (produces):**
- **The CSV.**
  - Columns: `tt_id,targets,statement_uk,evidence,chg_ids_r2,chg_ids_r3,already_in_text`.
    - `targets` lists `sec:` labels, separated by `;`.
    - `statement_uk` is at most 220 characters and serves as draft wording.
    - `evidence` holds `Project/<file>:<line>` or a spec section.
  - Rows: TT-2…TT-7, TT-9…TT-25, and F-P2-1 with targets `sec:2-1;sec:3-3`.
  - Inputs: `docs/state/delphi-r3-qual.md` and `docs/state/delphi-r3-close.md`, verified against `revisions/R2-dispositions.csv` and `R3-dispositions.csv`. Never the worksheets or the pools.
- **The demo.**
  - It builds S, F, F on three distinct tasks of one named concept through `student_model.trace`, with the app's observation roles (A-OBS-1, K_TRIES).
  - It prints P(L) after each observation, then k = `attempts_to_mastery(...)`, the tasks per concept (from `content.py` and `curriculum.json`), and the tasks left.

- [ ] **Step 1 — write the failing tests:**
  - `test_every_partial_disposition_maps_to_a_tt`;
  - `test_tt_targets_match_the_rationale_sections`: «Текст роботи: розділ X» ∈ targets;
  - `test_ids_unique_and_format`;
  - `test_statement_length_and_no_forbidden_phrases`: the global FP list from `sections.yaml`;
  - `test_tt13_demo_k_matches_independent_recomputation` (in `test_examples_tt13.py`);
  - `test_tt13_demo_tasks_left`.
- [ ] **Step 2:** Run both files — expect 6 failed.
- [ ] **Step 3:** Write the CSV and the demo. Run `PYTHONUTF8=1 python scripts/examples/s3_3_tt13_threshold_demo.py --out materials/data/examples/s3-3-tt13.txt`.
- [ ] **Step 4:** Rerun — expect all passed. Then run the full suite.
- [ ] **Step 5:** AI-use lines (`delphi-tt-map`: `text` for the CSV, `code` for the demo).

## Task 7: Checks and helpers (thesis-checks-final; TDD; after thesis-fixes-1 is committed)

**Files:**
- Modify `scripts/thesis/checks/meta.py` and `scripts/thesis/checks/structure.py`.
- Create `scripts/thesis/page_map.py` and `scripts/verify_all.py`.
- Tests: extend `scripts/tests/test_checkers.py`; create `scripts/tests/test_page_map.py` and `scripts/tests/test_verify_all.py`.

**Interfaces (produces):**
- **`meta.macro_drift`** also runs `report_tables.py --check` and `report_app.py --check` (with `--key` if the key exists). A non-zero exit is the failure «generated/delphi out of date».
- **C15 additions** («expected», so a failure in final mode):
  - every CSV row has `% TT: <id>` in at least one target file;
  - every `DEV-nn` in `deviations.md` and every `A-nn` in the run log appears in the `app:delphi` file. A range «A-xx…A-yy» counts.
- **C04 addition:** in `abstract-uk` and `abstract-en`, the keywords after «Ключові слова:» or «Keywords:» number 5–8, split on «,» or «;» («expected»).
- **`page_map.py [--aux my_thesis/build/main.aux] [--json]`** prints the label → page map, the section spans against the budgets (±1), the chapter spans against the budgets, and the main-text pages. Exit code 0.
- **`verify_all.py [--e2e] [--network] [--list]`** runs these steps in order and prints a table; it exits 1 if any step fails:
  1. the Project pytest (with `--e2e`, also `INS_E2E=1 pytest tests/e2e`);
  2. the scripts pytest with `-m "not network"`;
  3. `analyze.py --check`, `record_round.py verify`, and the three report `--check` runs;
  4. `simulate_learners.py --check`;
  5. `verify_bib.py`, only with `--network`; otherwise a warning;
  6. `build_thesis.py --final --validate`;
  7. `check_thesis.py --mode final`;
  8. `git_guard.py`.

- [ ] **Step 1 — write the failing tests:**
  - `test_drift_check_runs_all_delphi_producers`;
  - `test_tt_marker_missing_is_expected_and_present_passes`;
  - `test_deviation_not_disclosed_is_expected`;
  - `test_keywords_count_out_of_range_is_expected`;
  - `test_page_map_fixture_aux`;
  - `test_verify_all_order_and_exit_codes`;
  - `test_verify_all_skips_network_without_flag`.
- [ ] **Step 2:** Run the three test files — expect 7 failed.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Rerun — expect all passed. Then run the full suite.
- [ ] **Step 5:** AI-use line (`thesis-checks-final`, code). State file DONE.

## Task 8: Tooling review (review-delphi-report; read-only)

- [ ] **Spawn the reviewer** once Tasks 3–7 are DONE.
  - **Inputs:** the diffs against the Task 2 commit; Tasks 3–7 of this plan; A-28…A-33; protocol §11.7, §13.7 and §15.
  - **Output:** confirmed and plausible defects in its state file, each with a failing-test suggestion. No edits.
- [ ] Route each confirmed defect to the owning agent (TDD), then run the full suite — expect all passed.

## Task 9: Real-data run, compile check, commits (main)

- [ ] `PYTHONUTF8=1 python -m pytest scripts/tests -q -m "not network"` — expect all passed.
- [ ] `PYTHONUTF8=1 python scripts/delphi/analyze.py --track A` — expect `written R1-stats.json, R2-stats.json, R3-stats.json, track-A-summary.json, track-A-descriptives.json`.
- [ ] `git diff --exit-code -- materials/delphi/analysis/R1-stats.json materials/delphi/analysis/R2-stats.json materials/delphi/analysis/R3-stats.json materials/delphi/analysis/track-A-summary.json` — expect exit 0. Then `analyze.py --track A --check` — expect exit 0.
- [ ] `PYTHONUTF8=1 python scripts/delphi/report_tex.py` — expect exit 0. Then `git diff -U0 my_thesis/generated/delphi_macros.tex | grep -c '^-\\newcommand'` — expect 0.
- [ ] `PYTHONUTF8=1 python scripts/delphi/report_tables.py` — expect `written <n> files`. Then `--check` — expect exit 0.
- [ ] `PYTHONUTF8=1 python scripts/delphi/report_app.py --key materials/delphi/bank/sentinels.private.json` — expect files written. Then `--check --key …` — expect exit 0.
- [ ] `grep -rlE "C:/Users|C:.Users|/c/Users" my_thesis/generated/delphi/` — expect no output.
- [ ] **Compile check.**
  - Copy `my_thesis` to `$S/th-gen` (where `$S` is the scratchpad).
  - With a Python script, write `$S/th-gen/gencheck.tex`: the preamble of `main.tex`, then `\input` of every `generated/delphi/*.tex`.
  - `latexmk -lualatex` there — expect exit 0, no overfull box over 1 pt, and no lost characters.
  - Render every page to PNG and look at each table and figure.
- [ ] **C17 dry run** over the generated verbatim panel text. If it fires, exempt `generated/delphi/ta-*` from C17 test-first in Task 7's files: this is data, not the author's text.
- [ ] **Run-log entries:**
  - «Reporting tooling in force»: the sha256 of `analyze.py`, `report_tex.py`, `report_tables.py` and `report_app.py`, and the suite count;
  - «Descriptive analyses §11.7 c–d (A-28, A-29)»: the sha256 of the new JSON and a one-paragraph summary labelled «додатковий аналіз».
- [ ] AI-use lines (main: `analysis`, «scripted; --check reproduces»; and `code` for the merge). Then git_guard.
- [ ] **Commits:**
  - «Delphi tooling: descriptive analyses (§11.7 c–d)»;
  - «Delphi tooling: report tables, figures and appendix parts»;
  - «Thesis checks: Delphi output drift, thesis statements, keywords; page map; verify_all»;
  - «Specs: Delphi thesis statements and the TT-13 recomputation»;
  - «Delphi: descriptive analyses recorded»;
  - «Thesis: generated Delphi macros, tables and figures».
- [ ] Push.

## Task 10: Chapter 1 within budget (editor-ch1-final; starts after Task 1 if PB = (a) or (c))

**Brief:** the rules of `docs/plans/2026-11-30-writer-brief-ch2-ch3.md` §2–§5, plus this task.

**Goal:** chapter 1 ≤ 20 pp (now 23).
- Conclusions: one page.
- 1.4: at most 6 pp.
- One more page from 1.1–1.3.

**Order of means:**
1. under-filled tail pages and float placement;
2. moving tables or long enumerations to `app:curriculum`, with a pointer sentence;
3. only then condensing prose.

**Never:**
- drop a cited claim's support, a `% src:` row or a label;
- add a claim or a source.

Record every change in a trim log in the state file: the file, what changed, the page span before and after.

- [ ] Scratch build — expect exit 0 and no overfull box.
- [ ] `PYTHONUTF8=1 python scripts/thesis/page_map.py --aux <scratch>/build/main.aux` — expect chapter 1 ≤ 20 and every section within ±1.
- [ ] `check_thesis.py --mode draft --section s1-x --no-verapdf` for each section — expect 0 fail.
- [ ] The chapter 1 conclusions still answer tasks 1–3.
- [ ] AI-use line (`text`).
- [ ] Main: review the word diff, build, commit «Thesis: chapter 1 within the page budget».

## Task 11: Writer brief (main)

**Create:** `docs/plans/2026-12-01-writer-brief-final-sections.md`. Sections:
1. Read first: CLAUDE.md, the ch2/ch3 brief §2–§5 (still binding), the style guide §8, the glossary §7, and the protocol §0.2, §11.8, §14.
2. Delphi facts and the macro dictionary. Every `\delphiAnalysis…` and `\delphiRecords…` macro with its meaning, including:
   - the co-primary results;
   - the RV-02 pair;
   - `…WPText`;
   - clause (в) of the working assumption, judged against R1 and the final round (§11.8), never «підтверджено»;
   - «консенсус після зворотного зв’язку»;
   - the A-23 label;
   - A-21 and D28 (the sentinel floor effect);
   - DEV-01…DEV-11;
   - A-01…A-33.
3. Wording: the allowed and forbidden sentences; the English abstract uses only integer macros.
4. The TT table (from the CSV), the marker format `% TT: <id>`, the F-P2-1 text, and the TT-13 numbers from `s3-3-tt13.txt`.
5. The P8 status per D43.
6. The generated objects, their labels and where they are placed.
7. The ownership table.
8. Caps per file (Tasks 12–19).
9. Build and checks: scratch builds, `page_map.py`, section-mode `check_thesis`.
10. The AI-use line and the hand-over report.

- [ ] AI-use line. Commit «Plan: writer brief for the final sections».

## Task 12: 3.3 (writer-s3-3, opus/xhigh)

**File:** `my_thesis/chapters/ch3/s3-3.tex`.

**Content:**
- **(a) Results:**
  - R1 and final-round counts with macros;
  - `\input{generated/delphi/td4-consensus}` and `\input{generated/delphi/fd2-distribution}`;
  - stability R1→R2 and R2→R3;
  - W (descriptive; the ceiling effect of §11.4);
  - κ next to exact and ±1 agreement;
  - the sentinels (D28 floor effect, A-21);
  - conformity against the R1→RT control, and R2→R3 per A-23;
  - P6.3v2 as «консенсус після зворотного зв’язку»;
  - the new items (RV-02);
  - P8 per D43.
- **(b) Revisions:**
  - `\input{generated/delphi/td9-revisions}`: CH-R1-01…07 and CH-R2-01, the thesis-only adoptions, a summary of the risk codes, and F-P2-1.
- **(c) Discussion:**
  - what can and cannot be concluded (§14.2 wording);
  - a hand-written `tab:limitations`: threats T1–T13 condensed, plus grouped TT rows with markers;
  - pointers to the deviations in `app:delphi` and to all tables in `app:delphi-results`;
  - future work (§14.3).

**Citations:** at least 6 unique, including `vondergracht2012`, `diamond2014`, `panickssery2024`, `dillion2023` and `junger2017`. Optional where notes rows support them: `schmidt1997`, `kendall1939`, `sclar2024`, `nobrega2025`.

**Caps:** at most 4 pp in the scratch build; prose 540–720 words (aim ≤ 650); `tab:limitations` at most about 1 page.

**Acceptance:**
- [ ] `check_thesis.py --mode draft --section s3-3 --no-verapdf` — expect 0 fail.
- [ ] Every TT whose target is `sec:3-3`, and F-P2-1, has its marker.
- [ ] No literal Delphi statistic.
- [ ] AI-use line.

## Task 13: Appendices К and Л (writer-app-delphi)

**Files:** `my_thesis/appendices/app-delphi.tex` and `app-delphi-results.tex`.

**К (`app:delphi`):**
- a condensed protocol of about one page;
- `\input` of the `ta-*` parts, each with a short lead;
- hand-written Ukrainian tables:
  - `tab:delphi-deviations` (DEV-01…DEV-11);
  - `tab:delphi-interpretations` (A-01…A-33, condensed);
  - `tab:delphi-credes` (16 items, `\cite[Box~3, п.~n]{junger2017}` with `% src: junger2017#row`);
- the Claude Code versions and the isolation mode;
- repository paths, plus the public copy per Gate REPO (written by the main session later).

**Л (`app:delphi-results`):** every `td`/`fd` object of Task 4, each with a one-sentence lead and a `\ref` (C07).

**Acceptance:**
- [ ] `check_thesis.py --mode draft --section app:delphi` and `--section app:delphi-results` — expect 0 fail.
- [ ] The C15 disclosure check passes (every DEV and A ID).
- [ ] AI-use line.

## Task 14: 3.1, 3.2 and F-D1 (writer-ch3-fixes)

**Files:** `s3-1.tex`, `s3-2.tex` and `figures/tikz/delphi-design.tex`.

- **3.1:** replace the P6 stub (Proposal-Six macros; P6.3 → P6.3v2; a pointer to 3.3). Add the markers of the TTs that target `sec:3-1` (TT-20 and the rest as listed in the CSV).
- **3.2, per D43:**
  - the eight-proposals sentence (l. 9);
  - the A2 sentence and the stub (l. 28–31);
  - «трек Б – сім пунктів» (l. 72);
  - the Claude Code versions: 2.1.332 in R1, 2.1.333 from R1-RT on (DEV-07).
- **F-D1:**
  - macros instead of the literal counts (`RoundXNValid`, `RoundXItemCount`, `SentinelCount`, `RetestPanelists`, `Retries`, `Missing`);
  - under (A) or (C), the Track B frame is dashed and labelled «не проведено»;
  - the size stays the same.
- **Caps:** 3.1 ≤ 6 pp; 3.2 ≤ 5 pp.

**Acceptance:**
- [ ] Section checks pass (0 fail).
- [ ] AI-use line.

## Task 15: Chapter 2 statements and budget (editor-ch2-final)

**Files:** `chapters/ch2/*.tex`. It may append moved material to `app-explanations.tex` and `app-artefacts.tex`, but must not touch l. 9 of `app-artefacts.tex`.

- [ ] **2.1:**
  - replace the P2 stub (Proposal-Two macros);
  - TT-5: replace «Частина оцінок K5 попередня…» by: K5 is verified for the line «Алгоритми і програми» and the chosen topics, and is preliminary only for part of the other lines;
  - TT-6;
  - F-P2-1, with markers.
- [ ] **2.3:** replace the P4 stub. P4.2 and P4.4 (the a-priori values) are «стабільна відсутність консенсусу»; P4.N1 is «нестабільно після трьох раундів»; add a pointer to 3.3 (TT-11).
- [ ] **2.5:** the TT-23 marker and sentence: the deployment conditions; backups as the author's recommendation (D36, D41); the system does not check HTTPS.
- [ ] **2.6:** the TT-14 marker. `tab:sim-sensitivity` already exists; recommendations are not part of the grid.
- [ ] **Trim** under the Task 10 rules:
  - remove the float spill into the chapter 2 conclusions (3 pp → 1 p);
  - 2.2 ≤ 6 pp;
  - 2.4 ≤ 4 pp;
  - goal: `page_map.py` shows chapter 2 ≤ 25.
- [ ] Section checks pass (0 fail).
- [ ] AI-use line.

## Task 16: Review of Tasks 12–15 (review-final-sections; read-only)

**Checklist:**
- spot-check 20 numbers through the macro or generated table to the analysis JSON;
- RV-02 and the co-primary reporting;
- the wording of clause (в);
- labels and FP-09;
- each TT statement is faithful to the CSV and to the evidence: open the cited `Project/` lines;
- F-P2-1;
- the DEV and A rows against `deviations.md` and the run log;
- the CREDES rows against the `junger2017` notes; then use CREDES to check 3.3 (§15.2);
- citations against their notes rows;
- the page caps;
- no new claims in the trims, and no lost support for a source.

**Output:** findings in its state file.

- [ ] Route the fixes to the owners.
- [ ] Main: build, `check_thesis --mode draft`, commits:
  - «Thesis: 3.3»;
  - «Thesis: Delphi protocol and results appendices»;
  - «Thesis: 3.1, 3.2 and the Delphi design figure after Track A»;
  - «Thesis: chapter 2 statements after the Delphi; page budget».

## Tasks 17–20: Conclusions and abstracts

- [ ] **Task 17 — writer-ch3-concl:** `ch3/conclusions.tex`. Tasks 7 and 8, 240–260 words, macros only. Expect C05 and C17 section checks with 0 fail.
- [ ] **Task 18 — writer-conclusions (opus/xhigh):** `chapters/conclusions.tex`. Start only after Tasks 10, 16 and 17 are committed.
  - One top-level `enumerate` with 8 items; item n answers task n and reuses the Вступ wording of the task.
  - Item 8: the co-primary results, the sentence of style guide §8.2, clause (в) judged against R1 and the final round, and P8 per D43.
  - Then a paragraph of limitations and one of recommendations: a pilot with pupils, a Delphi with human experts, and the main TT items as future work.
  - Caps: 710–780 words, 3 pp, macros only.
  - Expect C04 to count 8 items.
- [ ] **Task 19 — writer-abstracts:** `abstract-uk.tex` (180–260 words) and `abstract-en.tex` (170–250 words).
  - The first line uses `\thesisauthor` and `\thesistitle`.
  - Content per thesis-framing §3.16.
  - 7 keywords: the §3.16 lists.
  - Integer macros only in the English text.
  - Each at most one page.
  - Expect C04 (keywords) and C05 to pass.
- [ ] **Task 20 — review-final-summaries (read-only):**
  - item n against task n;
  - number consistency across the Вступ, the анотації, 3.3 and the ВИСНОВКИ;
  - the English text faithful to the Ukrainian;
  - wording.

  Then fix, and commit «Thesis: Chapter 3 conclusions», «Thesis: ВИСНОВКИ» and «Thesis: анотація and abstract».

## Task 21: Integration and the final-mode to-do list (main)

- [ ] **Claims (`scripts/spec/make_claims.py`):**
  - C11: P1–P7 per D43; the strongest allowed wording with the real macro names; status `verified`.
  - C10: status from the run `INS_E2E=1 python -m pytest Project/tests/e2e -q`.
  - Regenerate with `make_claims.py` and `check_claims.py`. Run `gen_appendices.py`.
  - Fix the P8 prose in `app-traceability.tex` l. 5.
  - Commit «Specs: claims C10, C11 after the Delphi».
- [ ] **Words from the writers' reports:** whitelist and abbreviations. Commit.
- [ ] **Page-budget pass:**
  - full build, then `page_map.py`;
  - if a chapter is still over its budget, resume the editor of that chapter, or take the D44 fallback (an author decision; record a D).
- [ ] **Final-mode dry run.** `check_thesis.py --mode final --no-verapdf` → to-do list in the state file:
  - **C02** (27 unused entries): per entry, either cite it where a notes row supports an existing sentence, or retire it (`meta.json` `cluster: "retired"`, then `make_bib.py`, then `gen_macros.py`). The decision list goes in the state file.
  - **C03:** only the AI-use stubs may remain.
  - **C10:** spelling.
  - **C12** and **C15**.
- [ ] **Gate REPO (author):**
  - the public-copy file list from `docs/reviews/public-copy-review.md`;
  - the status of the name check Q6.1;
  - the wording at `app-artefacts.tex` l. 9: the URL once the repository exists, or «оприлюднюється після перевірки назви; до того – на запит».

  Record a D. Edit the line. Commit.

## Task 22: Hostile review R1 (M1)

- [ ] **Spawn three reviewers in parallel** (opus/xhigh, read-only):
  - **hostile-r1-supervisor:** structure, aims ↔ tasks ↔ conclusions, novelty, methodology;
  - **hostile-r1-recenzent:** REG compliance, formatting, citations (spot-check 30 against notes and stored files), consistency of numbers, typography;
  - **hostile-r1-xai-delphi:** the XAI and faithfulness claims, BKT, LLM grounding, the validity of the Delphi, CREDES, the statistics and their interpretation.
  - **Inputs:** the built PDF (render pages with `scripts/docs/render_pdf.py` into their scratch), sources, specs, `Приклади робіт/Оксанич/REVIEW_FULL.md` and `docs/specs/regulation-requirements.md`.
  - **Output:** `docs/reviews/hostile-r1-<role>.md`. Each finding has an ID, a severity (blocker, major or minor), the PDF page and `file:line`, the evidence, and a recommendation. Each reviewer logs its own AI-use line.
- [ ] **Register.** Main merges and deduplicates the findings into `docs/reviews/register.csv`:
  - columns: `id,round,reviewer,severity,location,finding,evidence,recommendation,decision,owner,status,commit`;
  - IDs R1-001 onwards;
  - each finding is triaged as fix, reject (with a reason) or author.
  - Commit «Review R1: register».
- [ ] **Gate R1 (author):** AskUserQuestion on the findings triaged «author». Record a D.
- [ ] **Fixes:** by the main session or by fixer-r1 (opus/high), per batch of findings that touch the same files.
  - Commit per register ID: «Review R1: R1-0nn <neutral summary>».
  - Then rerun `check_thesis --mode final --no-verapdf`.

## Task 23: AI-use log freeze and the author's approvals (Gates AF, AD)

- [ ] **Freeze.** When no further AI artefact is planned:
  - the main session logs its last integration line;
  - record the freeze convention FS-10 as a D, confirmed by the author.
- [ ] Run `PYTHONUTF8=1 python scripts/logs/author_review.py status` and `digest --out docs/reviews/ai-use-digest.md`.
- [ ] **Review guide.** Spawn ai-review-guide-final to write `docs/reviews/ai-use-author-review-final.md`:
  - themes:
    - 13: the final text;
    - 14: reporting tooling and checks;
    - 15: trims and fixes (word diffs);
    - 16: the hostile review;
  - the PDF map from `page_map.py`;
  - questions: the TT wording, the P8 deviation wording, the clause (в) wording, the keywords, acceptance of the trims.

  The guide's own log line is approved last.
- [ ] **Sittings with the author**, one per theme (AskUserQuestion). After each answer, `python scripts/logs/author_review.py approve --package <ID> … --basis "«<answer>», <date>"`. Repeat until `status` shows **0 unapproved**.
- [ ] **Gate AD.** The author gives the date of the AI-use declaration. Set `\thesisaideclarationdate` in `front/thesisdata.tex`; record a D.
- [ ] Run `gen_appendices.py` and `gen_macros.py`; expect no `\stub` in `ai_use_*`.
- [ ] Commit «AI-use log: author approvals of the final entries (D…)».

## Task 24: Final build and M1 (main)

- [ ] **Regenerate in this order:**
  1. `gen_test_summary.py`;
  2. `gen_macros.py`;
  3. `gen_appendices.py`;
  4. `simulate_learners.py --check`;
  5. `analyze.py --track A --check`;
  6. `report_tex.py`, `report_tables.py --check`, `report_app.py --check --key …`.
- [ ] **Build:** `PYTHONUTF8=1 python scripts/thesis/build_thesis.py --final --validate`. Expect:
  - exit 0;
  - veraPDF PDF/A-2b PASS;
  - the text-layer round trip OK;
  - the file `my_thesis/Харченко_Ім-25_КР_2026.pdf`.
- [ ] **Checks:** `PYTHONUTF8=1 python scripts/thesis/check_thesis.py --mode final`. Expect exit 0; only C16 warns; C12's total is ≤ 70 or warns per D44.
- [ ] `PYTHONUTF8=1 python scripts/verify_all.py --e2e` — expect exit 0.
- [ ] **Visual QA:** render about 10 sampled pages and every page with a figure, and look at them.
- [ ] git_guard, then commit «Thesis: v1 final build (PDF/A)».
- [ ] **Gate M1 (author):** «All checks pass; tag v1-submittable?». Then `git tag v1-submittable` and `git push origin main` and `git push origin v1-submittable`.
- [ ] Update `docs/state/main.md`, the Phase 4 boxes of the master plan, and this state file (DONE).

**Post-M1 (the user only; never agents):**
- sign the printed p. 2 by hand (D19);
- run the university similarity check;
- compare the title with the rector's order when it is issued (REG-08). If it differs, change `thesisdata.tex` and rebuild;
- create the public repository after the name check (Q6.1);
- apply the КЕП to the final PDF/A;
- upload at least 2 weeks before the defence;
- then Phase 6 (the defence kit).

## Author gates (summary)

| Gate | Decides | Task | Recorded as |
|---|---|---|---|
| TB | Track B for v1 | 1 | D43 (+ DEV-11) |
| PB | trim or change the budget | 1, 21 | D44 (+ fallback D) |
| REPO | public-copy file list, app Ж wording, name check | 21 | D |
| R1 | disputed hostile-review findings | 22 | D |
| AF | approval of every unapproved AI-use entry, theme by theme | 23 | approvals file, D |
| AD | date of the AI-use declaration | 23 | D |
| M1 | tag v1 | 24 | state file |

No agent asks or answers these questions on the author's behalf. Approvals are recorded only by `author_review.py approve`, run by the main session from the author's own words.

## Cut list (drop in this order)

| # | Step | What to record |
|---|---|---|
| 1 | Track B (the default already) | DEV-11 |
| 2 | Verbatim long texts in К (personas, agent template, instructions, prompt), replaced by paths and sha256 | DEV-12 (§13.7) |
| 3 | F-D3 and F-D4 (keep T-D6 and T-D10) | run-log note (A-31 amended) |
| 4 | `td9c` (the full TT list in Л); keep the grouped rows in 3.3 | run-log note |
| 5 | Example quotes for the risk codes | none (counts only) |
| 6 | §11.7 c–d | C-6 as DEV-1x |
| 7 | Three hostile reviewers reduced to two (merge supervisor and рецензент) | state-file note |
| 8 | `verify_all.py`, replaced by its steps run by hand | state-file note |
| 9 | `page_map.py`, replaced by reading the aux by hand | — |

**Not cuttable:**
- final-mode C01–C15 and C17 green;
- every AI-use entry approved by the author;
- PDF/A, the text layer and the file name;
- macros in the summary sections;
- the TT obligations and F-P2-1 (otherwise the approved dispositions would be false);
- the disclosure of every DEV and A;
- the honest framing;
- 8 conclusion items for 8 tasks;
- byte-identity of the existing analysis files;
- chapter budgets met, or an author-approved budget change.

## Risks

1. **3.3 or the ВИСНОВКИ overflow the pages.** Mitigation: word caps, compact generated floats, the F-D2 aggregate, `page_map.py` in every acceptance check, and the PB fallback.
2. **Trims change text the author has approved.** Mitigation: move material rather than reword it, keep a trim log, show word diffs in theme 15.
3. **`\AiLogEntries` and the AI-use texts change with every new log line.** Mitigation: the freeze convention, and the regeneration order of Task 24.
4. **The decimal comma in the English abstract.** Mitigation: integer macros only.
5. **RV-02 is misread.** Mitigation: two macros with distinct names, the brief, and the reviewer's checklist.
6. **Agents run concurrently.** Mitigation: the ownership table; Task 0 waits for the running agents.
7. **Generated TikZ or longtables break the build.** Mitigation: the compile check in Task 9.
8. **Verbatim panel text trips C17.** Mitigation: the Task 9 dry run and an exemption added test-first.
9. **The rector's order changes the title.** Mitigation: the title is in macros, so a rebuild is enough.
10. **Usage limits.** Mitigation: state files, resumable agents, small commits.
11. **The hostile review asks for structural changes.** Mitigation: triage by severity; author decisions at Gate R1.
12. **The main session's context fills up.** Mitigation: it reads reports and digests, not raw panel data.

## AI-use log entries

| Task | actor | model / effort | kind | human_review |
|---|---|---|---|---|
| 0 | plan-final | claude-opus-5-5 / max | plan | pending |
| 0–2, 9, 11, 21, 23, 24 | main | claude-opus-5-5 / xhigh | delphi-procedure, analysis, code, text | «main session» or «scripted; --check reproduces» |
| 3, 4, 5, 7 | delphi-report-a, -b, -c; thesis-checks-final | claude-opus-5-5 / high | code | pending |
| 6 | delphi-tt-map | claude-opus-5-5 / high | text, code | pending |
| 8, 16, 20 | the reviewers | claude-opus-5-5 / high | review | pending |
| 10, 15 | editor-ch1-final, editor-ch2-final | claude-opus-5-5 / high | text | pending |
| 12, 18 | writer-s3-3, writer-conclusions | claude-opus-5-5 / xhigh | text | pending |
| 13, 14, 17, 19 | the writers | claude-opus-5-5 / high | text | pending |
| 22 | hostile-r1-* | claude-opus-5-5 / xhigh | review | pending |
| 22 | fixer-r1 | claude-opus-5-5 / high | text | pending |
| 23 | ai-review-guide-final | claude-opus-5-5 / high | docs | pending |

Every line becomes approved only through Gate AF.

### Critical Files for Implementation
- `scripts/delphi/analyze.py`
- `scripts/delphi/report_tex.py` (plus the new report_tables.py and report_app.py beside it)
- `scripts/thesis/checks/meta.py`
- `my_thesis/specs/sections.yaml`
- `materials/delphi/run-log.md`
