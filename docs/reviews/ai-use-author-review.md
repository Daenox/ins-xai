# AI-use log: the author's review guide

Prepared 2026-12-01 for Харченко О. Є. and the supervisor Семеріков С. О. This guide is for the approval of every
AI-use log entry (`docs/logs/ai-use/*.jsonl`) required by Закон № 4742-IX, ст. 8 ч. 4, and the KDPU AI policy.
It approves nothing itself. The main session records each approval with
`python scripts/logs/author_review.py approve --package <ID> --basis "<the author's answer, quoted, date>"`,
and only from the author's own answers.

**State when written:** 261 entries in the log, 3 approved (main:1, main:56, main:58; D38), **258 unapproved in 90
packages** (`PYTHONUTF8=1 python scripts/logs/author_review.py status`; digest `docs/reviews/ai-use-digest.md`,
regenerated today). The brief mentioned 88 packages; since then `plan-r2` and `plan-r3` appeared, the R3 panel
responses grew `delphi-panel/delphi-response` from 78 to 90 entries, and `main/analysis` from 9 to 11.

**Not yet reviewable:**

- `delphi-r3-close`: the agent is still working (R3 dispositions, new-item groups, risk codes for Gate C). Its package
  is listed in theme 11 as «pending». Move it into that theme's `packages:` line once its log line exists.
- `ai-author-review-guide`: this guide. It appears in the log when this guide is finished and belongs to theme 8.

Thesis parts that are still `\stub` have no log entries yet, so nothing here covers them: анотація and abstract
(pp. 3–4), 3.3 (p. 79), the Chapter 3 conclusions (p. 80), Висновки (p. 81), appendices К and Л (pp. 155–156), and
the stub sentences in 2.1 (p. 44), 2.3 (p. 52), 3.1 (p. 74) and 3.2 (p. 76). They will need their own review later.

## 0. What an approval means

Approving a package means the author confirms four things:

1. The log entry correctly says what the AI produced and from which inputs.
2. The author has checked the artefact to the depth given below.
3. The author accepts responsibility for the artefact as used in the thesis (AI policy п. 1.7, 6.6).
4. Where the artefact is thesis text, the author has read it and accepts it as his own wording, or has asked for
   changes.

An approval is keyed to the sha256 of the **log line**, not to the current file. A later fix to a file gets its own
new log entry, so approving an earlier entry stays valid. The order of review is therefore free. Still, it is best
to settle the blocking questions before approving the text that contains the sentence concerned.

A `human_review` text that says «approved» (e.g. main:45) does **not** count (CLAUDE.md). Where a gate decision
already approved the content, the guide gives the D number, which can serve as the approval basis.

## 1. PDF map (my_thesis/Харченко_Ім-25_КР_2026.pdf, 156 pp., built 2026-12-01 19:08)

| Part | Pages | | Part | Pages |
|---|---|---|---|---|
| Title page / Запевнення | 1 / 2 | | 2.1 Content criteria | 40–43 |
| Анотація / Abstract (stubs) | 3 / 4 | | 2.2 Explanation model | 44–50 |
| Зміст | 5–9 | | 2.3 Learner model, selection, diagnosis | 51–54 |
| Перелік умовних скорочень | 10 | | 2.4 LLM tutor grounding | 55–58 |
| Вступ | 11–16 | | 2.5 Architecture | 59–61 |
| 1.1 Curriculum, age, novices | 17–20 | | 2.6 Tests and simulation | 62–65 |
| 1.2 ITS, learner models, LLM tutors | 21–24 | | Chapter 2 conclusions | 65–67 |
| 1.3 XAI concepts, faithfulness | 25–30 | | 3.1 Lesson methodology | 68–73 |
| 1.4 XAI in education, requirements | 31–37 | | 3.2 Simulated Delphi design | 74–78 |
| Chapter 1 conclusions | 38–39 | | 3.3 / ch3 concl. / Висновки (stubs) | 79 / 80 / 81 |
| Список використаної літератури | 82–94 | | А Publications | 96–100 |
| Б AI-use declaration | 101–105 | | В Curriculum analysis | 106–117 |
| Г Misconception catalogue | 118–122 | | Д Explanation examples, tutor prompt | 123–129 |
| Е Code listings | 130–137 | | Ж Repository and artefacts | 138–142 |
| З Traceability matrix | 143–145 | | И Lesson scenarios | 146–154 |
| К / Л Delphi protocol / results (stubs) | 155 / 156 | | | |

## 2. Themes (12), with packages and entry counts

Every one of the 90 current packages is in exactly one `packages:` line below. Entry counts are unapproved entries.

| # | Theme | Packages | Entries | Est. time |
|---|---|---|---|---|
| 1 | Вступ, front matter and Chapter 1 text | 9 | 12 | 3.5 h |
| 2 | Chapter 2 text | 8 | 9 | 3 h |
| 3 | Chapter 3 text and appendices | 8 | 10 | 3 h |
| 4 | Main-session reviews and integration fixes of the text | 1 | 15 | 45 min |
| 5 | Literature, sources, curriculum and regulations | 13 | 16 | 3 h |
| 6 | The tutoring software «Поясни» (Project/) and the simulation | 14 | 18 | 2 h |
| 7 | Specifications, framing and design notes | 6 | 7 | 1.5 h |
| 8 | Thesis and repository tooling, AI-use log tooling | 5 | 27 | 1 h |
| 9 | Delphi design, materials and procedure | 10 | 19 | 1.5 h |
| 10 | Delphi tooling and quantitative analysis | 8 | 22 | 1 h |
| 11 | Delphi qualitative records (Gates A/B) | 7 | 13 | 30 min |
| 12 | Delphi panel raw responses | 1 | 90 | 30 min |
| | **Total** | **90** | **258** | **≈ 21 h** |

---

### Theme 1. Вступ, front matter and Chapter 1 text (PDF pp. 1–2, 10–39)

Packages (12 entries): `writer-intro` (2), `writer-s1-1` (1), `writer-s1-2` (1), `writer-s1-3` (1), `writer-s1-4` (1),
`notes-s1-1` (1), `editor-ch1` (1), `main/text` (2: main:5 CLAUDE.md, main:20 abbreviations and expansions),
`main/text-edit` (2: main:54 intro appendix reference, main:55 «Особистий внесок», D33).

packages: writer-intro, writer-s1-1, writer-s1-2, writer-s1-3, writer-s1-4, notes-s1-1, editor-ch1, main/text, main/text-edit

**What to check**

- Read pp. 10–39 in full; this is drafted text the author signs as his own (D1). For each section, follow the
  `% src: key#row` comment after each cited sentence in `my_thesis/chapters/ch1/s1-*.tex`. Spot-check at least
  3 sentences per section: open `materials/sources/<key>/notes.md`, find the row, and look at the quote on the
  stated page of `materials/sources/<key>/file.pdf`. The quotes were machine-checked against the stored text, but
  the agents' notes say «claims need human check» (lit-llm package), i.e. whether the sentence says what the source
  says.
- Вступ p. 11–16: the facts only the author knows are in the questions below. Personal contribution (D33),
  supervisor agreement to AI use (D33 (2)) and «no апробація» (D11) are already decided; check only that the
  printed text matches them (p. 15–16).
- p. 16 shows the AI-use sentence as a stub («ще не перевірив і не схвалив …»). It turns into the final sentence
  when all entries are approved (check C14).
- `editor-ch1` only cut words (1.1, 1.3; «no new facts or sources»): compare with
  `git diff 51a899f -- my_thesis/chapters/ch1/` if you want to see the cuts. Reading the final pages is enough.
- `main:5` is the project's CLAUDE.md (instructions to the agents), not thesis text. Approve it as a working document.
- Automated coverage: `PYTHONUTF8=1 python scripts/thesis/check_thesis.py --mode draft --section s1-1` (also
  `s1-2`, `s1-3`, `s1-4`, `intro`) checks citations, `% src` rows, forbidden phrases, spelling, page budget. It does
  **not** check meaning.

**Questions for the author: blocking** (the thesis states something unverified)

- **Q1.1. Gap search in 1.4 (p. 34).** The thesis says that among 353 screened records no study was found where an
  adaptive system explained its decisions to school pupils in computing. The screening was done by an AI agent
  only. The search protocol itself says «human review pending (the student must check every include and
  borderline decision before the gap statement is used in 1.4)».
  - Sources: `materials/searches/2026-11-27-gap.md:4` and `:110` (borderline S7-06); `docs/state/lit-xaied.md:16, 83`;
    sentence in `my_thesis/chapters/ch1/s1-4.tex:57, 59`.
  - Why it matters: 1.4 justifies the research gap. The limitation sentence (l. 59) says «відбір … виконано одним
    кодувальником із застосуванням засобів ШІ без незалежної перевірки», which reads as if a human coder did the
    selection.
  - Proposed default: the author checks the 1 borderline record (S7-06), the 6 full-text decisions and the 2
    abstract-only near misses (barria-pineda2021, abdi2020) in `materials/data/gap/screening.csv` (≈ 30 min). The
    sentence then stays. If he does not, the main session rewords l. 59 to say the AI agent screened the records
    and the author checked none of them.
- **Q1.2. `mon-ai2025` annex version (Вступ p. 11, `intro.tex:21`).** The principles «прозорість» and «фаховий
  людський контроль» are cited to pp. 8–9 of an annex PDF.
  - Source: `materials/sources/mon-ai2025/notes.md:5` («Тотожність цього PDF затвердженому додатку не
    підтверджено»); `docs/state/lit-norm.md:73`.
  - Why it matters: the PDF carries «актуальна станом на травень 2024 року» marks, so it may be the 2024 draft and
    not the annex approved by the letter of 29.09.2025 № 1/20386-25.
  - Proposed default: the author downloads the annex from mon.gov.ua in a normal browser (Cloudflare blocks the
    agents) and confirms the two quotes and the pages. If the annex cannot be obtained, the citation is narrowed to
    the letter itself (rows 1–2) and the principles are attributed to the draft with its date.
- **Q1.3. `conati2021` was read only as the submitted preprint (p. 33–34).** The thesis cites it, as the
  *Artificial Intelligence* 298 article, for «учасниками були особи, набрані в університеті».
  - Source: `materials/sources/conati2021/notes.md:5–6`, row 2 (l. 17); `docs/state/lit-xaied.md:80` («G-2 NOT
    passed»).
  - Why it matters: the detail comes from a version that is not the one cited.
  - Proposed default: the author opens the published version (ScienceDirect, bronze OA, works in a browser) and
    confirms §5.1 «72 participants … recruited … at our campus». Then nothing changes.

**Questions for the author: nice to confirm**

- **Q1.4. Numbers from the author's own papers.**
  - p. 21: «у шести дослідженнях … когнітивне перевантаження»; ages «15–17 років або 10-го класу».
  - p. 43: «вісім … і дев’ять емпіричних досліджень».
  - These are cited to `kharchenko2026` pp. 377, 379 and `kharchenko2026b` p. 5 (`s1-1.tex:72–75`, `s2-1.tex:88`).
  - The self-notes agent found discrepancies between papers A and B: sample 28–70 vs 16–70, gamification 5/9 vs
    4/9, syntax 3 studies vs 5 of 8 (`docs/state/self-notes.md:6`).
  - Why it matters: only the author knows which figure is right.
  - Default: the cited page values stand, since each matches its own paper.
- **Q1.5. «Упровадження результатів у закладах освіти не здійснювалося» (p. 15).** This is a fact only the author
  can confirm. Default: true.
- **Q1.6. Indexing of the two papers.** D11 is decided: nothing about indexing goes into the thesis until it is
  verified, and the agents could not reach SCImago, Scopus or the МОН list (`docs/state/self-notes.md:4`). The thesis
  states no indexing today (FP-22 forbids it). Confirm it is fine to leave it out. Default: leave it out.

**Time:** about 3.5 h (≈ 29 pages, careful reading plus 15–20 spot-checks; Q1.1–Q1.3 ≈ 1 h of that).

---

### Theme 2. Chapter 2 text (PDF pp. 40–67)

Packages (9 entries): `writer-s2-1`, `writer-s2-2`, `writer-s2-3`, `writer-s2-4`, `writer-s2-5` (1 each), `writer-s2-6`
(2: section text and the test-summary generator), `editor-ch2` (1), `writer-ch-concl` (1: conclusions to Chapters 1
and 2, pp. 38–39 and 65–67).

packages: writer-s2-1, writer-s2-2, writer-s2-3, writer-s2-4, writer-s2-5, writer-s2-6, editor-ch2, writer-ch-concl

**What to check**

- Read pp. 40–67 and the chapter conclusions on pp. 38–39. Chapter 2 describes the author's own system, so the
  check is mainly «does the text match the app?» (CLAUDE.md: thesis and app must agree).
  - Open the app (theme 6) next to the text.
  - For 2.2 and 2.3, compare the explanation texts quoted in the tables with what the app shows for the demo pupil.
  - For 2.4, check that no real LLM answer is presented. The section says only rule-tutor runs and mocked model
    replies are used (`s2-4.tex:5`).
- Every quoted UI string, constant (θ = 0,95, K_TRIES, etc.) and table value comes from `Project/` or generated
  macros. The main session checked these against code for 2.5, 2.6 and 3.1 (main:31). The claims C1–C9 are
  «verified» in `docs/specs/claims-ledger.md`; `python scripts/spec/check_claims.py` prints «OK».
- **Known number mismatch (fix, not a question):** «\TestCount{} = 520 тестів застосунку» in 2.5 (p. 59;
  `s2-5.tex:22`, also `app-artefacts.tex:38`) vs 518 collected / 516 passed in 2.6 (p. 63) and in the Chapter 2
  conclusions (`ch2/conclusions.tex:18`). They come from two generators (`gen_macros.py` collect-only and
  `gen_test_summary.py`) run at different times. Ask the main session to regenerate both from one run before
  approving `writer-s2-6`.
- BKT parameter attributions follow D25. Check that the text says G = 0,20 and S = 0,10 lie within Baker's ranges,
  and that P(L0) and P(T) are labelled the author's assumptions (p. 51–52).
- Automated coverage: `check_thesis.py --mode draft --section s2-1 … s2-6`, `cd Project && python -m pytest -q`.

**Questions for the author: blocking:** none found. The 2.1 and 2.3 stubs wait for Delphi results.

**Questions for the author: nice to confirm**

- **Q2.1. Assumed BKT priors.** P(L0) and P(T) are the author's assumptions (D25 (1); p. 51–52). Confirm you
  accept these values as your own design choice and can defend them. Default: accept.

**Time:** about 3 h.

---

### Theme 3. Chapter 3 text and the appendices (PDF pp. 68–78, 96–154)

Packages (10 entries): `writer-s3-1` (1), `writer-s3-1-rev` (1), `writer-s3-2` (1), `writer-app-lessons` (1),
`appendix-code-expl` (2: listings generator; appendices А, Д, Е), `appendix-data` (2: generators; appendices Б, Г, Ж,
З), `writer-app-curriculum` (1: appendix В), `notes-app-curriculum` (1: notes rows and fixes in В).

packages: writer-s3-1, writer-s3-1-rev, writer-s3-2, writer-app-lessons, appendix-code-expl, appendix-data, writer-app-curriculum, notes-app-curriculum

**What to check**

- **3.1 (pp. 68–73) and appendix И (pp. 146–154):** the lesson methodology and three lesson scenarios. As a future
  teacher, judge whether each scenario is teachable in 45 min, grade-appropriate, and true to the app. Facts that
  are already decided:
  - grade-7 oral or choice answers and the «без мережі або електроенергії» fallback came in through CH-R1-04/05
    (D29);
  - the «без ШІ» mode is organisational, because the app has no per-class switch.
- **3.2 (pp. 74–78):** the design of the simulated Delphi. Check that it says plainly that the panel is simulated
  by language models and that no human experts took part. The main session checked dates, model ids and deviations
  (main:32).
- **Appendix А (pp. 96–100):** your two papers.
  - The abstracts are verbatim, and the first pages are images.
  - Licences: CC BY 4.0 (A, p. 374) and CC BY-NC-ND 4.0 (B, p. 1). Reproducing B's unchanged first page with
    attribution fits ND.
  - B's abstract contains «Scopus and Web of Science» as a quote, not as an indexing claim.
- **Appendix Б (pp. 101–105):** the AI-use declaration, generated from this log.
  - The date 30.11.2026 (D35) and the signature image (D32) are decided.
  - Check that the declared tools, models and purposes are true to what you know.
  - It turns final only after all approvals.
- **Appendix В (pp. 106–117):** programme lines and criterion scores. The cells were script-checked against
  `docs/specs/topic-criteria.md` (writer-app-curriculum state).
- **Appendices Г, Д, Е, З (pp. 118–145):** generated from `Project/content/curriculum.json`, real app output and
  code.
  - Run `PYTHONUTF8=1 python scripts/thesis/gen_appendices.py --check` and
    `PYTHONUTF8=1 python scripts/thesis/gen_code_listings.py --check`. Exit 0 means the printed appendices equal
    what the code produces now.
  - What still needs a human look: whether the catalogue's error descriptions (Г) are pedagogically right. Each
    has a source citekey.
- **Appendix Ж (pp. 138–142):** repository layout and commands. It contains the repository-URL stub (Q3.1).

**Questions for the author: blocking**

- **Q3.1. Public repository address (`my_thesis/appendices/app-artefacts.tex:9`, p. 138: «адреса публічного
  репозиторію – за рішенням автора»).**
  - The GitHub repository is private today.
  - If it is made public, the main session must first remove:
    - the signature images (D32 already says so);
    - `materials/delphi/bank/sentinels.private.json`;
    - third-party publisher PDFs (Q5.4);
    - `Project/` without a licence: there is no `LICENSE` file, so the Вступ avoids «відкритий код»
      (`docs/state/writer-intro.md`, Findings).
  - Why it matters: the stub fails the final build.
  - Proposed default: publish a cleaned copy (code, specs, generated data, anonymised Delphi records) under a
    chosen licence; otherwise reword Ж to «надається на запит».

**Questions for the author: nice to confirm**

- **Q3.2. Wording in 3.2 (p. 78, `s3-2.tex:105`)** «визначення якого дозволяє лише читання й запис файлів». The
  agent definition lists only Read and Write. The runtime also gives every subagent a hand-back channel
  (`SubagentHandback`), and the audits record it (`materials/delphi/run-log.md:93`). Default: add «(і повернення
  відповіді)». The statement about the definition is literally true.
- **Q3.3. Self-reuse statement.** Papers A and B are reused in 1.1, 2.1, 3.1 and appendices А and В (Art. 8 ч. 6;
  `docs/state/writer-intro.md`, Findings). Confirm the Вступ statement covers these sections. Default: yes (check C13
  passes).

**Time:** about 3 h (3.1, 3.2 and И read; the other appendices skimmed, after the generator checks).

---

### Theme 4. Main-session reviews and integration fixes of the text

Package (15 entries): `main/review`. These are main:13, 25, 27, 29, 31–36, 39–41, 44, 49. In each, the main session
read a writer's hand-over, spot-checked claims against sources or code, and made small fixes. The fixes were
TeX row ends, abbreviations, spelling whitelist entries, checker false positives (TDD), regenerated
claims and track-A summary, and one rewording to a literal MON quote (main:44, mon-letter-2026 p. 47).

packages: main/review

**What to check**

- These entries change little text. The real check is whether you agree with the spot-check results recorded in
  `human_review`. Sample three:
  - main:25 (the MON claim «в усіх затверджених МОН модельних програмах», `mon-letter-2026` PDF p. 46);
  - main:44 (p. 47);
  - main:13 (`agarwal2024` row #5).
  Open the PDF page and confirm the quote.
- main:33 relabels `docs/specs/thesis-framing.md` «approved at G1» (D16), so it is consistent with the decisions.
- main:35 (check-gemini-models review) and main:36 (Delphi tooling review) touch no thesis text.

**Questions for the author:** none beyond themes 1–3.

**Time:** about 45 min.

---

### Theme 5. Literature, sources, curriculum and regulations (bibliography pp. 82–94)

Packages (16 entries): `lit-delphi` (1), `lit-its` (1), `lit-llm` (3), `lit-norm` (1), `lit-novice` (1), `lit-ped` (2),
`lit-xai` (1), `lit-xaied` (1), `self-notes` (1), `vor-ingest` (1), `main/literature` (1: corporate authors
pyodide2024, python2026), `curriculum` (1: curriculum survey), `reg-extractor` (1: regulation requirements REG-xx).

packages: lit-delphi, lit-its, lit-llm, lit-norm, lit-novice, lit-ped, lit-xai, lit-xaied, self-notes, vor-ingest, main/literature, curriculum, reg-extractor

**What to check**

- The thesis cites 110 keys. Every cited key has `materials/sources/<key>/meta.json` and `notes.md` (checked by
  script today; check C-sources in `check_thesis.py` enforces it).
- `python scripts/lit/verify_bib.py` (needs network) re-checks titles, authors and years against
  Crossref/OpenAlex/arXiv. Reports are in `docs/logs/verify_bib/<cluster>/`.
- **The verification rule (CLAUDE.md, «Thesis rules»):** the student must verify every citation. A realistic
  sample: for each cluster, open 3 sources and compare one quoted notes row with the PDF page.
  - Clusters: norm-ua, reg-intl, its-sm, llm-cs, xai-core, xaied, age-novice, pedagogy, ua-sci, delphi, software,
    self.
  - Prefer sources cited with a page postnote.
- **Sources cited from their abstract only:** they are cited with the locator «[анотація]», which is honest. Check
  that each sentence says no more than the abstract.
  - vanlehn2011 (pp. 11, 21), kulik2016 (p. 21), abdi2020 and barria-pineda2021 (pp. 32–34);
  - diamond2014, vondergracht2012, cohen1968 (pp. 74–78).
  - `doignon1999` (2.3) is also abstract-only.
- **Sources read from a non-final version** (locators are sections only):
  - denny2024, kazemitabaar2023, kazemitabaar2024: AAM or camera-ready;
  - wang2025: accepted manuscript;
  - ooge2022: anonymised submission; only abstract rows 1–4 are cited;
  - conati2021: see Q1.3.
- **Known bibliography defects** (fix requests for the main session, not author facts):
  - Normative entries render without type, date or number, e.g. no. 16 «Типова освітня програма … від 2026» and
    nos. 4, 9–14 «… від 2025 №4742-IX» (p. 82–83). This is lit-norm issue G-3 (`docs/state/lit-norm.md`, «Issues
    for main session»): make_bib writes no `type`/`date` for @legal, so the ДСТУ 8302 form «Назва : Закон України
    від ДД.ММ.РРРР № …» cannot be built.
  - No. 17 prints «Acanonical trajectory…» (missing space; `tervo-clemmens2023` title).
  - Read the whole list pp. 82–94 once for such defects. The supervisor's review assesses citation correctness.
- `curriculum`, `reg-extractor`: specs derived from official documents. Spot-check 3 REG items in
  `docs/specs/regulation-requirements.md` against `materials/regulations/kdpu-kr-2026/text.md`.

**Questions for the author: blocking**

- Q1.2 (`mon-ai2025`) and Q1.3 (`conati2021`) belong here as well. Answer them once, in theme 1.

**Questions for the author: nice to confirm**

- **Q5.1. МОН documents taken from mirrors.** `mon-letter-2026`, `top1430-2026` and the six model programmes come
  from osvita.ua, osvita.od.gov.ua and the NAES repository, not from mon.gov.ua (`docs/state/lit-norm.md:73`). If
  you can, open the mon.gov.ua originals and compare one quoted page each. Default: keep the mirrors, which are
  named in the bibliography URLs.
- **Q5.2. Date of Типова освітня програма (top1430-2026).** The scan shows «17.08.2026», the mirror text says
  «17 липня 2026» (`materials/sources/top1430-2026/notes.md`, «Дата»). Confirm 17.08.2026. Default: 17.08.2026, as on
  the signed scan.
- **Q5.3. Are the six 2023 model programmes still current** after ДС № 1000 (2026) and Типова № 1430 (2026)? «Not
  checked» (`docs/state/lit-norm.md`, last bullet). As a teacher-education student you may know the 2026/27
  practice. Default: current, since the MON letter 2026 refers to them (s1-1 p. 17–18).
- **Q5.4. Third-party full texts in the repository.** The PDFs of hattie2007, black1998, sweller1988, wood1976 and
  biggs1996 are course-site or institutional copies of publisher PDFs, and they are committed to git
  (`docs/state/lit-ped.md:15`). That is fine while the repository is private; see Q3.1 before any publication.
  Default: exclude them from any public copy.
- **Q5.5. Law № 4742-IX.** zakon.rada shows a future redaction in force from 01.01.2027 (Закон № 4946-IX;
  `materials/sources/law4742/notes.md` header). Check before submission that ст. 8 is unchanged in the redaction in
  force on the submission date. Default: the current redaction applies (defence in December 2026).

**Time:** about 3 h (a sample of ≈ 30 quotes plus one pass over the list).

---

### Theme 6. The tutoring software «Поясни» (Project/) and the simulation

Packages (18 entries): `wp0` (baseline tests), `wp1-security`, `wp2a-content`, `wp2b-wp5b` (final curriculum, detectors),
`wp3-wp4-model-selector` (BKT, selector), `wp6-explain`, `wp7a-wp5a-guards-detectors`, `wp7b-tutor` (Gemini tutor),
`wp8-transparency` (2), `wp8-fixes`, `wp8-review`, `wp9-sim` (4: synthetic-learner simulation, data, macros),
`wp10-screens` (screenshots), `check-gemini-models` (1 each unless stated).

packages: wp0, wp1-security, wp2a-content, wp2b-wp5b, wp3-wp4-model-selector, wp6-explain, wp7a-wp5a-guards-detectors, wp7b-tutor, wp8-transparency, wp8-fixes, wp8-review, wp9-sim, wp10-screens, check-gemini-models

**What to check**

- `cd Project && python -m pytest -q`: the last recorded run had 516 passed, 2 skipped (the e2e browser tests).
  The tests pin:
  - security: CSRF, roles, teacher sees own classes only;
  - the AI-notice gate;
  - the faithfulness of explanations, as replays of the decision records (F1–F4, `test_xai_integration.py`);
  - the LLM-output guards (no solution leak, evidence ids, hint level);
  - the PII redaction;
  - the fact that nothing derived is stored.
- `PYTHONUTF8=1 python scripts/sim/simulate_learners.py --check`: the WP9 numbers in 2.6 (8558 decisions, all
  replays equal) are regenerated and compared. The data are synthetic: 200 generated learners, seed 42; no pupil
  took part.
- **Human look (≈ 45 min):** `cd Project && python app.py` with `INS_DEMO=1`, then log in as `student/student123`
  and `teacher/teacher123`. Things to judge:
  - The pupil texts: short, plain Ukrainian, no numbers or «ймовірність».
  - The teacher's «рішення на момент спроби #n».
  - The `/about-ai` page.
  - The AI notice.
  - `Project/content/curriculum.json`: 11 concepts × 5 tasks. Are the tasks correct, solvable, and right for
    grades 7–9? Are the hints sensible?
  - The misconception texts.
  This content goes to pupils, and no test can judge its pedagogy.
- `wp10-screens`: the screenshots in 2.5 and the appendices are of the real app with synthetic demo data.
- The real LLM tutor needs `GEMINI_API_KEY` and `GEMINI_MODELS` in `.env`. The thesis presents no real LLM replies.
  `scripts/check_gemini_models.py` lists the models available to a key. Approving does not require a live run.

**Questions for the author: nice to confirm**

- **Q6.1. The name «Поясни».** D17 says to check uniqueness or trademark before public use. Has it been checked?
  Default: keep «(робоча назва)» as printed (Вступ p. 15, 2.2), no public release under the name until checked.

**Time:** about 2 h (tests 10 min, simulation check 10 min, app walk-through and curriculum reading the rest).

---

### Theme 7. Specifications, framing and design notes (no thesis pages; they drive chapters 1–3)

Packages (7 entries): `spec-framing` (thesis framing, topic criteria, sections.yaml), `spec-xai-software` (xai-design,
software-spec, claims ledger), `spec-literature` (2: literature plan, glossary, style guide), `spec-methodology`
(lesson methodology), `spec-asbuilt-fixes` (specs aligned with the code), `main/docs` (main:9: decisions D15–D20, ADRs,
thesisdata and declaration edits).

packages: spec-framing, spec-xai-software, spec-literature, spec-methodology, spec-asbuilt-fixes, main/docs

**What to check**

- The framing was approved at G1 (D16): object, subject, aim, 8 tasks, «робоче припущення», novelty items. The
  topics are fixed by D18, the system name by D17, the software defaults by D20.
- Approving these entries means accepting the specs as the planning documents of the work. Skim
  `docs/specs/thesis-framing.md` §2–4 and `docs/specs/lesson-methodology.md` §1–4 (they are Delphi packet sources,
  D23 (6)).
- main:9 edited `my_thesis/front/thesisdata.tex`: the title page data. See Q7.1.

**Questions for the author: blocking** (printed on the title page, p. 1)

- **Q7.1. Title-page data** in `my_thesis/front/thesisdata.tex`:
  - l. 6–7: «Факультет фізико-математичний», «Кафедра інформатики та прикладної математики»;
  - l. 10–11: specialty «А4 Середня освіта (Інформатика)»;
  - l. 12–13: supervisor «д.пед.н., проф., старший дослідник Семеріков С. О.».

  Source: `docs/state/latex-skeleton.md`, «Deviations / open questions» (Q-01: the form asks for initials;
  faculty wording to confirm). Why it matters: only the author and the department know the exact official names
  and the specialty code as in the order. Default: as printed, after the author compares them with the faculty
  extract or the rector's order.
- **Q7.2. Title against the rector's order.** D15 is decided: the title must match the order verbatim. The order is
  due by 07.12. Once issued, compare it with `thesisdata.tex:3` (the full form without «ХАІ»). If the order keeps
  «ХАІ», D15 already says what to do. Default: no change until the order is out.

**Time:** about 1.5 h.

---

### Theme 8. Thesis and repository tooling, AI-use log tooling

Packages (27 entries): `latex-skeleton` (1: class file, forms, build), `thesis-checks` (4: check_thesis, gen_macros),
`lit-scripts` (1: source and bib scripts), `main/code` (19: git guard, docx extractor, AI log, PDF/OCR tools,
bib-script fixes, Delphi persona and audit scripts, checker fixes, layout, claims scripts, the signature (D32), R3
tooling verification, author_review), `ai-author-review-tool` (2: the approvals tool, generated AI-use statements,
check C14). After this guide is logged, also `ai-author-review-guide` (1).

packages: latex-skeleton, thesis-checks, lit-scripts, main/code, ai-author-review-tool, ai-author-review-guide

**What to check**

- `python -m pytest scripts/tests -q -m "not network"`. The last recorded run had 1103 passed (main:62). The tests
  are the main evidence for code; each entry's `human_review` records red→green TDD.
- `PYTHONUTF8=1 python scripts/thesis/check_thesis.py --mode draft` runs the 17 checks (structure, citations,
  numbers, spelling, PDF/A via veraPDF). The final mode fails until the stubs and approvals are done.
- `PYTHONUTF8=1 python scripts/thesis/gen_macros.py --check` confirms the generated numbers in the text are up to
  date.
- Human look: the PDF layout against the regulation (D6, D7, D14, D34). Check headings, margins, captions, the
  appendix letters (А Б В Г Д Е Ж З И К Л) and the declaration form (p. 2), on pp. 1–2, 10, 17, 40, 96 and 101.
  latex-skeleton's open layout points are recorded in its state file («Deviations»): full-page floats are not
  subtracted from the main-text count, and the appendix order is set by hand.
- main:37 (2 Project tests) and main:12/15/17/30/57 (Delphi scripts) are code entries filed under `main`. Approving
  them here is enough.

**Questions for the author:** none (tool behaviour is test-covered; the D-numbers cover the user's choices).

**Time:** about 1 h.

---

### Theme 9. Delphi design, materials and procedure

Packages (19 entries):

- `spec-delphi` (protocol, panelist agent definition, schemas);
- `delphi-items` (item bank, packets, A1);
- `delphi-a1-fixes` (5; D23, D26);
- `delphi-neutrality-review` (R1);
- `delphi-r2-neutrality` (D30 (1));
- `delphi-r3-neutrality` (D37 (1));
- `plan-r2`, `plan-r3` (the R2 and R3 plans);
- `main/delphi-inputs` (4: R1-RT, R2, R3 packet and freeze; main:42, 48, 59, 62);
- `main/delphi-procedure` (3: pre-specifications R1→R2 and R2→R3, Gate B record; main:28, 52, 61; D37).

Entries are 1 each unless stated.

packages: spec-delphi, delphi-items, delphi-a1-fixes, delphi-neutrality-review, delphi-r2-neutrality, delphi-r3-neutrality, plan-r2, plan-r3, main/delphi-inputs, main/delphi-procedure

**What to check**

- Most content was approved at gates:
  - D21: pre-A1 questions;
  - D23, D26, D28: A1, MASTER_SEED, sentinels;
  - D30, D37: neutrality fixes and R3 materials;
  - D31: run R3.
  These D numbers can be the approval basis.
- Read `docs/specs/delphi-protocol.md` §0–2 and §10 once (≈ 20 min) so you can defend the method at the defence:
  what is simulated, why sentinels, what counts as consensus.
- Integrity checks you can run without opening any response:
  - `sha256sum -c materials/delphi/R1-inputs.sha256` (likewise R1-RT, R2, R3): the frozen inputs are unchanged.
  - `python -m pytest scripts/tests -q -k delphi`: packets, instruments, immutability.
- Do not open `materials/delphi/bank/sentinels.private.json`: it is the sentinel key.

**Questions for the author:** none open; the gate decisions cover these.

**Time:** about 1.5 h.

---

### Theme 10. Delphi tooling and quantitative analysis

Packages (22 entries):

- `delphi-tooling` (guard, validation, prompts, audit, feedback, analysis, report scripts);
- `delphi-stats` (statistics);
- `delphi-r2-tooling-a` (3), `delphi-r2-tooling-b`, `delphi-r3-tooling-a` (2), `delphi-r3-tooling-b` (2);
- `review-delphi-r3-tooling`;
- `main/analysis` (11). This is a mixed package:
  - main:8: AI-policy requirements, G0 decisions, D1–D9;
  - main:16, 18, 24, 43, 50, 53, 63, 64: Delphi audit, statistics, comment pools, worksheets;
  - main:22: WP9 simulation rerun;
  - main:23: `dalkey1963` retired.

Entries are 1 each unless stated.

packages: delphi-tooling, delphi-stats, delphi-r2-tooling-a, delphi-r2-tooling-b, delphi-r3-tooling-a, delphi-r3-tooling-b, review-delphi-r3-tooling, main/analysis

**What to check**

- `PYTHONUTF8=1 python scripts/delphi/analyze.py --track A --check`: it recomputes every statistic (median,
  quartiles, consensus, Kendall's W, stability) from the immutable responses and fails on any difference. The
  `qual.py … --check` commands do the same for the comment pools.
- `python -m pytest scripts/tests -q -k "delphi or stats"`: `delphi-stats` has hand-computed fixtures.
- Human look: the consensus rule and the statistic definitions in `scripts/delphi/stats.py` docstrings against
  protocol §11. Are they the rules printed in 3.2 (tab:delphi-criteria, p. 78)?
- main:22 and main:23 are not Delphi. main:22 is the simulation rerun (theme 6 check); main:23 removes a duplicate
  source.

**Questions for the author:** none.

**Time:** about 1 h.

---

### Theme 11. Delphi qualitative records (gates)

Packages (13 entries):

| Package | Entries | Basis |
|---|---|---|
| `delphi-r1-riskcode` | 1 | D30 (2) |
| `delphi-r2-qual` | 4 | D29 |
| `delphi-r2-revisions` | 2 | D29, D30 (1) |
| `delphi-r2-riskcode` | 1 | D37 (2) |
| `delphi-r3-qual` | 2 | D36 |
| `main/delphi-qualitative` | 2 | main:38 skeletons by script; main:45 D29 |
| `main/delphi-revisions` | 1 | main:47, D30 (1) |

packages: delphi-r1-riskcode, delphi-r2-qual, delphi-r2-revisions, delphi-r2-riskcode, delphi-r3-qual, main/delphi-qualitative, main/delphi-revisions

pending: delphi-r3-close (R3 records for Gate C; agent still working, no log line yet. Add to the `packages:` line
above when its entry exists, and review it together with Gate C.)

**What to check**

- These records were reviewed and approved by the author and supervisor at Gates A and B (D29, D30, D36, D37). The
  dispositions and risk codes carry `reviewed_by` «Харченко О. Є., Семеріков С. О.».
- Approval of the log entries can cite those decisions. The only new act is confirming that the logged entries are
  the records that were reviewed. Run `PYTHONUTF8=1 python scripts/delphi/qual.py check --stage freeze` (exit 0).
- main:38 only built empty skeletons by script; nothing to judge.

**Questions for the author:** none; Gate C (R3 records) will come with `delphi-r3-close`.

**Time:** about 30 min (plus Gate C later).

---

### Theme 12. Delphi panel raw responses

Package (90 entries): `delphi-panel/delphi-response`, entries delphi-panel:1–90. Each entry is one response file of
one simulated panelist (Claude haiku, sonnet or opus at a set effort; persona prompts P01–P12, pilot PL1–PL2):

| Batch | Entries | Status |
|---|---|---|
| S0 smoke test, runs 2–5 | 48 | Configuration tests, **not used in any result** |
| R0 pilot | 2 | Pilot |
| R1 | 12 | Round 1 |
| R1-RT retest | 4 | Retest subset |
| R2 | 12 | Round 2 |
| R3 | 12 | Round 3, final |

packages: delphi-panel/delphi-response

**What approving these entries means.** By approving, the author accepts three things:

1. These records are the logged output of the simulated panel, **unedited**.
2. Each entry names the prompt and instrument (with their sha256) that produced it.
3. The R1, R1-RT, R2 and R3 responses are used as **data** in the analysis (3.2–3.3, appendix Л).

It does **not** mean that the author agrees with what the simulated panelists wrote, or vouches for their ratings or
comments. Their content is the object of the study, and the thesis discusses it critically.

**What to check (without reading the content)**

- **Integrity:** the digest lists a sha256 for every response file.
  - Compare them with `sha256sum materials/delphi/R1/responses/*.json` (likewise R1-RT, R2, R3, R0, S0/run*/).
    This hashes the files without displaying them.
  - `python -m pytest scripts/tests -q -k immutability` checks the same with the manifest.
- **Validity and audit:** `materials/delphi/R*/audit/audit.json` and `validation.json`. These cover model and effort
  as requested, the prompts matching, the path guard, and schema validity.
  - The run log records 12/12 passed for R1 (`materials/delphi/run-log.md:138`) and the later rounds.
  - Deviations are in `materials/delphi/deviations.md` (e.g. DEV-01: opus/max instead of the planned model for
    P04, P08, P12, per the user's rule).
- **Five S0 entries with `sha256:None`** (run 3: P03, P04, P08, P11, P12) record spawns stopped by the usage limit
  before they wrote a response (`materials/delphi/run-log.md:64`). Approving them accepts that no response exists.
  S0 also recorded that some smoke-test panelists could call an «advisor» tool (runs 3–4). That is why S0 was re-run
  under the final configuration, and S0 data are not used.

**Questions for the author:** none. The S0 failures and the advisor fix are documented in the run log and the
deviations file.

**Time:** about 30 min (hash comparison and reading the audit summaries).

---

## 3. Blocking questions, all in one place

| # | Question | Theme | Source | Default |
|---|---|---|---|---|
| Q1.1 | Check the gap-search decisions (1 borderline, 6 full-text, 2 abstract-only), or reword `s1-4.tex:59` to name the AI agent as screener | 1 | `materials/searches/2026-11-27-gap.md:4, :110` | Author checks (≈ 30 min) |
| Q1.2 | Is the `mon-ai2025` annex PDF the approved 2025 annex? (Вступ p. 11, pp. 8–9 quoted) | 1/5 | `materials/sources/mon-ai2025/notes.md:5` | Author obtains it from mon.gov.ua; else narrow the citation |
| Q1.3 | Confirm `conati2021` §5.1 (72 campus-recruited participants) in the published version | 1/5 | `materials/sources/conati2021/notes.md:5–6` | Author checks the VoR in a browser |
| Q3.1 | Public repository address and what to strip before publishing (stub in Ж, p. 138) | 3 | `app-artefacts.tex:9` | Cleaned public copy with a licence, or «на запит» |
| Q7.1 | Title-page data: faculty, department, specialty «А4 Середня освіта (Інформатика)», supervisor's degree and titles | 7 | `thesisdata.tex:6–13`; latex-skeleton Q-01 | As printed, after comparison with the official extract |
| Q7.2 | Title matches the rector's order (due 07.12; D15) | 7 | `thesisdata.tex:3` | Compare when issued |

Non-blocking fix requests found while preparing this guide (for the main session, not questions):

- the Project test count differs (520 in 2.5 and appendix Ж vs 518/516 in 2.6 and the Chapter 2 conclusions);
- normative bibliography entries lack date and number, and «Acanonical» needs a space (pp. 82–83);
- the 3.2 tool wording (Q3.2).

## 4. Suggested order of review

1. **Theme 11** (30 min): quick, mostly decided at the gates (D29, D30, D36, D37). It gets the routine started.
2. **Theme 1** (3.5 h) and **theme 5** (3 h) together: the blocking source questions Q1.1–Q1.3 sit here. Answers may
   trigger text fixes, which create new log entries for a later round.
3. **Theme 7** (1.5 h): Q7.1–Q7.2, cheap, printed on p. 1.
4. **Theme 2** (3 h), then **theme 6** (2 h) with the app open beside Chapter 2.
5. **Theme 3** (3 h), including Q3.1.
6. **Theme 4** (45 min): the main session's spot-checks, after the author knows the text.
7. **Themes 9, 10, 8** (1.5 h + 1 h + 1 h): procedure and tooling, mostly test-covered.
8. **Theme 12** (30 min): hashes and audits.
9. Later: `delphi-r3-close` (Gate C), the entries for the parts still stubbed, and the entries logged by fixes made
   during this review. Re-run `author_review.py status` until it shows 0 unapproved.

Estimated total: about 21 hours, in 12 sittings of 30 min to 3.5 h. Themes 1, 2, 3 and 5 take most of the time,
because the author must read the text as his own work and check sources.
