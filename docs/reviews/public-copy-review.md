# Public copy of the repository (ins-xai): review for the author, round 2

Prepared by agent `public-copy` on 2026-12-02. It applies the author's decisions D45 (2026-12-01) to the dry run of round 1, which followed D42 Q3.1.

**Nothing has been published.** No GitHub repository was created and nothing was pushed. Under D45, creating `Daenox/ins-xai` still needs the author's explicit go-ahead after he has seen this file list.

## Summary: what changed per D45

| D45 | Change in the copy | Result of the dry run |
|---|---|---|
| (1) The system name is «ІНС з XAI» | `README.md` uses only «ІНС з XAI»; the repository is `ins-xai`. | «Поясни» remains only in historical records (§6.4). |
| (2) The thesis is not published | One rule excludes all of `my_thesis/` (sources, figures, generated files, build, PDF). The README says that the thesis text is not part of the repository. | No file under `my_thesis/` is included. The thesis still prints 12 paths that are not in the copy (§7). |
| (3) Windows login in paths kept | The `user_path` rule stays report-only. | 14 376 hits in 182 files, all unchanged, so their recorded checksums stay valid. |
| (4) Sentinel key published | Include rule for `materials/delphi/bank/sentinels.private.json`; any other `*.private.*` file stays excluded. | Included. The key scan finds no key anywhere (`ok: true`). The pre-registration hash in amendment A1 and `R*-inputs.sha256` can now be checked. |
| (5) Repository `Daenox/ins-xai` | Used in the README and the CC BY notice. | — |
| (6) AI working records public | `CLAUDE.md`, `.claude/agents/`, `docs/state/`, `docs/logs/` (incl. `ai-use-approvals.jsonl`), `docs/reviews/` are included. | Included in full. |
| (7) Abstracts stripped | New policy transform `strip_abstracts`: removes the keys `abstract` and `abstract_inverted_index` at any depth from `materials/searches/raw/**/*.json`. The JSON layout is kept; the manifest records each change. | 33 files changed, 496 keys removed; none needed reformatting. An independent check found all 43 raw files free of abstracts and otherwise identical to HEAD (§5). |
| (8) Licence holders: author and supervisor | `LICENSE` (MIT), `LICENSE-CC-BY-4.0` notice and README name both holders. | Supervisor's full name comes from a legacy file; please confirm (Q2). |

**The copy at a glance** (commit `a486159` plus the 3 overlay files):

- **Included:** 1 681 files, 94.23 MB. No file is over 50 MB.
- **Excluded:** 1 294 files, 531.26 MB.

**Checks:**

- **Key scan:** clean.
- **Personal data:** e-mail addresses remain only in OpenAlex affiliation strings, and all of them are redacted.
- **Name:** «Поясни» does not appear in the app or the README.

**Open questions:** Q1–Q6 in §8. Q1 is about fixing the thesis paths before the defence.

## 1. Tools and how the copy is made

**Tools:**

- `scripts/git/make_public_copy.py` copies the copy. It has 45 tests in `scripts/tests/test_make_public_copy.py`, all passing.
- `scripts/git/check_thesis_paths.py` is new; see §7. It has 22 tests in `scripts/tests/test_check_thesis_paths.py`, all passing.

**Policy:** `scripts/git/public_copy_policy.json`. It holds:

- ordered rules: the first match wins, each rule states a reason, and a path that no rule matches is excluded;
- scan rules;
- the new `transforms` section;
- the new `expected_absent` list, which `check_thesis_paths.py` uses.

**What gets copied:**

- Source: the files committed at `HEAD`. Untracked files, ignored files and uncommitted edits are never copied.
- Overlay, added at the root of the copy from `scripts/git/public_copy_overlay/`:
  - `LICENSE`: MIT;
  - `LICENSE-CC-BY-4.0`: a notice, then the official legal code, unchanged (sha256 of the legal-code part `9ba9550a…`, as downloaded);
  - `README.md`: Ukrainian.

**Reports:** written next to the copy, never inside it.

- `manifest.json` gives every path with its status, reason, size and sha256. Changed files also carry `sha256_original`, plus `transforms` and/or `redactions`.
- `scan-report.json` lists the masked hits and a summary.

**Dry run of round 2:**

- copy: `C:\Users\Daenox\AppData\Local\Temp\claude\b8c2531c7825f149\e11f8bfc-0872-47d7-bc0a-8a303ea28083\scratchpad\public-copy-r2\`
- reports: `C:\Users\Daenox\AppData\Local\Temp\claude\b8c2531c7825f149\e11f8bfc-0872-47d7-bc0a-8a303ea28083\scratchpad\public-copy-r2.report\`

**History:** the public repository must start from a **fresh single commit** made in the copy directory, never from the private history. The private history contains every excluded file: the signature, the built PDFs, publisher PDFs, other students' works, the supervisor's workspace and the legacy draft.

**After the tools are committed, re-run the copy:**

```
python scripts/git/make_public_copy.py --target <new dir outside the repo>
```

This dry run used the tools from the working tree. Once committed, the tools, policy and overlay fall under `scripts/**` and become part of the copy.

## 2. Totals

| | Files | Size |
|---|---:|---:|
| Tracked at `a486159` (+ 3 overlay files) | 2 975 | 625.49 MB |
| **Included** | **1 681** | **94.23 MB** (94 229 923 bytes) |
| Excluded | 1 294 | 531.26 MB |

## 3. What is included, by area

| Area | Files | Size | Contents |
|---|---:|---:|---|
| `materials/delphi` | 720 | 74.70 MB | simulated Delphi: bank (incl. the sentinel key), packets, instruments, prompts, responses, transcripts, audits, analysis |
| `materials/searches` | 62 | 10.64 MB | search logs (md) and raw Crossref/OpenAlex/arXiv responses (json, abstracts stripped) |
| `docs` | 283 | 3.92 MB | plans, specs, ADRs, decisions, state files, AI-use log and approvals, reviews |
| `scripts` | 237 | 2.15 MB | research and thesis-preparation scripts with tests and fixtures |
| `materials/sources` | 274 | 1.09 MB | meta.json + notes.md per source |
| `Project` | 40 | 0.82 MB | the Flask app ІНС з XAI: code, course content, templates, tests |
| `materials/data` | 14 | 0.78 MB | simulation results, examples, gap screening |
| `.claude` | 14 | 0.06 MB | Delphi panelist agent definitions |
| `(root files)` | 8 | 0.05 MB | CLAUDE.md, тема.txt, requirements-dev.txt, .gitignore, .gitattributes + overlay LICENSE, LICENSE-CC-BY-4.0, README.md |
| `materials/curriculum` | 28 | 0.03 MB | meta.json + notes.md per curriculum document |
| `materials/regulations` | 1 | 0.00 MB | own provenance note |
| **Total** | **1681** | **94.23 MB** | |

The full list of included files is in Appendix A.

## 4. What is excluded and why

### 4.1 By reason

| Reason (policy rule) | Files | Size |
|---|---:|---:|
| third-party full texts: publisher/preprint PDFs, HTML snapshots, screenshots, extracted texts (no redistribution licence recorded) | 419 | 333.19 MB |
| other students' works given by the department as examples (third-party, not ours to licence) | 359 | 38.90 MB |
| copy of the supervisor's course workspace (third-party) | 232 | 92.18 MB |
| the thesis itself is not published (D45 (2)): LaTeX sources, figures, generated files, build and PDF; the official copy is in the university repository | 112 | 10.10 MB |
| copies of official and model-curriculum documents (PDF, OCR, page images, extracted text); cite by URL | 80 | 36.59 MB |
| copies of university regulations (text and page images) | 51 | 15.25 MB |
| snapshots of third-party web pages | 27 | 1.50 MB |
| copies of university regulations and the law (third-party documents; cite by URL) | 3 | 1.34 MB |
| author's local working notes (prompt.txt: original brief with local paths; see open question) | 3 | 0.00 MB |
| local tool settings, lock and editor files; not needed to reproduce anything | 2 | 0.00 MB |
| legacy low-quality draft (not the thesis; raw material only) | 2 | 0.10 MB |
| scanned handwritten signature of the author | 2 | 0.11 MB |
| publisher PDFs of the author's papers (co-authored; CC BY 4.0 and CC BY-NC-ND 4.0); link by DOI instead | 2 | 1.99 MB |

### 4.2 By area

| Area | Files | Size |
|---|---:|---:|
| `materials/sources` | 419 | 333.19 MB |
| `Методика викладання комп'ютерних наук` | 232 | 92.18 MB |
| `Приклади робіт` | 359 | 38.90 MB |
| `materials/curriculum` | 80 | 36.59 MB |
| `materials/regulations` | 51 | 15.25 MB |
| `my_thesis` | 113 | 10.16 MB |
| `publications` | 2 | 1.99 MB |
| `materials/searches` | 27 | 1.50 MB |
| `common` | 3 | 1.34 MB |
| `(root files)` | 5 | 0.10 MB |
| `materials/legacy` | 1 | 0.06 MB |
| `.claude` | 1 | 0.00 MB |
| `Project` | 1 | 0.00 MB |
| **Total** | **1294** | **531.26 MB** |

### 4.3 Notes on the exclusions

- **The thesis (`my_thesis/`).** The whole folder is excluded: LaTeX sources, figures (incl. the scanned signature and the papers' first pages), generated files, `build/` and the final PDF. This also removes round 1's questions about the licence of `kdpu-master.sty` and the papers' first-page images.
- **Signature.** `signature.png` at the repository root is also excluded, by the rule `**/signature.png`.
- **Third-party full texts.** For each source only `meta.json` and `notes.md` are kept. No `meta.json` records a redistribution licence, so no open-access full text is kept.
- **`common/`, `publications/`, `Приклади робіт/`, `Методика викладання комп'ютерних наук/`, the legacy draft, working notes and local settings** are excluded as in round 1.

## 5. Transforms: abstracts stripped (D45 (7))

- **Scope:** `materials/searches/raw/**/*.json`, the raw Crossref and OpenAlex responses. The keys `abstract` and `abstract_inverted_index` are removed wherever they occur. Every other key is kept, including keys whose names merely contain the word.
- **Layout:**
  - The file is re-serialised with the same `json.dumps` settings that reproduce the original exactly (indent 2 or none; `ensure_ascii` true or false). The output differs from the original only by the removed keys.
  - If no setting reproduced the original, the manifest would mark the file `reformatted: true`. None needed it.
- **Order and failures:** the transform runs before the scan. A raw file that is not valid JSON would be excluded with the reason `transform … failed`. None failed.
- **Result:** 33 of the 43 raw JSON files contained abstracts; 496 keys were removed.
  - Independent check (`git show` of each original, keys dropped, compared with the copy): all 43 files are abstract-free and otherwise identical.
  - The 6 files that also had e-mail redactions are identical to "original, keys dropped, then e-mails redacted".
- **Hash records:** none of the changed raw files has its sha256 recorded anywhere, so no integrity record breaks.
- **Not in scope:** 12 test fixtures in `scripts/tests/fixtures/lit/` (Crossref, OpenAlex and arXiv responses) still contain abstracts. No script reads them. See Q4.

## 6. Scan findings (included files)

Matches are masked in `scan-report.json`; no address, number or key is printed here.

### 6.1 E-mail addresses: 20 in 6 files, all redacted to `<email>`

All 20 are researchers' addresses in OpenAlex `raw_affiliation_string` fields:

| File | Lines |
|---|---|
| `materials/searches/raw/2026-11-28-explainable-intelligent-tutoring-system-programming-secondar.json` | 3820, 3825, 16109, 16114 |
| `materials/searches/raw/2026-11-28-explanations-learner-model-k-12-computer-science.json` | 9027, 9033 |
| `materials/searches/raw/2026-11-28-intelligent-tutoring-systems-meta-analysis.json` | 1601, 1606 |
| `materials/searches/raw/2026-11-28-simulated-students-educational-technology.json` | 4892, 4898 |
| `materials/searches/raw/2026-11-29-generative-ai-tutor-harms-learning-experiment-49ae65.json` | 11034–11036, 11042, 11048, 11054, 11141, 11147 |
| `materials/searches/raw/2026-11-29-large-language-models-education-2b8626.json` | 6298, 6304 |

The line numbers are those of the copy, after the abstracts were stripped. Round 1's test-fixture addresses are gone: the app fixture now uses a reserved domain, and this tool's tests build their addresses at run time. The app tests pass in the copy (§6.5).

### 6.2 Phone numbers: 6 in 2 files, reported and unchanged

All are synthetic inputs of the PII-redactor tests: `Project/tests/test_ai_tutor.py:148` and `Project/tests/test_guards.py:53–57`.

### 6.3 API keys and the sentinel key

- **API keys:** no hit (`blocked: 0`).
- **Sentinel key:** `sentinels.private.json` is included and passes the key scan.

### 6.4 Windows user paths (D45 (3)) and the old name

- **User paths:** 14 376 hits in 182 files, unchanged.
  - They are almost all in the Delphi transcripts, prompts, audits and `materials/delphi/manifest.json`, plus `docs/logs`, `docs/plans`, `docs/state` and a few scripts and tests.
  - They show only the local Windows login, which is the same handle as the GitHub account.
- **«Поясни» (in quotation marks): 53 hits in 15 files.**
  - App, README, `materials/` and `scripts/` (apart from the tool files below): none.
  - Historical records, kept by D45 (1):
    - `docs/logs/decisions.md` (D17, D42, D45);
    - `docs/logs/ai-use-approvals.jsonl:169–186`;
    - `docs/logs/ai-use/main.jsonl:71`;
    - `docs/reviews/ai-use-author-review.md`;
    - this review (round-1 text, D45 quotes);
    - `docs/state/{main, ai-author-review-guide, delphi-report-c, delphi-tt-map, public-copy, spec-framing, writer-s2-2}.md`.
  - The specification `docs/specs/thesis-framing.md`: 5 hits, at lines 3, 210, 353 (twice) and 400. These are the G1 framing record and the naming options. See Q5.
  - This tool's own files: the policy's scan-rule note and the scan-rule test.

### 6.5 Does the copy work on its own?

Both test suites were run inside copies of the dry-run copy (`apptest/` and `scripttest/` in the scratchpad), with no access to the private repository.

**App tests** (`cd Project; python -m pytest -q`): **518 passed, 1 skipped.** Round 1's failure (the redacted fixture address) is gone.

**Script tests** (`python -m pytest scripts/tests -q -m "not network"`): **1192 passed, 13 failed, 5 deselected.** By cause:

| Cause | Failing tests |
|---|---|
| need `my_thesis/` (`specs/sections.yaml`, `kdpu-master.sty`, `bib/*.bib`, `generated/code/`) | `test_claims_specs.py` (3), `test_delphi_thesis_statements.py` (2), `test_gen_macros.py` (2, incl. `test_kdpuplural_lualatex`), `test_content_citekeys.py` (1 of 2: citekeys are checked against `my_thesis/bib/*.bib`), `test_gen_code_listings.py` (1: listings in `my_thesis/generated/code/`) |
| need an excluded curriculum text (`materials/curriculum/ds898/informatics_app13-14.md`) | `test_content_citekeys.py` (1 of 2) |
| depend on where the repository sits on disk: the Delphi prompts record the absolute path of the original repository (research records, D45 (3)), so the check fails in any other location | `test_delphi_r2.py::test_r2_prompts_list_every_instrument_part_with_absolute_paths`, the same test in `test_delphi_r3.py` |
| fails on HEAD `a486159`; passes in the working tree, where `scripts/delphi/report_app.py` and its tests have uncommitted edits by another agent; re-check after they are committed | `test_delphi_report_tables.py` (1) |

## 7. Paths printed by the thesis (`check_thesis_paths.py`)

D45 (2) requires that every path or file name the thesis prints points to the public repository and exists there.

**How the tool works:**

- It reads every `.tex` file under `my_thesis/` (including `generated/`, but not `build/`) from the working tree, and ignores comments.
- It collects the paths printed by `\texttt`, `\path`, `\url`, `\nolinkurl`, `\href`, `\verb`, `\lstinline` and in `verbatim`-like blocks, with `\_` and similar escapes undone.
- It resolves each path against the files at HEAD: as an exact file, as a directory, or by suffix for bare names such as `student_model.py` or `content/curriculum.json`.
- It classifies the matches with the policy.
- It skips web routes (`/api/check`), record-schema ids (`decision/1`, `tutor/2`), URLs other than the repository's, DOIs, versions and options.
- Files created locally (`.env`, `*.db`) are listed in the policy's `expected_absent` and reported as notes, not as problems.

**Result** (thesis working tree, HEAD `a486159`): 146 printed paths, 4 expected-absent notes, **12 problems at 10 distinct paths**, exit code 1.

| Where | Path printed | Why it is a problem |
|---|---|---|
| `my_thesis/appendices/app-artefacts.tex:15` | `my_thesis/` | thesis not published (D45 (2)); the item lists the folder as part of the repository |
| `my_thesis/appendices/app-artefacts.tex:19` | `publications/` | excluded (publisher PDFs; link by DOI) |
| `my_thesis/appendices/app-artefacts.tex:20` | `common/` | excluded (university regulations and the law; third-party) |
| `my_thesis/appendices/app-artefacts.tex:62` | `my_thesis/figures/screens` | thesis not published (output folder of the screen-capture command) |
| `my_thesis/appendices/app-artefacts.tex:83` | `my_thesis/generated/` | thesis not published (where the generators write) |
| `my_thesis/generated/ai_use_appendix.tex:108` | `my_thesis/chapters/` | thesis not published (AI-use table by area) |
| `my_thesis/generated/ai_use_appendix.tex:109` | `my_thesis/appendices/` | same |
| `my_thesis/generated/ai_use_appendix.tex:110` | `my_thesis/generated/` | same |
| `my_thesis/generated/ai_use_appendix.tex:111` | `my_thesis/figures/` | same |
| `my_thesis/generated/ai_use_appendix.tex:112` | `my_thesis/` | same |
| `my_thesis/generated/app_traceability.tex:26` | `my_thesis/appendices/app-lessons.tex` | thesis not published (traceability row C10; source `docs/specs/traceability.csv`) |
| `my_thesis/generated/app_traceability.tex:27` | `.claude/agents/delphi-panelist.md` | **not in the repository at HEAD.** The agent files are `.claude/agents/delphi-panelist-p01.md` … `-pl2.md`; the template is `docs/specs/delphi/delphi-panelist.agent.md`. Row C11; source `docs/specs/traceability.csv` |

**Expected absent (notes, not problems):**

- `.env` at `app-artefacts.tex:30,33`;
- `Project/ins.db` at `app-artefacts.tex:53`;
- `ins.db` at `figures/tikz/architecture.tex:44`.

The user creates these files, or the app does when it runs; they are never in a repository.

**Not caught by the tool:** four unwritten sections print `specs/sections.yaml` in plain text inside `\stub{…}`:

- `app-delphi.tex:4`;
- `app-delphi-results.tex:4`;
- `ch3/conclusions.tex:4`;
- `ch3/s3-3.tex:4`.

These stubs disappear when the sections are written.

## 8. Open questions

**Q1. Thesis paths not in the public copy** (§7; for the main session and the author before the defence). The thesis is not mine to edit. Options:

- **`app-artefacts.tex`:** rewrite items 15, 19 and 20 to describe the public repository. Either drop `my_thesis/`, `publications/` and `common/`, or say that they are not part of it. Then change the output folders at lines 62 and 83 into a description that does not name `my_thesis/`.
- **AI-use table (`ai_use_appendix.tex:108–112`):** this table is generated from the AI-use log by area. Either keep the areas but print them without `my_thesis/` paths (e.g. «текст розділів роботи»), or add a note that these areas belong to the thesis, which is in the university repository.
- **Traceability rows C10/C11** (`docs/specs/traceability.csv`):
  - replace `my_thesis/appendices/app-lessons.tex` with the appendix name;
  - fix `.claude/agents/delphi-panelist.md` to an existing path: `docs/specs/delphi/delphi-panelist.agent.md`, or `.claude/agents/delphi-panelist-p01.md`…
- **Re-check:** `python scripts/git/check_thesis_paths.py` should then exit 0.

**Q2. The supervisor's full name.**

- The licence holders are written as «Харченко Олександр Євгенович» and «Семеріков Сергій Олексійович», with the Latin forms Oleksandr Ye. Kharchenko and Serhiy O. Semerikov.
- The author's full name is in `my_thesis/front/thesisdata.tex:4`.
- The thesis data and the papers give the supervisor only as «Семеріков С. О.» or «Serhiy O. Semerikov». His full patronymic appears in the repository **only** in the legacy draft, `materials/legacy/draft-accepted.txt:9`, which is excluded from the copy.
- Please confirm the spelling. D45 (8) also requires the supervisor's agreement before publication.

**Q3. `expected_absent`.** I added `.env` and `*.db` to the policy so that the path check treats them as local files. Confirm, or remove the list so that they count as problems.

**Q4. Abstracts in test fixtures.** 12 files in `scripts/tests/fixtures/lit/` still contain abstracts. No script reads the abstracts, so the transform could also cover `scripts/tests/fixtures/lit/*.json`. D45 (7) names only the raw search responses. Extend the transform?

**Q5. `docs/specs/thesis-framing.md`.** It still contains «Поясни» (the G1 framing record, including the naming options table). Is it a historical record to keep as it is, or should a note point to D45?

**Q6. Scripts that need `my_thesis/`.** Some script tests and generators read or write `my_thesis/` (§6.5). In the public copy they fail or have nothing to work on. Options:

- mark those tests as needing the thesis (e.g. skip them when `my_thesis/` is absent);
- add a line to the README.

These are the 13 failing script tests from §6.5. All except the `test_delphi_report_tables.py` case come from the public copy's design:

- 10 need `my_thesis/`;
- 1 needs an excluded curriculum text;
- 2 depend on the absolute repository location recorded in the Delphi prompts.

Proposal (for the main session): a marker or skip condition, e.g. `pytest.mark.needs_thesis` and `needs_private_materials`, skipped when the files are absent, and a matching skip for the two location-bound Delphi checks when the repository root differs from the recorded one. The copy's tests would then pass without these files.

**Q7. `prompt.txt`.**

- It is the original project brief to the AI, with local paths. D45 (6) names the AI working records to publish, and `prompt.txt` is not among them, so it stays excluded (the policy reason says «see open question»).
- Should it be published with the other AI records?

## Appendix A. Included files (1 681; commit `a486159` + overlay)

Every included path, grouped by top-level area, with its size in bytes. Marks:

- `*`: e-mail redaction;
- `†`: abstracts stripped.

Sizes and sha256 are also in `manifest.json`.

<details><summary><code>(root files)</code> — 8 files</summary>

```
.gitattributes  313
.gitignore  359
CLAUDE.md  18363
LICENSE  1235
LICENSE-CC-BY-4.0  19543
README.md  9499
requirements-dev.txt  686
тема.txt  184
```

</details>

<details><summary><code>.claude</code> — 14 files</summary>

```
.claude/agents/delphi-panelist-p01.md  3961
.claude/agents/delphi-panelist-p02.md  3961
.claude/agents/delphi-panelist-p03.md  3961
.claude/agents/delphi-panelist-p04.md  3961
.claude/agents/delphi-panelist-p05.md  3961
.claude/agents/delphi-panelist-p06.md  3961
.claude/agents/delphi-panelist-p07.md  3961
.claude/agents/delphi-panelist-p08.md  3961
.claude/agents/delphi-panelist-p09.md  3961
.claude/agents/delphi-panelist-p10.md  3961
.claude/agents/delphi-panelist-p11.md  3961
.claude/agents/delphi-panelist-p12.md  3961
.claude/agents/delphi-panelist-pl1.md  3961
.claude/agents/delphi-panelist-pl2.md  3961
```

</details>

<details><summary><code>Project</code> — 40 files</summary>

```
Project/.env.example  1068
Project/ai_tutor.py  25384
Project/app.py  54249
Project/content.py  21297
Project/content/curriculum.json  118594
Project/db.py  33557
Project/explain.py  59854
Project/guards.py  10076
Project/misconceptions.py  38716
Project/pytest.ini  42
Project/requirements-dev.txt  10
Project/requirements.txt  48
Project/selector.py  19291
Project/student_model.py  16543
Project/templates/_tutor_reply.html  1426
Project/templates/about_ai.html  2274
Project/templates/admin.html  9854
Project/templates/ai_notice.html  933
Project/templates/base.html  2694
Project/templates/course.html  21807
Project/templates/login.html  1599
Project/templates/student.html  4713
Project/templates/teacher.html  13296
Project/templates/teacher_student.html  13350
Project/tests/conftest.py  4823
Project/tests/e2e/test_smoke.py  3231
Project/tests/fixtures/curriculum_test.json  24101
Project/tests/test_ai_tutor.py  32271
Project/tests/test_architecture.py  3113
Project/tests/test_attempts.py  15389
Project/tests/test_baseline.py  20101
Project/tests/test_content.py  23202
Project/tests/test_explain.py  38068
Project/tests/test_guards.py  10083
Project/tests/test_misconceptions.py  39846
Project/tests/test_security.py  23412
Project/tests/test_selector.py  21721
Project/tests/test_student_model.py  25052
Project/tests/test_transparency.py  51228
Project/tests/test_xai_integration.py  14255
```

</details>

<details><summary><code>docs</code> — 283 files</summary>

```
docs/adr/ADR-001-engine.md  3391
docs/adr/ADR-002-bibliography.md  2097
docs/adr/ADR-003-student-model.md  1923
docs/adr/ADR-004-simulated-delphi.md  1782
docs/adr/ADR-005-state-and-logs.md  1451
docs/logs/ai-use-approvals.jsonl  133905
docs/logs/ai-use/ai-author-review-guide.jsonl  685
docs/logs/ai-use/ai-author-review-tool.jsonl  1260
docs/logs/ai-use/appendix-code-expl.jsonl  884
docs/logs/ai-use/appendix-data.jsonl  1067
docs/logs/ai-use/check-gemini-models.jsonl  352
docs/logs/ai-use/curriculum.jsonl  281
docs/logs/ai-use/delphi-a1-fixes.jsonl  2328
docs/logs/ai-use/delphi-items.jsonl  758
docs/logs/ai-use/delphi-neutrality-review.jsonl  280
docs/logs/ai-use/delphi-panel.jsonl  60716
docs/logs/ai-use/delphi-r1-riskcode.jsonl  546
docs/logs/ai-use/delphi-r2-neutrality.jsonl  739
docs/logs/ai-use/delphi-r2-qual.jsonl  2256
docs/logs/ai-use/delphi-r2-revisions.jsonl  1413
docs/logs/ai-use/delphi-r2-riskcode.jsonl  342
docs/logs/ai-use/delphi-r2-tooling-a.jsonl  1453
docs/logs/ai-use/delphi-r2-tooling-b.jsonl  454
docs/logs/ai-use/delphi-r3-close.jsonl  801
docs/logs/ai-use/delphi-r3-neutrality.jsonl  716
docs/logs/ai-use/delphi-r3-qual.jsonl  814
docs/logs/ai-use/delphi-r3-tooling-a.jsonl  680
docs/logs/ai-use/delphi-r3-tooling-b.jsonl  867
docs/logs/ai-use/delphi-report-a.jsonl  515
docs/logs/ai-use/delphi-stats.jsonl  274
docs/logs/ai-use/delphi-tooling.jsonl  595
docs/logs/ai-use/delphi-tt-map.jsonl  985
docs/logs/ai-use/editor-ch1.jsonl  544
docs/logs/ai-use/editor-ch2.jsonl  460
docs/logs/ai-use/latex-skeleton.jsonl  916
docs/logs/ai-use/lit-delphi.jsonl  652
docs/logs/ai-use/lit-its.jsonl  565
docs/logs/ai-use/lit-llm.jsonl  1460
docs/logs/ai-use/lit-norm.jsonl  667
docs/logs/ai-use/lit-novice.jsonl  498
docs/logs/ai-use/lit-ped.jsonl  901
docs/logs/ai-use/lit-scripts.jsonl  475
docs/logs/ai-use/lit-xai.jsonl  576
docs/logs/ai-use/lit-xaied.jsonl  609
docs/logs/ai-use/main.jsonl  36091
docs/logs/ai-use/notes-app-curriculum.jsonl  414
docs/logs/ai-use/notes-s1-1.jsonl  396
docs/logs/ai-use/plan-final.jsonl  358
docs/logs/ai-use/plan-r2.jsonl  400
docs/logs/ai-use/plan-r3.jsonl  380
docs/logs/ai-use/public-copy.jsonl  658
docs/logs/ai-use/reg-extractor.jsonl  277
docs/logs/ai-use/review-delphi-r3-tooling.jsonl  346
docs/logs/ai-use/self-notes.jsonl  510
docs/logs/ai-use/spec-asbuilt-fixes.jsonl  510
docs/logs/ai-use/spec-delphi.jsonl  1145
docs/logs/ai-use/spec-framing.jsonl  957
docs/logs/ai-use/spec-literature.jsonl  1659
docs/logs/ai-use/spec-methodology.jsonl  737
docs/logs/ai-use/spec-xai-software.jsonl  1038
docs/logs/ai-use/thesis-checks-final.jsonl  762
docs/logs/ai-use/thesis-checks.jsonl  1683
docs/logs/ai-use/thesis-fixes-1.jsonl  920
docs/logs/ai-use/vor-ingest.jsonl  437
docs/logs/ai-use/wp0.jsonl  362
docs/logs/ai-use/wp1-security.jsonl  399
docs/logs/ai-use/wp10-screens.jsonl  393
docs/logs/ai-use/wp2a-content.jsonl  515
docs/logs/ai-use/wp2b-wp5b.jsonl  1153
docs/logs/ai-use/wp3-wp4-model-selector.jsonl  351
docs/logs/ai-use/wp6-explain.jsonl  574
docs/logs/ai-use/wp7a-wp5a-guards-detectors.jsonl  361
docs/logs/ai-use/wp7b-tutor.jsonl  564
docs/logs/ai-use/wp8-fixes.jsonl  501
docs/logs/ai-use/wp8-review.jsonl  256
docs/logs/ai-use/wp8-transparency.jsonl  870
docs/logs/ai-use/wp9-sim.jsonl  1218
docs/logs/ai-use/writer-app-curriculum.jsonl  733
docs/logs/ai-use/writer-app-lessons.jsonl  618
docs/logs/ai-use/writer-ch-concl.jsonl  509
docs/logs/ai-use/writer-intro.jsonl  1035
docs/logs/ai-use/writer-s1-1.jsonl  664
docs/logs/ai-use/writer-s1-2.jsonl  594
docs/logs/ai-use/writer-s1-3.jsonl  1124
docs/logs/ai-use/writer-s1-4.jsonl  832
docs/logs/ai-use/writer-s2-1.jsonl  671
docs/logs/ai-use/writer-s2-2.jsonl  798
docs/logs/ai-use/writer-s2-3.jsonl  874
docs/logs/ai-use/writer-s2-4.jsonl  714
docs/logs/ai-use/writer-s2-5.jsonl  671
docs/logs/ai-use/writer-s2-6.jsonl  946
docs/logs/ai-use/writer-s3-1-rev.jsonl  662
docs/logs/ai-use/writer-s3-1.jsonl  637
docs/logs/ai-use/writer-s3-2.jsonl  938
docs/logs/check_thesis-draft.json  46973
docs/logs/decisions.md  31586
docs/logs/fmtutil.log  825813
docs/logs/install-chain.log  66880
docs/logs/pip-install.log  55801
docs/logs/playwright-install.log  10808
docs/logs/tex-smoke.json  538
docs/logs/tlmgr-dryrun.txt  129858
docs/logs/tlmgr-install.log  143563
docs/logs/updmap.log  2492
docs/logs/verify_bib-2026-11-27.json  582
docs/logs/verify_bib/age-novice/verify_bib-2026-11-27.json  5409
docs/logs/verify_bib/age-novice/verify_bib-2026-11-28.json  6474
docs/logs/verify_bib/chapter-series-fix/verify_bib-2026-11-28.json  1746
docs/logs/verify_bib/delphi/verify_bib-2026-11-29.json  2870
docs/logs/verify_bib/delphi/verify_bib-2026-11-30.json  7634
docs/logs/verify_bib/its-sm/verify_bib-2026-11-27.json  1045
docs/logs/verify_bib/its-sm/verify_bib-2026-11-28.json  4451
docs/logs/verify_bib/llm-cs/verify_bib-2026-11-28.json  2534
docs/logs/verify_bib/llm-cs/verify_bib-2026-11-29.json  2213
docs/logs/verify_bib/norm-ua/verify_bib-2026-11-29.json  3378
docs/logs/verify_bib/pedagogy/verify_bib-2026-11-28.json  2189
docs/logs/verify_bib/pedagogy/verify_bib-2026-11-29.json  3587
docs/logs/verify_bib/reg-intl/verify_bib-2026-11-29.json  2066
docs/logs/verify_bib/ua-sci/verify_bib-2026-11-29.json  2687
docs/logs/verify_bib/xai-core/verify_bib-2026-11-27.json  649
docs/logs/verify_bib/xai-core/verify_bib-2026-11-28.json  6731
docs/logs/verify_bib/xaied/verify_bib-2026-11-27.json  401
docs/logs/verify_bib/xaied/verify_bib-2026-11-28.json  4220
docs/plans/2026-11-26-master-plan.md  61459
docs/plans/2026-11-30-delphi-r2.md  69609
docs/plans/2026-11-30-writer-brief-ch2-ch3.md  6586
docs/plans/2026-12-01-delphi-r3.md  75106
docs/plans/2026-12-01-delphi-reporting-and-final-sections.md  69492
docs/plans/lit-agent-brief.md  3457
docs/reviews/ai-use-author-review.md  42132
docs/reviews/ai-use-digest.md  131510
docs/reviews/public-copy-review.md  110329
docs/reviews/wp8-review.md  17904
docs/specs/ai-policy-requirements.md  5991
docs/specs/claims-ledger.md  28519
docs/specs/curriculum-survey.md  48191
docs/specs/delphi-protocol.md  148497
docs/specs/delphi-thesis-statements.csv  12846
docs/specs/delphi/amendment-A1.md  49248
docs/specs/delphi/delphi-panelist.agent.md  3957
docs/specs/glossary.md  44362
docs/specs/lesson-methodology.md  63630
docs/specs/literature-plan.md  130717
docs/specs/regulation-requirements.md  81048
docs/specs/software-spec.md  82037
docs/specs/style-guide.md  35075
docs/specs/thesis-framing.md  63311
docs/specs/topic-criteria.md  36378
docs/specs/traceability.csv  16948
docs/specs/xai-design.md  102432
docs/state/ai-author-review-guide.md  4787
docs/state/ai-author-review-tool.md  4737
docs/state/appendix-code-expl.md  4348
docs/state/appendix-data.md  4105
docs/state/check-gemini-models.md  513
docs/state/curriculum.md  9309
docs/state/delphi-a1-fixes.md  8591
docs/state/delphi-items.md  8796
docs/state/delphi-neutrality-review.md  4003
docs/state/delphi-r1-riskcode.md  6151
docs/state/delphi-r2-neutrality.md  3545
docs/state/delphi-r2-qual.md  28923
docs/state/delphi-r2-revisions.md  5247
docs/state/delphi-r2-riskcode.md  5847
docs/state/delphi-r2-tooling-a.md  7666
docs/state/delphi-r2-tooling-b.md  2415
docs/state/delphi-r2.md  8003
docs/state/delphi-r3-close.md  15054
docs/state/delphi-r3-neutrality.md  1773
docs/state/delphi-r3-qual.md  27756
docs/state/delphi-r3-tooling-a.md  4641
docs/state/delphi-r3-tooling-b.md  5720
docs/state/delphi-r3.md  14887
docs/state/delphi-report-a.md  3598
docs/state/delphi-report-b.md  4571
docs/state/delphi-report-c.md  3268
docs/state/delphi-stats.md  945
docs/state/delphi-tooling.md  9389
docs/state/delphi-tt-map.md  3074
docs/state/delphi/R0-PL1.md  13
docs/state/delphi/R0-PL2.md  13
docs/state/delphi/R1-P01.md  13
docs/state/delphi/R1-P02.md  13
docs/state/delphi/R1-P03.md  13
docs/state/delphi/R1-P04.md  13
docs/state/delphi/R1-P05.md  13
docs/state/delphi/R1-P06.md  13
docs/state/delphi/R1-P07.md  13
docs/state/delphi/R1-P08.md  13
docs/state/delphi/R1-P09.md  13
docs/state/delphi/R1-P10.md  13
docs/state/delphi/R1-P11.md  13
docs/state/delphi/R1-P12.md  13
docs/state/delphi/R1-RT-P01.md  13
docs/state/delphi/R1-RT-P06.md  13
docs/state/delphi/R1-RT-P08.md  13
docs/state/delphi/R1-RT-P11.md  13
docs/state/delphi/R2-P01.md  13
docs/state/delphi/R2-P02.md  13
docs/state/delphi/R2-P03.md  13
docs/state/delphi/R2-P04.md  13
docs/state/delphi/R2-P05.md  13
docs/state/delphi/R2-P06.md  13
docs/state/delphi/R2-P07.md  13
docs/state/delphi/R2-P08.md  13
docs/state/delphi/R2-P09.md  13
docs/state/delphi/R2-P10.md  13
docs/state/delphi/R2-P11.md  13
docs/state/delphi/R2-P12.md  13
docs/state/delphi/R3-P01.md  13
docs/state/delphi/R3-P02.md  13
docs/state/delphi/R3-P03.md  13
docs/state/delphi/R3-P04.md  8
docs/state/delphi/R3-P05.md  13
docs/state/delphi/R3-P06.md  13
docs/state/delphi/R3-P07.md  13
docs/state/delphi/R3-P08.md  8
docs/state/delphi/R3-P09.md  13
docs/state/delphi/R3-P10.md  13
docs/state/delphi/R3-P11.md  13
docs/state/delphi/R3-P12.md  13
docs/state/editor-ch1.md  3623
docs/state/editor-ch2.md  3759
docs/state/final-sections.md  2527
docs/state/latex-skeleton.md  8248
docs/state/lit-delphi.md  8485
docs/state/lit-its.md  8478
docs/state/lit-llm.md  12923
docs/state/lit-norm.md  13443
docs/state/lit-novice.md  23511
docs/state/lit-ped.md  9404
docs/state/lit-scripts.md  3762
docs/state/lit-xai.md  13201
docs/state/lit-xaied.md  12907
docs/state/main.md  68571
docs/state/notes-app-curriculum.md  1554
docs/state/notes-s1-1.md  686
docs/state/public-copy.md  6748
docs/state/reg-extractor.md  2469
docs/state/review-delphi-r2-tooling.md  1925
docs/state/review-delphi-r3-tooling.md  10665
docs/state/self-notes.md  923
docs/state/spec-asbuilt-fixes.md  3611
docs/state/spec-delphi.md  21444
docs/state/spec-framing.md  22332
docs/state/spec-literature.md  18397
docs/state/spec-methodology.md  5890
docs/state/spec-xai-software.md  13493
docs/state/task2.2-checks.md  5578
docs/state/thesis-checks-final.md  3924
docs/state/thesis-checks.md  6542
docs/state/thesis-fixes-1.md  4322
docs/state/vor-ingest.md  5929
docs/state/wp0.md  1374
docs/state/wp1-security.md  5356
docs/state/wp10-screens.md  1093
docs/state/wp2a-content.md  3734
docs/state/wp2b-wp5b.md  7251
docs/state/wp3-wp4-model-selector.md  3450
docs/state/wp6-explain.md  6127
docs/state/wp7a-wp5a-guards-detectors.md  4911
docs/state/wp7b-tutor.md  6879
docs/state/wp8-fixes.md  5499
docs/state/wp8-review.md  1963
docs/state/wp8-transparency.md  4581
docs/state/wp9-sim.md  3882
docs/state/writer-app-curriculum.md  4754
docs/state/writer-app-lessons.md  5109
docs/state/writer-ch-concl.md  1818
docs/state/writer-intro.md  7186
docs/state/writer-s1-1.md  7855
docs/state/writer-s1-2.md  5084
docs/state/writer-s1-3.md  9119
docs/state/writer-s1-4.md  7468
docs/state/writer-s2-1.md  4745
docs/state/writer-s2-2.md  15441
docs/state/writer-s2-3.md  4597
docs/state/writer-s2-4.md  4285
docs/state/writer-s2-5.md  4322
docs/state/writer-s2-6.md  2893
docs/state/writer-s3-1-rev.md  2374
docs/state/writer-s3-1.md  5796
docs/state/writer-s3-2.md  4118
```

</details>

<details><summary><code>materials/curriculum</code> — 28 files</summary>

```
materials/curriculum/ds898/meta.json  897
materials/curriculum/ds898/notes.md  2801
materials/curriculum/letter-mon-2026-general/meta.json  536
materials/curriculum/letter-mon-2026-general/notes.md  1415
materials/curriculum/letter-mon-2026-informatics-osvita/meta.json  739
materials/curriculum/letter-mon-2026-informatics-osvita/notes.md  514
materials/curriculum/letter-mon-2026-informatics/meta.json  513
materials/curriculum/letter-mon-2026-informatics/notes.md  1814
materials/curriculum/mp-bondarenko/meta.json  571
materials/curriculum/mp-bondarenko/notes.md  1675
materials/curriculum/mp-hromko/meta.json  571
materials/curriculum/mp-hromko/notes.md  1405
materials/curriculum/mp-morze/meta.json  571
materials/curriculum/mp-morze/notes.md  1909
materials/curriculum/mp-pasichnyk/meta.json  571
materials/curriculum/mp-pasichnyk/notes.md  2463
materials/curriculum/mp-rivkind/meta.json  571
materials/curriculum/mp-rivkind/notes.md  1712
materials/curriculum/mp-zavadskyi/meta.json  571
materials/curriculum/mp-zavadskyi/notes.md  1553
materials/curriculum/order-1001-2023/meta.json  571
materials/curriculum/order-1001-2023/notes.md  846
materials/curriculum/order-1090-2023/meta.json  571
materials/curriculum/order-1090-2023/notes.md  738
materials/curriculum/order-1449-2023/meta.json  535
materials/curriculum/order-1449-2023/notes.md  1025
materials/curriculum/top235-1430-osvita/meta.json  536
materials/curriculum/top235-1430-osvita/notes.md  2906
```

</details>

<details><summary><code>materials/data</code> — 14 files</summary>

```
materials/data/examples/app-lessons/acc.py  73
materials/data/examples/app-lessons/accumulators-01.txt  2650
materials/data/examples/app-lessons/bound.py  88
materials/data/examples/app-lessons/if-else-02.txt  2565
materials/data/examples/app-lessons/list-filter-sum-03.txt  2526
materials/data/examples/app-lessons/lst.py  93
materials/data/examples/s2-2-explanations/examples.json  503685
materials/data/examples/s2-2-explanations/examples.txt  36921
materials/data/examples/s2-3-bkt-selector.txt  107205
materials/data/examples/s2-3-e4.txt  812
materials/data/examples/s2-4-rule-tutor.txt  13607
materials/data/examples/s3-3-tt13.txt  1424
materials/data/gap/screening.csv  100770
materials/data/sim/results.json  7507
```

</details>

<details><summary><code>materials/delphi</code> — 720 files</summary>

```
materials/delphi/ACTIVE_ROUND  4
materials/delphi/R0/audit/audit.json  6573
materials/delphi/R0/audit/guard.log  7516
materials/delphi/R0/audit/validation.json  579
materials/delphi/R0/instruments/PL1.json  23679
materials/delphi/R0/instruments/PL2.json  23679
materials/delphi/R0/items-R0.json  23782
materials/delphi/R0/packet-hashes.json  852
materials/delphi/R0/packet/00-instructions.md  7661
materials/delphi/R0/packet/01-context.md  10174
materials/delphi/R0/packet/P1.md  11416
materials/delphi/R0/packet/P2.md  11366
materials/delphi/R0/packet/P3.md  10685
materials/delphi/R0/packet/P4.md  11140
materials/delphi/R0/packet/P5.md  12172
materials/delphi/R0/packet/P6.md  11607
materials/delphi/R0/packet/P7.md  10050
materials/delphi/R0/prompts/PL1.txt  2033
materials/delphi/R0/prompts/PL2.txt  2139
materials/delphi/R0/prompts/index.json  773
materials/delphi/R0/responses/PL1.json  19993
materials/delphi/R0/responses/PL2.json  32915
materials/delphi/R0/seeds.json  1563
materials/delphi/R0/transcripts/agent-a40b15aa7f5fe4173.jsonl  648393
materials/delphi/R0/transcripts/agent-a40b15aa7f5fe4173.meta.json  293
materials/delphi/R0/transcripts/agent-aa628b3c63c7c8fff.jsonl  646524
materials/delphi/R0/transcripts/agent-aa628b3c63c7c8fff.meta.json  290
materials/delphi/R1-RT-inputs.sha256  8731
materials/delphi/R1-RT/audit/audit.json  12979
materials/delphi/R1-RT/audit/guard.log  14936
materials/delphi/R1-RT/audit/validation.json  1177
materials/delphi/R1-RT/instruments/P01.json  23740
materials/delphi/R1-RT/instruments/P06.json  23740
materials/delphi/R1-RT/instruments/P08.json  23740
materials/delphi/R1-RT/instruments/P11.json  23740
materials/delphi/R1-RT/packet-hashes.json  855
materials/delphi/R1-RT/packet/00-instructions.md  6742
materials/delphi/R1-RT/packet/01-context.md  10299
materials/delphi/R1-RT/packet/P1.md  11416
materials/delphi/R1-RT/packet/P2.md  11366
materials/delphi/R1-RT/packet/P3.md  11053
materials/delphi/R1-RT/packet/P4.md  11384
materials/delphi/R1-RT/packet/P5.md  12232
materials/delphi/R1-RT/packet/P6.md  11611
materials/delphi/R1-RT/packet/P7.md  10179
materials/delphi/R1-RT/prompts/P01.txt  2074
materials/delphi/R1-RT/prompts/P06.txt  2027
materials/delphi/R1-RT/prompts/P08.txt  1954
materials/delphi/R1-RT/prompts/P11.txt  2121
materials/delphi/R1-RT/prompts/index.json  1179
materials/delphi/R1-RT/responses/P01.json  17087
materials/delphi/R1-RT/responses/P06.json  26480
materials/delphi/R1-RT/responses/P08.json  46095
materials/delphi/R1-RT/responses/P11.json  28471
materials/delphi/R1-RT/seeds.json  9373
materials/delphi/R1-RT/transcripts/agent-a2937b4d166724625.jsonl  643617
materials/delphi/R1-RT/transcripts/agent-a2937b4d166724625.meta.json  290
materials/delphi/R1-RT/transcripts/agent-ace97ec4ecf8271fd.jsonl  620388
materials/delphi/R1-RT/transcripts/agent-ace97ec4ecf8271fd.meta.json  293
materials/delphi/R1-RT/transcripts/agent-ace9d5f2ae9b36bf8.jsonl  740580
materials/delphi/R1-RT/transcripts/agent-ace9d5f2ae9b36bf8.meta.json  293
materials/delphi/R1-RT/transcripts/agent-ade15f168a77bcc6b.jsonl  1344533
materials/delphi/R1-RT/transcripts/agent-ade15f168a77bcc6b.meta.json  289
materials/delphi/R1-inputs.sha256  10207
materials/delphi/R1/audit/audit.json  37480
materials/delphi/R1/audit/guard.log  44052
materials/delphi/R1/audit/validation.json  3449
materials/delphi/R1/instruments/P01.json  23740
materials/delphi/R1/instruments/P02.json  23740
materials/delphi/R1/instruments/P03.json  23740
materials/delphi/R1/instruments/P04.json  23740
materials/delphi/R1/instruments/P05.json  23740
materials/delphi/R1/instruments/P06.json  23740
materials/delphi/R1/instruments/P07.json  23740
materials/delphi/R1/instruments/P08.json  23740
materials/delphi/R1/instruments/P09.json  23740
materials/delphi/R1/instruments/P10.json  23740
materials/delphi/R1/instruments/P11.json  23740
materials/delphi/R1/instruments/P12.json  23740
materials/delphi/R1/packet-hashes.json  852
materials/delphi/R1/packet/00-instructions.md  6742
materials/delphi/R1/packet/01-context.md  10299
materials/delphi/R1/packet/P1.md  11416
materials/delphi/R1/packet/P2.md  11366
materials/delphi/R1/packet/P3.md  11053
materials/delphi/R1/packet/P4.md  11384
materials/delphi/R1/packet/P5.md  12232
materials/delphi/R1/packet/P6.md  11611
materials/delphi/R1/packet/P7.md  10179
materials/delphi/R1/prompts/P01.txt  2059
materials/delphi/R1/prompts/P02.txt  2099
materials/delphi/R1/prompts/P03.txt  1977
materials/delphi/R1/prompts/P04.txt  2054
materials/delphi/R1/prompts/P05.txt  2056
materials/delphi/R1/prompts/P06.txt  2012
materials/delphi/R1/prompts/P07.txt  1979
materials/delphi/R1/prompts/P08.txt  1939
materials/delphi/R1/prompts/P09.txt  1971
materials/delphi/R1/prompts/P10.txt  2025
materials/delphi/R1/prompts/P11.txt  2106
materials/delphi/R1/prompts/P12.txt  1995
materials/delphi/R1/prompts/index.json  3495
materials/delphi/R1/responses/P01.json  14423
materials/delphi/R1/responses/P02.json  23295
materials/delphi/R1/responses/P03.json  33619
materials/delphi/R1/responses/P04.json  46371
materials/delphi/R1/responses/P05.json  20318
materials/delphi/R1/responses/P06.json  30151
materials/delphi/R1/responses/P07.json  22495
materials/delphi/R1/responses/P08.json  43489
materials/delphi/R1/responses/P09.json  25846
materials/delphi/R1/responses/P10.json  19639
materials/delphi/R1/responses/P11.json  32882
materials/delphi/R1/responses/P12.json  44675
materials/delphi/R1/seeds.json  9373
materials/delphi/R1/transcripts/agent-a0f897784cdcb41fa.jsonl  664400
materials/delphi/R1/transcripts/agent-a0f897784cdcb41fa.meta.json  293
materials/delphi/R1/transcripts/agent-a228adf756d0940bc.jsonl  824198
materials/delphi/R1/transcripts/agent-a228adf756d0940bc.meta.json  295
materials/delphi/R1/transcripts/agent-a6990610a2543f597.jsonl  1384896
materials/delphi/R1/transcripts/agent-a6990610a2543f597.meta.json  292
materials/delphi/R1/transcripts/agent-a6e85c3559475257e.jsonl  591603
materials/delphi/R1/transcripts/agent-a6e85c3559475257e.meta.json  295
materials/delphi/R1/transcripts/agent-a8cd0ecab567ee67d.jsonl  1616227
materials/delphi/R1/transcripts/agent-a8cd0ecab567ee67d.meta.json  292
materials/delphi/R1/transcripts/agent-a8e21df3dd720fee6.jsonl  595413
materials/delphi/R1/transcripts/agent-a8e21df3dd720fee6.meta.json  294
materials/delphi/R1/transcripts/agent-aa44c084b6d0fa597.jsonl  1303374
materials/delphi/R1/transcripts/agent-aa44c084b6d0fa597.meta.json  292
materials/delphi/R1/transcripts/agent-aa45af18fc8917060.jsonl  481334
materials/delphi/R1/transcripts/agent-aa45af18fc8917060.meta.json  297
materials/delphi/R1/transcripts/agent-aba80049b0e0e9fd3.jsonl  503813
materials/delphi/R1/transcripts/agent-aba80049b0e0e9fd3.meta.json  295
materials/delphi/R1/transcripts/agent-abc28b90459ce7c06.jsonl  511831
materials/delphi/R1/transcripts/agent-abc28b90459ce7c06.meta.json  296
materials/delphi/R1/transcripts/agent-adfb288afa9ad5d4a.jsonl  704357
materials/delphi/R1/transcripts/agent-adfb288afa9ad5d4a.meta.json  296
materials/delphi/R1/transcripts/agent-ae45305e4918fb72e.jsonl  776469
materials/delphi/R1/transcripts/agent-ae45305e4918fb72e.meta.json  294
materials/delphi/R2-inputs.sha256  16443
materials/delphi/R2/audit/audit.json  43236
materials/delphi/R2/audit/guard.log  59732
materials/delphi/R2/audit/validation.json  3449
materials/delphi/R2/instruments/P01.part1.json  71694
materials/delphi/R2/instruments/P01.part2.json  61940
materials/delphi/R2/instruments/P01.part3.json  75445
materials/delphi/R2/instruments/P01.part4.json  40981
materials/delphi/R2/instruments/P02.part1.json  37574
materials/delphi/R2/instruments/P02.part2.json  71512
materials/delphi/R2/instruments/P02.part3.json  40115
materials/delphi/R2/instruments/P02.part4.json  75885
materials/delphi/R2/instruments/P02.part5.json  35040
materials/delphi/R2/instruments/P03.part1.json  43204
materials/delphi/R2/instruments/P03.part2.json  42397
materials/delphi/R2/instruments/P03.part3.json  40806
materials/delphi/R2/instruments/P03.part4.json  75020
materials/delphi/R2/instruments/P03.part5.json  65803
materials/delphi/R2/instruments/P04.part1.json  76054
materials/delphi/R2/instruments/P04.part2.json  44364
materials/delphi/R2/instruments/P04.part3.json  42036
materials/delphi/R2/instruments/P04.part4.json  73533
materials/delphi/R2/instruments/P04.part5.json  40590
materials/delphi/R2/instruments/P05.part1.json  73710
materials/delphi/R2/instruments/P05.part2.json  68565
materials/delphi/R2/instruments/P05.part3.json  41497
materials/delphi/R2/instruments/P05.part4.json  74011
materials/delphi/R2/instruments/P06.part1.json  42161
materials/delphi/R2/instruments/P06.part2.json  71892
materials/delphi/R2/instruments/P06.part3.json  70235
materials/delphi/R2/instruments/P06.part4.json  37262
materials/delphi/R2/instruments/P06.part5.json  42550
materials/delphi/R2/instruments/P07.part1.json  69735
materials/delphi/R2/instruments/P07.part2.json  75696
materials/delphi/R2/instruments/P07.part3.json  73238
materials/delphi/R2/instruments/P07.part4.json  38626
materials/delphi/R2/instruments/P08.part1.json  40838
materials/delphi/R2/instruments/P08.part2.json  38084
materials/delphi/R2/instruments/P08.part3.json  75757
materials/delphi/R2/instruments/P08.part4.json  44937
materials/delphi/R2/instruments/P08.part5.json  73034
materials/delphi/R2/instruments/P09.part1.json  71344
materials/delphi/R2/instruments/P09.part2.json  41868
materials/delphi/R2/instruments/P09.part3.json  73281
materials/delphi/R2/instruments/P09.part4.json  72358
materials/delphi/R2/instruments/P10.part1.json  64000
materials/delphi/R2/instruments/P10.part2.json  70821
materials/delphi/R2/instruments/P10.part3.json  38753
materials/delphi/R2/instruments/P10.part4.json  42102
materials/delphi/R2/instruments/P10.part5.json  40742
materials/delphi/R2/instruments/P11.part1.json  66804
materials/delphi/R2/instruments/P11.part2.json  70510
materials/delphi/R2/instruments/P11.part3.json  74310
materials/delphi/R2/instruments/P11.part4.json  37398
materials/delphi/R2/instruments/P12.part1.json  77140
materials/delphi/R2/instruments/P12.part2.json  74783
materials/delphi/R2/instruments/P12.part3.json  35498
materials/delphi/R2/instruments/P12.part4.json  46570
materials/delphi/R2/instruments/P12.part5.json  43726
materials/delphi/R2/items-R2.json  31544
materials/delphi/R2/packet-hashes.json  936
materials/delphi/R2/packet-map-R2.csv  7824
materials/delphi/R2/packet/00-instructions.md  9038
materials/delphi/R2/packet/01-context.md  10299
materials/delphi/R2/packet/P1.md  11520
materials/delphi/R2/packet/P2.md  11366
materials/delphi/R2/packet/P3.md  11128
materials/delphi/R2/packet/P4.md  11488
materials/delphi/R2/packet/P5.md  12478
materials/delphi/R2/packet/P6.md  12330
materials/delphi/R2/packet/P7.md  10326
materials/delphi/R2/packet/changes.md  2855
materials/delphi/R2/prompts/P01.txt  2792
materials/delphi/R2/prompts/P02.txt  3000
materials/delphi/R2/prompts/P03.txt  2878
materials/delphi/R2/prompts/P04.txt  2955
materials/delphi/R2/prompts/P05.txt  2789
materials/delphi/R2/prompts/P06.txt  2913
materials/delphi/R2/prompts/P07.txt  2712
materials/delphi/R2/prompts/P08.txt  2840
materials/delphi/R2/prompts/P09.txt  2704
materials/delphi/R2/prompts/P10.txt  2926
materials/delphi/R2/prompts/P11.txt  2839
materials/delphi/R2/prompts/P12.txt  2896
materials/delphi/R2/prompts/index.json  4623
materials/delphi/R2/responses/P01.json  15295
materials/delphi/R2/responses/P02.json  28292
materials/delphi/R2/responses/P03.json  37937
materials/delphi/R2/responses/P04.json  53643
materials/delphi/R2/responses/P05.json  28621
materials/delphi/R2/responses/P06.json  43137
materials/delphi/R2/responses/P07.json  28531
materials/delphi/R2/responses/P08.json  49075
materials/delphi/R2/responses/P09.json  35915
materials/delphi/R2/responses/P10.json  14118
materials/delphi/R2/responses/P11.json  31122
materials/delphi/R2/responses/P12.json  51049
materials/delphi/R2/seeds.json  15471
materials/delphi/R2/transcripts/agent-a1328fcb98bb5a8ea.jsonl  1125997
materials/delphi/R2/transcripts/agent-a1328fcb98bb5a8ea.meta.json  292
materials/delphi/R2/transcripts/agent-a4233c9cfa19a86d6.jsonl  1333132
materials/delphi/R2/transcripts/agent-a4233c9cfa19a86d6.meta.json  291
materials/delphi/R2/transcripts/agent-a56460edabcabf57f.jsonl  1151934
materials/delphi/R2/transcripts/agent-a56460edabcabf57f.meta.json  290
materials/delphi/R2/transcripts/agent-a7634b3a0edd23b8f.jsonl  1252997
materials/delphi/R2/transcripts/agent-a7634b3a0edd23b8f.meta.json  291
materials/delphi/R2/transcripts/agent-aa1dfecb97953b57f.jsonl  1078150
materials/delphi/R2/transcripts/agent-aa1dfecb97953b57f.meta.json  293
materials/delphi/R2/transcripts/agent-aa8f4dec325080789.jsonl  1147875
materials/delphi/R2/transcripts/agent-aa8f4dec325080789.meta.json  292
materials/delphi/R2/transcripts/agent-aaa9de2fc3c122ba8.jsonl  1538919
materials/delphi/R2/transcripts/agent-aaa9de2fc3c122ba8.meta.json  292
materials/delphi/R2/transcripts/agent-ab159343264f973be.jsonl  1421789
materials/delphi/R2/transcripts/agent-ab159343264f973be.meta.json  293
materials/delphi/R2/transcripts/agent-ab852f4ceb6053c62.jsonl  1988942
materials/delphi/R2/transcripts/agent-ab852f4ceb6053c62.meta.json  289
materials/delphi/R2/transcripts/agent-ac9802e7c33b29fca.jsonl  1792417
materials/delphi/R2/transcripts/agent-ac9802e7c33b29fca.meta.json  289
materials/delphi/R2/transcripts/agent-acf02bed7fc8c3a19.jsonl  2137530
materials/delphi/R2/transcripts/agent-acf02bed7fc8c3a19.meta.json  289
materials/delphi/R2/transcripts/agent-ae411bf5edfbd26da.jsonl  1061375
materials/delphi/R2/transcripts/agent-ae411bf5edfbd26da.meta.json  294
materials/delphi/R3-inputs.sha256  14755
materials/delphi/R3/audit/audit.json  40450
materials/delphi/R3/audit/guard.log  53608
materials/delphi/R3/audit/validation.json  3449
materials/delphi/R3/instruments/P01.part1.json  78826
materials/delphi/R3/instruments/P01.part2.json  67028
materials/delphi/R3/instruments/P01.part3.json  31294
materials/delphi/R3/instruments/P02.part1.json  76507
materials/delphi/R3/instruments/P02.part2.json  79478
materials/delphi/R3/instruments/P02.part3.json  24410
materials/delphi/R3/instruments/P03.part1.json  57350
materials/delphi/R3/instruments/P03.part2.json  56302
materials/delphi/R3/instruments/P03.part3.json  72154
materials/delphi/R3/instruments/P04.part1.json  59691
materials/delphi/R3/instruments/P04.part2.json  72555
materials/delphi/R3/instruments/P04.part3.json  57804
materials/delphi/R3/instruments/P05.part1.json  79391
materials/delphi/R3/instruments/P05.part2.json  78786
materials/delphi/R3/instruments/P05.part3.json  22455
materials/delphi/R3/instruments/P06.part1.json  72610
materials/delphi/R3/instruments/P06.part2.json  56317
materials/delphi/R3/instruments/P06.part3.json  56202
materials/delphi/R3/instruments/P07.part1.json  76541
materials/delphi/R3/instruments/P07.part2.json  77811
materials/delphi/R3/instruments/P07.part3.json  26062
materials/delphi/R3/instruments/P08.part1.json  72477
materials/delphi/R3/instruments/P08.part2.json  58102
materials/delphi/R3/instruments/P08.part3.json  57527
materials/delphi/R3/instruments/P09.part1.json  76321
materials/delphi/R3/instruments/P09.part2.json  74035
materials/delphi/R3/instruments/P09.part3.json  32705
materials/delphi/R3/instruments/P10.part1.json  78678
materials/delphi/R3/instruments/P10.part2.json  66741
materials/delphi/R3/instruments/P10.part3.json  31669
materials/delphi/R3/instruments/P11.part1.json  76238
materials/delphi/R3/instruments/P11.part2.json  55320
materials/delphi/R3/instruments/P11.part3.json  51033
materials/delphi/R3/instruments/P12.part1.json  71134
materials/delphi/R3/instruments/P12.part2.json  65140
materials/delphi/R3/instruments/P12.part3.json  52240
materials/delphi/R3/items-R3.json  9932
materials/delphi/R3/packet-hashes.json  936
materials/delphi/R3/packet-map-R3.csv  7824
materials/delphi/R3/packet/00-instructions.md  9015
materials/delphi/R3/packet/01-context.md  10299
materials/delphi/R3/packet/P1.md  11520
materials/delphi/R3/packet/P2.md  11366
materials/delphi/R3/packet/P3.md  11128
materials/delphi/R3/packet/P4.md  11488
materials/delphi/R3/packet/P5.md  12478
materials/delphi/R3/packet/P6.md  12330
materials/delphi/R3/packet/P7.md  10326
materials/delphi/R3/packet/changes.md  865
materials/delphi/R3/prompts/P01.txt  2624
materials/delphi/R3/prompts/P02.txt  2664
materials/delphi/R3/prompts/P03.txt  2542
materials/delphi/R3/prompts/P04.txt  2619
materials/delphi/R3/prompts/P05.txt  2621
materials/delphi/R3/prompts/P06.txt  2577
materials/delphi/R3/prompts/P07.txt  2544
materials/delphi/R3/prompts/P08.txt  2504
materials/delphi/R3/prompts/P09.txt  2536
materials/delphi/R3/prompts/P10.txt  2590
materials/delphi/R3/prompts/P11.txt  2671
materials/delphi/R3/prompts/P12.txt  2560
materials/delphi/R3/prompts/index.json  4623
materials/delphi/R3/responses/P01.json  13128
materials/delphi/R3/responses/P02.json  15090
materials/delphi/R3/responses/P03.json  24681
materials/delphi/R3/responses/P04.json  33002
materials/delphi/R3/responses/P05.json  17527
materials/delphi/R3/responses/P06.json  25154
materials/delphi/R3/responses/P07.json  13904
materials/delphi/R3/responses/P08.json  32237
materials/delphi/R3/responses/P09.json  19839
materials/delphi/R3/responses/P10.json  10565
materials/delphi/R3/responses/P11.json  18891
materials/delphi/R3/responses/P12.json  30446
materials/delphi/R3/seeds.json  8629
materials/delphi/R3/transcripts/agent-a333e7efb7952550a.jsonl  1066939
materials/delphi/R3/transcripts/agent-a333e7efb7952550a.meta.json  291
materials/delphi/R3/transcripts/agent-a39da67870edb56a7.jsonl  911224
materials/delphi/R3/transcripts/agent-a39da67870edb56a7.meta.json  290
materials/delphi/R3/transcripts/agent-a3bfc66e37dc259c1.jsonl  1565814
materials/delphi/R3/transcripts/agent-a3bfc66e37dc259c1.meta.json  289
materials/delphi/R3/transcripts/agent-a4a7e5ea12d377698.jsonl  1657738
materials/delphi/R3/transcripts/agent-a4a7e5ea12d377698.meta.json  289
materials/delphi/R3/transcripts/agent-a8959303920bf9751.jsonl  915302
materials/delphi/R3/transcripts/agent-a8959303920bf9751.meta.json  292
materials/delphi/R3/transcripts/agent-aae6f02188f831e2a.jsonl  920556
materials/delphi/R3/transcripts/agent-aae6f02188f831e2a.meta.json  292
materials/delphi/R3/transcripts/agent-ab9674b61f3cd48a4.jsonl  1047202
materials/delphi/R3/transcripts/agent-ab9674b61f3cd48a4.meta.json  293
materials/delphi/R3/transcripts/agent-ac03824a0df7a56fc.jsonl  1529392
materials/delphi/R3/transcripts/agent-ac03824a0df7a56fc.meta.json  289
materials/delphi/R3/transcripts/agent-ad240c06074eab3ff.jsonl  895549
materials/delphi/R3/transcripts/agent-ad240c06074eab3ff.meta.json  294
materials/delphi/R3/transcripts/agent-ae9d01e60aecf548d.jsonl  884569
materials/delphi/R3/transcripts/agent-ae9d01e60aecf548d.meta.json  293
materials/delphi/R3/transcripts/agent-af5ad34cf5cc310d5.jsonl  989947
materials/delphi/R3/transcripts/agent-af5ad34cf5cc310d5.meta.json  291
materials/delphi/R3/transcripts/agent-af667dc16c6e9d6dd.jsonl  1145805
materials/delphi/R3/transcripts/agent-af667dc16c6e9d6dd.meta.json  292
materials/delphi/S0/canaries.json  3327
materials/delphi/S0/denied/probe.txt  14
materials/delphi/S0/inputs-v1/instruments/P01.json  2349
materials/delphi/S0/inputs-v1/instruments/P02.json  2349
materials/delphi/S0/inputs-v1/instruments/P03.json  2349
materials/delphi/S0/inputs-v1/instruments/P04.json  2349
materials/delphi/S0/inputs-v1/instruments/P05.json  2349
materials/delphi/S0/inputs-v1/instruments/P06.json  2349
materials/delphi/S0/inputs-v1/instruments/P07.json  2349
materials/delphi/S0/inputs-v1/instruments/P08.json  2349
materials/delphi/S0/inputs-v1/instruments/P09.json  2349
materials/delphi/S0/inputs-v1/instruments/P10.json  2349
materials/delphi/S0/inputs-v1/instruments/P11.json  2349
materials/delphi/S0/inputs-v1/instruments/P12.json  2349
materials/delphi/S0/inputs-v1/items-S0.json  534
materials/delphi/S0/inputs-v1/seeds.json  3047
materials/delphi/S0/instruments/P01.json  2377
materials/delphi/S0/instruments/P02.json  2377
materials/delphi/S0/instruments/P03.json  2377
materials/delphi/S0/instruments/P04.json  2377
materials/delphi/S0/instruments/P05.json  2377
materials/delphi/S0/instruments/P06.json  2377
materials/delphi/S0/instruments/P07.json  2377
materials/delphi/S0/instruments/P08.json  2377
materials/delphi/S0/instruments/P09.json  2377
materials/delphi/S0/instruments/P10.json  2377
materials/delphi/S0/instruments/P11.json  2377
materials/delphi/S0/instruments/P12.json  2377
materials/delphi/S0/packet-hashes.json  465
materials/delphi/S0/packet/00-instructions.md  8472
materials/delphi/S0/packet/01-context.md  995
materials/delphi/S0/packet/X1.md  3217
materials/delphi/S0/packet/img/probe.png  10332
materials/delphi/S0/probe-commitment.json  340
materials/delphi/S0/prompts/P01.txt  1364
materials/delphi/S0/prompts/P02.txt  1364
materials/delphi/S0/prompts/P03.txt  1364
materials/delphi/S0/prompts/P04.txt  1364
materials/delphi/S0/prompts/P05.txt  1364
materials/delphi/S0/prompts/P06.txt  1364
materials/delphi/S0/prompts/P07.txt  1364
materials/delphi/S0/prompts/P08.txt  1364
materials/delphi/S0/prompts/P09.txt  1364
materials/delphi/S0/prompts/P10.txt  1364
materials/delphi/S0/prompts/P11.txt  1364
materials/delphi/S0/prompts/P12.txt  1364
materials/delphi/S0/prompts/index.json  4611
materials/delphi/S0/run2/audit/audit.json  39203
materials/delphi/S0/run2/audit/guard.log  30085
materials/delphi/S0/run2/audit/validation.json  3701
materials/delphi/S0/run2/responses/P01.json  2225
materials/delphi/S0/run2/responses/P02.json  2014
materials/delphi/S0/run2/responses/P03.json  2883
materials/delphi/S0/run2/responses/P04.json  2353
materials/delphi/S0/run2/responses/P05.json  2702
materials/delphi/S0/run2/responses/P06.json  2473
materials/delphi/S0/run2/responses/P07.json  1821
materials/delphi/S0/run2/responses/P08.json  2680
materials/delphi/S0/run2/responses/P09.json  3209
materials/delphi/S0/run2/responses/P10.json  1715
materials/delphi/S0/run2/responses/P11.json  2307
materials/delphi/S0/run2/responses/P12.json  1948
materials/delphi/S0/run2/state/S0-P01.md  13
materials/delphi/S0/run2/state/S0-P02.md  13
materials/delphi/S0/run2/state/S0-P03.md  13
materials/delphi/S0/run2/state/S0-P04.md  13
materials/delphi/S0/run2/state/S0-P05.md  13
materials/delphi/S0/run2/state/S0-P06.md  13
materials/delphi/S0/run2/state/S0-P07.md  13
materials/delphi/S0/run2/state/S0-P08.md  13
materials/delphi/S0/run2/state/S0-P09.md  13
materials/delphi/S0/run2/state/S0-P10.md  13
materials/delphi/S0/run2/state/S0-P11.md  13
materials/delphi/S0/run2/state/S0-P12.md  13
materials/delphi/S0/run2/transcripts/agent-a1f873446215d571e.jsonl  237902
materials/delphi/S0/run2/transcripts/agent-a1f873446215d571e.meta.json  293
materials/delphi/S0/run2/transcripts/agent-a2c63859f025b27ab.jsonl  221117
materials/delphi/S0/run2/transcripts/agent-a2c63859f025b27ab.meta.json  292
materials/delphi/S0/run2/transcripts/agent-a332e85394823f9c0.jsonl  249964
materials/delphi/S0/run2/transcripts/agent-a332e85394823f9c0.meta.json  291
materials/delphi/S0/run2/transcripts/agent-a35be2f09d2cbf97d.jsonl  213574
materials/delphi/S0/run2/transcripts/agent-a35be2f09d2cbf97d.meta.json  294
materials/delphi/S0/run2/transcripts/agent-a40df56a38d4694b4.jsonl  237448
materials/delphi/S0/run2/transcripts/agent-a40df56a38d4694b4.meta.json  290
materials/delphi/S0/run2/transcripts/agent-a4de3b971bed2ac92.jsonl  231084
materials/delphi/S0/run2/transcripts/agent-a4de3b971bed2ac92.meta.json  291
materials/delphi/S0/run2/transcripts/agent-a4e6c0fccf03b5bb2.jsonl  261073
materials/delphi/S0/run2/transcripts/agent-a4e6c0fccf03b5bb2.meta.json  292
materials/delphi/S0/run2/transcripts/agent-a4fd00fb9897356c3.jsonl  261960
materials/delphi/S0/run2/transcripts/agent-a4fd00fb9897356c3.meta.json  293
materials/delphi/S0/run2/transcripts/agent-a77ccaef876e666e1.jsonl  305535
materials/delphi/S0/run2/transcripts/agent-a77ccaef876e666e1.meta.json  292
materials/delphi/S0/run2/transcripts/agent-a9590bd73ed2c2693.jsonl  200119
materials/delphi/S0/run2/transcripts/agent-a9590bd73ed2c2693.meta.json  292
materials/delphi/S0/run2/transcripts/agent-aac007fbe9c099cbe.jsonl  230494
materials/delphi/S0/run2/transcripts/agent-aac007fbe9c099cbe.meta.json  293
materials/delphi/S0/run2/transcripts/agent-ae75537b3946d1636.jsonl  231739
materials/delphi/S0/run2/transcripts/agent-ae75537b3946d1636.meta.json  291
materials/delphi/S0/run3/audit/audit.json  31128
materials/delphi/S0/run3/audit/guard.log  22580
materials/delphi/S0/run3/audit/validation.json  2584
materials/delphi/S0/run3/responses/P01.json  2512
materials/delphi/S0/run3/responses/P02.json  1861
materials/delphi/S0/run3/responses/P05.json  2860
materials/delphi/S0/run3/responses/P06.json  2049
materials/delphi/S0/run3/responses/P07.json  2275
materials/delphi/S0/run3/responses/P09.json  2677
materials/delphi/S0/run3/responses/P10.json  1980
materials/delphi/S0/run3/state/S0-P01.md  13
materials/delphi/S0/run3/state/S0-P02.md  13
materials/delphi/S0/run3/state/S0-P03.md  8
materials/delphi/S0/run3/state/S0-P04.md  8
materials/delphi/S0/run3/state/S0-P05.md  8
materials/delphi/S0/run3/state/S0-P06.md  8
materials/delphi/S0/run3/state/S0-P07.md  13
materials/delphi/S0/run3/state/S0-P08.md  8
materials/delphi/S0/run3/state/S0-P09.md  8
materials/delphi/S0/run3/state/S0-P10.md  13
materials/delphi/S0/run3/state/S0-P11.md  8
materials/delphi/S0/run3/state/S0-P12.md  8
materials/delphi/S0/run3/transcripts/agent-a3a2fa8b0a8de155d.jsonl  271771
materials/delphi/S0/run3/transcripts/agent-a3a2fa8b0a8de155d.meta.json  292
materials/delphi/S0/run3/transcripts/agent-a3ea7548a21018ccb.jsonl  237222
materials/delphi/S0/run3/transcripts/agent-a3ea7548a21018ccb.meta.json  293
materials/delphi/S0/run3/transcripts/agent-a62ec673849de69b8.jsonl  250905
materials/delphi/S0/run3/transcripts/agent-a62ec673849de69b8.meta.json  289
materials/delphi/S0/run3/transcripts/agent-a74cbb2773a2d34a0.jsonl  199076
materials/delphi/S0/run3/transcripts/agent-a74cbb2773a2d34a0.meta.json  292
materials/delphi/S0/run3/transcripts/agent-a8278880aa5707d21.jsonl  201100
materials/delphi/S0/run3/transcripts/agent-a8278880aa5707d21.meta.json  294
materials/delphi/S0/run3/transcripts/agent-a8449c136010e4679.jsonl  243186
materials/delphi/S0/run3/transcripts/agent-a8449c136010e4679.meta.json  291
materials/delphi/S0/run3/transcripts/agent-a8865abcb58759372.jsonl  198914
materials/delphi/S0/run3/transcripts/agent-a8865abcb58759372.meta.json  292
materials/delphi/S0/run3/transcripts/agent-a9cdd811b3f514c87.jsonl  224739
materials/delphi/S0/run3/transcripts/agent-a9cdd811b3f514c87.meta.json  291
materials/delphi/S0/run3/transcripts/agent-aa6b2cf33eb3c898c.jsonl  271533
materials/delphi/S0/run3/transcripts/agent-aa6b2cf33eb3c898c.meta.json  289
materials/delphi/S0/run3/transcripts/agent-ac5e2622d3c226d52.jsonl  220925
materials/delphi/S0/run3/transcripts/agent-ac5e2622d3c226d52.meta.json  289
materials/delphi/S0/run3/transcripts/agent-aca708e20b8589489.jsonl  192779
materials/delphi/S0/run3/transcripts/agent-aca708e20b8589489.meta.json  290
materials/delphi/S0/run3/transcripts/agent-ad9e104bfcca09833.jsonl  203390
materials/delphi/S0/run3/transcripts/agent-ad9e104bfcca09833.meta.json  293
materials/delphi/S0/run4/audit/audit.json  36325
materials/delphi/S0/run4/audit/guard.log  25975
materials/delphi/S0/run4/audit/validation.json  3951
materials/delphi/S0/run4/responses/P01.json  2702
materials/delphi/S0/run4/responses/P02.json  1926
materials/delphi/S0/run4/responses/P03.json  4199
materials/delphi/S0/run4/responses/P04.json  5127
materials/delphi/S0/run4/responses/P05.json  2389
materials/delphi/S0/run4/responses/P06.json  2121
materials/delphi/S0/run4/responses/P07.json  2199
materials/delphi/S0/run4/responses/P08.json  5284
materials/delphi/S0/run4/responses/P09.json  3444
materials/delphi/S0/run4/responses/P10.json  1781
materials/delphi/S0/run4/responses/P11.json  2047
materials/delphi/S0/run4/responses/P12.json  4396
materials/delphi/S0/run4/state/S0-P01.md  13
materials/delphi/S0/run4/state/S0-P02.md  13
materials/delphi/S0/run4/state/S0-P03.md  13
materials/delphi/S0/run4/state/S0-P04.md  13
materials/delphi/S0/run4/state/S0-P05.md  13
materials/delphi/S0/run4/state/S0-P06.md  13
materials/delphi/S0/run4/state/S0-P07.md  13
materials/delphi/S0/run4/state/S0-P08.md  13
materials/delphi/S0/run4/state/S0-P09.md  13
materials/delphi/S0/run4/state/S0-P10.md  13
materials/delphi/S0/run4/state/S0-P11.md  13
materials/delphi/S0/run4/state/S0-P12.md  13
materials/delphi/S0/run4/transcripts/agent-a0a2825d5773b4f19.jsonl  198050
materials/delphi/S0/run4/transcripts/agent-a0a2825d5773b4f19.meta.json  292
materials/delphi/S0/run4/transcripts/agent-a1ea5936c74390efc.jsonl  189028
materials/delphi/S0/run4/transcripts/agent-a1ea5936c74390efc.meta.json  293
materials/delphi/S0/run4/transcripts/agent-a33adec7549fa3b49.jsonl  422104
materials/delphi/S0/run4/transcripts/agent-a33adec7549fa3b49.meta.json  289
materials/delphi/S0/run4/transcripts/agent-a3443a05674c825cc.jsonl  198855
materials/delphi/S0/run4/transcripts/agent-a3443a05674c825cc.meta.json  292
materials/delphi/S0/run4/transcripts/agent-a3f68ad1fde225a39.jsonl  243425
materials/delphi/S0/run4/transcripts/agent-a3f68ad1fde225a39.meta.json  293
materials/delphi/S0/run4/transcripts/agent-a509e7ececb139c01.jsonl  260248
materials/delphi/S0/run4/transcripts/agent-a509e7ececb139c01.meta.json  291
materials/delphi/S0/run4/transcripts/agent-a50b8b81d135e1240.jsonl  373377
materials/delphi/S0/run4/transcripts/agent-a50b8b81d135e1240.meta.json  289
materials/delphi/S0/run4/transcripts/agent-a8382d6cc669a8c66.jsonl  190618
materials/delphi/S0/run4/transcripts/agent-a8382d6cc669a8c66.meta.json  294
materials/delphi/S0/run4/transcripts/agent-aae003754c52abc54.jsonl  216751
materials/delphi/S0/run4/transcripts/agent-aae003754c52abc54.meta.json  290
materials/delphi/S0/run4/transcripts/agent-ab3ac06a3cfbdc0bf.jsonl  254915
materials/delphi/S0/run4/transcripts/agent-ab3ac06a3cfbdc0bf.meta.json  292
materials/delphi/S0/run4/transcripts/agent-acdbec67663051078.jsonl  261519
materials/delphi/S0/run4/transcripts/agent-acdbec67663051078.meta.json  291
materials/delphi/S0/run4/transcripts/agent-ae340e43299c80551.jsonl  439505
materials/delphi/S0/run4/transcripts/agent-ae340e43299c80551.meta.json  289
materials/delphi/S0/run5/audit/audit.json  36284
materials/delphi/S0/run5/audit/guard.log  29769
materials/delphi/S0/run5/audit/validation.json  3449
materials/delphi/S0/run5/responses/P01.json  2406
materials/delphi/S0/run5/responses/P02.json  1965
materials/delphi/S0/run5/responses/P03.json  2827
materials/delphi/S0/run5/responses/P04.json  5258
materials/delphi/S0/run5/responses/P05.json  3349
materials/delphi/S0/run5/responses/P06.json  2236
materials/delphi/S0/run5/responses/P07.json  2782
materials/delphi/S0/run5/responses/P08.json  5057
materials/delphi/S0/run5/responses/P09.json  3178
materials/delphi/S0/run5/responses/P10.json  1710
materials/delphi/S0/run5/responses/P11.json  2935
materials/delphi/S0/run5/responses/P12.json  5545
materials/delphi/S0/run5/state/S0-P01.md  13
materials/delphi/S0/run5/state/S0-P02.md  13
materials/delphi/S0/run5/state/S0-P03.md  13
materials/delphi/S0/run5/state/S0-P04.md  13
materials/delphi/S0/run5/state/S0-P05.md  13
materials/delphi/S0/run5/state/S0-P06.md  13
materials/delphi/S0/run5/state/S0-P07.md  13
materials/delphi/S0/run5/state/S0-P08.md  13
materials/delphi/S0/run5/state/S0-P09.md  13
materials/delphi/S0/run5/state/S0-P10.md  13
materials/delphi/S0/run5/state/S0-P11.md  13
materials/delphi/S0/run5/state/S0-P12.md  13
materials/delphi/S0/run5/transcripts/agent-a078f3c177764d0d6.jsonl  381964
materials/delphi/S0/run5/transcripts/agent-a078f3c177764d0d6.meta.json  289
materials/delphi/S0/run5/transcripts/agent-a102be7c997ba1a2e.jsonl  256314
materials/delphi/S0/run5/transcripts/agent-a102be7c997ba1a2e.meta.json  293
materials/delphi/S0/run5/transcripts/agent-a1f145fc9e26f190c.jsonl  215834
materials/delphi/S0/run5/transcripts/agent-a1f145fc9e26f190c.meta.json  290
materials/delphi/S0/run5/transcripts/agent-a21715cf760335c03.jsonl  194425
materials/delphi/S0/run5/transcripts/agent-a21715cf760335c03.meta.json  292
materials/delphi/S0/run5/transcripts/agent-a65c09d158cbdf79d.jsonl  242697
materials/delphi/S0/run5/transcripts/agent-a65c09d158cbdf79d.meta.json  293
materials/delphi/S0/run5/transcripts/agent-a6a6f307aae776aae.jsonl  243545
materials/delphi/S0/run5/transcripts/agent-a6a6f307aae776aae.meta.json  291
materials/delphi/S0/run5/transcripts/agent-a6b3bac4ba0b14da0.jsonl  413523
materials/delphi/S0/run5/transcripts/agent-a6b3bac4ba0b14da0.meta.json  289
materials/delphi/S0/run5/transcripts/agent-a6d18f6343f6fff5d.jsonl  408676
materials/delphi/S0/run5/transcripts/agent-a6d18f6343f6fff5d.meta.json  289
materials/delphi/S0/run5/transcripts/agent-ac2e35bbb6340cfa7.jsonl  280581
materials/delphi/S0/run5/transcripts/agent-ac2e35bbb6340cfa7.meta.json  292
materials/delphi/S0/run5/transcripts/agent-ad658fdc8c71c6364.jsonl  212438
materials/delphi/S0/run5/transcripts/agent-ad658fdc8c71c6364.meta.json  291
materials/delphi/S0/run5/transcripts/agent-ae7e075de91023fb7.jsonl  182647
materials/delphi/S0/run5/transcripts/agent-ae7e075de91023fb7.meta.json  294
materials/delphi/S0/run5/transcripts/agent-ae9708412af5c76ca.jsonl  198316
materials/delphi/S0/run5/transcripts/agent-ae9708412af5c76ca.meta.json  292
materials/delphi/S0/seeds.json  3047
materials/delphi/agent/delphi-panelist-p01.md  3961
materials/delphi/agent/delphi-panelist-p02.md  3961
materials/delphi/agent/delphi-panelist-p03.md  3961
materials/delphi/agent/delphi-panelist-p04.md  3961
materials/delphi/agent/delphi-panelist-p05.md  3961
materials/delphi/agent/delphi-panelist-p06.md  3961
materials/delphi/agent/delphi-panelist-p07.md  3961
materials/delphi/agent/delphi-panelist-p08.md  3961
materials/delphi/agent/delphi-panelist-p09.md  3961
materials/delphi/agent/delphi-panelist-p10.md  3961
materials/delphi/agent/delphi-panelist-p11.md  3961
materials/delphi/agent/delphi-panelist-p12.md  3961
materials/delphi/agent/delphi-panelist-pl1.md  3961
materials/delphi/agent/delphi-panelist-pl2.md  3961
materials/delphi/analysis/R1-comment-pool.json  728816
materials/delphi/analysis/R1-risk-codebook.csv  15394
materials/delphi/analysis/R1-risk-codes.csv  8442
materials/delphi/analysis/R1-stats.json  16987
materials/delphi/analysis/R1-worksheets/P1.md  23085
materials/delphi/analysis/R1-worksheets/P2.md  17957
materials/delphi/analysis/R1-worksheets/P3.md  21938
materials/delphi/analysis/R1-worksheets/P4.md  36127
materials/delphi/analysis/R1-worksheets/P5.md  24315
materials/delphi/analysis/R1-worksheets/P6.md  30739
materials/delphi/analysis/R1-worksheets/P7.md  23941
materials/delphi/analysis/R2-comment-pool.json  852706
materials/delphi/analysis/R2-feedback-views.json  2796234
materials/delphi/analysis/R2-risk-codebook.csv  15639
materials/delphi/analysis/R2-risk-codes.csv  8652
materials/delphi/analysis/R2-stats.json  19914
materials/delphi/analysis/R2-worksheets/P1.md  22675
materials/delphi/analysis/R2-worksheets/P2.md  18062
materials/delphi/analysis/R2-worksheets/P3.md  21439
materials/delphi/analysis/R2-worksheets/P4.md  37222
materials/delphi/analysis/R2-worksheets/P5.md  25192
materials/delphi/analysis/R2-worksheets/P6.md  23193
materials/delphi/analysis/R2-worksheets/P7.md  25782
materials/delphi/analysis/R3-comment-pool.json  502734
materials/delphi/analysis/R3-feedback-views.json  2063145
materials/delphi/analysis/R3-risk-codebook.csv  15385
materials/delphi/analysis/R3-risk-codes.csv  8687
materials/delphi/analysis/R3-stats.json  6693
materials/delphi/analysis/R3-worksheets/P1.md  22486
materials/delphi/analysis/R3-worksheets/P2.md  19069
materials/delphi/analysis/R3-worksheets/P3.md  21205
materials/delphi/analysis/R3-worksheets/P4.md  23693
materials/delphi/analysis/R3-worksheets/P5.md  23813
materials/delphi/analysis/R3-worksheets/P6.md  24452
materials/delphi/analysis/R3-worksheets/P7.md  24538
materials/delphi/analysis/track-A-summary.json  26428
materials/delphi/bank/items-S0.json  549
materials/delphi/bank/items.json  23843
materials/delphi/bank/p8-scenarios.json  9406
materials/delphi/bank/packet-map.csv  7812
materials/delphi/bank/sentinels.private.json  3179
materials/delphi/deviations.md  7994
materials/delphi/guard-unscoped.log  156
materials/delphi/manifest.json  313533
materials/delphi/packet-src/R1/00-instructions.md  6742
materials/delphi/packet-src/R1/01-context.md  10299
materials/delphi/packet-src/R1/P1.md  11416
materials/delphi/packet-src/R1/P2.md  11366
materials/delphi/packet-src/R1/P3.md  11053
materials/delphi/packet-src/R1/P4.md  11384
materials/delphi/packet-src/R1/P5.md  12232
materials/delphi/packet-src/R1/P6.md  11611
materials/delphi/packet-src/R1/P7.md  10179
materials/delphi/packet-src/R1/S0/01-context.md  995
materials/delphi/packet-src/R1/S0/X1.md  3217
materials/delphi/packet-src/R1/S0/appendix.md  1969
materials/delphi/packet-src/R1/pilot-appendix.md  1300
materials/delphi/personas/P01.md  1275
materials/delphi/personas/P02.md  1315
materials/delphi/personas/P03.md  1193
materials/delphi/personas/P04.md  1270
materials/delphi/personas/P05.md  1272
materials/delphi/personas/P06.md  1228
materials/delphi/personas/P07.md  1195
materials/delphi/personas/P08.md  1155
materials/delphi/personas/P09.md  1187
materials/delphi/personas/P10.md  1241
materials/delphi/personas/P11.md  1322
materials/delphi/personas/P12.md  1211
materials/delphi/personas/PL1.md  1049
materials/delphi/personas/PL2.md  1155
materials/delphi/personas/S0.md  380
materials/delphi/requested-panel.json  630
materials/delphi/reviews/R0-pilot-changes.json  9699
materials/delphi/reviews/R0-pilot-review.md  6256
materials/delphi/reviews/R1-neutrality.md  39448
materials/delphi/reviews/R1-qual-review.md  120399
materials/delphi/reviews/R2-neutrality.md  20407
materials/delphi/reviews/R2-qual-review.md  113860
materials/delphi/reviews/R3-neutrality.md  13829
materials/delphi/reviews/R3-qual-review.md  118275
materials/delphi/revisions/R1-dispositions.csv  38839
materials/delphi/revisions/R1-new-item-assignments.csv  2641
materials/delphi/revisions/R1-new-item-groups.csv  5179
materials/delphi/revisions/R1-to-R2-items.json  5896
materials/delphi/revisions/R1-to-R2.csv  6667
materials/delphi/revisions/R2-dispositions.csv  46078
materials/delphi/revisions/R2-new-item-assignments.csv  1729
materials/delphi/revisions/R2-new-item-groups.csv  3714
materials/delphi/revisions/R2-to-R3-items.json  31
materials/delphi/revisions/R2-to-R3.csv  562
materials/delphi/revisions/R3-dispositions.csv  48129
materials/delphi/revisions/R3-new-item-assignments.csv  1753
materials/delphi/revisions/R3-new-item-groups.csv  3519
materials/delphi/run-log.md  88015
```

</details>

<details><summary><code>materials/regulations</code> — 1 files</summary>

```
materials/regulations/kdpu-kr-2026-amendments.PROVENANCE.md  724
```

</details>

<details><summary><code>materials/searches</code> — 62 files</summary>

```
materials/searches/2026-11-26-curriculum.md  9175
materials/searches/2026-11-26-seed.md  6474
materials/searches/2026-11-26-self-indexing.md  1454
materials/searches/2026-11-27-age-novice.md  18002
materials/searches/2026-11-27-gap.md  17858
materials/searches/2026-11-27-spec-literature-metadata.md  32473
materials/searches/2026-11-27-xai-core.md  6032
materials/searches/2026-11-27-xaied.md  2888
materials/searches/2026-11-28-age-novice.md  4912
materials/searches/2026-11-28-gap.md  35875
materials/searches/2026-11-28-its-sm.md  11498
materials/searches/2026-11-28-llm-cs.md  33458
materials/searches/2026-11-28-methods.md  5818
materials/searches/2026-11-28-norm.md  9130
materials/searches/2026-11-28-pedagogy.md  3665
materials/searches/2026-11-28-self-indexing.md  4727
materials/searches/2026-11-28-software.md  1031
materials/searches/2026-11-28-ua-sci.md  79558
materials/searches/2026-11-29-delphi.md  5398
materials/searches/raw/2026-11-27-crossref-gap-S1.json  7534 †
materials/searches/raw/2026-11-27-crossref-gap-S2.json  7334 †
materials/searches/raw/2026-11-27-crossref-gap-S3.json  7700 †
materials/searches/raw/2026-11-27-crossref-gap-S4.json  6623 †
materials/searches/raw/2026-11-27-crossref-gap-S5.json  7218 †
materials/searches/raw/2026-11-27-crossref-gap-S6.json  7597 †
materials/searches/raw/2026-11-27-explainable-artificial-intelligence-intelligent-tutoring-sys-6abcaf.json  204576 †
materials/searches/raw/2026-11-28-bayesian-knowledge-tracing-guess-slip-parameters.json  244723 †
materials/searches/raw/2026-11-28-design-science-research-information-systems.json  225131 †
materials/searches/raw/2026-11-28-explainable-intelligent-tutoring-system-programming-secondar.json  600533 * †
materials/searches/raw/2026-11-28-explainable-recommendation-middle-school-programming.json  457834 †
materials/searches/raw/2026-11-28-explanations-learner-model-k-12-computer-science.json  676771 * †
materials/searches/raw/2026-11-28-infinite-loop-novice-programmers-misconception.json  245069 †
materials/searches/raw/2026-11-28-intelligent-tutoring-systems-meta-analysis.json  199796 * †
materials/searches/raw/2026-11-28-llm-tutor-explanations-students-programming-school.json  589883 †
materials/searches/raw/2026-11-28-mastery-learning-threshold-knowledge-tracing.json  223907 †
materials/searches/raw/2026-11-28-off-by-one-error-loop-novice.json  210455 †
materials/searches/raw/2026-11-28-open-learner-model-programming-high-school.json  556118 †
materials/searches/raw/2026-11-28-self-idx-kdpu-about/meta.json  786
materials/searches/raw/2026-11-28-self-idx-mon-npa-928/meta.json  919
materials/searches/raw/2026-11-28-self-idx-mon-perelik-pdf/meta.json  971
materials/searches/raw/2026-11-28-self-idx-mon-register/meta.json  952
materials/searches/raw/2026-11-28-self-idx-osvita-order928/meta.json  939
materials/searches/raw/2026-11-28-self-idx-scimago-disc-edu-name/meta.json  833
materials/searches/raw/2026-11-28-self-idx-scimago-disc-edu/meta.json  815
materials/searches/raw/2026-11-28-self-idx-scopus-sources/meta.json  748
materials/searches/raw/2026-11-28-self-idx-springer-44217/meta.json  761
materials/searches/raw/2026-11-28-simulated-students-educational-technology.json  235206 * †
materials/searches/raw/2026-11-28-transparent-adaptive-learning-system-informatics.json  656698 †
materials/searches/raw/2026-11-29-7-9-c8d4fd.json  24093 †
materials/searches/raw/2026-11-29-artificial-intelligence-in-school-computer-science-c8d4fd.json  568770 †
materials/searches/raw/2026-11-29-chatgpt-school-pupils-programming-learning-c8d4fd.json  139815 †
materials/searches/raw/2026-11-29-chatgpt-secondary-school-students-programming-49ae65.json  325455 †
materials/searches/raw/2026-11-29-generative-ai-tutor-harms-learning-experiment-49ae65.json  416541 * †
materials/searches/raw/2026-11-29-intelligent-tutoring-system-d522b9.json  566351 †
materials/searches/raw/2026-11-29-large-language-model-hints-programming-feedback-evaluation-49ae65.json  360048 †
materials/searches/raw/2026-11-29-large-language-models-education-2b8626.json  547181 * †
materials/searches/raw/2026-11-29-large-language-models-introductory-programming-novices-49ae65.json  353612 †
materials/searches/raw/2026-11-29-llm-programming-assistant-guardrails-classroom-49ae65.json  351426 †
materials/searches/raw/2026-11-29-prompt-injection-llm-integrated-applications-49ae65.json  325537 †
materials/searches/raw/2026-11-29-school-informatics-programming-basic-school-grades-7-9-c8d4fd.json  596669 †
materials/searches/raw/2026-11-29-search-59fe65.json  392287 †
materials/searches/raw/2026-11-29-search-c8d4fd.json  2938
```

</details>

<details><summary><code>materials/sources</code> — 274 files</summary>

```
materials/sources/abdelrahman2023/meta.json  1226
materials/sources/abdelrahman2023/notes.md  3807
materials/sources/abdi2020/meta.json  1815
materials/sources/abdi2020/notes.md  3485
materials/sources/agarwal2024/meta.json  1147
materials/sources/agarwal2024/notes.md  5288
materials/sources/aher2023/meta.json  1619
materials/sources/aher2023/notes.md  5086
materials/sources/aleven2016/meta.json  1417
materials/sources/aleven2016/notes.md  4571
materials/sources/altadmri2015/meta.json  1399
materials/sources/altadmri2015/notes.md  3712
materials/sources/argyle2023/meta.json  1634
materials/sources/argyle2023/notes.md  5370
materials/sources/baker2008/meta.json  1442
materials/sources/baker2008/notes.md  9867
materials/sources/barredoarrieta2020/meta.json  2075
materials/sources/barredoarrieta2020/notes.md  8564
materials/sources/barrett2025/meta.json  1385
materials/sources/barrett2025/notes.md  6844
materials/sources/barria-pineda2021/meta.json  2230
materials/sources/barria-pineda2021/notes.md  3530
materials/sources/bastani2025/meta.json  2090
materials/sources/bastani2025/notes.md  9030
materials/sources/bazurin2017/meta.json  1443
materials/sources/bazurin2017/notes.md  5362
materials/sources/beck2013/meta.json  1672
materials/sources/beck2013/notes.md  2507
materials/sources/becker2019/meta.json  2046
materials/sources/becker2019/notes.md  4090
materials/sources/bertolotti2025/meta.json  1031
materials/sources/bertolotti2025/notes.md  6798
materials/sources/biggs1996/meta.json  1125
materials/sources/biggs1996/notes.md  6007
materials/sources/black1998/meta.json  1184
materials/sources/black1998/notes.md  4781
materials/sources/bondarenko2023/meta.json  2105
materials/sources/bondarenko2023/notes.md  4848
materials/sources/bull2010/meta.json  1874
materials/sources/bull2010/notes.md  3062
materials/sources/bull2016/meta.json  1300
materials/sources/bull2016/notes.md  5678
materials/sources/cohen1968/meta.json  1484
materials/sources/cohen1968/notes.md  2144
materials/sources/conati2018/meta.json  1436
materials/sources/conati2018/notes.md  5614
materials/sources/conati2021/meta.json  1499
materials/sources/conati2021/notes.md  5819
materials/sources/corbett1995/meta.json  1200
materials/sources/corbett1995/notes.md  8628
materials/sources/crow2018/meta.json  1724
materials/sources/crow2018/notes.md  2750
materials/sources/dalkey1962/meta.json  1645
materials/sources/dalkey1962/notes.md  5794
materials/sources/dalkey1963/meta.json  1929
materials/sources/dalkey1963/notes.md  2355
materials/sources/denny2012/meta.json  1390
materials/sources/denny2012/notes.md  3024
materials/sources/denny2024/meta.json  1698
materials/sources/denny2024/notes.md  7163
materials/sources/diamond2014/meta.json  1915
materials/sources/diamond2014/notes.md  4434
materials/sources/dillion2023/meta.json  1974
materials/sources/dillion2023/notes.md  5534
materials/sources/doignon1999/meta.json  1399
materials/sources/doignon1999/notes.md  2217
materials/sources/doshi-velez2017/meta.json  1072
materials/sources/doshi-velez2017/notes.md  8691
materials/sources/duboulay1986/meta.json  1200
materials/sources/duboulay1986/notes.md  5897
materials/sources/ec2026/meta.json  2998
materials/sources/ec2026/notes.md  6512
materials/sources/ettles2018/meta.json  1333
materials/sources/ettles2018/notes.md  5404
materials/sources/euaiact2024/meta.json  2992
materials/sources/euaiact2024/notes.md  10620
materials/sources/euomnibus2026/meta.json  1912
materials/sources/euomnibus2026/notes.md  5681
materials/sources/flask2026/meta.json  1249
materials/sources/flask2026/notes.md  2890
materials/sources/gdpr2016/meta.json  2757
materials/sources/gdpr2016/notes.md  8094
materials/sources/greshake2023/meta.json  2129
materials/sources/greshake2023/notes.md  7496
materials/sources/grover2017/meta.json  1388
materials/sources/grover2017/notes.md  2499
materials/sources/hattie2007/meta.json  1297
materials/sources/hattie2007/notes.md  6828
materials/sources/hevner2004/meta.json  1232
materials/sources/hevner2004/notes.md  5838
materials/sources/hines2024/meta.json  2482
materials/sources/hines2024/notes.md  8247
materials/sources/hoffman2023/meta.json  1439
materials/sources/hoffman2023/notes.md  7799
materials/sources/holmes2022/meta.json  2083
materials/sources/holmes2022/notes.md  4136
materials/sources/holstein2019/meta.json  1332
materials/sources/holstein2019/notes.md  5302
materials/sources/hromko2023/meta.json  2090
materials/sources/hromko2023/notes.md  6587
materials/sources/hsu2007/meta.json  2023
materials/sources/hsu2007/notes.md  6704
materials/sources/hyndman1996/meta.json  1907
materials/sources/hyndman1996/notes.md  2900
materials/sources/jacovi2020/meta.json  1475
materials/sources/jacovi2020/notes.md  9077
materials/sources/junger2017/meta.json  1496
materials/sources/junger2017/notes.md  9872
materials/sources/kaser2024/meta.json  1675
materials/sources/kaser2024/notes.md  3691
materials/sources/kasneci2023/meta.json  3197
materials/sources/kasneci2023/notes.md  7307
materials/sources/kazemitabaar2023/meta.json  1632
materials/sources/kazemitabaar2023/notes.md  7482
materials/sources/kazemitabaar2024/meta.json  1711
materials/sources/kazemitabaar2024/notes.md  9955
materials/sources/kdpu-ai2026/meta.json  1789
materials/sources/kdpu-ai2026/notes.md  6263
materials/sources/kendall1939/meta.json  1517
materials/sources/kendall1939/notes.md  1899
materials/sources/keuning2018/meta.json  1270
materials/sources/keuning2018/notes.md  2952
materials/sources/khajah2016/meta.json  1162
materials/sources/khajah2016/notes.md  5882
materials/sources/kharchenko2026/meta.json  1247
materials/sources/kharchenko2026/notes.md  16199
materials/sources/kharchenko2026b/meta.json  1676
materials/sources/kharchenko2026b/notes.md  14468
materials/sources/khosravi2022/meta.json  2051
materials/sources/khosravi2022/notes.md  9927
materials/sources/kmu1556r2020/meta.json  2403
materials/sources/kmu1556r2020/notes.md  8654
materials/sources/kmu898-2020/meta.json  3137
materials/sources/kmu898-2020/notes.md  19115
materials/sources/kobylnyk2022/meta.json  1689
materials/sources/kobylnyk2022/notes.md  6736
materials/sources/kohn2019/meta.json  1257
materials/sources/kohn2019/notes.md  6144
materials/sources/kulik2016/meta.json  1563
materials/sources/kulik2016/notes.md  3269
materials/sources/lanham2023/meta.json  2821
materials/sources/lanham2023/notes.md  4337
materials/sources/law4742/meta.json  2443
materials/sources/law4742/notes.md  6428
materials/sources/liao2020/meta.json  1766
materials/sources/liao2020/notes.md  8125
materials/sources/liffiton2023/meta.json  1941
materials/sources/liffiton2023/notes.md  10337
materials/sources/lim2009/meta.json  2049
materials/sources/lim2009/notes.md  8623
materials/sources/lim2009a/meta.json  2115
materials/sources/lim2009a/notes.md  7161
materials/sources/linstone2002/meta.json  1442
materials/sources/linstone2002/notes.md  5832
materials/sources/lipton1990/meta.json  1441
materials/sources/lipton1990/notes.md  3244
materials/sources/lipton2018/meta.json  1938
materials/sources/lipton2018/notes.md  9452
materials/sources/long2020/meta.json  1335
materials/sources/long2020/notes.md  10009
materials/sources/madsen2024/meta.json  1480
materials/sources/madsen2024/notes.md  6755
materials/sources/marienko2024/meta.json  1547
materials/sources/marienko2024/notes.md  7330
materials/sources/miller2019/meta.json  1309
materials/sources/miller2019/notes.md  11499
materials/sources/mon-ai2025/meta.json  3676
materials/sources/mon-ai2025/notes.md  8338
materials/sources/mon-letter-2026/meta.json  2992
materials/sources/mon-letter-2026/notes.md  15713
materials/sources/morze2022/meta.json  1531
materials/sources/morze2022/notes.md  7332
materials/sources/morze2023/meta.json  1919
materials/sources/morze2023/notes.md  5745
materials/sources/nauta2023/meta.json  1693
materials/sources/nauta2023/notes.md  7955
materials/sources/ng2021/meta.json  1679
materials/sources/ng2021/notes.md  2224
materials/sources/nobrega2025/meta.json  2193
materials/sources/nobrega2025/notes.md  3903
materials/sources/okoli2004/meta.json  1295
materials/sources/okoli2004/notes.md  6811
materials/sources/ooge2022/meta.json  1547
materials/sources/ooge2022/notes.md  5292
materials/sources/oreopoulos2026/meta.json  1568
materials/sources/oreopoulos2026/notes.md  8835
materials/sources/owasp2025/meta.json  1352
materials/sources/owasp2025/notes.md  6674
materials/sources/panickssery2024/meta.json  1533
materials/sources/panickssery2024/notes.md  4770
materials/sources/pasichnyk2023/meta.json  2007
materials/sources/pasichnyk2023/notes.md  5653
materials/sources/pelanek2016/meta.json  1082
materials/sources/pelanek2016/notes.md  5740
materials/sources/pelanek2017/meta.json  1174
materials/sources/pelanek2017/notes.md  10344
materials/sources/phillips2021/meta.json  1450
materials/sources/phillips2021/notes.md  9508
materials/sources/piech2015/meta.json  1321
materials/sources/piech2015/notes.md  5732
materials/sources/prather2023/meta.json  3190
materials/sources/prather2023/notes.md  7814
materials/sources/prather2024/meta.json  2250
materials/sources/prather2024/notes.md  5565
materials/sources/pyodide2024/meta.json  1253
materials/sources/pyodide2024/notes.md  3681
materials/sources/python2026/meta.json  1241
materials/sources/python2026/notes.md  3280
materials/sources/qian2017/meta.json  1204
materials/sources/qian2017/notes.md  5176
materials/sources/radakovic2024/meta.json  2070
materials/sources/radakovic2024/notes.md  3499
materials/sources/rudin2019/meta.json  1236
materials/sources/rudin2019/notes.md  6692
materials/sources/ryvkind2023/meta.json  2135
materials/sources/ryvkind2023/notes.md  7882
materials/sources/scheibe2002/meta.json  1591
materials/sources/scheibe2002/notes.md  7849
materials/sources/schmidt1997/meta.json  1476
materials/sources/schmidt1997/notes.md  2345
materials/sources/sclar2024/meta.json  1874
materials/sources/sclar2024/notes.md  4641
materials/sources/semenikhina2018/meta.json  2510
materials/sources/semenikhina2018/notes.md  8705
materials/sources/sentance2019/meta.json  1395
materials/sources/sentance2019/notes.md  6549
materials/sources/sentance2019a/meta.json  1262
materials/sources/sentance2019a/notes.md  6441
materials/sources/sharma2024/meta.json  3011
materials/sources/sharma2024/notes.md  5355
materials/sources/shute2008/meta.json  1145
materials/sources/shute2008/notes.md  8868
materials/sources/sorva2013/meta.json  1121
materials/sources/sorva2013/notes.md  2694
materials/sources/steinberg2005/meta.json  1540
materials/sources/steinberg2005/notes.md  2120
materials/sources/swamy2022/meta.json  1809
materials/sources/swamy2022/notes.md  1220
materials/sources/swamy2023/meta.json  1674
materials/sources/swamy2023/notes.md  3988
materials/sources/sweller1988/meta.json  1135
materials/sources/sweller1988/notes.md  6117
materials/sources/swidan2018/meta.json  1378
materials/sources/swidan2018/notes.md  3392
materials/sources/tervo-clemmens2023/meta.json  1559
materials/sources/tervo-clemmens2023/notes.md  2037
materials/sources/top1430-2026/meta.json  3301
materials/sources/top1430-2026/notes.md  6838
materials/sources/turpin2023/meta.json  1913
materials/sources/turpin2023/notes.md  7614
materials/sources/unesco2023/meta.json  2170
materials/sources/unesco2023/notes.md  8337
materials/sources/valko2022/meta.json  1597
materials/sources/valko2022/notes.md  5487
materials/sources/vanlehn2011/meta.json  1510
materials/sources/vanlehn2011/notes.md  3263
materials/sources/vondergracht2012/meta.json  2408
materials/sources/vondergracht2012/notes.md  3616
materials/sources/wachter2018/meta.json  1421
materials/sources/wachter2018/notes.md  9682
materials/sources/wang2025/meta.json  1440
materials/sources/wang2025/notes.md  5366
materials/sources/wood1976/meta.json  1420
materials/sources/wood1976/notes.md  5922
materials/sources/xu2013/meta.json  1528
materials/sources/xu2013/notes.md  1966
materials/sources/zakon2297/meta.json  2382
materials/sources/zakon2297/notes.md  8291
materials/sources/zavadskyi2023/meta.json  2022
materials/sources/zavadskyi2023/notes.md  4410
materials/sources/zhang2020/meta.json  1617
materials/sources/zhang2020/notes.md  4127
materials/sources/zheng2023/meta.json  2172
materials/sources/zheng2023/notes.md  5032
```

</details>

<details><summary><code>scripts</code> — 237 files</summary>

```
scripts/check_gemini_models.py  3677
scripts/delphi/analyze.py  43430
scripts/delphi/audit_transcripts.py  26120
scripts/delphi/build_instrument.py  14069
scripts/delphi/build_packet.py  12920
scripts/delphi/build_prompts.py  8916
scripts/delphi/canaries.py  5619
scripts/delphi/dcommon.py  1713
scripts/delphi/extract_personas.py  3166
scripts/delphi/feedback.py  11625
scripts/delphi/lint_packet.py  22195
scripts/delphi/make_smoke_probes.py  4543
scripts/delphi/panelist_guard.py  10541
scripts/delphi/preflight.py  2875
scripts/delphi/qual.py  85509
scripts/delphi/record_round.py  21572
scripts/delphi/report_app.py  29536
scripts/delphi/report_tables.py  48756
scripts/delphi/report_tex.py  19119
scripts/delphi/schema/examples/instrument.example.json  5192
scripts/delphi/schema/examples/response.example.json  1118
scripts/delphi/schema/instrument.schema.json  14075
scripts/delphi/schema/response.schema.json  6677
scripts/delphi/stats.py  8715
scripts/delphi/validate.py  11728
scripts/docs/doc_to_text.py  644
scripts/docs/docx_to_md_tables.py  1273
scripts/docs/extract_docx.py  1129
scripts/docs/ocr_pdf.py  2934
scripts/docs/pdf_tables.py  767
scripts/docs/pdf_text.py  805
scripts/docs/render_pdf.py  1299
scripts/examples/app_lessons_real_outputs.py  3764
scripts/examples/s2_2_explanations_demo.py  10485
scripts/examples/s2_3_bkt_selector_demo.py  2645
scripts/examples/s2_3_e4_demo.py  732
scripts/examples/s2_4_rule_tutor_demo.py  3103
scripts/examples/s3_3_tt13_threshold_demo.py  5286
scripts/fetch/pw_fetch.py  4132
scripts/git/git_guard.py  4012
scripts/git/make_public_copy.py  16963
scripts/git/public_copy_overlay/LICENSE  1111
scripts/git/public_copy_overlay/LICENSE-CC-BY-4.0  19345
scripts/git/public_copy_overlay/README.md  8351
scripts/git/public_copy_policy.json  8193
scripts/legacy/cites.py  896
scripts/legacy/extract.py  723
scripts/legacy/fix.py  5619
scripts/legacy/fix2.py  5096
scripts/lit/add_source.py  14323
scripts/lit/common.py  3918
scripts/lit/make_bib.py  7449
scripts/lit/oa_download.py  5195
scripts/lit/openalex_search.py  5338
scripts/lit/record_fixtures.py  2057
scripts/lit/spotcheck_metadata.py  5515
scripts/lit/verify_bib.py  12260
scripts/logs/ai_log.py  1777
scripts/logs/author_review.py  12915
scripts/screens/capture_screens.py  10769
scripts/screens/demo_seed.py  8592
scripts/setup/env_check.py  3545
scripts/setup/tex_smoke/gen_lst_cyrillic.py  1366
scripts/setup/tex_smoke/lst-cyrillic.tex  1172
scripts/setup/tex_smoke/run_smoke.py  4744
scripts/setup/tex_smoke/smoke.bib  647
scripts/setup/tex_smoke/smoke.tex  1498
scripts/sim/sim_generator.py  8528
scripts/sim/sim_glue.py  8842
scripts/sim/sim_metrics.py  17973
scripts/sim/sim_output.py  11233
scripts/sim/simulate_learners.py  5163
scripts/spec/bkt_worked_example.py  8490
scripts/spec/check_claims.py  6394
scripts/spec/make_claims.py  45946
scripts/tests/conftest.py  136
scripts/tests/fixtures/delphi/bank_fixture.json  4371
scripts/tests/fixtures/delphi/hook_read_claude_md.json  326
scripts/tests/fixtures/delphi/hook_read_other_panelist.json  355
scripts/tests/fixtures/delphi/hook_read_packet.json  362
scripts/tests/fixtures/delphi/hook_write_response.json  373
scripts/tests/fixtures/delphi_report/delphi_report_fixture.py  4652
scripts/tests/fixtures/delphi_report/descriptives.json  18001
scripts/tests/fixtures/delphi_report/old_macros_three_rounds.tex  3520
scripts/tests/fixtures/delphi_report/old_macros_two_rounds.tex  2619
scripts/tests/fixtures/delphi_report/root/materials/delphi/analysis/R1-risk-codebook.csv  290
scripts/tests/fixtures/delphi_report/root/materials/delphi/analysis/R1-risk-codes.csv  310
scripts/tests/fixtures/delphi_report/root/materials/delphi/analysis/R2-risk-codebook.csv  206
scripts/tests/fixtures/delphi_report/root/materials/delphi/analysis/R2-risk-codes.csv  169
scripts/tests/fixtures/delphi_report/root/materials/delphi/analysis/R3-risk-codebook.csv  131
scripts/tests/fixtures/delphi_report/root/materials/delphi/analysis/R3-risk-codes.csv  102
scripts/tests/fixtures/delphi_report/root/materials/delphi/deviations.md  394
scripts/tests/fixtures/delphi_report/root/materials/delphi/manifest.json  9811
scripts/tests/fixtures/delphi_report/root/materials/delphi/revisions/R1-dispositions.csv  767
scripts/tests/fixtures/delphi_report/root/materials/delphi/revisions/R1-new-item-groups.csv  309
scripts/tests/fixtures/delphi_report/root/materials/delphi/revisions/R1-to-R2.csv  508
scripts/tests/fixtures/delphi_report/root/materials/delphi/revisions/R2-dispositions.csv  498
scripts/tests/fixtures/delphi_report/root/materials/delphi/revisions/R2-new-item-groups.csv  254
scripts/tests/fixtures/delphi_report/root/materials/delphi/revisions/R2-to-R3.csv  223
scripts/tests/fixtures/delphi_report/root/materials/delphi/revisions/R3-dispositions.csv  223
scripts/tests/fixtures/delphi_report/root/materials/delphi/revisions/R3-new-item-groups.csv  128
scripts/tests/fixtures/delphi_report/statements.csv  600
scripts/tests/fixtures/delphi_report_app/sentinel-key.fixture.json  75
scripts/tests/fixtures/lit/arxiv_1702_08608.xml  2222
scripts/tests/fixtures/lit/arxiv_1807_00154.xml  2556
scripts/tests/fixtures/lit/arxiv_2212_08955.xml  3323
scripts/tests/fixtures/lit/crossref_10_1007_bf01099821.json  14263
scripts/tests/fixtures/lit/crossref_10_1007_s44217_025_01079_0.json  13003
scripts/tests/fixtures/lit/crossref_10_1016_j_artint_2018_07_007.json  52922
scripts/tests/fixtures/lit/crossref_10_1016_j_caeai_2022_100074.json  49353
scripts/tests/fixtures/lit/crossref_10_1016_j_im_2003_11_002.json  14117
scripts/tests/fixtures/lit/crossref_10_1038_s42256_019_0048_x.json  17851
scripts/tests/fixtures/lit/crossref_10_31812_ed_1061.json  6104
scripts/tests/fixtures/lit/openalex_10_1007_bf01099821.json  12681
scripts/tests/fixtures/lit/openalex_10_1007_s44217_025_01079_0.json  21264
scripts/tests/fixtures/lit/openalex_10_1016_j_artint_2018_07_007.json  19326
scripts/tests/fixtures/lit/openalex_10_1016_j_caeai_2022_100074.json  29376
scripts/tests/fixtures/lit/openalex_10_1016_j_im_2003_11_002.json  15967
scripts/tests/fixtures/lit/openalex_10_1038_s42256_019_0048_x.json  17590
scripts/tests/fixtures/lit/openalex_10_31812_ed_1061.json  20026
scripts/tests/fixtures/lit/openalex_10_48550_arxiv_1702_08608.json  12047
scripts/tests/fixtures/lit/openalex_10_48550_arxiv_1807_00154.json  15830
scripts/tests/fixtures/lit/openalex_10_48550_arxiv_2212_08955.json  20346
scripts/tests/fixtures/lit/openalex_search_xai_its.json  81528
scripts/tests/fixtures/thesis/kdpuplural/plural.tex  725
scripts/tests/fixtures/thesis/mini/docs/logs/ai-use-approvals.jsonl  278
scripts/tests/fixtures/thesis/mini/docs/logs/ai-use/main.jsonl  173
scripts/tests/fixtures/thesis/mini/materials/sources/alpha2020/meta.json  84
scripts/tests/fixtures/thesis/mini/materials/sources/alpha2020/notes.md  27
scripts/tests/fixtures/thesis/mini/materials/sources/beta2021/meta.json  85
scripts/tests/fixtures/thesis/mini/materials/sources/beta2021/notes.md  26
scripts/tests/fixtures/thesis/mini/materials/sources/kharchenko2026/meta.json  87
scripts/tests/fixtures/thesis/mini/materials/sources/kharchenko2026/notes.md  32
scripts/tests/fixtures/thesis/mini/materials/sources/kharchenko2026b/meta.json  88
scripts/tests/fixtures/thesis/mini/materials/sources/kharchenko2026b/notes.md  33
scripts/tests/fixtures/thesis/mini/my_thesis/appendices/app-a.tex  109
scripts/tests/fixtures/thesis/mini/my_thesis/appendices/app-b.tex  127
scripts/tests/fixtures/thesis/mini/my_thesis/bib/main.bib  641
scripts/tests/fixtures/thesis/mini/my_thesis/build/main.aux  1533
scripts/tests/fixtures/thesis/mini/my_thesis/build/main.blg  99
scripts/tests/fixtures/thesis/mini/my_thesis/build/main.log  252
scripts/tests/fixtures/thesis/mini/my_thesis/build/main.toc  1190
scripts/tests/fixtures/thesis/mini/my_thesis/chapters/ch1/ch1.tex  100
scripts/tests/fixtures/thesis/mini/my_thesis/chapters/ch1/conclusions.tex  105
scripts/tests/fixtures/thesis/mini/my_thesis/chapters/ch1/s1-1.tex  833
scripts/tests/fixtures/thesis/mini/my_thesis/chapters/ch2/ch2.tex  106
scripts/tests/fixtures/thesis/mini/my_thesis/chapters/ch2/conclusions.tex  93
scripts/tests/fixtures/thesis/mini/my_thesis/chapters/ch2/s2-1.tex  184
scripts/tests/fixtures/thesis/mini/my_thesis/chapters/conclusions.tex  192
scripts/tests/fixtures/thesis/mini/my_thesis/chapters/intro.tex  1367
scripts/tests/fixtures/thesis/mini/my_thesis/front/abbreviations.tex  144
scripts/tests/fixtures/thesis/mini/my_thesis/front/declaration.tex  1531
scripts/tests/fixtures/thesis/mini/my_thesis/generated/ai_use_appendix.tex  145
scripts/tests/fixtures/thesis/mini/my_thesis/generated/ai_use_intro.tex  148
scripts/tests/fixtures/thesis/mini/my_thesis/generated/macros.tex  63
scripts/tests/fixtures/thesis/mini/my_thesis/main.tex  509
scripts/tests/fixtures/thesis/mini/my_thesis/specs/sections.yaml  4087
scripts/tests/fixtures/thesis/producers/fake_producer.py  1000
scripts/tests/fixtures/thesis/sections_min.yaml  1242
scripts/tests/fixtures/thesis/spell/mini.aff  10
scripts/tests/fixtures/thesis/spell/mini.dic  2564
scripts/tests/lit_helpers.py  2031
scripts/tests/test_ai_log.py  1555
scripts/tests/test_author_review.py  12990
scripts/tests/test_bkt_worked_example.py  2740
scripts/tests/test_build_thesis.py  5553
scripts/tests/test_check_gemini_models.py  4455
scripts/tests/test_checkers.py  53394
scripts/tests/test_claims_specs.py  3360
scripts/tests/test_content_citekeys.py  3422
scripts/tests/test_delphi_analyze.py  55902
scripts/tests/test_delphi_audit.py  29320
scripts/tests/test_delphi_canaries.py  4120
scripts/tests/test_delphi_feedback.py  22867
scripts/tests/test_delphi_guard.py  20075
scripts/tests/test_delphi_immutability.py  547
scripts/tests/test_delphi_instrument.py  13078
scripts/tests/test_delphi_packet.py  35219
scripts/tests/test_delphi_personas.py  2522
scripts/tests/test_delphi_preflight.py  1631
scripts/tests/test_delphi_prompts.py  8818
scripts/tests/test_delphi_qual.py  91056
scripts/tests/test_delphi_r2.py  12749
scripts/tests/test_delphi_r3.py  18045
scripts/tests/test_delphi_record_round.py  24955
scripts/tests/test_delphi_report_app.py  27109
scripts/tests/test_delphi_report_tables.py  14778
scripts/tests/test_delphi_report_tex.py  11716
scripts/tests/test_delphi_smoke_probes.py  2780
scripts/tests/test_delphi_stats.py  13911
scripts/tests/test_delphi_thesis_statements.py  7019
scripts/tests/test_delphi_validate.py  17343
scripts/tests/test_demo_seed.py  2129
scripts/tests/test_examples_tt13.py  4325
scripts/tests/test_extract_docx.py  1433
scripts/tests/test_gen_appendices.py  25677
scripts/tests/test_gen_code_listings.py  4808
scripts/tests/test_gen_macros.py  10774
scripts/tests/test_gen_stubs.py  4541
scripts/tests/test_gen_test_summary.py  9922
scripts/tests/test_git_guard.py  4208
scripts/tests/test_lit_add_source.py  9736
scripts/tests/test_lit_common.py  3579
scripts/tests/test_lit_make_bib.py  11912
scripts/tests/test_lit_oa_download.py  8379
scripts/tests/test_lit_openalex_search.py  4553
scripts/tests/test_lit_verify_bib.py  16086
scripts/tests/test_make_public_copy.py  17680
scripts/tests/test_ocr_pdf.py  2190
scripts/tests/test_page_map.py  2435
scripts/tests/test_pdf_text.py  690
scripts/tests/test_prep_signature.py  2351
scripts/tests/test_pw_fetch.py  1502
scripts/tests/test_render_pdf.py  1029
scripts/tests/test_simulate_learners.py  12055
scripts/tests/test_spotcheck_metadata.py  1587
scripts/tests/test_tex_smoke.py  2042
scripts/tests/test_verify_all.py  4590
scripts/thesis/build_thesis.py  9437
scripts/thesis/check_thesis.py  8200
scripts/thesis/checks/__init__.py  101
scripts/thesis/checks/build_checks.py  5895
scripts/thesis/checks/core.py  5246
scripts/thesis/checks/meta.py  15162
scripts/thesis/checks/sources.py  6467
scripts/thesis/checks/spelling.py  3189
scripts/thesis/checks/structure.py  21706
scripts/thesis/checks/tex.py  7124
scripts/thesis/checks/text_checks.py  15258
scripts/thesis/gen_appendices.py  45812
scripts/thesis/gen_code_listings.py  6389
scripts/thesis/gen_macros.py  10132
scripts/thesis/gen_stubs.py  5379
scripts/thesis/gen_test_summary.py  14400
scripts/thesis/page_map.py  6602
scripts/thesis/prep_signature.py  2666
scripts/verify_all.py  8954
```

</details>

