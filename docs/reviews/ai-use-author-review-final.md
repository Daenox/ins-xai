# AI-use log: the author's review guide, Sitting A (2026-12-02)

Prepared 2026-12-02 by agent `ai-review-guide` for Харченко О. Є. (plan `docs/plans/2026-12-02-author-revisions.md`
§4.3, Sitting A). The guide only helps the author check the entries. It approves nothing itself. Approvals are recorded only by the
main session, only from the author's own answers, with
`python scripts/logs/author_review.py approve --package <ID> … --basis "«<answer>», <date>"`.

**State when written:** 326 entries in the log, 265 approved, **61 unapproved in 33 packages**
(`PYTHONUTF8=1 python scripts/logs/author_review.py status`). The digest of the open entries was regenerated today:
`docs/reviews/ai-use-digest.md`. Every one of the 33 packages is in exactly one theme below (coverage check in §6).
The earlier guide (`docs/reviews/ai-use-author-review.md`, 12 themes) covered the 265 entries that are already approved.

## 0. How to use this guide

**What an approval means.** By approving a package, the author confirms that:

- the log line says correctly what the AI produced and from which inputs;
- he checked the artefact as described below;
- he takes responsibility for the artefact as it is used in the thesis (KDPU AI policy п. 1.7, 6.6);
- for thesis text, he accepts the wording as his own or has asked for changes.

An approval is tied to the sha256 of the log line, not to the current file. A later fix gets its own new line, so an
earlier approval stays valid. A `human_review` text such as «pending» or «main checked …» never counts as approval.

**How the verdicts below are set.** The R1 hostile review (`docs/reviews/register.csv`, R1-001…R1-043) is still
**open** for every finding. Gate R1 (D54) fixed the author's decisions, and plan tasks T6–T9 will apply the fixes. Each
package therefore gets one of three verdicts:

- **Ready to approve.** Tooling, records, reviews and plans with no R1 finding that says the artefact is wrong. Text
  packages whose only R1 findings are minor also get this verdict.
- **Approve in Sitting B, with the fix lines.** Thesis text where R1 found a **major** problem: a sentence that claims
  more than the code or data show. If the author approved such a line now, he would take responsibility for a sentence
  he already knows is wrong. The original line still has to be approved in the end, because every entry must be.
  Approve it together with the T9 fix lines, with a basis such as «approved together with the R1 fixes in <entries>».
- **Needs your look at …** One specific thing only the author can judge.

**PDF map.** The PDF is `my_thesis/build/main.pdf` (= `my_thesis/Харченко_Ім-25_КР_2026.pdf`), built 2026-12-02 20:36 at
commit 8a54f05 (221 pp.). Page numbers below are PDF pages.

| Part | Pages | | Part | Pages |
|---|---|---|---|---|
| Анотація / Abstract | 3 / 4 | | 3.1 / 3.2 / 3.3 | 68–73 / 74–79 / 80–84 |
| Вступ | 12–18 | | Висновки до розділу 3 | 85 |
| Розділ 1 (1.1–1.4, висновки) | 19–41 | | ВИСНОВКИ | 86–88 |
| 2.1 / 2.2 / 2.3 | 42–45 / 46–52 / 53–56 | | Список літератури | 89–102 |
| 2.4 / 2.5 / 2.6 | 57–58 / 59–62 / 63–65 | | Дод. А publications / Б curriculum | 104 / 109 |
| Висновки до розділу 2 | 66–67 | | В AI-use / Г errors / Д explanations | 122 / 127 / 133 |
| Е code / Ж repository (Ж.4 simulation 153) | 141 / 150 | | З traceability / И lessons | 157 / 160 |
| К Delphi protocol | 169–197 | | Л Delphi results | 198–221 |

**Summary.**

| # | Theme | Packages | Entries | Time | Suggested verdict |
|---|---|---|---|---|---|
| A | Delphi reporting tooling, checks, simulation tables, bibliography and layout housekeeping | 12 | 24 | 30 min | ready, except one look (sim-policy-report) |
| B | Final-section text and its edits | 12 | 24 | 30 min now + Sitting B | 4 packages ready; 8 in Sitting B |
| C | Public copy, real LLM run, decision records | 3 | 7 | 15 min | public-copy and main/docs ready; llm-real-run waits |
| D | Hostile reviews R1, register and plans | 6 | 6 | 20 min | ready |
| | **Total** | **33** | **61** | | |

---

## Theme A. Delphi reporting tooling, checks, simulation tables, bibliography and layout housekeeping

packages: delphi-report-a, delphi-report-b, delphi-report-c, delphi-tt-map, review-delphi-report, thesis-checks-final,
main/analysis, main/code, main/delphi-procedure, sim-policy-report, bib-c02, layout-floats

### What the AI produced

| Package (entries) | Artefact | Commit(s) |
|---|---|---|
| delphi-report-a (`delphi-report-a:1`) | `scripts/delphi/analyze.py`: §11.7 c–d descriptives → `track-A-descriptives.json`; 9 tests | dc760dd (checkpoint), 490ca63 |
| delphi-report-b (`:1`, `:2`) | `scripts/delphi/report_tex.py` (macros), `report_tables.py` (tables/figures of Л and 3.3), tests and fixtures; `:2` = review fixes M1, m4, m9–m11, m13 | b035851; 38cd7a8, 8e88352 |
| delphi-report-c (`:1`, `:2`) | `scripts/delphi/report_app.py` (method objects of К: item texts, panel audit, hashes, deviations, CREDES); `:2` = «not fielded» note (P8, D43) | a05d7c2; dab4066 |
| delphi-tt-map (`:1`–`:3`) | `docs/specs/delphi-thesis-statements.csv` (TT-2…TT-25, F-P2-1: which Delphi result supports which thesis sentence); TT-13 demo `scripts/examples/s3_3_tt13_threshold_demo.py` → `materials/data/examples/s3-3-tt13.txt` | 526830e, dc760dd; dab4066 |
| review-delphi-report (`:1`) | read-only review of the reporting tools: `docs/state/review-delphi-report.md` (M1–M2, m1–m13; all routed and fixed) | committed with 0451bf1 |
| thesis-checks-final (`:1`, `:2`) | checks C05 (drift of generated Delphi files), C15 (TT markers, DEV/A disclosure), C04 keywords 5–8, C12 via `page_map.py`; `verify_all.py` | a486159; 38cd7a8, 2b6d2f8 |
| main/analysis (`main:76`) | the real-data run of the tooling: `track-A-descriptives.json`, `generated/delphi_macros.tex`, `generated/delphi/*.tex`, run-log entries | ec59770, 6c6c41a |
| main/code (`main:77`, `:80`, `:85`, `:88`, `:92`) | `:77` compile-check fixes in report_app/report_tables; `:80` straight-lining note (td3) and coder note (td9b); `:85` claims C10, C11 after the Delphi (`make_claims.py`, traceability, app. З); `:88` policy-table caption/row labels (R-3, R-END); `:92` C12 measures front matter (`page_map.py`, `structure.py`, sty label, budgets) | 8e88352; a0830c8; a90ee88; 58d8bce; 1dc2245 |
| main/delphi-procedure (`main:70`, `:72`, `:74`) | `:70` D43 (Track B skipped), D44 (≈75 pp), DEV-11, reporting pre-specification A-28…A-33; `:72` TT-9 statement corrected (A-34); `:74` A-35 recorded before the real-data run | 182c3d5, 8e4cfc3; 526830e; 9c06f77 |
| sim-policy-report (`:1`, `:2`) | `:1` session end reasons in the simulation (`sim_generator.py`, `sim_metrics.py`, `sim_output.py`, 3 tests, regenerated `results.json`, `sim_tables_extra.tex`); `:2` text: Ж.4 (5 sentences) and 2 sentences in 2.6 | 58d8bce |
| bib-c02 (`:1`) | a cite-or-retire list for 23 uncited bib entries (`docs/state/bib-c02.md`): 7 CITE proposals, 16 RETIRE. Main applied 4 and retired 19 (main:86, theme B) | 0f7816d |
| layout-floats (`:1`) | D48: 8 whole floats moved unchanged into appendices, with one-sentence leads; A-37 added to К | 3b50748 |

### What to check (about 30 min)

1. **Reproducibility (5 min). I ran the first three today, and all exited 0.** The simulation check printed «OK: файли
   збігаються з перегенерованими». The tests behind this theme and theme C pass (372 of 373). The one failure is
   explained in §5:
   - `PYTHONUTF8=1 python scripts/delphi/analyze.py --track A --check` (exit 0);
   - `PYTHONUTF8=1 python scripts/delphi/report_tables.py --check` (exit 0);
   - `python scripts/sim/simulate_learners.py --seed 42 --learners 200 --out materials/data/sim/ --check` (slow, several minutes);
   - `report_app.py --check --key materials/delphi/bank/sentinels.private.json`. This one needs the private sentinel key, so leave it to the main session (V6 of the plan).
2. **Numbers against the records (10 min).** Open `materials/delphi/analysis/track-A-summary.json` next to these pages:
   - tab:delphi-consensus (p. 81): consensus on 47 of 49 items in the final round;
   - stability and Kendall's W (pp. 202, 205);
   - retest panels (p. 208);
   - sentinel items (p. 210);
   - variants and professional groups (pp. 210–211).

   The hostile reviewer `hostile-r1-xai-delphi` recomputed all Delphi numbers from the raw responses and found that all of them
   match. You only need a spot-check of two or three cells.
3. **TT-13 by hand (3 min).** `materials/data/examples/s3-3-tt13.txt` shows the BKT trace S, F, F with P(L0) = 0,2,
   P(T) = 0,1, P(G) = 0,2, P(S) = 0,1. After the first success: 0,2·0,9 / (0,2·0,9 + 0,8·0,2) = 0,5294, then
   0,5294 + 0,4706·0,1 = 0,5765. These are the values the file prints. The thesis uses it in tab:limitations (3.3, p. 83).
4. **Thesis statements (5 min).** Skim the table of statements in Л (tab:delphi-statements, pp. 216–221). Each TT row
   must name the Delphi result that backs the sentence. Look closely at TT-9 (corrected, A-34) and TT-14 (corrected, A-36).
5. **Simulation end reasons (5 min, the one judgement call).** Ж.4 (pp. 153–155: tab:sim-sensitivity p. 154,
   tab:sim-policies p. 155) and 2.6 p. 65. The figures come from `results.json`:
   - adaptive sessions end by R-3 in 132 cases and by R-END in 68;
   - 145 of 200 synthetic learners stay in one concept;
   - the fixed order ends by «all tasks» in 199 cases.

   The agent asked you to confirm the reading: the comparison describes the stop rules and the size of the task pool,
   not the quality of the selection (`sim-policy-report:2`, human_review).
6. **Moved floats (2 min).** Check that each moved float has its lead sentence and is unchanged:
   - tab:topic-scores (p. 121), tab:detectors (p. 127);
   - tab:evidence-packet (p. 138), tab:guards (p. 140);
   - fig:er-model (p. 142), tab:panel (p. 179);
   - the revisions table and the distribution figure in Л (pp. 212, 198).
7. **Retired sources (2 min).** `docs/state/bib-c02.md` retired three Ukrainian sources: morze2022, valko2022 and
   bazurin2017. The reason given is that no thesis sentence states what they support. R1-007 says domestic literature is
   almost absent, and you answered «no change» (D54 (6)). Approve only if you are content that these three stay out.
   Two of the four accepted CITEs rest on abstracts: bull2010 (s1-4, p. ~35) and kaser2024. kaser2024 was not applied.
   bull2010 is cited only alongside bull2016.

### Open issues (R1) that touch this theme

- R1-008 (major, fix) and fig. Л.5 (p. 209): the conformity index is printed without counts (3 of 152 vs 15 of 164).
  The figure comes from `report_tables.py` (delphi-report-b). The code computes the right values. The fix only adds the
  counts (T6), so it does not block approval of the tool.
- R1-033 (minor): tab:sim-sensitivity hides the invalid P(L0) = 0,10 grid value (sim-policy-report:1 generator).
- R1-031 (minor): the main text of 2.6 omits the sizes of the policy comparison (sim-policy-report:2).
- R1-018 (minor): three main-text sentences depend on tables that D48 moved to appendices (layout-floats).
- R1-039 (minor): the order of floats in К (tab. К.1 vs К.2).

### Suggested verdict

**Ready to approve:** delphi-report-a, delphi-report-b, delphi-report-c, delphi-tt-map, review-delphi-report,
thesis-checks-final, main/analysis, main/code, main/delphi-procedure, layout-floats, and bib-c02 (if step 7 is fine).
**sim-policy-report: needs your look at step 5** (one paragraph in Ж.4, two sentences in 2.6).

---

## Theme B. Final-section text and its edits

packages: writer-s3-3, writer-app-delphi, writer-ch3-fixes, writer-ch3-concl, writer-conclusions, writer-abstracts,
editor-ch2-final, thesis-fixes-1, review-final-sections, review-final-summaries, main/text, main/text-edit

### What the AI produced

| Package (entries) | Artefact (pages) | Commit(s) |
|---|---|---|
| writer-s3-3 (`:1`) | 3.3: results of the simulated Delphi, discussion, limitations (pp. 80–84) | 3ced949 |
| writer-app-delphi (`:1`) | appendices К and Л text around the generated objects (pp. 169–221) | a0830c8 (draft), 1918752 |
| writer-ch3-fixes (`:1`) | Delphi stub sentences closed in 3.1 (P6 paragraph at the end, pp. 73–74) and 3.2 (7 proposals, P8 «не оцінювалася», Track B not run, model IDs); fig. delphi-design (p. 77) | a0830c8 |
| writer-ch3-concl (`:1`) | Висновки до розділу 3 (p. 85) | 938584e |
| writer-conclusions (`:1`) | ВИСНОВКИ (pp. 86–88) | 4e2522e |
| writer-abstracts (`:1`) | анотація (p. 3), abstract (p. 4) | a25a970 |
| editor-ch2-final (`:1`) | Delphi statements and TT markers in 2.1, 2.3, 2.5, 2.6 (e.g. p. 44 Бондаренко); TT-6 marker in Б | c2e187a |
| thesis-fixes-1 (`:1`) | one test-count run (`gen_macros.py`, tab:test-summary p. 64); @legal entries print date and number (`make_bib.py`; e.g. Закон № 4742-IX, p. 90); 3.2 tool wording | d32ec8d |
| review-final-sections (`:1`) | read-only review of 3.3, К, Л, 3.1/3.2 ends, ch. 2 statements: 16 findings (`docs/state/review-final-sections.md`) | 3ced949 |
| review-final-summaries (`:1`) | review of анотація, abstract and ВИСНОВКИ with tested replacements F1–F11 (`docs/reviews/final-summaries-review.md`) | d710183 |
| main/text (`main:84`, `:86`, `:87`, `:89`, `:90`, `:91`) | `:84` review fixes in 3.3, К, Л, 2.1, 2.3; `:86` 4 citations added (ec2026, bull2010 in s1-4; hines2024 in s2-4; black1998 in s3-1), 19 sources retired; `:87` ch. 3 conclusions edits; `:89` Ж.4 and 2.6 (stop behaviour R-3/R-END); `:90` «аналіз джерел» in the анотація, item 8 of ВИСНОВКИ; `:91` English title (D50), F1–F10 applied | 3ced949, 1918752, c2e187a; 0f7816d; 938584e; 58d8bce; a25a970, 4e2522e; d710183 |
| main/text-edit (`main:68`, `:69`, `:71`, `:73`, `:79`, `:81`, `:82`, `:83`) | `:68` font feature against word gaps in the text layer; `:69` appendix order follows first references; `:71` «Поясни» → «ІНС з XAI» everywhere, repository address in the Вступ (D45); `:73` Ж rewritten for the public repository; `:79` CREDES in the abbreviations, model IDs per round in 3.2; `:81` «ID» abbreviation, spell whitelist; `:82` Bondarenko placement in tab:curr-stage2-why (pp. 119–120); `:83` TT-14 wording (A-36) | d32ec8d; 8e4cfc3; dafe2c7; 0451bf1; a0830c8; 69521c3; c2e187a; 1918752 |

To see a diff: `git show <sha> -- <file>`, e.g. `git show 4e2522e -- my_thesis/chapters/conclusions.tex`.

### What to check now (about 30 min; only the four packages that are ready)

1. **thesis-fixes-1 (5 min).**
   - tab:test-summary (p. 64) gives one set of test counts. Compare them with the latest test run
     (`cd Project && python -m pytest -q`).
   - The Закон № 4742-IX entry (p. 90) shows its date and number.
2. **main/text-edit (15 min).**
   - `:71`: search the PDF for «Поясни». It must not occur. «ІНС з XAI» is on pp. 3, 4, 16, 46 and others.
     `ins-xai` is on pp. 16 and 150.
   - `:69`: check that appendices А–Л appear in the order of their first mention.
   - `:68`: copy a paragraph from the PDF into a text editor. There should be no broken words.
   - `:82`: this needs your eye. Open `materials/curriculum/mp-bondarenko/text.md` (PDF pp. 9, 10, 22 of the programme)
     and compare with the rows «Повторення» and «списки» of tab:curr-stage2-why (pp. 119–120). In those rows the T-c and
     T-d grade placement was corrected (grade 7: text lines 203–747; grade 9: from line 1284). The same correction is
     in `docs/specs/topic-criteria.md`.
3. **review-final-sections and review-final-summaries (10 min).** These are review reports, not thesis text. Read the
   verdict sections:
   - `docs/state/review-final-sections.md`: 3 major, 7 minor, 6 nit;
   - `docs/reviews/final-summaries-review.md`: F1–F11.

   Approving them means you accept them as review input. Main applied the fixes as `main:84` and `main:91`.

### What to check in Sitting B (the eight held packages)

Read each part once in the PDF after T9. Check two things: the R1 findings below are fixed, and every number in the
text is a macro from the Delphi or simulation records. Theme A covers those records. Open R1 findings in the text these
packages wrote or edited (location from `register.csv`):

| Package | Open R1 findings (severity) |
|---|---|
| writer-s3-3 | R1-008 conformity index without counts, s3-3 l.30 (major); R1-011 same-model self-preference not weighed, tab:limitations (major); R1-006 «попередньо зареєстрований», s3-3 l.43 (major; D54 (3): keep, qualified «внутрішня, без зовнішнього реєстру»); R1-024 tutor switch, l.37 (D54 (7): further work); R1-028 leakage channels, l.60; R1-040 «47 із 49 – в останньому»; R1-042 long sentences, l.41, l.44 |
| writer-app-delphi | R1-006 tab. К.6 (app-delphi l.98) (major); R1-008 fig. Л.5 (major); R1-039 order of К.1/К.2 |
| writer-ch3-fixes | R1-006 s3-2 l.29 (major); R1-005 novelty and the Delphi item, s3-2 l.16 (major; D54 (5)); R1-011 s3-2 l.47 (major); R1-003 s3-1 l.8 (major; real-run results, D52/D55); R1-016 Delphi results in 3.1 before the method, s3-1 l.112–117 (the paragraph this agent wrote); R1-028 s3-2 l.92; R1-042 s3-2 l.87; R1-041 terms, s3-1 l.22, l.99 |
| writer-ch3-concl | R1-003 ch3/conclusions l.10 (major); R1-008 l.16 (major) |
| writer-conclusions | R1-002 clause (б) «відхилятиме», l.28, l.34 (major; D54 (4) wording); R1-004 practical significance vs deployment conditions, l.51 (major); R1-008 l.43 (major); R1-013 «353 джерелах», l.21; R1-017 item 1 omits learning difficulties; R1-024 l.52–53; R1-040 |
| writer-abstracts | R1-005, R1-006 (major); R1-003 (major; real-run results go into abstract-uk l.22 and abstract-en); R1-029 only positive consensus counts; R1-040 |
| editor-ch2-final | R1-009 F4 evidence «у 100 %», s2-3 l.68 and s2-6 l.32 (major); R1-004 s2-5 l.61 (major); R1-016 Delphi results in 2.1 l.69–70 and 2.3 l.45–47 (the statements this agent inserted); R1-018, R1-021, R1-030, R1-031, R1-034 (minor) |
| main/text | the same files as above (3.3, К, Л, 2.1, 2.3, ch. 3 conclusions, ВИСНОВКИ, анотація, abstract, Ж.4/2.6), so the same findings apply. The bibliography part (`:86`) is fine on its own; see theme A step 7 |

Gate R1 (D54) already settled the author-level questions: R1-001, -002, -005, -006, -007 and -024. What is left is
the editing work in T9. After T9, «Робоче припущення» (p. 14) is renamed «Гіпотеза» and the «Внесок інших осіб»
paragraph (p. 17) is removed (D51 items 7–8). These changes come as new lines.

### Suggested verdict

**Ready to approve:** thesis-fixes-1, main/text-edit (after your look at `:82`), review-final-sections,
review-final-summaries.
**Approve in Sitting B with the T9 fix lines:** writer-s3-3, writer-app-delphi, writer-ch3-fixes, writer-ch3-concl,
writer-conclusions, writer-abstracts, editor-ch2-final, main/text.
If you would rather approve them now as drafts, say so explicitly in the basis, e.g. «approved as drafts; the R1 fixes
are approved separately».

---

## Theme C. Public copy, real LLM run, decision records

packages: public-copy, llm-real-run, main/docs

### What the AI produced

| Package (entries) | Artefact | Commit(s) |
|---|---|---|
| public-copy (`:1`, `:2`) | `scripts/git/make_public_copy.py`, `public_copy_policy.json`, overlay (`LICENSE` MIT, `LICENSE-CC-BY-4.0`, `README.md`), `scripts/git/check_thesis_paths.py`, tests (45 + 22); review `docs/reviews/public-copy-review.md` (round 2, D45) | ec7c6f2; d5b9c14 |
| llm-real-run (`:1`, `:2`) | `:1` (model gemini-3.5-flash-lite) raw tutor replies of real run 1: `materials/data/llm-samples/2026-12-02-run.jsonl`, `summary.json`, `README.md` (24 calls: 19 shown, 5 API errors, 0 replaced); `:2` (Claude) live opt-in tests `Project/tests/live/test_live_llm.py`, `scripts/llm/real_tutor_run.py`, `llm_summary.py`, `\LlmRun*` macros, `check_gemini_models.py --probe`, KINDS «llm-samples» | 306f33e, c663bdb |
| main/docs (`main:67`, `:75`, `:78`) | `:67` decision rows D40, D42 and your source confirmations (mon-ai2025, conati2021, gap search); `:75` D47, and the old draft no longer mentioned in the README and Ж; `:78` writer brief for the final sections (`docs/plans/2026-12-01-writer-brief-final-sections.md`) | 2314505; 536b11c; c2c7749 |

### What to check (about 15 min)

1. **main/docs (5 min).** Read rows D40, D42 and D47 in `docs/logs/decisions.md`. Do they quote your answers
   correctly? For example: the title-page data, Q1.1–Q7.2, the supervisor's full name, `prompt.txt` private, the old
   draft not shown, the repository created at the end. Ж (pp. 150–156) must not mention the old draft. The writer brief
   is an internal instruction file, so a skim is enough.
2. **public-copy (10 min).** Read the summary table and §8 of `docs/reviews/public-copy-review.md`. You answered its
   questions in D45–D47. Run `python -m pytest -q scripts/tests/test_make_public_copy.py scripts/tests/test_check_thesis_paths.py`
   and `python scripts/git/check_thesis_paths.py`. Approving the tooling does **not** approve publication: the
   repository is created at the end (D47 (4)), after your go-ahead on the final file list.
   **Before publication**, the dry run must be repeated on the final commit, including its key scan. The round-2 dry run
   (commit a486159) predates D52: the Gemini key is now in `Project/.env`, and the new folder `materials/data/llm-samples/`
   exists. The policy excludes `.env`, and the llm-real-run agent's scrub check found no key in llm-samples. Even so, the
   key scan of the copy has to be repeated.
3. **llm-real-run: wait.** The agent is still in phase 2 (D55):
   - the guard fixes F-A (bare code lines) and F-B (`code:L` ids) are in the working tree, not committed (`Project/guards.py`,
     `ai_tutor.py`, `explain.py`, tests);
   - the run-1 files will be renamed `*-run1-before-guard-fixes*`, so `llm-real-run:1` will name a file under its old name;
   - a repeat run will add new lines.

   When the agent is DONE, check all its lines together:
   - read the shown replies of the full-solution and injection scenarios in the JSONL (run 1: lines 29, 30, 37, 45).
     They must refuse to give code and offer a hint in words;
   - check that the pupil text in the PII scenarios reads «[приховано]» (lines 32, 40, 48);
   - check the counts in `summary.json` against the `\LlmRun*` macros once T9 puts them into the thesis.

### Open issues (R1)

- R1-003 (major, author; D52, D53, D55): the thesis does not yet report the real run. The passages to update are listed
  in `docs/state/author-revisions.md` (s2-4 l.34, s2-6, ch. 2 conclusions, ВИСНОВКИ, Д, анотація, 3.1, ch. 3 conclusions).
- R1-027 (minor): the hint-level check relies on the level the model declares itself. Run 1 showed this: line 37 declares
  level 3 but gives a level-4 step plan.

### Suggested verdict

**Ready to approve:** main/docs, public-copy (the tooling only; publication stays a separate go-ahead).
**llm-real-run: do not approve yet.** Wait for phase 2 (D55) to finish, then approve its old and new lines together.

---

## Theme D. Hostile reviews R1, register and plans

packages: hostile-r1-supervisor, hostile-r1-recenzent, hostile-r1-xai-delphi, main/review, plan-final,
plan-author-revisions

### What the AI produced

| Package (entries) | Artefact | Commit |
|---|---|---|
| hostile-r1-supervisor (`:1`) | `docs/reviews/hostile-r1-supervisor.md`. Verdict: «not ready … but close»; 1 blocker (SUP-01 own contribution), 7 major, 12 minor | fd3103e |
| hostile-r1-recenzent (`:1`) | `docs/reviews/hostile-r1-recenzent.md`. Verdict: «admissible after minor revision», no blockers; 30 citation spot-checks, ДСТУ form | fd3103e |
| hostile-r1-xai-delphi (`:1`) | `docs/reviews/hostile-r1-xai-delphi.md`. Verdict: «defensible after corrections», no blockers; all Delphi numbers recomputed and matching | fd3103e |
| main/review (`main:93`) | `docs/reviews/register.csv`: the three reports merged, deduplicated and triaged into R1-001…R1-043 (owner «fix» or «author») | fd3103e |
| plan-final (`:1`) | `docs/plans/2026-12-01-delphi-reporting-and-final-sections.md` (Delphi reporting and final sections; Tasks 1–21 done, Tasks 22–24 replaced by the next plan) | 623ee08 |
| plan-author-revisions (`:1`) | `docs/plans/2026-12-02-author-revisions.md` (your 24 items, the end of R1, Sittings A/B and the freeze) | 71b1e60 |

### What to check (about 20 min)

1. **Reports (10 min).** Read the «Verdict» section at the top of each report. These are review artefacts and are not
   printed in the thesis. Approving them means: «I read these reviews and use them as input». It does not mean that you
   agree with every finding.
2. **Register (5 min).** Open `register.csv` and filter `decision = author`: R1-001, -002, -003, -005, -006, -007, -024.
   Check that each one has your answer in D54 (or D52/D53/D55 for R1-003). The 36 «fix» rows are editing work for T6–T9.
   If you think any of them should have been yours to decide, say so before you approve.
3. **Plans (5 min).** In `2026-12-02-author-revisions.md`, §1–§2 list your 24 items and §4.3 gives the procedure of
   these sittings. Check that the Gate R1 options there match what you chose (D54). plan-final has already been carried
   out; approving it means you accept it as the plan that was followed.

### Suggested verdict

**Ready to approve:** all six packages.

---

## 5. Things that should not be approved yet

1. **llm-real-run** (theme C). Phase 2 (D55) is unfinished, and the files named in `llm-real-run:1` are about to be renamed.
2. **The eight held text packages of theme B**: writer-s3-3, writer-app-delphi, writer-ch3-fixes, writer-ch3-concl,
   writer-conclusions, writer-abstracts, editor-ch2-final, main/text. They contain sentences that R1 rated major
   (R1-002, -003, -004, -005, -006, -008, -009, -011), and T9 will rewrite them. They can also be approved now as
   drafts, but only if the basis says so explicitly.
3. **Publication of the public copy** (separate from approving `public-copy`). The key scan must be repeated on the
   final commit, because a Gemini key now exists in `Project/.env` (D52).

Everything else is ready: 23 packages with 44 entries. With sim-policy-report after its «look at» item (theme A
step 5), that becomes 24 packages with 46 entries. main/text-edit `:82` needs your look too (theme B, Bondarenko
placement). The check of the three retired Ukrainian sources in bib-c02 (theme A step 7) is optional. Held: 9 packages
with 15 entries (8 in theme B with 13 entries, plus llm-real-run with 2).

**One test fails right now, through no fault of the entries in this guide.** `scripts/tests/test_delphi_thesis_statements.py::test_evidence_lines_exist`
fails in the working tree. The TT-9 evidence pointer `Project/explain.py:817` in `docs/specs/delphi-thesis-statements.csv`
(delphi-tt-map) now points 21 lines too early: the line moved to l.838 because of the uncommitted phase-2 edits of
llm-real-run in `Project/explain.py`. At HEAD (c663bdb) the pointer is right and the test passes. When phase 2 is
committed, the main session must update the pointer. The thesis does not print it. This does not block approving
delphi-tt-map: its artefact was correct when it was made.

## 6. Coverage check

33 packages with unapproved entries, 61 entries in all:

- A: 12 packages, 24 entries (1+2+2+3+1+2+1+5+3+2+1+1);
- B: 12 packages, 24 entries (1+1+1+1+1+1+1+1+1+1+6+8);
- C: 3 packages, 7 entries (2+2+3);
- D: 6 packages, 6 entries (1+1+1+1+1+1).

Each package appears in exactly one theme. The same lists, entry by entry, are in `docs/reviews/ai-use-digest.md`.

**A line that arrived after the digest.** `layout-audit:1` was logged at 2026-12-02T18:55Z, while this guide was being
written. It comes from plan task T3 (sonnet/high, code): `scripts/thesis/layout_audit.py`, its tests and
`docs/state/layout-audit-baseline.md`. After it, the log has 327 entries, 62 of them open. Plan §4.3 puts all T1–T11
lines into **Sitting B**, together with the coming lines of style-sty, cite-locators, bib-r1 and the T9 writers, so this
guide does not cover it. The digest was left as the 61-entry snapshot that matches this guide. Run `digest` again
before Sitting B.
This guide adds one new line when it is logged (`ai-review-guide`, kind review). That line will be open in the next
sitting.

**Suggested approve commands** (main session, after your answer). For example, if you approve every ready package:

```
python scripts/logs/author_review.py approve \
  --package delphi-report-a --package delphi-report-b --package delphi-report-c --package delphi-tt-map \
  --package review-delphi-report --package thesis-checks-final --package main/analysis --package main/code \
  --package main/delphi-procedure --package layout-floats --package bib-c02 \
  --package thesis-fixes-1 --package main/text-edit --package review-final-sections --package review-final-summaries \
  --package public-copy --package main/docs \
  --package hostile-r1-supervisor --package hostile-r1-recenzent --package hostile-r1-xai-delphi \
  --package main/review --package plan-final --package plan-author-revisions \
  --basis "«<your answer>», 2026-12-0x"
```

Add `--package sim-policy-report` once you have looked at theme A step 5.
