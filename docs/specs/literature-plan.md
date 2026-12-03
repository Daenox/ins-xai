# Literature plan (Track L)

**Status:** draft v1 for main-session review. Planning agent `spec-literature` (claude-opus-5-5, effort max), 2026-11-27. State file: `docs/state/spec-literature.md`.

**What this is.** The plan that the literature agents (Track L) and the section writers follow. It fixes:
- the clusters, their bib files and owners;
- the candidate sources, harvested from every spec and deduplicated;
- the final citekeys;
- the search strings, the per-source workflow and the quality gates.

Every source in this file is a **candidate**: nothing here may be cited until `materials/sources/<key>/meta.json` has `verified: true` and `notes.md` holds claim rows (CLAUDE.md, «Thesis rules»).

**Binding inputs:**
- CLAUDE.md (thesis rules, state rule, AI-use log);
- `docs/logs/decisions.md`: D3 (ДСТУ 8302:2015, alphabetical, Cyrillic first), D10–D11 (A/B; no indexing claims), D15–D18 (title, framing, system name, topics);
- `docs/specs/regulation-requirements.md`: REG-05, REG-20, REG-51–REG-57, REG-69, Q-11, Q-12;
- `my_thesis/specs/sections.yaml`: `min_unique_cites`, `required_keys`, `content`, `forbidden_phrases`;
- `docs/specs/thesis-framing.md`, `xai-design.md`, `claims-ledger.md`, `delphi-protocol.md`, `topic-criteria.md`, `curriculum-survey.md` and `lesson-methodology.md`, which all carry `[cand: …]` mentions;
- the master plan (`docs/plans/2026-11-26-master-plan.md`), Track L.

**Companion specs:**
- `docs/specs/glossary.md` (terms);
- `docs/specs/style-guide.md` (how sources are cited and how claims map to notes).

**Evidence for the identifiers in this file:**
- `materials/searches/2026-11-27-spec-literature-metadata.md` holds the metadata spot-checks of 2026-11-27, with tool, score and raw result per candidate.
- An identifier marked **lookup** comes from that log. It means only that a record with a matching title exists. It is **not** a verification.

## Legend
- **Mentioned in:**
  - F = `thesis-framing.md`;
  - S = `sections.yaml` (`sN-N` = section id);
  - X = `xai-design.md`;
  - D = `delphi-protocol.md`;
  - T = `topic-criteria.md`;
  - M = `lesson-methodology.md`;
  - C = `claims-ledger.md` (literature areas only);
  - P = master plan;
  - O = OpenAlex seed search (`materials/searches/2026-11-26-seed.md`);
  - L = the supervisor's course library (`Методика викладання комп'ютерних наук/library/bibliography-apa.md`), used for orientation only;
  - G = the old draft's reference list (`materials/legacy/draft-accepted.txt`, l. 228–278). It is legacy material of low quality, so its entries are unverified; its disposition is in Appendix A;
  - N = new, proposed in this plan.
- **ID origin:**
  - **seed** = stored and `verify_bib.py` passed (Task 2.5);
  - **spec** = the identifier is written in a spec;
  - **lookup** = metadata spot-check of 2026-11-27, not verified;
  - **old draft** = copied from G, unverified unless a lookup is also stated;
  - **—** = no identifier yet.
- **Priority:**
  - **must** = a section's `required_keys`, or needed to reach its `min_unique_cites` or to support a planned statement;
  - **should** = planned, but replaceable;
  - **reserve** = use only if a must/should source fails or a ratio target is short.
- **Pri.** is the priority column in the cluster tables.
- **Key** is the frozen citekey (§ 2.8). The key column is authoritative even where a spec uses another placeholder; see § 7.

---

## 0. Summary

### 0.1 Clusters

Bib files: `my_thesis/bib/<cluster>.bib`. Owner agents are defined in § 4.

| # | Cluster | Scope | Target (final cited) | Must | Owner | Batch |
|---|---|---|---|---|---|---|
| 1 | `self` | the author's publications A, B | 2 | 2 | main session | 0 |
| 2 | `norm-ua` | Ukrainian normative and curriculum documents; KDPU regulations | 13 | 13 | lit-norm | 2 |
| 3 | `reg-intl` | international regulation, ethics, guidance (AI Act, GDPR, UNESCO …) | 5 | 3 | lit-norm | 2 |
| 4 | `ua-sci` | Ukrainian scholarly literature (REG-20) | 5 | 5 | lit-ped | 2 |
| 5 | `age-novice` | age 12–15; novice difficulties, misconceptions, error messages (branching, loops, lists) | 11 | 9 | lit-novice | 1 |
| 6 | `its-sm` | ITS architecture, learner models, BKT, meta-analyses | 11 | 9 | lit-its | 1 |
| 7 | `methods` | design science; simulated learners | 2 | 2 | lit-its | 1 |
| 8 | `software` | documentation of the software stack (2.5) | 3 | 3 | lit-its | 1 |
| 9 | `llm-cs` | LLM tutors in CS education, their risks; LLM security | 8 | 7 | lit-llm | 2 |
| 10 | `xai-core` | XAI concepts, taxonomies, faithfulness vs plausibility, evaluation, LLM self-explanations | 16 | 15 | lit-xai | 1 |
| 11 | `xaied` | XAI in education, open learner models, explainable recommendations, teachers, trust; gap search | 11 | 10 | lit-xaied | 1 |
| 12 | `pedagogy` | feedback, scaffolding, cognitive load, alignment, school programming pedagogy, AI literacy | 7 | 6 | lit-ped | 2 |
| 13 | `delphi` | Delphi method, consensus, reporting, statistics; LLMs as participants and raters; LLM-Delphi | 19 | 19 | lit-delphi | 3 |
| | **Total** | | **113** | **103** | | |

- `sections.yaml` already requires 72 unique keys (60 `cand:`, 10 `stored:`, 2 `own:`). The rest of the must column is needed to reach the per-section minima (§ 6) or to support planned statements: Elo and DKT in `tab:learner-models`, the stack documentation in 2.5, the threats table in 3.3, the age sources in 1.1.
- **The total is planned citations, not a collection goal.** Thesis check 2 forbids unused bib entries, so a source that no section cites is removed from the bib, although it may stay in `materials/sources/`.
- The master plan's 90–110 is a target band; the regulation sets no limit (Q-05). If the final count exceeds 110, the main session drops reserves first, then should items, never a must.

### 0.2 Ratio targets and projection (counting rules in § 1)

| Target (master plan; REG-20) | Required | Projected with the targets above | Margin / action |
|---|---|---|---|
| verified sources | 90–110 | 113 | trim reserves and conditional items if > 110 |
| peer-reviewed share | ≥ 60 % | ≈ 72 % (≈ 82 of 113; non-PR: 13 norm-ua, 4 reg-intl documents, 3 software, NIST, OWASP if used, arXiv-only items, working papers, 3–4 books or chapters, 1 law-review article) | safe |
| 2021–2026 share | ≥ 40 % | ≈ 44 % (≈ 50 of 113), if age-novice's two school-age studies are from 2021–2026; ≈ 42 % if they are older | **thin**: age-novice prefers recent school-age studies; its-sm prefers `abdelrahman2023`; pedagogy adds the reserve `ng2021` if needed |
| XAI/XAIED sources | ≥ 25 | 27 (xai-core 16 + xaied 11) | **thin**: named reserves in § 5.10 and § 5.11 |
| Ukrainian scholarly literature (REG-20: «вітчизняної і зарубіжної наукової літератури») | not quantified by REG | ≥ 5 (ua-sci), plus any Ukrainian-authored work elsewhere; A and B are not counted | new requirement, not in the master plan |
| normative documents | current redaction | — | § 2.5 |

### 0.3 Batches (rationale in § 8)
- **Batch 0** (main session, now):
  - re-cluster the 10 seeds and retire `seed.bib`;
  - apply the key map of § 7 to `sections.yaml`;
  - write the `self` notes;
  - check the indexing of A/B from primary sources (D11).
- **Batch 1** (start at once, in parallel). These clusters feed running code and the first chapter to be written.
  - **lit-novice:** one verified source per E4 detector rule. WP2b replaces the content placeholders with these keys.
  - **lit-its:** the BKT parameter sources behind A-BKT-1..5; also `methods` and `software`.
  - **lit-xai:** for 1.3, which is written first.
  - **lit-xaied:** for 1.4, plus the logged gap search.
- **Batch 2** (when batch-1 agents finish searching): **lit-norm**, **lit-ped** (with hattie2007 / shute2008 / long2020 first, because 1.4 needs them), **lit-llm**.
- **Batch 3:** **lit-delphi**. The R1 packets carry no citations (delphi-protocol T5); only 3.2 and 3.3 need these sources.

---

## 1. Counting rules

Each count uses the fields of `meta.json`. The main session computes the counts with a script (proposal: `scripts/lit/lit_stats.py`, owner main or lit-scripts) from `type`, `year`, `arxiv`, `container`, `cluster` and a manual override list kept in that script.

1. **Verified.** A source counts as verified only when all of these hold:
   - `meta.json` has `verified: true` (`verify_bib.py`);
   - `notes.md` passes gate G-2 (§ 9);
   - it is cited in the thesis.

   A verified `meta.json` alone does not make a source citable: the 10 seeds are verified, yet their notes are empty templates.
2. **Peer-reviewed (PR).** These count:
   - an article in a refereed journal;
   - a paper in refereed conference or workshop proceedings (ACM, IEEE, Springer LNCS/LNAI, ACL, NeurIPS/ICML/ICLR, refereed CEUR volumes).

   These do **not** count:
   - preprints without a version of record (arXiv, SSRN);
   - books, textbooks and chapters in edited books;
   - dissertations;
   - laws, regulations, standards, policy documents and reports (NIST, UNESCO, OWASP);
   - software documentation;
   - law reviews that are not peer-reviewed.

   Where it is unclear (e.g. a CEUR workshop), count the source as non-PR.
3. **Recent.** The `year` of the bibliographic record lies in 2021–2026.
   - For a normative act, `year` is the year of adoption or approval. A later redaction goes into the note and the access date, not into `year`.
   - So ДС 898 (2020) is not recent, while the 2026 order and letter are.
   - Software documentation without a release year is excluded from both the numerator and the denominator.
4. **XAI/XAIED.** Every source of the clusters `xai-core` and `xaied`. These are sources whose main subject is the explainability or interpretability of AI decisions, explanations of AI to people (including open learner models), or the faithfulness of LLM self-explanations.
5. **Ukrainian scholarly (REG-20).** Ukrainian-authored scholarly works in any language: journal or proceedings papers, dissertations, monographs, textbooks with a grif. The author's own A and B do not count.

---

## 2. Rules for every source

### 2.1 Status ladder
**candidate** (this plan) → **stored** (`add_source.py`) → **verified** (`verify_bib.py` exit 0) → **read** (`notes.md` rows with locators) → **citable** (gate G-2 passed). A writer may cite only a citable source. If a statement needs a source that is not yet citable, the writer puts `\stub{потрібне джерело: …}` in its place and reports it. The writer never writes the sentence unsupported (style guide § 2).

### 2.2 Version policy (locators must come from the cited version)
- **Version of record (VoR) read:** cite the VoR with its printed page numbers.
- **Only the author-accepted manuscript (AAM, post-print) read:** cite the VoR record but use **section, figure or table locators** («розд. 3.2», «табл. 2»), unless the AAM reproduces the VoR pagination. Record «версія: AAM, <URL>» in the notes header.
- **Only a submitted preprint read, and a VoR exists:** either obtain and read the VoR, or cite the preprint itself as an `online` (arXiv) entry. In the second case the source counts as non-PR. **Never attach preprint page numbers to a VoR record.**
- **Seeds affected:**
  - `miller2019`: the stored PDF is the arXiv *submitted* version, while the record is the AIJ article. Obtain the VoR, or switch the record to arXiv 1706.07269 and count it as non-PR.
  - `rudin2019`: the stored PDF is the arXiv *accepted* version, so use section locators or obtain the VoR.
  - `swamy2022`: arXiv; a LAK 2023 VoR exists (`swamy2023`, § 5.11), so replace the seed.
  - `conati2018`: a workshop arXiv paper; cite as is (non-PR).
  - `doshi-velez2017`: arXiv only; cite as is (non-PR).

### 2.3 Paywalled sources
1. **Try, in this order:**
   - `oa_download.py`, which uses OpenAlex OA locations and arXiv;
   - the author's or institution's repository, found with a WebSearch for the exact title plus «pdf»;
   - the publisher page through `scripts/fetch/pw_fetch.py` (some journals are fully open access although no OA flag was found).

   Shadow libraries are never used.
2. **If no full text is obtained:**
   - keep `meta.json` and the landing-page snapshot that `oa_download.py` saves;
   - check that the snapshot really shows the article page. `khosravi2022/snapshot` is a cookie banner and is no evidence, so re-fetch it with `pw_fetch.py --wait-selector …`;
   - record the abstract from the Crossref or OpenAlex record in the notes.
3. **Add the source to the access-request list** in `docs/state/lit-<cluster>.md` (section «Потрібен доступ»: key, DOI, why it is needed, priority). The user may drop legally obtained PDFs, e.g. from the KDPU library or from the authors, into `materials/inbox/`.
4. **Cite only what was read.**
   - For an abstract-only source, the notes header says «Прочитано: лише анотація».
   - Its claims may restate only what the abstract states. They carry no page locator and no numbers unless the abstract gives them.
   - Such a source is never the only support of a definition, a number or a must-statement.
   - If a must source is still unread in full when its section is drafted, the writer uses another verified source or a `\stub{}`.

### 2.4 Secondary citations
- Avoid them. Read the primary source.
- If the primary cannot be obtained and the point is essential:
  - cite the secondary source with the attribution in the sentence: «за даними [N, с. x]», or «(цит. за: [N, с. x])» for a quotation;
  - do **not** add the primary to the bibliography.
- Example: du Boulay 1986 is known in the supervisor's library only through Sorva 2012. Track L reads the primary itself (§ 5.5).

### 2.5 Normative documents, grey literature, software
- **Laws and КМУ acts.** Use the text from zakon.rada.gov.ua (the print page through `pw_fetch.py`) in its current redaction. Record:
  - the redaction date («Дата оновлення», REG-57);
  - the URL and the access date;
  - the status as stated on the page (e.g. «чинний»).

  Binding status in Ukraine is taken from the document or the official card, never from recall.
- **MON documents.** mon.gov.ua is behind a Cloudflare challenge.
  - Use the stored osvita.ua copies or the user inbox. Record the mirror in `how_obtained`, with the caveat «не звірено з оригіналом на mon.gov.ua» (curriculum survey, «Limits»).
  - Model programmes carry the grif «Рекомендовано МОН» and are recommendations. The Типова освітня програма and the letter's status are taken from their own texts.
- **EU acts.** Use the official text on EUR-Lex. A Ukrainian translation on zakon.rada.gov.ua may be cited only as a translation, with its status stated. EU acts are **not binding law in Ukraine**: they are a benchmark of European integration (framing A5; `sections.yaml` s1-4).
- **Reports, guidance, standards and software documentation.** Store a snapshot or PDF with an access date (`add_source.py --url … --type online|report`). Prefer a version-stamped page, e.g. the Pyodide documentation for the version the app pins.

### 2.6 Language
- **Accepted languages:** English and Ukrainian sources.
- **Other languages:** only if essential and read in full.
- **Russian- or Belarusian-published sources:** not needed for this topic. If one seems essential, flag it to the main session for the supervisor's decision.

### 2.7 Claims never exceed what was read
- A claim states only what the source supports, for its own sample, age, setting and language.
- Effect sizes, percentages and counts are copied with a page locator and their context (design, N, population).
- Effects of others' ITS or LLM studies are context only and are never transferred to this system (framing A2; FP-03/FP-04 are exempt only with a citation).

### 2.8 Citekeys
- `add_source.py` requires `--key`, and `common.validate_key` enforces `^[a-z][a-z0-9-]*\d{4}[a-z]?$`.
  - Convention: the lower-case ASCII family name of the first author (`common.ascii_family`: Ukrainian names transliterated per КМУ № 55, diacritics stripped, hyphens kept, spaces dropped), then the year, then an optional a/b.
  - Documents without a personal author get a short mnemonic, e.g. `kmu898-2020` or `euaiact2024`.
- **The keys in the cluster tables are frozen.**
  - Writers and Track S (content `sources`) use them now.
  - If `add_source.py` reveals that the first author differs, e.g. Crossref splits a compound surname differently, the agent changes the key once, before anyone cites it, and records the change in § 7 via the main session.
- Placeholders in specs that violate the regex (`phillips2021nist`, `arxiv2502.21092`, `ds898`, `mp-*`, `kdpu-ai-policy`) are replaced by the keys in § 7.

### 2.9 One home cluster per source
- Every source has exactly one home cluster: the one listed in § 5. Other clusters cite it by key.
- Before `add_source.py`, the agent checks that `materials/sources/<key>/` does not exist and that the key is not listed under another cluster.
- A source discovered by one agent but belonging to another cluster is proposed in that cluster's state file, not added.

---

## 3. Workflow per source (commands run from the repository root)

Set `PYTHONUTF8=1`; the console is cp1251.

1. **Search and log.**
   - Run `python scripts/lit/openalex_search.py --query "<query>" [--filter from_publication_date:YYYY-MM-DD] [--filter type:article] --cluster <cluster> --per-page 25`. It appends to `materials/searches/<YYYY-MM-DD>-<cluster>.md` and saves the raw JSON in `materials/searches/raw/`.
   - For every MCP or web search (Consensus, SciSpace, alphaXiv, Wiley, PubMed, paper-review academic-search, WebSearch), paste a block into the same log: tool, exact query, date, number of hits, selected items and the reason for each selection or rejection (master plan L2).
   - OpenAlex rate-limits shared use (HTTP 429 on 2026-11-27), so spread queries over tools and do not loop on 429.
2. **Screen.** Apply the cluster's inclusion and exclusion criteria (§ 5) and record the decision in the log.
3. **Store.**
   - DOI: `python scripts/lit/add_source.py --key <key> --doi <doi> --cluster <cluster>`.
   - arXiv: `--arxiv <id>`.
   - Documents: `--url <url> --title "<title>" --year <yyyy> --type legal|report|online --author "<Family, G.>"`.
   - Local copy: add `--file <path>`. For the stored curriculum documents use the files under `materials/curriculum/<dir>/`.
3a. **Obtain the full text.** Run `python scripts/lit/oa_download.py --key <key>`. If it yields only a snapshot, follow § 2.3.
4. **Verify.** Run `python scripts/lit/verify_bib.py --key <key> … --report-dir docs/logs/verify_bib/<cluster>`.
   - The per-cluster report directory prevents parallel agents from overwriting each other's `verify_bib-<date>.json`.
   - Fix mismatches in `meta.json` from the primary record, never from memory, and re-run.
   - A year flag (online vs print) is resolved by the printed volume year and recorded in the notes.
5. **Read and note** (§ 3.1). Answer every «confirm while reading» item of the source's table row in the notes (confirmed / not found / differs: …).
6. **Generate the bib.** Run `python scripts/lit/make_bib.py --cluster <cluster>`. It writes `my_thesis/bib/<cluster>.bib` with verified sources only. Never edit a `.bib` by hand.
7. **Report.** Update `docs/state/lit-<cluster>.md` and append the AI-use log line (`python scripts/logs/ai_log.py --actor lit-<cluster> …`).
8. **Hand over.** The agent never commits. The main session runs the gate (§ 9), adds `\addbibresource{bib/<cluster>.bib}` to `main.tex`, builds and commits.

### 3.1 `notes.md` format

**Template change (owner: main session or lit-scripts).** `scripts/lit/add_source.py` `NOTES_TEMPLATE` gets:
- the header lines below;
- an **ID** column.

The 10 seed notes, still empty, are converted by hand.

```markdown
# <key>

<citation line written by add_source.py>

Джерело: <how obtained>. Перевірено: <verify_bib result, date>.
Прочитано: повний текст | лише анотація | розділи …; версія: VoR | AAM (<URL>) | препринт arXiv vN | офіційний текст (ред. від ДД.ММ.РРРР).
Обмеження: <sample, age, country, language, setting, design — what the findings do NOT cover>.
Кластер: <cluster>.

| ID | Твердження (як у роботі, українською) | Сторінка | Цитата (дослівно, мовою джерела, ≤ 30 слів) |
|---|---|---|---|
| 1 | Вірність пояснення відрізняють від його правдоподібності для людини. | с. 4198 | "…" |
```

The example row is illustrative only: its page number and wording are invented placeholders.

- **ID:** an integer, never renumbered. A deleted row leaves a gap.
- **Сторінка:**
  - «с. N» or «с. N–M» is the printed page of the cited version;
  - «розд. 3.2», «табл. 2» or «рис. 4» for sources without pagination or read as AAM;
  - «PDF с. N» only with a note in the header;
  - «—» for an abstract-only row.
- **Цитата:** short and verbatim, enough for the auditor to find the passage. Long quotations are not copied (copyright; similarity check).
- **Rows to write:** one row per distinct claim a section will make, including the «confirm while reading» items. A source with no usable row is not citable.
- **Batch-1 note:** if `NOTES_TEMPLATE` has not been updated yet when batch 1 starts, batch-1 agents write the format above by hand.
- **Who edits `notes.md`:** only the cluster owner. Writers never edit it. Which sections use a source is derived from the writers' `% src:` comments (§ 3.2), not recorded in the notes.

### 3.2 How writers link text to notes (detail in the style guide § 9)
- Every cited sentence is followed in the LaTeX source by a comment `% src: <key>#<ID>[; <key>#<ID>]`.
- The citation audit (master plan Phase 5) and a future check in `check_thesis.py` verify that:
  - each `\cite` has a `% src:` row;
  - the row exists;
  - a page postnote equals the row's «Сторінка».

---

## 4. Ownership and agents

| Agent (state file `docs/state/<agent>.md`) | Clusters (bib files it alone generates) | Search | Metadata, downloads, snapshots | Reading notes |
|---|---|---|---|---|
| main session | `self` | — | — | sonnet/high reader for A, B; main checks |
| lit-novice | `age-novice` | sonnet/medium | haiku/low | sonnet/high; opus/high for the rule-to-source table (it feeds code) |
| lit-its | `its-sm`, `methods`, `software` | sonnet/medium | haiku/low | opus/high for `corbett1995`, `baker2008`, `pelanek2017` (parameter statements); sonnet/high otherwise |
| lit-xai | `xai-core` | sonnet/medium | haiku/low | opus/high |
| lit-xaied | `xaied` (+ gap search L-GAP) | sonnet/medium | haiku/low | opus/high; screening for L-GAP sonnet/high |
| lit-norm | `norm-ua`, `reg-intl` | sonnet/medium (zakon.rada, EUR-Lex, UNESCO) | haiku/low | sonnet/high for Ukrainian acts; **opus/high** for the AI Act and GDPR provisions |
| lit-ped | `pedagogy`, `ua-sci` | sonnet/medium | haiku/low | sonnet/high |
| lit-llm | `llm-cs` | sonnet/medium | haiku/low | sonnet/high; opus/high for `bastani2025` (harm findings) |
| lit-delphi | `delphi` | sonnet/medium | haiku/low | **opus/high** for the LLM-as-participant, rater-bias and LLM-Delphi sources and for consensus, stability and CREDES; sonnet/high for statistics |
| reference auditor | — | — | — | `paper-review-system:reference-auditor` (sonnet/high) per cluster bib; haiku/low 20 % sample re-check |

**Files an agent owns:**
- `materials/searches/<date>-<cluster>.md` for its clusters;
- `materials/sources/<key>/` for the keys of its clusters;
- `my_thesis/bib/<cluster>.bib` (generated);
- `docs/logs/verify_bib/<cluster>/`;
- `docs/state/<agent>.md`;
- `docs/logs/ai-use/<agent>.jsonl`.

`materials/searches/raw/` is shared but append-only, with unique file names.

**Files an agent never edits:**
- `my_thesis/main.tex`, `sections.yaml` and every spec (main session);
- `Project/` (Track S);
- other clusters' sources;
- the supervisor's folder. Its README forbids redistribution, so nothing is copied from it into the repository; agents obtain their own copies.

Every agent prompt includes the state-file path, the CLAUDE.md state rule, the no-attribution rule and «do not commit; report back» (master plan, «Agent prompts»).

---

## 5. Clusters

Each cluster lists:
- its purpose (sections, claims, requirements, Delphi proposals);
- its target;
- inclusion and exclusion criteria;
- the deduplicated candidates with where they were mentioned;
- the search strings per tool;
- the items to confirm while reading.

### 5.1 `self` — the author's publications A and B (owner: main session; batch 0)
- **Purpose:**
  - in the Вступ: «Публікації», «Особистий внесок», «Використання власних раніше опублікованих результатів» (law Art. 8 ч. 5–6; framing § 3.10–3.12);
  - the reuse points `sec:1-1`, `sec:2-1`, `sec:3-1` (`reuse_flag`);
  - `app:publications`;
  - thesis check 13.
- **Target:** 2 (must 2). No search.

| Key | Candidate | ID (origin) | Mentioned in | Pri. | Use | Confirm while reading |
|---|---|---|---|---|---|---|
| `kharchenko2026` | **A.** Kharchenko O. Ye., Semerikov S. O. «Teaching web design in secondary schools through HTML and CSS: a systematic synthesis…», *Educational Dimension*, 2026, vol. 14, pp. 374–388 | 10.31812/ed.1061 (seed) | F A8, § 3.10; S intro, s1-1, s2-1, s3-1; M | must | Вступ, 1.1, 2.1, 3.1 | Framing A8 figures: «8 досліджень 2007–2023; синтаксичні труднощі у 5 з 8». Methodology note: pp. 382–383 (worked examples, progressive complexity) and p. 382 (immediate feedback). Licence CC BY 4.0. |
| `kharchenko2026b` | **B.** Kharchenko O. Ye., Semerikov S. O. «A systematic review of research on teaching web design to secondary school students through HTML and CSS», *Discover Education*, (2026) 5:59 | 10.1007/s44217-025-01079-0 (seed) | as A | must | as A | Framing A8 figures: «9 досліджень 2007–2024; «nascent state»». Methodology note: Table 5 (p. 11) and pp. 13–14. Licence CC BY-NC-ND 4.0: adapted tables or figures need the co-author's consent. Year: Crossref says 2025 (online), the article header says 2026; the main session chose 2026, so record this in the notes header. |

- **Tasks:**
  1. Fill both notes with one row per reused finding (page + quote). These rows are the only allowed basis of the reuse sentences.
  2. **D11 indexing check.** Only primary sources count:
     - the SCImago page for *Discover Education* (ISSN in `materials/searches/2026-11-26-self-indexing.md`);
     - the МОН list of фахові видання for *Educational Dimension*.

     Log the result in `materials/searches/<date>-self-indexing.md`. Until it is done, FP-22 stays and no indexing claim enters the thesis.

### 5.2 `norm-ua` — Ukrainian normative and curriculum documents, KDPU regulations (owner: lit-norm; batch 2)
- **Purpose:**
  - **1.1:** `tab:content-lines`, `tab:outcomes-xai`, `app:curriculum`;
  - **1.4:** `tab:norms-requirements`, RQ-12;
  - **2.1:** K4, K7;
  - **3.1:** the letter's two AI modes, `tab:ai-modes`;
  - **Вступ:** актуальність A1, A5, A6; the self-reuse and AI paragraphs.
  - Claims: C6, C7, C9.
- **Target:** 13 (must 13), plus `mon-ai2025` if it is found and 1.4 or 3.1 uses it. Most documents are already stored; the work is records, redaction dates and notes, not search.
- **Inclusion:**
  - official texts in their current redaction (§ 2.5);
  - MON documents from the stored mirrors, with the mirror caveat.
- **Exclusion:**
  - news items, secondary summaries, drafts;
  - superseded redactions, except as a dated note: the 1120 redaction of the Типова програма is superseded by № 1430 (survey § 1).

| Key | Candidate | ID / location (origin) | Mentioned in | Pri. | Use | Confirm while reading |
|---|---|---|---|---|---|---|
| `kmu898-2020` | Державний стандарт базової середньої освіти, затверджений постановою КМУ від 30.09.2020 № 898 (current redaction; changes № 972 of 30.08.2022 and № 1000 of 06.08.2026, survey § 1) | stored `materials/curriculum/ds898/` (spec) | F A6; S intro, s1-1, s2-1, s3-1 (`stored:ds898`); X RQ-06, RQ-13; T K4, K7; M | must | Вступ, 1.1, 2.1, 3.1 | The act's official title and redaction date from zakon.rada.gov.ua. A locator in Додатки 13–14 for every code the thesis quotes (e.g. «9 ІФО 2.2.2-2»). |
| `top1430-2026` | Типова освітня програма для 5–9 класів (наказ МОН № 235 від 19.02.2021) у редакції наказу МОН № 1430 від 17.08.2026 | stored `materials/curriculum/top235-1430-osvita/` (spec; scan + OCR) | S s1-1 | must | 1.1 (hours) | Survey § 1 notes a date conflict (body «17 липня 2026», header 17.08.2026); record both. Quote from the page images, not from the OCR. |
| `mon-letter-2026` | Лист МОН від 17.08.2026 № 1/17756-26 (інструктивно-методичні рекомендації 2026/2027) | stored `letter-mon-2026-general/` (+ informatics excerpt `letter-mon-2026-informatics/`) (spec) | F A1, A5, A6; S intro, s1-1, s1-4, s2-1, s3-1; T K4; M M-P2, M-P4, M-P8 | must | Вступ, 1.1, 1.4, 2.1, 3.1 | Make one record for the whole letter and give the excerpt's page mapping in the notes. The number and date come from the osvita.ua page because the PDF form is blank; say so. Take its status from the text. |
| `ryvkind2023` | Модельна навчальна програма «Інформатика. 7–9 класи» (first author per folder: Ривкінд), гриф: наказ МОН від 16.08.2023 № 1001 | stored `mp-rivkind/` (spec) | S s1-1 (`stored:mp-rivkind`); survey § 4–5 | must | 1.1, app:curriculum | Exact title and authors from the title page. The key is provisional (§ 2.8). |
| `zavadskyi2023` | the same series (first author per folder: Завадський), № 1001 | stored `mp-zavadskyi/` (spec) | S s1-1 | must | 1.1 | as above |
| `morze2023` | the same series (first author per folder: Морзе), № 1090 | stored `mp-morze/` (spec) | S s1-1 | must | 1.1 | as above. Survey § 6 notes internal inconsistencies. |
| `bondarenko2023` | the same series (first author per folder: Бондаренко), № 1090 | stored `mp-bondarenko/` (spec) | S s1-1 | must | 1.1 | as above |
| `hromko2023` | the same series (Громко Г. Ю., Шевчук П. Г., Ковбаса В. М., per survey § 1), № 1449 | stored `mp-hromko/` (spec) | S s1-1 | must | 1.1 | The programme's own title page has no order number (survey § 1). |
| `pasichnyk2023` | the same series (first author per folder: Пасічник), № 1090 | stored `mp-pasichnyk/` (spec) | S s1-1 | must | 1.1 | Survey § 3 notes a self-contradictory hours table. |
| `law4742` | Закон України «Про академічну доброчесність» № 4742-IX (прийнятий 18.12.2025; the card shows entry into force 31.07.2026) | stored `common/law.txt` (zakon.rada `/laws/show/4742-20`) | F § 3.12–3.14; S intro (`stored:law4742`) | must | Вступ, app:ai-use | The wording of ст. 8 ч. 4–6 (`common/law.txt` l. 174–196) and the current redaction date. |
| `kmu1556r2020` | Розпорядження КМУ № 1556-р (2020) (Концепція розвитку штучного інтелекту в Україні) | — | F A5; S s1-4; X § 12, § 17 | must | Вступ A5, 1.4 | The title and date from zakon.rada.gov.ua. Whether the text addresses education or transparency; claims stay within the text. |
| `zakon2297` | Закон України «Про захист персональних даних» (№ 2297, per the placeholder) | — | F A5; S s1-4; X § 12, § 17 | must | 1.4 (RQ-12, `tab:norms-requirements`) | The number, date and current redaction. Which articles support the requirements (purpose, minimisation, consent); quote them. |
| `kdpu-ai2026` | Положення КДПУ про використання технологій ШІ (`common/Положення_ШІ.pdf`; text `materials/regulations/kdpu-ai-policy/text.md`; dated 31.08.2026 in the text) | stored (spec: AIP-01..11) | F § 3.14 | must | Вступ (AI paragraph), app:ai-use (form = its Додаток 1) | The official title, the approving body and the date from the title page. |
| `mon-ai2025` | Інструктивно-методичні рекомендації щодо запровадження та використання технологій штучного інтелекту в закладах загальної середньої освіти (додаток до листа МОН від 29.09.2025 № 1/20386-25; МОН, Мінцифри), per G | — (old draft) | G l. 241 | should (high value) | 1.4, 3.1 | Existence, number and date (mon.gov.ua is behind Cloudflare, so use mirrors or the inbox). What it recommends on pupils' use of AI, personal data and the teacher's role, quoted. |
| `zakon463-2020` | Закон України «Про повну загальну середню освіту» (№ 463-IX, 2020, per G) | — (old draft) | G; P (old 1.5 list) | reserve | 1.1 (context) | current redaction |
| `zakon2145-2017` | Закон України «Про освіту» (№ 2145-VIII, 2017, per G) | — (old draft) | G | reserve | 1.1 | — |
| `kmu167r2021` | Розпорядження КМУ № 167-р (2021) «Про схвалення Концепції розвитку цифрових компетентностей …» (per G) | — (old draft) | G | reserve | 1.4 | — |

- **Status in Ukraine** (provisional, by document type; **confirm each from the document itself**, § 2.5):

| Key | Статус в Україні |
|---|---|
| `kmu898-2020` | обов’язковий: нормативно-правовий акт КМУ (Державний стандарт) |
| `top1430-2026` | нормативний документ МОН, на основі якого заклади освіти розробляють освітні програми; record the precise legal force from the order's text |
| `mon-letter-2026`, `mon-ai2025` | рекомендаційні: інструктивно-методичні рекомендації МОН |
| `ryvkind2023` … `pasichnyk2023` | рекомендаційні: гриф «Рекомендовано МОН»; заклад обирає модельну програму |
| `law4742`, `zakon2297`, `zakon463-2020`, `zakon2145-2017` | обов’язкові: закони України. For `law4742`, the card shows entry into force on 31.07.2026. |
| `kmu1556r2020`, `kmu167r2021` | акти політики (схвалення концепцій): they set directions, not obligations for developers of educational software. Confirm from the text. |
| `kdpu-ai2026` | обов’язковий у межах КДПУ (для здобувача й наукового керівника) |

- **Reserve:** the НУШ concept (an КМУ act); the grif orders № 1001, № 1090, № 1449 of 2023 (stored `order-*`), only if `app:curriculum` cites them. The superseded Типова програма (№ 1120 of 2024, listed in G) is not cited.
- **Search:**
  - zakon.rada.gov.ua: search by title or number; fetch the print page with `pw_fetch.py`;
  - osvita.ua: MON mirrors;
  - WebSearch «рекомендації МОН штучний інтелект заклади загальної середньої освіти 2025 2026».

  OpenAlex is not used for this cluster.

### 5.3 `reg-intl` — international regulation, ethics and guidance (owner: lit-norm; batch 2)
- **Purpose:**
  - 1.4 (`tab:norms-requirements`; RQ-10, RQ-11, RQ-12; the AI Act as a benchmark, not binding law);
  - Вступ A5;
  - 3.1 (teacher oversight).
  - Claims C6 and C7 carry no compliance claims (claims ledger).
- **Target:** 5: must 3, plus `holmes2022` and one of `ec2026` / `unicef2021`. Add `euomnibus2026` if 1.4 states the AI Act's application timeline.
- **Inclusion:** official texts and official guidance documents; peer-reviewed ethics frameworks for AI in education.
- **Exclusion:** commentaries, law-firm summaries, news.
- **Reading notes:** opus/high, because the AI Act provisions and their applicability are subtle.

| Key | Candidate | ID (origin) | Mentioned in | Pri. | Use | Confirm while reading |
|---|---|---|---|---|---|---|
| `euaiact2024` | Regulation (EU) 2024/1689 (Artificial Intelligence Act) | CELEX 32024R1689 (derived from the regulation number) | F A5; S intro, s1-4; X RQ-10, RQ-11, § 12; M M-P5 | must | Вступ, 1.4 | The wording of Art. 13, 14, 50 and 86 and Annex III point 3 (education). The application dates as amended (see `euomnibus2026`). |
| `euomnibus2026` | Regulation (EU) 2026/1744 amending Regulation (EU) 2024/1689 and others («Digital Omnibus on AI»), per G | — (old draft; the master plan's «Omnibus 2026/1744») | P (old 1.5 list); G | should (conditional) | 1.4 (AI Act timeline) | Existence on EUR-Lex, the exact title and date, and what it changes in the application timeline. Cite it only if found; otherwise say nothing about amendments. |
| `holmes2022` | Holmes W. … 2022 «Ethics of AI in education: towards a community-wide framework», *IJAIED* | 10.1007/s40593-021-00239-1 (old draft; Crossref lookup) | G | should | 1.4 (ethics) | The framework's dimensions, with page. A scholarly article, not a norm. |
| `gdpr2016` | Regulation (EU) 2016/679 (GDPR) | CELEX 32016R0679 (derived) | S s1-4; X RQ-12, § 12 | must | 1.4 | The wording of Art. 5(1)(c), 8, 12–14, 22 with recital 71, and 25. |
| `unesco2023` | UNESCO 2023, «Guidance for generative AI in education and research» (G gives the authors as Miao F., Holmes W.) | — (G gives an unesdoc URL and an ISBN; unverified) | F A5; S s1-4 (`cand:unesco2023`); X § 12; M § 9; G | must | Вступ, 1.4, 3.1 | Whether the title page names personal authors (key rule: if none, the key is `unesco2023`). The recommendations on labelling, human oversight and age, with exact wording and page. |
| `ec2026` | European Commission, ethical guidelines (the 2022 edition is superseded by the 2026 «Latest edition», lit-norm 2026-11-29) on the use of AI and data in teaching and learning for educators | — (not checked) | N | should (one of `ec2026` / `unicef2021`) | 1.4, 3.1 | existence, exact title, year |
| `unicef2021` | UNICEF 2021, policy guidance on AI for children | — (not checked) | N | should (alternative) | 1.4 | existence, version, year |

- **Status in Ukraine** (provisional; confirm from the document):

| Key | Статус в Україні |
|---|---|
| `euaiact2024`, `euomnibus2026` | не є правом України; орієнтир у контексті європейської інтеграції (framing A5). Never presented as binding (`sections.yaml` s1-4). |
| `gdpr2016` | не є законом України; орієнтир |
| `unesco2023` (and `miao2024` in `pedagogy`) | рекомендації міжнародної організації (ЮНЕСКО); не обов’язкові |
| `ec2026`, `unicef2021` | рекомендаційні настанови; не обов’язкові |
| `holmes2022` | наукова публікація, не нормативний документ |

- **Reserve:** the Council of Europe Framework Convention on AI (2024), only with a verified statement of Ukraine's status.
- Placement of related documents:
  - NIST IR 8312 is in `xai-core`;
  - OWASP is in `llm-cs`;
  - the UNESCO 2024 competency framework for students is in `pedagogy`.
- **Search:**
  - EUR-Lex by CELEX;
  - UNESCO unesdoc by exact title;
  - the EU Publications Office;
  - the UNICEF site;
  - zakon.rada.gov.ua for Ukrainian translations (cite them as translations);
  - WebSearch «Regulation (EU) 2024/1689 amendment 2025 2026 application dates».

### 5.4 `ua-sci` — Ukrainian scholarly literature (owner: lit-ped; batch 2)
- **Purpose:**
  - REG-20 (MUST): the Вступ актуальність must rest on «аналізу вітчизняної і зарубіжної наукової літератури»;
  - also 1.1 (methodology of teaching informatics and programming in Ukrainian schools; adolescent age in Ukrainian psychology), 1.2 or 1.4 (Ukrainian research on ITS, AI and LLMs in education, AI literacy) and 3.1.
- **Target:** 5 (must 5, of which ≥ 3 in Ukrainian). A and B do not count.
- **Inclusion:**
  - Ukrainian-authored scholarly works on the cluster topics, in any language;
  - 2016 or later preferred (НУШ era), except classic methodology textbooks;
  - full text available (most Ukrainian journals are open access).
- **Exclusion:**
  - Russian- or Belarusian-published works (§ 2.6);
  - unrefereed web articles, student theses;
  - works without full text.
- **Candidates.** These are orientation only, from the supervisor's library (L). Obtain them independently and judge their relevance before adding them.

| Key | Candidate | ID (origin) | Mentioned in | Pri. | Use | Confirm while reading |
|---|---|---|---|---|---|---|
| `morze2004` (or `morze2003`) | Морзе Н. В. «Методика навчання інформатики. Ч. 1. Загальна методика навчання інформатики» (за ред. М. І. Жалдака) | — (L gives an OA URL; check it) | L; G | should | 1.1, 3.1 | **The year:** L says 2004, G says 2003; the title page decides, and so does the key. The publisher. A textbook, so it counts as non-PR. Which definition or principle is used, with page. |
| — | Спірін О. М., 2008, doctoral dissertation (credit-modular training of future informatics teachers) | — | L | reserve | — | Low relevance (teacher training) |
| — | Гришко Л. В., dissertation on a methodical system of teaching the basics of programming (future specialists) | — | L (research note) | reserve | 1.1 | Relevance; year; full text |
| N | the supervisor's publications on AI, LLMs and ITS in education | search | N | should | Вступ, 1.2, 1.4 | Search by author in OpenAlex and Google-Scholar-like search |
| N | Ukrainian studies of teaching programming in grades 7–9 or of typical pupil errors | search | N | should | 1.1, 2.1 | Sample age and setting |
| N | a Ukrainian textbook of age psychology (підлітковий вік: мислення, увага, пам’ять) | search | N | should | 1.1 (age 12–15) | A textbook with a grif; page |

- **Venues to search:**
  - «Інформаційні технології і засоби навчання»;
  - «Теорія та методика навчання математики, фізики, інформатики»;
  - «Освітній вимір» (*Educational Dimension*);
  - «Педагогіка вищої та середньої школи»;
  - «Фізико-математична освіта»;
  - «Комп’ютер у школі та сім’ї»;
  - CTE Workshop Proceedings and AREdu Workshop Proceedings (CEUR; Ukrainian authors);
  - Електронна бібліотека НАПН (lib.iitta.gov.ua);
  - elibrary.kdpu.edu.ua.
- **Search strings:**
  - OpenAlex (`openalex_search.py --cluster ua-sci`):
    - `--query "штучний інтелект навчання інформатики" --filter language:uk`
    - `--query "інтелектуальна навчальна система" --filter language:uk`
    - `--query "навчання програмування учнів" --filter language:uk`
    - `--query "типові помилки учнів програмування" --filter language:uk`
    - `--query "large language models education" --filter institutions.country_code:ua --filter from_publication_date:2023-01-01`. Check the filter name in the OpenAlex docs if it fails.
    - `--query "intelligent tutoring system" --filter institutions.country_code:ua`
  - WebSearch:
    - «ШІ-грамотність учнів закладів загальної середньої освіти»;
    - «вікові особливості підлітків навчання інформатики»;
    - «методика навчання програмування 7 клас НУШ»;
    - «генеративний штучний інтелект шкільна інформатика»;
    - «Семеріков штучний інтелект освіта».
  - Consensus: «Ukrainian secondary school computer science education artificial intelligence».

### 5.5 `age-novice` — age 12–15; novice difficulties, misconceptions and error messages for branching, loops and lists (owner: lit-novice; batch 1)
- **Purpose:**
  - **1.1:** age 12–15 and typical difficulties; claim C9;
  - **2.1:** K5 evidence and the summary of the error catalogue; claims C9, C3;
  - **2.3:** the detector framework, `tab:detectors`;
  - **`app:errors`:** one source per rule (C3; RQ-06);
  - xai-design § 6.3;
  - topic-criteria K5, which is **PROV** for every line except web;
  - lesson-methodology § 3.2–3.3.
- **Critical path.** Track S already ships 7 generic detectors (WP5a, commit e220ccc). `Project/content/curriculum.json` (WP2a) cites them through placeholders such as `cand:qian-lehman-2017`. WP2b/WP5b will replace them with real keys, and `scripts/tests/test_content_citekeys.py` requires those keys to resolve to verified sources with notes (software-spec V-C-12 and S5).
- **Target:** 11 (must 9, plus ≥ 2 school-age studies, preferably from 2021–2026, for the recency ratio).
- **Inclusion:**
  - empirical studies or systematic reviews of novice errors and misconceptions;
  - text-based languages (Python preferred) for detector sources;
  - block-based studies only for conceptual misconceptions (loops, Boolean logic);
  - school-age samples preferred;
  - for age 12–15: reviews of adolescent cognitive development.
- **Exclusion:**
  - opinion pieces without data;
  - studies of experienced programmers;
  - tool papers without error data.
- **Candidate column:** co-authors are named only where a spec names them; otherwise the first author is followed by «…».

| Key | Candidate | ID (origin) | Mentioned in | Pri. | Use | Confirm while reading |
|---|---|---|---|---|---|---|
| `qian2017` | Qian Y., Lehman J. 2017 «Students' misconceptions and other difficulties in introductory programming: a literature review», *ACM TOCE* | 10.1145/3077618 (lookup) | S s1-1, s2-1; X M-ASSIGN-01, M-RANGE-01, RQ-06, § 17; T K5; M § 9; content `cand:qian-lehman-2017` | must | 1.1, 2.1, 2.3, app:errors | Which misconceptions it reports on assignment vs equality, loop bounds (off-by-one) and conditionals. School vs university samples. A page for each detector it backs. |
| `sorva2013` | Sorva J. 2013 «Notional machines and introductory programming education», *ACM TOCE* | 10.1145/2483710.2483713 (lookup) | S s1-1; T K5 | must | 1.1 | The definition of a notional machine (glossary: «уявна машина»), with page. |
| `duboulay1986` | du Boulay B. 1986 «Some difficulties of learning to program», *J. Educational Computing Research* | 10.2190/3lfx-9rrf-67t8-uvk9 (lookup) | S s1-1; X M-ASSIGN-01; T K5; M § 9; content `cand:du-boulay-1986` | must | 1.1, app:errors | Read the primary (the supervisor's library knows it only through Sorva 2012). The difficulties with assignment and equality and with the notional machine, with page. |
| `keuning2018` | Keuning H., Jeuring J., Heeren B. 2018 «A systematic literature review of automated feedback generation for programming exercises», *ACM TOCE* | 10.1145/3231711 (lookup) | S s2-1, s2-3; X M-OUT-01; T K2; content `cand:keuning-jeuring-heeren-2018` | must | 2.1, 2.3 | The feedback-type classification (e.g. knowledge about mistakes), with page. |
| `altadmri2015` | Altadmri A., Brown N. C. C. 2015 «37 million compilations: investigating novice programming mistakes in large-scale student data», SIGCSE | 10.1145/2676723.2677258 (lookup) | X M-NAME-01; content `cand:altadmri-brown-2015` | must | 2.3, app:errors | Which of its mistake categories correspond to M-NAME-01, and to «=» vs «==» (M-ASSIGN-01). The data are Java (BlueJ), not Python; say so. |
| `becker2019` | Becker B. A. et al. 2019 «Compiler error messages considered unhelpful: the landscape of text-based programming error message research», ITiCSE-WGR | 10.1145/3344429.3372508 (lookup) | X M-IND-01, M-SYN-01; content `cand:becker-et-al-2019` | must | 2.3, app:errors | Guidance on error-message wording, which supports the plain detector texts. Whether indentation errors are documented. |
| `denny2012` | Denny P., Luxton-Reilly A., Tempero E. «All syntax errors are not equal», ITiCSE | 10.1145/2325296.2325318 (lookup: **2012**; the specs and content say 2014) | X M-IND-01, M-SYN-01; content `cand:denny-luxton-reilly-tempero-2014` | must | 2.3, app:errors | The year. Its data are Java syntax errors, so M-IND-01 (Python `IndentationError`) needs a Python-specific source as well (see `kohn2019`). |
| `kohn2019` | Kohn T. 2019 «The error behind the message: finding the cause of error messages in Python», SIGCSE | 10.1145/3287324.3287381 (lookup) | X M-NAME-01, M-RUN-01; content `cand:kohn-2019` | must | 2.3, app:errors | Python error types and their causes (`NameError`, indentation, runtime errors), with a page per detector. It is the candidate Python source for M-IND-01. |
| `steinberg2005` | Steinberg L. 2005 «Cognitive and affective development in adolescence», *Trends in Cognitive Sciences* | 10.1016/j.tics.2004.12.005 (lookup; online 2004) | S s1-1 content («1–2 verified sources on adolescent cognition») | must (or an equivalent review) | 1.1 (age 12–15; plain-language rationale A-TXT-1) | The claims about cognitive development in early adolescence, exactly as stated. The volume year. |
| `grover2017` | Grover S. … 2017 «Measuring student learning in introductory block-based programming: examining misconceptions of loops, variables, and Boolean logic», SIGCSE | 10.1145/3017680.3017723 (lookup) | N | should (school-age) | 1.1, 2.1 (K5), app:errors | The sample (school level, block-based) and the misconceptions found. Transfer to text-based Python is the author's inference and must be worded so. |
| `swidan2018` | Swidan A. … 2018 «Programming misconceptions for school students», ICER | 10.1145/3230977.3230995 (lookup) | N | should (school-age) | 1.1, 2.1 (K5) | Ages, language, list of misconceptions |
| `ettles2018` | Ettles A. … 2018 «Common logic errors made by novice programmers», ACE | 10.1145/3160489.3160493 (lookup) | N | should | app:errors | Which logic errors are catalogued. Candidate for M-RANGE-01, the accumulator reset and the min/max initialisation detectors. |
| `pea1986` | Pea R. D. 1986 «Language-independent conceptual "bugs" in novice programming», *J. Educational Computing Research* | 10.2190/689t-1r2a-x4w4-29j2 (lookup) | N | reserve | 1.1, app:errors | sample age |
| `soloway1983` | Soloway E. … 1983 «Cognitive strategies and looping constructs: an empirical study», *CACM* | 10.1145/182.358436 (lookup) | N | reserve | app:errors (loops) | — |
| `spohrer1986` | Spohrer J. … 1986 «Novice mistakes: are the folk wisdoms correct?», *CACM* | 10.1145/6138.6145 (lookup) | N | reserve | app:errors | — |
| `brown2017` | Brown N. C. C. … 2017 «Novice Java programming mistakes: large-scale data vs. educator beliefs», *ACM TOCE* | 10.1145/2994154 (lookup) | N | reserve | app:errors | — |
| `kaczmarczyk2010` | Kaczmarczyk L. C. … 2010 «Identifying student misconceptions of programming», SIGCSE | 10.1145/1734263.1734299 (lookup) | N | reserve | 1.1 | — |
| `sorva2012` | Sorva J. 2012 «Visual program simulation in introductory programming education» (doctoral dissertation, Aalto University) | Aaltodoc record (lookup; L gives an OA URL) | L | reserve | 1.1, app:errors | Whether it contains a catalogue of misconceptions. A dissertation, so non-PR. |
| `robins2003` | Robins A. … 2003 «Learning and teaching programming: a review and discussion», *Computer Science Education* | 10.1076/csed.13.2.137.14200 (lookup) | N | reserve | 1.1 | — |
| `luxton-reilly2018` | Luxton-Reilly A. … 2018 «Introductory programming: a systematic literature review», ITiCSE-WGR | 10.1145/3293881.3295779 (lookup) | N | reserve | 1.1 | — |
| `blakemore2006` | Blakemore S.-J. … 2006 «Development of the adolescent brain: implications for executive function and social cognition» | — (lookup rejected: it returned a same-titled 2018 abstract) | N | reserve (alternative to `steinberg2005`) | 1.1 | Locate the 2006 article |
| `piaget1969` | Piaget J., Inhelder B. 1969 «The psychology of the child» (book), per G | — (old draft) | G | reserve | 1.1 | A book. Prefer a current review (`steinberg2005`) for claims about ages 12–15. |
| `panko1998` | Panko R. R. 1998 «What we know about spreadsheet errors», *J. Organizational and End User Computing* | 10.4018/joeuc.1998040102 (lookup) | T K5 (spreadsheets) | could | app:curriculum | Cite only if `app:curriculum` states that K5 value with a source. |
| `taipalus2018` | Taipalus T. … 2018 «Errors and complications in SQL query formulation», *ACM TOCE* | 10.1145/3231712 (lookup) | T K5 (databases) | could | app:curriculum | as above |

- **Deliverable D-RS: rule-to-source table.** Hand it to the main session first, in `docs/state/lit-novice.md` and the cluster search log; the main session passes it to WP2b.
  - **Rules covered:**
    - the 7 implemented generic rules M-ASSIGN-01, M-IND-01, M-SYN-01, M-NAME-01, M-RANGE-01, M-RUN-01, M-OUT-01;
    - the candidate topic rules of `topic-criteria.md` § 7: for T-b «=» vs «==», a missing colon or indentation, boundary «>» vs «>=», `elif` order; for T-c off-by-one bounds, a non-terminating loop, an accumulator re-initialised inside the loop, output inside instead of after the loop; for T-d `IndexError`, off-by-one index loops, a minimum or maximum initialised with 0, changing a list while iterating, confusing index and value.
  - **Contents per rule:** `key#ID` of a notes row (page + quote) showing that novices make this error, with the sample's age and language.
  - A rule with no verified source is reported as **«немає джерела»**. Whether such a detector is dropped or kept with only the curricular error class («9 ІФО 2.2.2-2») is decided by the main session and Track S. C3 says «literature-based».
- **Deliverable D-K5: K5 evidence.** For each Stage-1 line (T-a…T-f, web, spreadsheets, databases), report:
  - the number of empirical studies found (school-age / other);
  - whether a systematic review exists;
  - the K5 value (0–3) the evidence supports.

  The main session updates the PROV values in `topic-criteria.md`.
- **Search strings:**
  - OpenAlex (`--cluster age-novice`):
    - `--query "misconceptions conditionals loops novice programmers" --filter from_publication_date:2010-01-01`
    - `--query "school students programming misconceptions" --filter from_publication_date:2018-01-01`
    - `--query "programming misconceptions systematic review" --filter from_publication_date:2021-01-01`
    - `--query "Python error messages novices"`
    - `--query "off-by-one error loop novice"`
    - `--query "array list index misconceptions introductory programming"`
    - `--query "accumulator variable initialization error novice programmers"`
    - `--query "infinite loop novice programmers"`
    - `--query "Boolean expressions misconceptions students"`
  - Consensus:
    - «What misconceptions do secondary school students have about loops, conditionals and lists in text-based programming?»
    - «What are the most common Python errors of novice programmers?»
  - SciSpace:
    - «programming misconceptions school students year:2019-2026»
    - «novice Python errors indentation year:2015-2026»
  - paper-review academic-search `search_related_work`: «misconceptions of loops and conditionals among secondary school students».
  - PubMed (age):
    - «adolescent cognitive development executive function review»
    - «working memory development adolescence review»
  - WebSearch (UA): «типові помилки учнів Python шкільна інформатика». Age-psychology textbooks belong to `ua-sci`.
- **Plain-language guidance for pupil texts (xai-design A-TXT-1: «plain-language/readability guidance — to find in Track L»).** It backs the pupil-text limits P-1..P-4 for ages 12–15. If a source is found and cited, it becomes a should item of this cluster. If none is found, the thesis presents the limits as design assumptions (REG-05).
  - OpenAlex `--query "readability sentence length comprehension children texts"`
  - OpenAlex `--query "plain language guidelines"`
  - OpenAlex `--query "error message readability novice programmers" --filter from_publication_date:2015-01-01`
  - WebSearch «plain language standard ISO guidelines», «рекомендації зрозумілою мовою для дітей тексти»
  - Consensus «What sentence length and vocabulary make explanations comprehensible to 12–15-year-olds?»

### 5.6 `its-sm` — ITS architecture, learner models, BKT, meta-analyses (owner: lit-its; batch 1)
- **Purpose:**
  - **1.2:** `fig:its-architecture`; `tab:learner-models` (BKT, Elo, DKT); ITS effects only as context from meta-analyses;
  - **2.3:** BKT equations (B1–B5); the a-priori parameters A-BKT-1..5, which are labelled assumptions; constraints C-2 and C-3; θ; «opportunity = item» (A-OBS-1); the stuck rule (A-SEL-1);
  - **2.4:** the hint ladder (A-HINT-1);
  - **2.6;**
  - **Вступ** A2.
  - Claims C1, C2; Delphi P4.
- **Target:** 11 (must 9).
- **Inclusion:** foundational and review papers on knowledge tracing and ITS; meta-analyses; refereed proceedings (ITS, AIED, EDM).
- **Exclusion:** system descriptions without a learner-model contribution; deep-learning KT papers beyond DKT itself (not needed).

| Key | Candidate | ID (origin) | Mentioned in | Pri. | Use | Confirm while reading |
|---|---|---|---|---|---|---|
| `corbett1995` | Corbett A. T., Anderson J. R. «Knowledge tracing: modeling the acquisition of procedural knowledge», *UMUAI* vol. 4 | 10.1007/BF01099821 (seed; Crossref year 1995, specs say 1994) | F; S s1-2, s2-3, s2-6; X § 4.2, A-BKT-1, A-BKT-5, § 14; T K1 | must | 1.2, 2.3, 2.6 | The four-parameter model and the equations as used (no forgetting). **Whether a 0.95 mastery criterion is stated (A-BKT-5).** The year printed on the article. No OA PDF yet (snapshot only), so it goes on the access list. |
| `baker2008` | Baker R. S. J. d., Corbett A. T., Aleven V. 2008 «More accurate student modeling through contextual estimation of slip and guess probabilities in Bayesian knowledge tracing», ITS 2008 (LNCS) | 10.1007/978-3-540-69132-7_44 (lookup) | S s1-2, s2-3; X § 4.3 (A-BKT-3, A-BKT-4, C-2, C-3) | must | 1.2, 2.3 | The definition of «model degeneracy». **Any guess/slip bounds:** the master plan's G < 0.3, S < 0.2 may be stated as sourced only if found, with page. |
| `pelanek2017` | Pelánek R. 2017 «Bayesian knowledge tracing, logistic models, and beyond: an overview of learner modeling techniques», *UMUAI* | 10.1007/s11257-017-9193-2 (lookup) | S s1-2, s2-3, s2-6; X A-OBS-1, § 4.8; T K3 | must | 1.2, 2.3, 2.6 | Typical parameter values or ranges, «one opportunity per item», known limitations. |
| `pelanek2016` | Pelánek R. 2016 «Applications of the Elo rating system in adaptive educational systems», *Computers & Education* | 10.1016/j.compedu.2016.03.017 (lookup) | P («Pelánek 2016/2017»); N (`tab:learner-models`) | must | 1.2 | Elo update as described |
| `khajah2016` | Khajah M. … 2016 «How deep is knowledge tracing?» (EDM 2016) | 10.48550/arxiv.1604.02416 (lookup: arXiv record) | S s1-2; X § 4.8 | must | 1.2, 2.3 | Cite the EDM proceedings version if found (PR); the BKT vs DKT comparison. |
| `piech2015` | Piech C. … 2015 «Deep knowledge tracing» (NeurIPS 2015) | 10.48550/arxiv.1506.05908 (lookup: arXiv record; NeurIPS) | N (`tab:learner-models`) | must | 1.2 | Cite the NeurIPS proceedings version. |
| `vanlehn2011` | VanLehn K. 2011 «The relative effectiveness of human tutoring, intelligent tutoring systems, and other tutoring systems», *Educational Psychologist* | 10.1080/00461520.2011.611369 (lookup) | F A2; S s1-2 | must | Вступ, 1.2 | The effect sizes exactly as reported, with page. Context only. |
| `kulik2016` | Kulik J. A., Fletcher J. D. 2016 «Effectiveness of intelligent tutoring systems: a meta-analytic review», *Review of Educational Research* | 10.3102/0034654315581420 (lookup) | F A2; S s1-2 | must | Вступ, 1.2 | The median effect and its scope, with page. |
| `doignon1999` | Doignon J.-P., Falmagne J.-C. 1999 «Knowledge spaces» (book) | 10.1007/978-3-642-58625-5 (lookup) | S s2-3; T K3 | must | 2.3 (prerequisite structures) | The page of the definition used. A book, so non-PR. |
| `beck2013` | Beck J. E., Gong Y. 2013 «Wheel-spinning: students who fail to master a skill», AIED 2013 (LNCS) | 10.1007/978-3-642-39112-5_44 (lookup) | X A-SEL-1, § 14 | should | 2.3 (R-3) | The definition, quoted exactly. xai-design calls it a related but different definition. |
| `aleven2016` | Aleven V. et al. 2016 «Help helps, but only so much: research on help seeking with intelligent tutoring systems», *IJAIED* | 10.1007/s40593-015-0089-1 (lookup) | X RQ-08, A-HINT-1, § 14 | should | 2.4 (hint ladder) | Findings on hint use and help abuse, with page. |
| `nwana1990` | Nwana H. S. 1990 «Intelligent tutoring systems: an overview», *Artificial Intelligence Review* | 10.1007/bf00168958 (lookup) | N (`fig:its-architecture`) | reserve | 1.2 | the four-component architecture; prefer a newer overview if found |
| `ma2014` | Ma W. … 2014 «Intelligent tutoring systems and learning outcomes: a meta-analysis», *J. Educational Psychology* | 10.1037/a0037123 (lookup) | N | reserve | 1.2 | — |
| `steenbergen-hu2013` | Steenbergen-Hu S. … 2013 «A meta-analysis of the effectiveness of intelligent tutoring systems on K–12 students' mathematical learning», *J. Educational Psychology* | 10.1037/a0032447 (lookup) | N | reserve | 1.2 (K-12 evidence) | — |
| `crow2018` | Crow T. … 2018 «Intelligent tutoring systems for programming education: a systematic review», ACE | 10.1145/3160489.3160492 (old draft; Crossref lookup) | G | should | 1.2 (ITS for programming) | Which systems, which learner models, which levels of education |
| `abdelrahman2023` | Abdelrahman G. … 2023 «Knowledge tracing: a survey», *ACM Computing Surveys* | 10.1145/3569576 (old draft; Crossref lookup) | G | should (recent) | 1.2 (`tab:learner-models`) | — |
| `anderson1995` | Anderson J. R., Corbett A. T., Koedinger K. R., Pelletier R. 1995 «Cognitive tutors: lessons learned», *J. Learning Sciences* (authors per G) | 10.1207/s15327809jls0402_2 (old draft; Crossref lookup) | G | reserve | 1.2 | — |
| `woolf2009` | Woolf B. P. 2009 «Building intelligent interactive tutors…» (book), per G | — (old draft) | G | reserve | 1.2 (architecture) | — |
| `brusilovsky2007` | Brusilovsky P., Millán E. 2007 «User models for adaptive hypermedia and adaptive educational systems» (LNCS 4321) | 10.1007/978-3-540-72079-9_1 (old draft; Crossref lookup) | G | reserve | 1.2 | — |
| `bloom1984` | Bloom B. S. 1984 «The 2 sigma problem…», *Educational Researcher* | 10.3102/0013189x013006004 (old draft; Crossref lookup) | G | reserve | 1.2 (context only) | — |

- **Choosing the two should items (target 11).** Pick two of `beck2013`, `aleven2016`, `crow2018`, `abdelrahman2023`, according to what 1.2, 2.3 and 2.4 actually state.
  - If 2.3 or 2.4 attributes A-SEL-1 or A-HINT-1 to a source, `beck2013` or `aleven2016` becomes must.
  - Prefer `abdelrahman2023` for the recency ratio.
  - The target rises only if all are needed; report this to the main session.
- `lu2024` (trustworthy knowledge tracing) is in `xaied` (§ 5.11).
- **Search strings:**
  - OpenAlex (`--cluster its-sm`):
    - `--query "Bayesian knowledge tracing guess slip parameters"`
    - `--query "knowledge tracing review" --filter from_publication_date:2017-01-01`
    - `--query "mastery learning threshold knowledge tracing"`
    - `--query "intelligent tutoring systems meta-analysis"`
    - `--query "intelligent tutoring system architecture student model domain model"`
    - `--query "Elo rating system adaptive learning"`
  - Consensus:
    - «How effective are intelligent tutoring systems compared with other instruction?»
    - «What mastery thresholds are used in Bayesian knowledge tracing?»
  - alphaXiv: «interpretable knowledge tracing».
  - WebSearch: «Corbett Anderson 1994 knowledge tracing pdf» (author copy).

### 5.7 `methods` — design science, simulated learners (owner: lit-its; batch 1)
- **Purpose:**
  - 2.1: K6 feasibility as a design-science criterion;
  - 2.6: the synthetic-learner simulation as a method, labelled synthetic;
  - the Вступ «Методи» item (optional).
- **Target:** 2 (must 2).

| Key | Candidate | ID (origin) | Mentioned in | Pri. | Use | Confirm while reading |
|---|---|---|---|---|---|---|
| `hevner2004` | Hevner A. R. … 2004 «Design science in information systems research», *MIS Quarterly* 28(1) | lookup returned an ACM DL pseudo-DOI (10.5555/2017212.2017217); obtain the MISQ/JSTOR record | S s2-1; T K6 | must | 2.1 | Which guideline supports feasibility or utility evaluation, with page. |
| `kaser2024` | Käser T. … 2024 «Simulated learners in educational technology: a systematic literature review and a Turing-like test», *IJAIED* | 10.1007/s40593-023-00337-2 (lookup) | N (s2-6 needs a third source) | must | 2.6 | The purposes of simulated learners (e.g. testing systems), with page. |
| `vanlehn1994` | VanLehn K. … 1994 «Applications of simulated students: an exploration» | — (lookup: record without DOI or venue) | N | reserve | 2.6 | venue and year |

- **Search:**
  - OpenAlex `--query "simulated students educational technology"`, `--query "design science research information systems"`;
  - WebSearch «Hevner March Park Ram 2004 MIS Quarterly design science» for the record.

### 5.8 `software` — documentation of the software stack (owner: lit-its; batch 1)
- **Purpose:** 2.5 needs 3 citations (`sections.yaml`: «software and documentation sources, e.g. Pyodide and Flask»). Also `app:code` and `app:artefacts`.
- **Target:** 3 (must 3).
- **Type:** `online` with snapshot and access date (`add_source.py --url …`). If a project provides a citable DOI (e.g. a Zenodo record), prefer it, after checking.

| Key | Candidate | Version used by `Project/` | Pri. | Use |
|---|---|---|---|---|
| `pyodide2024` (year = release year of the cited version; adjust the key) | Pyodide documentation / project page | v0.26.4 (`Project/templates/course.html`, l. 157) | must | 2.5: in-browser Python in a Web Worker; Python 3.12 inside Pyodide (xai-design § 6.3) |
| `flask2026` (year = access or release year; adjust) | Flask documentation | `flask>=3.0` (`Project/requirements.txt`) | must | 2.5 |
| `python2026` (adjust) | Python Standard Library documentation, `ast` module | server Python 3.14 (CLAUDE.md) | must | 2.3, 2.5: `ast.parse` in the detectors; the server never executes code |
| — | SQLite, Jinja2, google-genai / Gemini API documentation, Chart.js 4.4.1 | per `requirements.txt` and `base.html` | could | 2.5, only if described |

- These keys follow the organisation+year rule (§ 2.8). The agent fixes the year from the cited page and informs the main session before anyone cites them.

### 5.9 `llm-cs` — LLM tutors in CS education, their risks, LLM security (owner: lit-llm; batch 2)
- **Purpose:**
  - **1.2:** LLM tutors: opportunities, harms without guardrails, opacity, self-reported «confidence»;
  - **2.4:** guardrails, hint ladder, no complete solutions, the limits of injection delimiting, fallback;
  - **3.1:** the two AI modes, dependence on AI;
  - **Вступ** A1, A4.
  - Claims C4, C8, C10; Delphi P5.
- **Target:** 8 (must 7).
- **Inclusion:** empirical studies or authoritative position papers on LLM assistants for programming learners, preferably with classroom deployments; security work on prompt injection.
- **Exclusion:** studies of professional developers' productivity; vendor blogs; non-refereed opinion, except OWASP for the security taxonomy.

| Key | Candidate | ID (origin) | Mentioned in | Pri. | Use | Confirm while reading |
|---|---|---|---|---|---|---|
| `kasneci2023` | Kasneci E. … 2023 «ChatGPT for good? On opportunities and challenges of large language models for education», *Learning and Individual Differences* | 10.1016/j.lindif.2023.102274 (lookup) | F A1 | must | Вступ A1, 1.2 | It is a position paper, so its claims are not empirical findings; word them so. |
| `prather2023` | Prather J. … 2023 «The robots are here: navigating the generative AI revolution in computing education», ITiCSE-WGR | 10.1145/3623762.3633499 (lookup) | F A1; S s1-2 | must | Вступ, 1.2 | Which concerns and recommendations, with page |
| `denny2024` | Denny P. … 2024 «Computing education in the era of generative AI», *CACM* | 10.1145/3624720 (lookup) | F A1; S s1-2, s2-4; M § 9 | must | 1.2, 2.4 | as above |
| `kazemitabaar2024` | Kazemitabaar M. … 2024 «CodeAid: evaluating a classroom deployment of an LLM-based programming assistant that balances student and educator needs», CHI | 10.1145/3613904.3642773 (lookup) | S s1-2, s2-4; X RQ-07, § 17; M § 9 | must | 1.2, 2.4 | The design choices (e.g. withholding code solutions), the findings, the sample (course level). |
| `liffiton2023` | Liffiton M. … 2023 «CodeHelp: using large language models with guardrails for scalable support in programming classes», Koli Calling | 10.1145/3631802.3631830 (lookup) | S s1-2, s2-4; X RQ-08, A-HINT-1, A-GUARD-1, § 17; M § 9 | must | 1.2, 2.4 | The guardrail mechanisms and the evidence for them, with page. |
| `bastani2025` | Bastani H. … 2025 «Generative AI without guardrails can harm learning: evidence from high school mathematics», *PNAS* | 10.1073/pnas.2422633122 (lookup) | F A4; S intro, s1-2, s2-4 | must | Вступ A4, 1.2, 2.4 | The design (guarded vs unguarded tutors) and the harm result with exact figures and page. The domain is mathematics, not programming; state it. |
| `greshake2023` | Greshake K. … 2023 «Not what you've signed up for: compromising real-world LLM-integrated applications with indirect prompt injection», AISec (ACM workshop) | 10.1145/3605764.3623985 (lookup) | X § 7.7, § 17 | must | 2.4 | It supports the claim that delimiting reduces but does not eliminate injection. |
| `kazemitabaar2023` | Kazemitabaar M. … 2023 «Studying the effect of AI code generators on supporting novice learners in introductory programming», CHI | 10.1145/3544548.3580919 (lookup) | N | should | 1.2 | The age range and setting of the sample: possibly young novices, which would make it relevant to grades 7–9. |
| `owasp2025` (adjust the year to the version cited) | OWASP Top 10 for LLM Applications, LLM01 «Prompt Injection» | — | X § 7.7, § 17 | should (alternative to `kazemitabaar2023`) | 2.4 | The version and its date; non-PR. |
| `prather2024` | Prather J. … 2024 «The widening gap: the benefits and harms of generative AI for novice programmers», ICER | 10.1145/3632620.3671116 (lookup) | M § 9; L (indirect) | reserve | 1.2, 3.1 | — |
| `bernstein2025` | Bernstein S. … 2025 «Beyond the benefits: a systematic review of the harms and consequences of generative AI in computing education», Koli Calling | 10.1145/3769994.3770036 (lookup; L) | L | reserve | 1.2 | The supervisor's notes record a paraphrase misattributed to it, so quote the paper itself. |
| `liu2024` | Liu R. … 2024 «Teaching CS50 with AI: leveraging generative artificial intelligence in computer science education», SIGCSE | 10.1145/3626252.3630938 (lookup) | N | reserve | 2.4 | — |
| `leinonen2023` | Leinonen J. … 2023 «Using large language models to enhance programming error messages», SIGCSE | 10.1145/3545945.3569770 (lookup) | N | reserve | 2.3, 2.4 | — |
| `hellas2023` | Hellas A. … 2023 «Exploring the responses of large language models to beginner programmers' help requests», ICER | 10.1145/3568813.3600139 (lookup) | N | reserve | 1.2 | — |
| `lee2025` | Lee H.-P. … 2025 «The impact of generative AI on critical thinking…», CHI | 10.1145/3706598.3713778 (L; not looked up) | M § 9; L | reserve | 3.1 | Its respondents are knowledge workers, not pupils. The supervisor's notes forbid one specific paraphrase. |
| `lehmann2024` | Lehmann M. … 2024 «AI meets the classroom: when does ChatGPT harm learning?» (SSRN working paper) | 10.2139/ssrn.4941259 (lookup; the title differs from the query) | N | reserve | 1.2 | A working paper, so non-PR. |
| `oreopoulos2026` | Oreopoulos P., Low N. 2026 «One click away: AI tutoring with Khanmigo in a two-year school experiment» (EdWorkingPaper 26-1551; also NBER Working Paper 35620), per G | DOI 10.26300/kner-hv33 (old draft; Crossref returned 404) | P (Track L list); G | should (recent; school setting) | 1.2 | The identity and identifiers on the Annenberg and NBER pages. The design and the findings with exact figures. A working paper, so non-PR. |
| `ji2023` | Ji Z. … 2023 «Survey of hallucination in natural language generation», *ACM Computing Surveys* | 10.1145/3571730 (old draft; Crossref lookup) | G | reserve | 1.2 | — |
| `holmes2019` | Holmes W., Bialik M., Fadel C. 2019 «Artificial intelligence in education: promises and implications for teaching and learning» (book), per G | — (old draft) | G | reserve | 1.2 | A book, so non-PR. |

- **Search strings:**
  - OpenAlex (`--cluster llm-cs`):
    - `--query "large language models introductory programming novices" --filter from_publication_date:2023-01-01`
    - `--query "LLM programming assistant guardrails classroom"`
    - `--query "generative AI tutor harms learning experiment"`
    - `--query "large language model hints programming feedback evaluation"`
    - `--query "ChatGPT secondary school students programming"`
    - `--query "prompt injection LLM-integrated applications"`
  - alphaXiv:
    - «LLM tutor guardrails novice programmers»
    - «generative AI tutoring randomized controlled trial learning outcomes»
  - Consensus:
    - «Does unrestricted access to GPT-4 harm student learning?»
    - «Classroom evaluations of LLM programming assistants for novices»
  - WebSearch:
    - «OWASP Top 10 for Large Language Model Applications LLM01 prompt injection»
    - «Oreopoulos Low "One Click Away" Khanmigo EdWorkingPaper»

### 5.10 `xai-core` — XAI concepts, taxonomies, faithfulness vs plausibility, evaluation, LLM self-explanations (owner: lit-xai; batch 1)
- **Purpose:**
  - **1.3**, all of it: `tab:xai-taxonomy`, `tab:xai-evaluation`, `fig:faithfulness`;
  - **2.2:** question types, contrastive and counterfactual forms, the NIST mapping, F1–F4;
  - **2.3:** E3 counterfactual;
  - **2.4:** grounded ≠ faithful;
  - **Вступ** A3.
  - Claims C1, C2, C4, C5; the novelty N2 bases (`liao2020`, `lim2009`).
- **Target:** 16 (must 15).
- **Reserves for the XAI/XAIED floor:** `lim2009a`, `agarwal2024`, `lanham2023`, `guidotti2018`, `mohseni2021`, `adadi2018`.
- **Inclusion:**
  - foundational definitions;
  - peer-reviewed surveys and taxonomies;
  - evaluation frameworks;
  - empirical or theoretical work on the faithfulness of explanations, including LLM self-explanations;
  - NIST IR 8312.
- **Exclusion:** papers on specific post-hoc attribution algorithms (SHAP/LIME variants) unless a definition is needed. The thesis uses interpretable-by-design decisions (`rudin2019`).

| Key | Candidate | ID (origin) | Mentioned in | Pri. | Use | Confirm while reading |
|---|---|---|---|---|---|---|
| `doshi-velez2017` | Doshi-Velez F., Kim B. 2017 «Towards a rigorous science of interpretable machine learning» | arXiv 1702.08608 (seed) | S s1-3 (`cand:doshivelez2017`); X § 1.2, § 17; P | must | 1.3 | The three evaluation levels (application-, human-, functionally-grounded) and the definition of interpretability, with section locators. arXiv only, so non-PR. |
| `lipton2018` | Lipton Z. C. 2018 «The mythos of model interpretability», *ACM Queue* | 10.1145/3236386.3241340 (lookup) | F A3; S s1-3; X § 17; P | must | 1.3 | Transparency vs post-hoc interpretability. A CACM version also exists; cite the one read. |
| `lipton1990` | Lipton P. 1990 «Contrastive explanation», *Royal Institute of Philosophy Supplement* | 10.1017/s1358246100005130 (lookup) | X § 1.2, § 17 | must | 1.3, 2.2 | The fact–foil formulation, with page. |
| `miller2019` | Miller T. 2019 «Explanation in artificial intelligence: insights from the social sciences», *Artificial Intelligence* | 10.1016/j.artint.2018.07.007 (seed) | S s1-3, s2-2; X § 1.2, RQ-04; T K3 | must | 1.3, 2.2 | The stored PDF is the arXiv **submitted** version (§ 2.2). Explanations are contrastive, selected and social, with locators. |
| `wachter2018` | Wachter S., Mittelstadt B., Russell C. 2018 «Counterfactual explanations without opening the black box: automated decisions and the GDPR», *Harvard Journal of Law & Technology* | — (lookup: repository copy, no DOI) | S s1-3, s2-3; X § 1.2, RQ-04; T K3 | must | 1.3, 2.3 (E3) | The definition of a counterfactual explanation, with page. A law review, so count as non-PR. |
| `rudin2019` | Rudin C. 2019 «Stop explaining black box machine learning models for high stakes decisions and use interpretable models instead», *Nature Machine Intelligence* | 10.1038/s42256-019-0048-x (seed) | S s1-3; X § 1.1 | must | 1.3, 2.2 | The stored PDF is the arXiv accepted version, so use section locators. |
| `barredoarrieta2020` | Barredo Arrieta A. et al. 2020 «Explainable Artificial Intelligence (XAI): concepts, taxonomies, opportunities and challenges toward responsible AI», *Information Fusion* | 10.1016/j.inffus.2019.12.012 (lookup; online 2019) | S s1-3 (`cand:arrieta2020`); X § 1.2 | must | 1.3 (taxonomy) | The volume year (2020). Its definitions of transparency, interpretability and explainability. The first-author family as Crossref gives it decides the key (§ 2.8). |
| `jacovi2020` | Jacovi A., Goldberg Y. 2020 «Towards faithfully interpretable NLP systems: how should we define and evaluate faithfulness?», ACL 2020 | 10.18653/v1/2020.acl-main.386 (lookup) | F A3; S s1-3, s2-2; X § 1.2, RQ-02, § 7.9; T K1 | must | 1.3, 2.2, 2.4 | **The definitions of faithfulness vs plausibility**, with page. They are the glossary's basis. |
| `turpin2023` | Turpin M. … 2023 «Language models don't always say what they think: unfaithful explanations in chain-of-thought prompting», NeurIPS 2023 | 10.52202/075280-3275 (lookup) | F A3; S intro, s1-3, s2-4; X RQ-07, § 7.9 | must | Вступ, 1.3, 2.4 | The experimental finding (biasing features; explanations that misrepresent the reason), with exact wording. |
| `liao2020` | Liao Q. V., Gruen D., Miller S. 2020 «Questioning the AI: informing design practices for explainable AI user experiences», CHI | 10.1145/3313831.3376590 (lookup) | F N2; S s1-3, s2-2; X RQ-03, § 3 | must | 1.3, 2.2 | The question categories of the XAI question bank, with page. |
| `lim2009` | Lim B. Y., Dey A. K. 2009 «Assessing demand for intelligibility in context-aware applications», UbiComp | 10.1145/1620545.1620576 (lookup) | F N2; S s1-3, s2-2 (`cand:limdey2009`); X § 3 | must | 1.3, 2.2 | The list of intelligibility types (why, why not, what if, how to…), with page. Confirm that this is the paper the specs mean (see `lim2009a`). |
| `lim2009a` | Lim B. Y., Dey A. K., Avrahami D. 2009 «Why and why not explanations improve the intelligibility of context-aware intelligent systems», CHI | 10.1145/1518701.1519023 (lookup) | N (disambiguation) | should | 1.3, 2.2 («чому не») | Its findings |
| `phillips2021` | Phillips P. J. … 2021 «Four principles of explainable artificial intelligence» (NIST IR 8312) | 10.6028/nist.ir.8312 (lookup) | S s1-3, s2-2 (`cand:phillips2021nist`); X RQ-02, RQ-10, § 11 | must | 1.3, 2.2 (NIST mapping) | **The exact wording of the four principles.** The paraphrases in xai-design § 11 must be checked against it. A report, so non-PR. |
| `hoffman2023` | Hoffman R. R. … 2023 «Measures for explainable AI: explanation goodness, user satisfaction, mental models, curiosity, trust, and human-AI performance», *Frontiers in Computer Science* | 10.3389/fcomp.2023.1096257 (lookup) | S s1-3 (`cand:hoffman2018` = arXiv 1812.04608, lookup) | must (replaces `hoffman2018`) | 1.3 (`tab:xai-evaluation`) | That it is the published successor of the 2018 preprint. The measures used in the table. |
| `nauta2023` | Nauta M. … 2023 «From anecdotal evidence to quantitative evaluation methods: a systematic review on evaluating explainable AI», *ACM Computing Surveys* | 10.1145/3583558 (lookup) | N | must | 1.3 (`tab:xai-evaluation`) | The evaluation properties it proposes, with page. |
| `madsen2024` | Madsen A. … 2024 «Are self-explanations from large language models faithful?», Findings of ACL 2024 | 10.18653/v1/2024.findings-acl.19 (lookup) | N | must (or `agarwal2024`) | 1.3 (`fig:faithfulness`), 2.4 | Its findings and their scope |
| `agarwal2024` | Agarwal C. … 2024 «Faithfulness vs. plausibility: on the (un)reliability of explanations from large language models» | arXiv (lookup: 10.48550/arxiv.2402.04614) | N | reserve | 1.3 | A preprint, so non-PR. |
| `lanham2023` | Lanham T. … 2023 «Measuring faithfulness in chain-of-thought reasoning» | arXiv (lookup: 10.48550/arxiv.2307.13702) | N | reserve | 1.3 | A preprint |
| `guidotti2018` | Guidotti R. … 2018 «A survey of methods for explaining black box models», *ACM Computing Surveys* | 10.1145/3236009 (lookup) | N | reserve | 1.3 (local vs global, post-hoc) | — |
| `adadi2018` | Adadi A. … 2018 «Peeking inside the black-box: a survey on explainable artificial intelligence (XAI)», *IEEE Access* | 10.1109/access.2018.2870052 (lookup) | N | reserve | 1.3 | — |
| `mohseni2021` | Mohseni S. … 2021 «A multidisciplinary survey and framework for design and evaluation of explainable AI systems», *ACM TiiS* | 10.1145/3387166 (lookup) | N | reserve | 1.3 (evaluation by user group) | — |

- **Search strings:**
  - OpenAlex (`--cluster xai-core`):
    - `--query "faithfulness of explanations evaluation"`
    - `--query "self-explanations large language models faithful" --filter from_publication_date:2023-01-01`
    - `--query "explainable artificial intelligence survey taxonomy"`
    - `--query "counterfactual explanations"`
    - `--query "evaluating explainable AI systematic review"`
    - `--query "contrastive explanation"`
  - alphaXiv:
    - «chain-of-thought unfaithful explanations»
    - «faithfulness plausibility LLM explanations»
  - Consensus: «Are self-explanations of large language models faithful to their reasoning?»
  - paper-review academic-search `search_related_work`: «faithfulness vs plausibility of explanations».
  - WebSearch: «NIST IR 8312 Four Principles of Explainable Artificial Intelligence».

### 5.11 `xaied` — XAI in education, open learner models, explainable recommendations, teachers, trust; gap search (owner: lit-xaied; batch 1)
- **Purpose:**
  - **1.4:** `tab:xaied-approaches`; the gap statement; RQ-01, RQ-03, RQ-11; trust calibration;
  - **2.2:** audience rules; the open learner model;
  - **3.1:** the open learner model as a prompt for reflection; the teacher in the loop;
  - **Вступ** A7.
  - Claims C5, C6, C10; Delphi P1, P3, P7; the novelty N2 base (`khosravi2022`).
- **Target:** 11 (must 10).
- **Reserves for the XAI/XAIED floor:** `bull2020`, `clancey2021`, `putnam2019`, `farrow2023`, `lu2024`.
- **Inclusion:**
  - explanations of AI decisions in educational systems (ITS, recommenders, learning analytics, LLM tutors);
  - open learner models;
  - studies with school-age learners or teachers, preferred.
- **Exclusion:** general learning-analytics dashboards without explanations of model decisions.

| Key | Candidate | ID (origin) | Mentioned in | Pri. | Use | Confirm while reading |
|---|---|---|---|---|---|---|
| `khosravi2022` | Khosravi H. et al. 2022 «Explainable artificial intelligence in education», *Computers and Education: Artificial Intelligence* | 10.1016/j.caeai.2022.100074 (seed) | F A7, N2; S intro, s1-4, s2-2; X RQ-01, § 17; P | must | Вступ, 1.4, 2.2 | The snapshot is a cookie banner: check whether the journal is open access and re-fetch (§ 2.3). The XAI-ED framework's dimensions, exactly, with page. Check the parsing of the second author's surname (Crossref «Shum»). |
| `conati2018` | Conati C., Porayska-Pomsta K., Mavrikis M. 2018 «AI in education needs interpretable machine learning: lessons from open learner modelling» | arXiv 1807.00154 (seed; WHI 2018 workshop) | P | must | 1.4 | Non-PR |
| `conati2021` | Conati C. et al. 2021 «Toward personalized XAI: a case study in intelligent tutoring systems», *Artificial Intelligence* | 10.1016/j.artint.2021.103503 (O; lookup) | F A7; S s1-4; X RQ-03 | must | 1.4, 2.2 | Which user characteristics moderated the effects of explanations. The sample (not grades 7–9), so do not generalise. |
| `bull2016` | Bull S., Kay J. 2016 «SMILI☺: a framework for interfaces to learning data in open learner models, learning analytics and related fields», *IJAIED* | 10.1007/s40593-015-0090-8 (lookup) | S s1-4, s2-2, s3-1 (`cand:bullkay2016`); T K7; M M-P3 | must | 1.4, 2.2, 3.1 | The framework's dimensions and the purposes of an open learner model (reflection, planning), with page. |
| `bull2010` | Bull S., Kay J. 2010 «Open learner models» (chapter in an edited volume on ITS) | 10.1007/978-3-642-14363-2_15 (lookup) | X § 1.2, RQ-01; M | must | 1.4, 2.2 | The definition of an open learner model used in xai-design § 1.2. A chapter, so non-PR. |
| `barria-pineda2021` | Barria-Pineda J. … 2021 «Explainable recommendations in a personalized programming practice system», AIED 2021 (LNCS) | 10.1007/978-3-030-78292-4_6 (lookup) | S s1-4 (`cand:barriapineda2021`); P | must | 1.4 | What is explained, to whom (course level), what was measured |
| `ooge2022` | Ooge J. … 2022 «Explaining recommendations in e-learning: effects on adolescents' trust», IUI | 10.1145/3490099.3511140 (lookup) | S s1-4; P | must | 1.4 (adolescents, trust) | The age group, the setting and the trust result, exactly |
| `abdi2020` | Abdi S. … 2020 «Complementing educational recommender systems with open learner models», LAK | 10.1145/3375462.3375520 (lookup) | S s1-4; P | must | 1.4 | — |
| `holstein2019` | Holstein K., McLaren B. M., Aleven V. 2019 «Co-designing a real-time classroom orchestration tool to support teacher–AI complementarity», *Journal of Learning Analytics* | 10.18608/jla.2019.62.3 (lookup) | S s1-4; X RQ-11; M M-P5 | must | 1.4, 3.1 | The notion of teacher–AI complementarity, with page. |
| `swamy2023` | Swamy V., Du S., Marras M., Käser T. 2023 «Trusting the explainers: teacher validation of explainable artificial intelligence for course design», LAK 2023 | 10.1145/3576050.3576147 (lookup); arXiv 2212.08955 = seed `swamy2022` | P (seed) | must (replaces `swamy2022`) | 1.4 (teacher-facing explanations; disagreement between explainers) | That the VoR matches; then retire the seed (§ 7). |
| `zhang2020` | Zhang Y., Liao Q. V., Bellamy R. K. E. 2020 «Effect of confidence and explanation on accuracy and trust calibration in AI-assisted decision making» | — (not checked) | N (trust calibration; the reason the LLM's «confidence» is hidden from pupils) | should (or `bull2020`) | 1.4, 2.2 | Existence and venue; its findings on displayed confidence |
| `bull2020` | Bull S. 2020 «There are open learner models about!», *IEEE TLT* | 10.1109/tlt.2020.2978473 (lookup) | X § 1.2; M § 9 | reserve | 1.4 | — |
| `clancey2021` | Clancey W. J., Hoffman R. R. 2021 «Methods and standards for research on explainable artificial intelligence: lessons from intelligent tutoring systems», *Applied AI Letters* | 10.1002/ail2.53 (O; lookup) | O | reserve | 1.4 | — |
| `putnam2019` | Putnam V., Conati C. 2019 «Exploring the need for explainable artificial intelligence (XAI) in intelligent tutoring systems (ITS)» (CEUR workshop) | — (lookup: CEUR record, no DOI) | O | reserve | 1.4 | Non-PR (workshop) |
| `farrow2023` | Farrow R. 2023 «The possibilities and limits of explicable artificial intelligence (XAI) in education: a socio-technical perspective», *Learning, Media and Technology* | 10.1080/17439884.2023.2185630 (lookup) | N | reserve | 1.4 (critical view) | — |
| `lu2024` | Lu Y. … 2024 «Design and evaluation of trustworthy knowledge tracing model for intelligent tutoring system», *IEEE TLT* | 10.1109/tlt.2024.3403135 (O; lookup) | O | reserve | 1.2, 1.4 | — |
| `lee2004` | Lee J. D., See K. A. 2004 «Trust in automation: designing for appropriate reliance» | — (not checked) | N | reserve | 1.4 (trust calibration, general) | It is not an XAI source: it does not count toward the XAI floor. |

- **L-GAP: the logged gap search.** It is required by framing A7 and the `sections.yaml` s1-4 forbidden phrase «досліджень немає».
  - **Question:** which published studies explain the adaptive decisions of an ITS, a recommender or an LLM tutor (mastery estimate, task choice, error diagnosis, tutor reply) to school-age learners or their teachers in informatics or programming?
  - **Searches:**
    - OpenAlex queries, run separately and each logged:
      - «explainable intelligent tutoring system programming secondary school»;
      - «explanations learner model K-12 computer science»;
      - «open learner model programming high school»;
      - «explainable recommendation middle school programming»;
      - «LLM tutor explanations students programming school»;
      - «transparent adaptive learning system informatics»;
    - Consensus and SciSpace with the same question;
    - Wiley («explainable AI education school»);
    - alphaXiv for preprints.
  - **Record** the date and the exact strings.
  - **Screening:**
    - title and abstract first, then full text;
    - inclusion: (i) the system makes adaptive decisions; (ii) it explains them to learners or teachers; (iii) the learners are school-age, or they are their teachers; (iv) the content is informatics or programming;
    - exclusion codes per record: E1 no explanations of decisions, E2 not school-age, E3 not informatics, E4 not an adaptive system, E5 no full text.
  - **Output:**
    - `materials/searches/<date>-gap.md`: the protocol and the counts identified → deduplicated → screened → full-text → included;
    - `materials/data/gap/screening.csv`: one row per record (title, year, source, decision, code);
    - the count of screened records for the macro `\nGapSources` (`gen_macros.py`; the main session fixes the name).
  - **Wording in the thesis:** «у проаналізованих \nGapSources джерелах (пошук від <дата>, протокол — додаток \ref{app:artefacts}) не виявлено …». Never «досліджень немає».
  - **Bib rule:** included studies that are cited go to `xaied` or `llm-cs`. Screened-but-uncited records stay only in the CSV, because check 2 forbids unused bib entries.
- **Search strings:**
  - OpenAlex (`--cluster xaied`):
    - `--query "explainable artificial intelligence education" --filter from_publication_date:2019-01-01`
    - `--query "open learner model explanation"`
    - `--query "explainable recommendation students"`
    - `--query "explainable knowledge tracing"`
    - `--query "teachers explainable AI learning analytics trust"`
    - `--query "adolescents explanations recommendations trust"`
  - Consensus: «Do explanations of adaptive learning system decisions affect students' trust or learning?»
  - SciSpace: «explainable AI K-12 education year:2019-2026».
  - Wiley: «explainable artificial intelligence education» (*BJET*, *JCAL*, *Applied AI Letters*).

### 5.12 `pedagogy` — feedback, scaffolding, cognitive load, alignment, school programming pedagogy, AI literacy (owner: lit-ped; batch 2, with `hattie2007`, `shute2008`, `long2020` first because 1.4 needs them)
- **Purpose:**
  - **1.4:** feedback theory as the bridge between explanations and formative feedback;
  - **2.2:** feedback roles feed up / feed back / feed forward (xai-design § 3);
  - **3.1**, all of it: lesson-methodology M-P1..M-P8, `tab:lesson-flow`, `fig:explanation-learning-cycle`.
  - Claim C10; Delphi P6.
- **Target:** 7 (must 6). Add the reserve `ng2021` if the recency ratio needs it.
- **Inclusion:** classic and review sources on feedback, scaffolding, cognitive load and alignment; school programming pedagogy (PRIMM, Use–Modify–Create); K-12 AI-literacy frameworks.
- **Exclusion:** higher-education-only course design papers, unless they define a principle the thesis applies, and then say so.

| Key | Candidate | ID (origin) | Mentioned in | Pri. | Use | Confirm while reading |
|---|---|---|---|---|---|---|
| `hattie2007` | Hattie J., Timperley H. 2007 «The power of feedback», *Review of Educational Research* | 10.3102/003465430298487 (lookup) | S s1-4, s3-1; X § 3, § 17; T K7; M M-P7 | must | 1.4, 2.2, 3.1 | The three feedback questions (feed up, feed back, feed forward) and the four levels, with page. |
| `shute2008` | Shute V. J. 2008 «Focus on formative feedback», *Review of Educational Research* | 10.3102/0034654307313795 (lookup) | S s1-4, s3-1; X § 17; M M-P7 | must | 1.4, 3.1 | The guidelines the thesis uses (specificity, timing, elaboration), with page. |
| `sweller1988` | Sweller J. 1988 «Cognitive load during problem solving: effects on learning», *Cognitive Science* | 10.1207/s15516709cog1202_4 (lookup) | S s3-1; M M-P6 | must | 3.1 | — |
| `wood1976` | Wood D., Bruner J. S., Ross G. 1976 «The role of tutoring in problem solving», *J. Child Psychology and Psychiatry* | 10.1111/j.1469-7610.1976.tb00381.x (lookup) | S s3-1; M M-P6 | must | 3.1 | The definition of scaffolding and its functions, with page. |
| `biggs1996` | Biggs J. 1996 «Enhancing teaching through constructive alignment», *Higher Education* | 10.1007/bf00138871 (lookup) | S s3-1; M M-P1 | must | 3.1 | The definition, with page. The context is higher education, so the transfer to school is the author's application. |
| `long2020` | Long D., Magerko B. 2020 «What is AI literacy? Competencies and design considerations», CHI | 10.1145/3313831.3376727 (lookup) | M M-P4, § 9 | must | 1.4, 3.1 (C10) | Which numbered competencies support «explanations as AI-literacy objects», with page. |
| `black1998` | Black P., Wiliam D. 1998 «Assessment and classroom learning», *Assessment in Education* | 10.1080/0969595980050102 (lookup) | M M-P7, § 9 | should (or `sentance2019`) | 3.1 | — |
| `sentance2019` | Sentance, Waite & Kallia 2019, PRIMM (lookup found the SIGCSE 2019 paper «Teachers' experiences of using PRIMM to teach programming in school») | 10.1145/3287324.3287477 (lookup, addendum) | M § 9 | should (alternative) | 3.1 (predict–run–investigate–modify–make; school setting) | Which PRIMM publication the methodology means |
| `ng2021` | Ng D. T. K. … 2021 «Conceptualizing AI literacy: an exploratory review», *CAEAI* | 10.1016/j.caeai.2021.100041 (lookup) | N | reserve (recent) | 1.4, 3.1 | — |
| `touretzky2019` | Touretzky D. et al. 2019 «Envisioning AI for K-12: what should every child know about AI?», AAAI | 10.1609/aaai.v33i01.33019795 (lookup) | M § 9 | reserve | 3.1 | — |
| `miao2024` (or `unesco2024` if the title page names no personal authors) | UNESCO 2024 «AI competency framework for students» (G gives the authors as Miao F., Shiohira K.) | 10.54675/jkjb9835 (old draft; Crossref lookup: the record lists no authors) | M § 9; G | reserve (recent; non-PR) | 3.1 | the personal authors on the title page |
| `lister2004` | Lister R. … 2004 «A multi-national study of reading and tracing skills in novice programmers», ITiCSE-WGR (*SIGCSE Bulletin*) | 10.1145/1041624.1041673 (lookup, addendum) | M § 9 | reserve | 3.1 (reading and tracing before writing) | — |
| `wing2006` | Wing J. M. 2006 «Computational thinking», *CACM* (per G) | — (G gives a DOI; not checked) | G | reserve | 3.1 | — |
| `chi1989` | Chi et al. 1989 «Self-explanations: how students study and use examples in learning to solve problems», *Cognitive Science* | 10.1016/0364-0213(89)90002-5 (lookup, addendum) | M § 9 | reserve | 3.1 | — |
| `atkinson2000` | Atkinson et al. 2000 «Learning from examples: instructional principles from the worked examples research», *Review of Educational Research* | 10.2307/1170661 (lookup, addendum) | M § 9 | reserve | 3.1 | — |
| `lee2011` | Lee et al. 2011 (Use–Modify–Create) | — (lookup rejected) | M § 9 | reserve | 3.1 | locate it |
| `kalyuga2003` | Kalyuga et al. 2003 «The expertise reversal effect» | — (lookup rejected: a 2009 chapter) | M § 9 | reserve | 3.1 | locate it |
| `sweller1998` | Sweller, van Merriënboer & Paas 1998 «Cognitive architecture and instructional design» | — (lookup rejected) | M § 9 | reserve | 3.1 | locate it |
| `biggs2011` | Biggs & Tang 2011, «Teaching for quality learning at university» (book) | — | M § 9 | reserve | 3.1 | the latest edition (REG-53) |
| `collins1989` | Collins A., Brown J. S., Newman S. E. 1989 «Cognitive apprenticeship…» (chapter) | — (lookup found only a 2018 reprint) | L (indirect); P | reserve | 3.1 | the original chapter and its volume |
| `vygotsky1978` | Vygotsky L. S. 1978 «Mind in society» | — (not checked) | P | reserve | 3.1 (zone of proximal development) | edition |
| `cast2018` | CAST 2018, Universal Design for Learning Guidelines | — | M § 9 | reserve | 3.1 (inclusion) | version |

- **Search strings:**
  - OpenAlex (`--cluster pedagogy`):
    - `--query "PRIMM programming school"`
    - `--query "Use-Modify-Create computational thinking"`
    - `--query "AI literacy K-12 framework" --filter from_publication_date:2019-01-01`
    - `--query "worked examples programming novices"`
    - `--query "formative feedback review"`
  - Consensus:
    - «What competencies make up AI literacy for school students?»
    - «Effects of feedback on learning: meta-analyses»
  - WebSearch:
    - «UNESCO AI competency framework for students 2024»
    - «CAST UDL guidelines version»

  Ukrainian methodology sources belong to `ua-sci`.

### 5.13 `delphi` — Delphi method, consensus and stability, reporting, statistics; LLMs as participants and raters; LLM-Delphi (owner: lit-delphi; batch 3)
- **Purpose:**
  - **3.2:** theory; why the panel is simulated; panel; criteria; anti-bias measures; `tab:delphi-criteria`;
  - **3.3:** interpretation; `tab:limitations` with threats T1, T3, T4, T6 (delphi-protocol § 14.1); the CREDES reporting check (§ 15.2);
  - **Вступ:** the method item and the novelty N3 bases;
  - `app:delphi`.
  - Claim C11.
  - The agent reports whether the N3 bases (`dalkey1963`, `junger2017`, `bertolotti2025`, `barrett2025`) are verified. The main session then keeps the «дістали подальшого розвитку» wording or switches to the «обґрунтовано» fallback (framing § 3.8).
- **Target:** 19 (must 19), plus `scheibe1975` if 3.2 attributes the 15 % stability threshold to it.
- **Inclusion:**
  - methodological Delphi sources (consensus, stability, reporting);
  - the original statistics papers;
  - peer-reviewed or preprint work on LLMs as simulated participants, on LLM raters' biases and on LLM-run Delphi procedures.
- **Exclusion:** individual Delphi applications without methodological content; LLM-agent papers without a participant-simulation or rating component.

| Key | Candidate | ID (origin) | Mentioned in | Pri. | Use | Confirm while reading |
|---|---|---|---|---|---|---|
| `dalkey1963` | Dalkey N., Helmer O. 1963 «An experimental application of the Delphi method to the use of experts», *Management Science* | 10.1287/mnsc.9.3.458 (lookup) | F N3; S s3-2; D § 16.1; P | must | 3.2, Вступ | The method's defining features, with page. |
| `linstone1975` | Linstone H. A., Turoff M. (eds.) 1975 «The Delphi method: techniques and applications» (book) | — (not checked) | S s3-2; D § 16.1 | must | 3.2 | The publisher. Whether a later edition exists (REG-53). A book, so non-PR. |
| `okoli2004` | Okoli C., Pawlowski S. D. 2004 «The Delphi method as a research tool: an example, design considerations and applications», *Information & Management* | 10.1016/j.im.2003.11.002 (seed) | S s3-2; D § 16.1 | must | 3.2 | The stored PDF is an AAM (Concordia repository), so use section locators unless the VoR is read. |
| `hsu2007` | Hsu C.-C., Sandford B. A. 2007 «The Delphi technique: making sense of consensus», *Practical Assessment, Research & Evaluation* | 10.7275/pdz9-th90 (lookup) | S s3-2; D § 16.1 | must | 3.2 | The consensus criteria discussed, with page. |
| `vondergracht2012` | von der Gracht H. A. 2012 «Consensus measurement in Delphi studies…», *Technological Forecasting and Social Change* 79(8):1525–1536 | 10.1016/j.techfore.2012.04.013 (spec; lookup) | S s3-2, s3-3; D § 16.1 | must | 3.2, 3.3 | The consensus measures (IQR, percentage agreement) and the stability measures, with page. |
| `diamond2014` | Diamond I. R. … 2014 «Defining consensus: a systematic review recommends methodologic criteria for reporting of Delphi studies», *J. Clinical Epidemiology* | 10.1016/j.jclinepi.2013.12.002 (lookup) | S s3-2, s3-3; D § 16.1 | must | 3.2, 3.3 | The reported distribution of consensus definitions, with exact figures and page. |
| `junger2017` | Jünger S., Payne S. A., Brine J., Radbruch L., Brearley S. G. 2017 «Guidance on Conducting and REporting DElphi Studies (CREDES) in palliative care…», *Palliative Medicine* 31(8):684–706 | 10.1177/0269216317690685 (spec; lookup) | F N3; S s3-2, s3-3; D § 15.2, § 16.2 | must | 3.2, 3.3 | The CREDES items as a list with page, used for the reporting check before 3.3 is final. |
| `kendall1939` | Kendall M. G., Babington Smith B. 1939 «The problem of m rankings», *Annals of Mathematical Statistics* | 10.1214/aoms/1177732186 (lookup) | D § 16.3 | must | 3.2 (W) | The definition of W and its χ² relation |
| `cohen1968` | Cohen J. 1968 «Weighted kappa: nominal scale agreement provision for scaled disagreement or partial credit», *Psychological Bulletin* | 10.1037/h0026256 (lookup) | D § 16.3 | must | 3.2 (test–retest κ_w) | — |
| `argyle2023` | Argyle, Busby, Fulda, Gubler, Rytting & Wingate 2023 «Out of one, many: using language models to simulate human samples», *Political Analysis* | 10.1017/pan.2023.2 (spec; lookup: *Political Analysis*); arXiv 2209.06899 (spec) | S s3-2; D § 16.4 | must | 3.2 | «silicon samples» and «algorithmic fidelity», with page. Cite the journal version. |
| `aher2023` | Aher, Arriaga & Kalai 2023 «Using large language models to simulate multiple humans and replicate human subject studies» (ICML 2023) | — (no DOI expected for PMLR; Crossref lookup rejected) | S s3-2; D § 16.4 | must | 3.2 | The PMLR record (volume, pages) |
| `dillion2023` | Dillion et al. 2023 «Can AI language models replace human participants?», *Trends in Cognitive Sciences* | 10.1016/j.tics.2023.04.008 (lookup) | S s3-2, s3-3; D § 16.4 | must | 3.2, 3.3 | The argument and its caveats, with page. |
| `wang2025` | Wang, Morgenstern & Dickerson 2025 «Large language models that replace human participants can harmfully misportray and flatten identity groups», *Nature Machine Intelligence* | 10.1038/s42256-025-00986-z (lookup); arXiv 2402.01908 (spec) | D § 14.1 T4, § 16.4 | must (threats table) | 3.3 | Cite the journal version. |
| `panickssery2024` | Panickssery, Bowman & Feng 2024 «LLM evaluators recognize and favor their own generations» | arXiv 2404.13076 (spec; lookup) | S s3-2, s3-3; D § 14.1 T3, § 16.5 | must | 3.2, 3.3 | Find the published version (§ 2.2). |
| `sharma2024` (the year follows the version cited: `sharma2023` if arXiv) | Sharma et al. «Towards understanding sycophancy in language models» | arXiv 2310.13548 (spec; lookup); published version not checked | D § 14.1 T1, § 16.5 | must (threats table) | 3.3 | the published version |
| `zheng2023` | Zheng et al. 2023 «Judging LLM-as-a-judge with MT-Bench and Chatbot Arena» | — (not checked) | S s3-2; D § 16.5 | must | 3.2 | Which judge biases are documented, with page. |
| `sclar2024` (the year follows the version cited) | Sclar et al. «Quantifying language models' sensitivity to spurious features in prompt design…» | — (not checked) | D § 14.1 T6, § 16.5 | must (threats table) | 3.3 | the published version |
| `bertolotti2025` | Bertolotti & Mari 2025 «An LLM-based Delphi study to predict GenAI evolution» | arXiv 2502.21092 (spec; lookup) | F N3; S s3-2 (`cand:arxiv2502.21092`); D § 16.6 | must | 3.2, Вступ (N3) | The limitations the authors name. arXiv, so non-PR. |
| `barrett2025` | Barrett, Fox, Krook, Mondal, Mylius & Tlaie 2025 «Assessing confidence in frontier AI safety cases» | arXiv 2502.05791 (spec; lookup) | F N3; S s3-2 (`cand:arxiv2502.05791`); D § 16.6 | must | 3.2, Вступ (N3) | How the LLM-only Delphi is implemented. arXiv, so non-PR. |
| `scheibe1975` | Scheibe M., Skutsch M., Schofer J. 1975 «Experiments in Delphi methodology» (chapter IV.C in Linstone & Turoff) | — (lookup: a chapter record without year) | D § 16.1 (the expected anchor of the 15 % stability threshold; not read) | conditional must | 3.2 | **Whether 15 % is stated, in what sense, and on which page.** If not, the thesis presents the threshold as the protocol's pre-registered choice without a source. |
| `siegel1988` | Siegel S., Castellan N. J. 1988 «Nonparametric statistics for the behavioral sciences» (book) | — (not checked) | D § 16.3 | reserve | 3.2 | The edition; W with the ties correction |
| `schmidt1997` | Schmidt R. C. 1997 «Managing Delphi surveys using nonparametric statistical techniques», *Decision Sciences* | 10.1111/j.1540-5915.1997.tb01330.x (lookup) | D § 16.3 | reserve | 3.2 | The interpretation of W in Delphi studies |
| `feinstein1990` | Feinstein A. R., Cicchetti D. V. 1990 «High agreement but low kappa: I. The problems of two paradoxes», *J. Clinical Epidemiology* | 10.1016/0895-4356(90)90158-l (lookup) | D § 16.3 | reserve | 3.3 | — |
| `hyndman1996` | Hyndman R. J., Fan Y. 1996 «Sample quantiles in statistical packages», *The American Statistician* | 10.1080/00031305.1996.10473566 (lookup) | D § 16.3 | reserve | app:delphi (IQR, type 7) | — |
| `nobrega2025` | Nóbrega et al. 2025 «AI-Delphi: emulating personas toward machine–machine collaboration», *AI* 6(11):294 | 10.3390/ai6110294 (spec; lookup) | D § 16.6 | reserve | 3.2 | The validation limits the authors state |
| `lorenz2026` | Lorenz & Fritz 2026 «Scalable Delphi: large language models for structured risk estimation» | arXiv 2602.08889 (spec; lookup) | D § 16.6 | reserve | 3.2 | — |

- **Search strings:**
  - OpenAlex (`--cluster delphi`):
    - `--query "Delphi method consensus definition"`
    - `--query "Delphi stability between rounds"`
    - `--query "Delphi reporting guideline"`
    - `--query "large language models simulate survey respondents" --filter from_publication_date:2022-01-01`
    - `--query "LLM as a judge bias"`
    - `--query "Delphi large language model agents" --filter from_publication_date:2024-01-01`
    - `--query "Kendall coefficient of concordance Delphi"`
  - PubMed: «Delphi technique consensus definition systematic review»; «Delphi studies reporting guidance».
  - alphaXiv: «LLM-based Delphi study», «silicon samples language models», «sycophancy language models», «prompt formatting sensitivity», «LLM evaluators self-preference».
  - Consensus: «Can large language models replace human participants in surveys or expert panels?»
  - Wiley: «Delphi nonparametric statistics» (*Decision Sciences*).

---

## 6. Per-section coverage

Counts were computed by script from `sections.yaml` on 2026-11-27. «Req.» is the number of `required_keys` and «gap» is `max(0, min − req.)`. Keys are the frozen keys of § 5; the placeholder mapping is in § 7. The chapter conclusions and the ВИСНОВКИ cite nothing new (`min_unique_cites: 0`).

| Section | Min | Req. | Gap | Clusters | Must-have (from `required_keys`) | Added to close the gap or needed by the section's content |
|---|---|---|---|---|---|---|
| intro | 12 | 9 | 3 | self, norm-ua, xaied, xai-core, reg-intl, llm-cs, its-sm, ua-sci | `kharchenko2026`, `kharchenko2026b`, `kmu898-2020`, `mon-letter-2026`, `law4742`, `khosravi2022`, `turpin2023`, `euaiact2024`, `bastani2025` | `kasneci2023` (A1); `vanlehn2011` or `kulik2016` (A2); `jacovi2020` (A3); `conati2021` (A7); `unesco2023` (A5); ≥ 1 `ua-sci` work (REG-20); `kdpu-ai2026` (AI paragraph) |
| s1-1 | 14 | 14 | 0 | norm-ua, self, age-novice, ua-sci | `kmu898-2020`, `top1430-2026`, `mon-letter-2026`, `ryvkind2023`, `zavadskyi2023`, `morze2023`, `bondarenko2023`, `hromko2023`, `pasichnyk2023`, `kharchenko2026`, `kharchenko2026b`, `qian2017`, `sorva2013`, `duboulay1986` | `steinberg2005` (age 12–15, required by the content bullet); a Ukrainian age-psychology or methodology source (`ua-sci`); ≥ 1 school-age misconception study |
| s1-2 | 12 | 11 | 1 | its-sm, llm-cs | `vanlehn2011`, `kulik2016`, `corbett1995`, `pelanek2017`, `khajah2016`, `baker2008`, `kazemitabaar2024`, `liffiton2023`, `denny2024`, `prather2023`, `bastani2025` | `pelanek2016` (Elo) and `piech2015` (DKT) for `tab:learner-models`; `kasneci2023`; `nwana1990` (reserve, `fig:its-architecture`) |
| s1-3 | 15 | 12 | 3 | xai-core | `doshi-velez2017`, `lipton2018`, `miller2019`, `wachter2018`, `rudin2019`, `barredoarrieta2020`, `jacovi2020`, `turpin2023`, `liao2020`, `lim2009`, `phillips2021`, `hoffman2023` | `lipton1990`, `nauta2023`, `madsen2024`; reserves `agarwal2024`, `lanham2023`, `guidotti2018`, `lim2009a` |
| s1-4 | 16 | 15 | 1 | xaied, pedagogy, reg-intl, norm-ua (+ L-GAP) | `khosravi2022`, `bull2016`, `conati2021`, `barria-pineda2021`, `ooge2022`, `abdi2020`, `holstein2019`, `hattie2007`, `shute2008`, `euaiact2024`, `gdpr2016`, `unesco2023`, `kmu1556r2020`, `zakon2297`, `mon-letter-2026` | `swamy2023`, `conati2018`, `bull2010`, `long2020`, `zhang2020` (trust calibration); the gap statement from L-GAP |
| s2-1 | 6 | 7 | 0 | norm-ua, self, age-novice, methods | `kmu898-2020`, `mon-letter-2026`, `kharchenko2026`, `kharchenko2026b`, `keuning2018`, `qian2017`, `hevner2004` | the D-K5 evidence and the D-RS sources cited in the summary of the error catalogue |
| s2-2 | 8 | 7 | 1 | xai-core, xaied, pedagogy | `liao2020`, `lim2009`, `miller2019`, `khosravi2022`, `phillips2021`, `jacovi2020`, `bull2016` | `hattie2007` (feedback roles), `conati2021` (audience), `wachter2018`, `rudin2019` |
| s2-3 | 7 | 6 | 1 | its-sm, age-novice, xai-core | `corbett1995`, `pelanek2017`, `baker2008`, `wachter2018`, `doignon1999`, `keuning2018` | D-RS detector sources (`qian2017`, `kohn2019`, `altadmri2015`, `becker2019`, `denny2012`); `khajah2016` (BKT limitations); `beck2013` (R-3) |
| s2-4 | 6 | 5 | 1 | llm-cs, xai-core, its-sm | `liffiton2023`, `kazemitabaar2024`, `bastani2025`, `turpin2023`, `denny2024` | `greshake2023` (and `owasp2025`); `aleven2016` (hint ladder); `jacovi2020` |
| s2-5 | 3 | 0 | 3 | software | — | the three documentation entries of § 5.8 |
| s2-6 | 3 | 2 | 1 | methods, its-sm | `pelanek2017`, `corbett1995` | `kaser2024` |
| s3-1 | 10 | 10 | 0 | pedagogy, norm-ua, self, xaied, ua-sci, llm-cs | `mon-letter-2026`, `kmu898-2020`, `kharchenko2026`, `kharchenko2026b`, `hattie2007`, `shute2008`, `sweller1988`, `wood1976`, `biggs1996`, `bull2016` | `long2020` (C10), `holstein2019` (M-P5), `black1998` or `sentance2019`, a Ukrainian methodology source, `kazemitabaar2024` / `liffiton2023` (lesson-methodology § 3.5) |
| s3-2 | 12 | 14 | 0 | delphi | `dalkey1963`, `linstone1975`, `okoli2004`, `hsu2007`, `vondergracht2012`, `diamond2014`, `junger2017`, `argyle2023`, `aher2023`, `dillion2023`, `zheng2023`, `panickssery2024`, `bertolotti2025`, `barrett2025` | `kendall1939`, `cohen1968`; `scheibe1975` (conditional) |
| s3-3 | 6 | 5 | 1 | delphi | `vondergracht2012`, `diamond2014`, `panickssery2024`, `dillion2023`, `junger2017` | `sharma2024`, `wang2025`, `sclar2024` (`tab:limitations`, T1, T4, T6) |

- **Appendices.** They may cite too; their citations count for check 2:
  - `app:errors`: the D-RS sources;
  - `app:curriculum`: the D-K5 sources, with `panko1998` and `taipalus2018` only if used;
  - `app:delphi`: `hyndman1996`, if the IQR type is stated.

---

## 7. Key maps (for the main session and Track S)

### 7.1 `sections.yaml` placeholders that change
The main session owns `sections.yaml` and applies this map. Placeholders not listed keep their name without the prefix (e.g. `cand:khosravi2022` → `khosravi2022`).

| Placeholder | Frozen key | Why |
|---|---|---|
| `stored:ds898` | `kmu898-2020` | `ds898` violates the key regex (no 4-digit year) |
| `stored:mp-rivkind`, `stored:mp-zavadskyi`, `stored:mp-morze`, `stored:mp-bondarenko`, `stored:mp-hromko`, `stored:mp-pasichnyk` | `ryvkind2023`, `zavadskyi2023`, `morze2023`, `bondarenko2023`, `hromko2023`, `pasichnyk2023` | regex; first-author convention. Provisional until the title pages are read (§ 5.2). |
| `stored:top1430-2026`, `stored:mon-letter-2026`, `stored:law4742` | unchanged | valid keys |
| (new) KDPU AI policy | `kdpu-ai2026` | not yet in `sections.yaml`; cited in the Вступ AI paragraph and `app:ai-use` |
| `cand:doshivelez2017` | `doshi-velez2017` | the existing seed key |
| `cand:arrieta2020` | `barredoarrieta2020` | first-author convention (compound surname). If Crossref gives the family as «Arrieta», keep `arrieta2020`. |
| `cand:limdey2009` | `lim2009` | first-author convention; the CHI 2009 paper would be `lim2009a` |
| `cand:phillips2021nist` | `phillips2021` | regex (no letters after the year except one a/b) |
| `cand:hoffman2018` | `hoffman2023` | the published, peer-reviewed version (§ 5.10); keep `hoffman2018` only if the preprint is preferred |
| `cand:bullkay2016` | `bull2016` | first-author convention |
| `cand:barriapineda2021` | `barria-pineda2021` | `ascii_family` keeps the hyphen |
| `cand:unesco2023` | `unesco2023` | the title page names no personal author (checked 2026-11-29 by lit-norm; Crossref lists none, OpenAlex lists Miao F., Holmes W.) |
| `cand:arxiv2502.21092` | `bertolotti2025` | regex |
| `cand:arxiv2502.05791` | `barrett2025` | regex |
| `cand:euaiact2024`, `cand:gdpr2016`, `cand:kmu1556r2020`, `cand:zakon2297` | unchanged | valid keys for documents without a personal author |

### 7.2 Content placeholders in `Project/content/curriculum.json` (for WP2b; software-spec V-C-12)

| Placeholder (WP2a) | Frozen key | Note |
|---|---|---|
| `cand:qian-lehman-2017` | `qian2017` | — |
| `cand:du-boulay-1986` | `duboulay1986` | — |
| `cand:becker-et-al-2019` | `becker2019` | — |
| `cand:denny-luxton-reilly-tempero-2014` | `denny2012` | The lookup shows ITiCSE **2012**. The year in xai-design § 6.3 and in the `misconceptions.py` comments should be corrected by their owners. |
| `cand:kohn-2019` | `kohn2019` | also the candidate Python-specific source for M-IND-01 |
| `cand:altadmri-brown-2015` | `altadmri2015` | Java data; state it in `app:errors` |
| `cand:keuning-jeuring-heeren-2018` | `keuning2018` | — |

WP2b must use only keys whose sources passed gate G-2. The D-RS table (§ 5.5) says which rule each key supports and on which page.

### 7.3 Seeds (Task 2.5) → home clusters (main session, batch 0)

| Seed key | Home cluster | Action |
|---|---|---|
| `kharchenko2026`, `kharchenko2026b` | `self` | set `cluster`; fill the notes |
| `doshi-velez2017`, `miller2019`, `rudin2019` | `xai-core` | set `cluster`. `miller2019`: obtain the VoR or switch to arXiv (§ 2.2). `rudin2019`: section locators or the VoR. |
| `khosravi2022`, `conati2018` | `xaied` | set `cluster`; re-fetch `khosravi2022` (cookie-banner snapshot) |
| `swamy2022` | `xaied` | Replace it with `swamy2023` (LAK VoR). Retire the seed once `swamy2023` is verified: it must not stay in any bib, or it would be an unused entry. |
| `corbett1995` | `its-sm` | set `cluster`; full text on the access list |
| `okoli2004` | `delphi` | set `cluster` |

Then regenerate the cluster bibs with `make_bib.py --cluster <c>`. Replace `\addbibresource{bib/seed.bib}` in `main.tex` with the cluster files, and delete `seed.bib`. A key in two bib files would be a duplicate.

---

## 8. Batching and schedule

**Writing order** (master plan, Track W): 1.3 and 1.4 first; then 1.1 and 1.2; Ch. 2 as features land (G2); 3.1 and 3.2 from the specs; 3.3 after the Delphi; the Вступ, анотації and висновки last.

| Batch | Agents (parallel) | Why now | First deliverable (before anything else) | Unblocks |
|---|---|---|---|---|
| 0 (main) | main session (+ a sonnet/high reader for A, B) | housekeeping that every cluster needs | seed re-clustering; key map in `sections.yaml`; notes template; `self` notes; D11 indexing check | all |
| 1 | lit-novice, lit-its, lit-xai, lit-xaied | Code depends on them (WP2b/WP5b citekeys; BKT assumptions behind WP3). The first section to be written is 1.3. | lit-novice: **D-RS** table with verified keys. lit-its: notes on `corbett1995`, `baker2008`, `pelanek2017` answering A-BKT-1..5 and C-3. lit-xai: definitions (`jacovi2020`, `lipton2018`, `doshi-velez2017`, `miller2019`, `wachter2018`). lit-xaied: `khosravi2022` framework, then L-GAP. | WP2b/WP5b (stage S5); 1.3; 2.2; 2.3 |
| 2 | lit-norm, lit-ped, lit-llm | 1.4 needs the norms and the feedback theory; 1.1 needs the curriculum records and `ua-sci` | lit-norm: records for the stored documents and the 1.4 norms (`kmu1556r2020`, `zakon2297`, `euaiact2024`, `gdpr2016`, `unesco2023`). lit-ped: `hattie2007`, `shute2008`, `long2020`. lit-llm: `bastani2025`, `liffiton2023`, `kazemitabaar2024`. | 1.4; 1.1; 1.2; 2.4; 3.1 |
| 3 | lit-delphi | R1 packets carry no citations (delphi-protocol T5). 3.2 can be written from the protocol once the sources are read, and 3.3 comes after the rounds. | the N3 bases (`dalkey1963`, `junger2017`, `bertolotti2025`, `barrett2025`) and the CREDES item list | 3.2, 3.3, the Вступ novelty wording |

- **Concurrency.** Batches 1 and 2 may be merged if the main session can supervise seven agents. OpenAlex then becomes the bottleneck (HTTP 429 seen on 2026-11-27), so agents must spread searches over Consensus, SciSpace, alphaXiv, Crossref and WebSearch.
- **Batch 2 starts** as soon as any batch-1 agent finishes its search phase. Reading can overlap.

---

## 9. Quality gates

### 9.1 Per cluster (run by the agent, checked by the main session before `\addbibresource`)
- **G-1. Verification.** `python scripts/lit/verify_bib.py --key <all cluster keys> --report-dir docs/logs/verify_bib/<cluster>` exits 0.
- **G-2. Notes.** Every key's `notes.md`:
  - has the § 3.1 header (Прочитано, версія, Обмеження);
  - has at least one claim row with a locator and a verbatim quote, or «—» for abstract-only rows, which must be flagged;
  - answers every «confirm while reading» item from its table row.

  A must source read only as an abstract is reported, and the section owner decides on an alternative.
- **G-3. Bib.** `make_bib.py --cluster <cluster>` output builds without biber warnings for these keys (main session build).
- **G-4. Traceability of selection.** Every stored source traces to a logged search or to a spec mention (§ 5 «Mentioned in»). Rejections and drops are logged with reasons.
- **G-5. Independent second check.**
  - `paper-review-system:reference-auditor` (sonnet/high) runs `verify_references_batch` on `my_thesis/bib/<cluster>.bib`;
  - a haiku/low agent re-checks a 20 % sample of notes rows: the quote is present at the stated locator in the stored file.
- **G-6. Cluster report** in `docs/state/<agent>.md`:
  - counts: stored / verified / read in full / abstract-only / PR / 2021–2026 / Ukrainian / XAI;
  - the access-request list;
  - drops with reasons;
  - deviations from this plan (new keys, changed keys).

### 9.2 Global (main session, before Phase 4 «submittable v1»)
- Every `required_keys` entry of `sections.yaml` resolves to a key with `verified: true` and passing notes. Thesis check 2 also requires no unused entries and no duplicate keys, DOIs or titles across the cluster bibs.
- The counting script (§ 1) reports the totals and ratios against § 0.2. A shortfall is reported to the user; it is never padded with sources that no section needs.
- FP-22 is resolved by the D11 check, or remains in force.
- The D-RS keys used in `Project/content/curriculum.json` pass `scripts/tests/test_content_citekeys.py`.
- The reference auditor has passed every cluster bib.

---

## 10. Open issues and actions for the main session

1. **Key map.** Apply § 7.1 to `sections.yaml`. Give § 7.2 to WP2b. Re-cluster the seeds per § 7.3, and replace `seed.bib` in `main.tex`.
2. **Notes template.** Add the header lines and the ID column (§ 3.1) to `NOTES_TEMPLATE` in `scripts/lit/add_source.py` (owner main or lit-scripts), and convert the 10 seed notes.
3. **Versions.** `miller2019` (submitted preprint attached to the VoR record), `rudin2019` and `okoli2004` (AAMs): locator policy per § 2.2. `swamy2022` is replaced by `swamy2023`.
4. **`khosravi2022`.** The snapshot is a cookie banner. Check its OA status and re-fetch.
5. **Corbett & Anderson year.** Keep `corbett1995` (Crossref, vol. 4). The specs' «1994» is aligned when they are next edited, and the thesis text follows the bibliography.
6. **Denny et al.** The year is 2012, not 2014 (§ 7.2). Inform the owners of xai-design § 6.3 and `misconceptions.py`.
7. **«баєсівське» vs «байєсівське».** The glossary recommends «баєсівське». The claims ledger (C1, via `scripts/spec/make_claims.py`) uses «байєсівське». Add «баєс» to the pupil-text stem list P-3 (xai-design § 9.2, `explain.py`) next to «байєс».
8. **LLM vs ВММ.** The glossary recommends «LLM», with justification. Confirm.
9. **Q-12 multi-citation form.** `kpi-thesis-dstu.cbx` renders «[1–3, 7]» with commas, and the built PDF shows «[1–3]». Page-specific citations of several sources go in separate brackets (style guide § 6). Confirm, or ask the supervisor.
10. **REG-20 cluster `ua-sci`.** It is a new requirement, not in the master plan's Track L. Approve its target of ≥ 5.
11. **Unverified planning claims.**
    - «Omnibus 2026/1744»: the old draft identifies it as Regulation (EU) 2026/1744, «Digital Omnibus on AI». It is now row `euomnibus2026`; lit-norm checks EUR-Lex and it is cited only if found.
    - «Oreopoulos & Low 2026»: the old draft identifies it as the working paper «One click away…». It is now row `oreopoulos2026`. Crossref returned 404 for its DOI, so verify it on the publisher's pages.
12. **Totals.** The planned total of 112 is above the 90–110 band. Trim reserves at the end; check 2 already removes unused entries.
13. **Counting script.** Proposal: `scripts/lit/lit_stats.py`, to compute § 1 and § 0.2 from `meta.json` with an override list.
14. **Gap macro.** `\nGapSources` (name owned by `gen_macros.py`). The gap protocol is referenced from `app:artefacts`.
15. **M-IND-01.** It needs a Python-specific source. If none is verified, Track S decides whether the rule stays with only the curricular error class.
16. **Old-draft list.** The «re-verified» old-draft list of Track L is reconciled in Appendix A.2: each of its 50 entries is mapped to a key or dropped with a reason. None of its identifiers counts as verified.

---

## Appendix A. Harvest reconciliation

### A.1 What was harvested (2026-11-27)
- **`[cand: …]` mentions** in `docs/specs/*.md` (`docs/specs/delphi/` has none) and the master plan's Track L list: 203 pieces.
  - A mechanical pass matched each first surname against § 5 (scratch script).
  - Every piece is covered except «Lister et al. 2004», which has since been added as `lister2004` (§ 5.12).
- **`sections.yaml` `required_keys`:** 72 keys, all present in § 5 (§ 7 maps the renamed ones).
- **The OpenAlex seed log (O)** and the 2026-11-27 metadata log (`materials/searches/2026-11-27-spec-literature-metadata.md`).
- **The supervisor's library (L)**, for orientation (A.3).
- **The old draft's reference list (G)**, 50 entries (A.2).
- **Search tasks rather than titles:** plain-language guidance (A-TXT-1, § 5.5), the gap search (L-GAP, § 5.11), Ukrainian scholarly literature (§ 5.4), recent school-age misconception studies (§ 5.5).

### A.2 Old-draft reference list (G), in the draft's order

All entries are unverified; a key here means «candidate in § 5».

| # | G entry (short) | Disposition |
|---|---|---|
| 1 | Holmes, Bialik, Fadel 2019 (AIED book) | `holmes2019` (llm-cs, reserve) |
| 2 | розпорядження КМУ № 1556-р | `kmu1556r2020` (must) |
| 3 | постанова КМУ № 898 (ДС) | `kmu898-2020` (must). Check G's title wording against zakon.rada. |
| 4 | Bloom 1984 | `bloom1984` (its-sm, reserve) |
| 5 | VanLehn 2011 | `vanlehn2011` (must) |
| 6 | Corbett & Anderson (G: 1994) | `corbett1995` (must; year per Crossref) |
| 7 | Piech et al. 2015 | `piech2015` (must) |
| 8 | Kasneci et al. 2023 | `kasneci2023` (must) |
| 9 | Miao & Holmes 2023 (UNESCO) | `unesco2023` (must) |
| 10 | Закон № 2297-VI | `zakon2297` (must) |
| 11 | GDPR | `gdpr2016` (must) |
| 12 | AI Act | `euaiact2024` (must) |
| 13 | МОН, рекомендації щодо ШІ в ЗЗСО (лист від 29.09.2025) | `mon-ai2025` (should) |
| 14 | Закон № 463-IX | `zakon463-2020` (reserve) |
| 15 | Закон № 2145-VIII | `zakon2145-2017` (reserve) |
| 16 | Типова програма, наказ № 1120 (2024) | dropped: superseded by № 1430 (`top1430-2026`) |
| 17 | Ривкінд та ін., модельна програма | `ryvkind2023` (must). G confirms the first author. |
| 18 | Морзе та ін., модельна програма (наказ № 1090) | `morze2023` (must) |
| 19 | розпорядження КМУ № 167-р | `kmu167r2021` (reserve) |
| 20 | лист МОН 2026/2027 | `mon-letter-2026` (must) |
| 21 | Wing 2006 | `wing2006` (pedagogy, reserve) |
| 22 | Piaget & Inhelder 1969 | `piaget1969` (age-novice, reserve) |
| 23 | Steinberg 2005 | `steinberg2005` (must) |
| 24 | Vygotsky 1978 | `vygotsky1978` (pedagogy, reserve) |
| 25 | Ryan & Deci 2000 | dropped: motivation is not studied, and citing it invites a motivation claim |
| 26 | Qian & Lehman 2017 | `qian2017` (must) |
| 27 | Sweller 1988 | `sweller1988` (must) |
| 28 | Морзе 2003 (методика) | `morze2004` / `morze2003` (ua-sci, should; year to confirm) |
| 29 | Woolf 2009 | `woolf2009` (its-sm, reserve) |
| 30 | Anderson et al. 1995 | `anderson1995` (its-sm, reserve) |
| 31 | Brusilovsky & Millán 2007 | `brusilovsky2007` (its-sm, reserve) |
| 32 | Crow et al. 2018 | `crow2018` (its-sm, should) |
| 33 | Hattie & Timperley 2007 | `hattie2007` (must) |
| 34 | Shute 2008 | `shute2008` (must) |
| 35 | Kulik & Fletcher 2016 | `kulik2016` (must) |
| 36 | Vaswani et al. 2017 | dropped: the transformer architecture is not discussed |
| 37 | Ouyang et al. 2022 | dropped: LLM training is not discussed |
| 38 | Ji et al. 2023 | `ji2023` (llm-cs, reserve) |
| 39 | Bastani et al. 2025 | `bastani2025` (must) |
| 40 | Oreopoulos & Low 2026 | `oreopoulos2026` (llm-cs, should) |
| 41 | Abdelrahman et al. 2023 | `abdelrahman2023` (its-sm, should) |
| 42 | Doignon & Falmagne 1999 | `doignon1999` (must) |
| 43–46 | Khanmigo, Code.org, Всеукраїнська школа онлайн, Moodle (websites) | dropped: the approved framing has no platform comparison |
| 47 | Цивільний кодекс України | dropped: no planned statement |
| 48 | Regulation (EU) 2026/1744 (Digital Omnibus on AI) | `euomnibus2026` (reg-intl, should, conditional) |
| 49 | Miao & Shiohira 2024 (UNESCO) | `miao2024` (pedagogy, reserve) |
| 50 | Holmes et al. 2022 (ethics of AI in education) | `holmes2022` (reg-intl, should) |

### A.3 The supervisor's course library (L)
- **Given rows:**
  - Bernstein et al. 2025 and Lee et al. 2025 (`llm-cs`, reserve);
  - Морзе 2004, Спірін 2008, Гришко (`ua-sci`);
  - Sorva 2012 (`age-novice`, reserve);
  - Collins, Brown & Newman 1989 (`pedagogy`, reserve).
- **Biggs (HEA document, year not printed):** not used; the journal article `biggs1996` is cited instead.
- **Dropped:** these focus on higher education or software-engineering teaching, outside grades 7–9.
  - curricula and bodies of knowledge: CS2023, CC2020, SE2014, SWEBOK;
  - GenAI in university courses: Chung 2026, Grewe et al. 2026, Nathaniel et al. 2025, Nizamudeen et al. 2024, Mak et al. 2026, Ali et al. 2025, Alshammari 2025, Perkins et al. 2024, Crompton & Burke 2023;
  - peer instruction: Crouch & Mazur 2001, Porter et al. 2011;
  - Sorva 2010;
  - the agile and software-engineering teaching papers.
- **Never cited:** the course's own unpublished working terms (`lesson-methodology.md`, conventions).

