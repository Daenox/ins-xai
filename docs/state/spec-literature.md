# State: spec-literature (Phase 1 remainder) — DONE (2026-11-27)

Actor: spec-literature (planning agent; Opus, max effort). Started 2026-11-27. Resumed after a usage-limit reset
(coordinator message, 2026-11-27).

## Task as given
Write three specs that the section writers and literature agents will follow:
- A. `docs/specs/literature-plan.md` — clusters (purpose, target count, inclusion/exclusion, consolidated
  deduplicated candidate list harvested from ALL specs with where each was mentioned, search strings per tool,
  priority, suggested agent model/effort), per-section coverage table (section id -> min unique cites ->
  clusters -> must-have candidates), per-source workflow (search log -> add_source -> oa_download ->
  verify_bib -> notes.md claim/page/quote -> make_bib per cluster file my_thesis/bib/<cluster>.bib), file
  ownership per cluster, paywall rule, batching proposal, quality gate.
- B. `docs/specs/glossary.md` — Ukrainian terminology + English equivalents + short definitions; preferred
  terms / terms to avoid; abbreviation policy (ІНС, ШІ, XAI, LLM vs ВММ — recommend one, justify).
- C. `docs/specs/style-guide.md` — writing rules (register, quotes, apostrophe, dashes, decimal comma,
  numbers/units, abbreviations, citations per D3/REG, own publications A/B + self-reuse statement, labelling
  simulated evidence, forbidden phrases with alternatives, refs to appendices/figures/tables, TeX conventions
  from my_thesis/kdpu-master.sty, paragraph claims -> notes.md mapping).
Rules: no git writes; no invented bibliographic details (all entries `[cand]`); docs prose in English, terms in
Ukrainian; AI-use log line at the end (scripts/logs/ai_log.py).

## Status
- [x] Read inputs: CLAUDE.md, decisions.md (D1–D20), thesis-framing.md, sections.yaml, master plan (Track L,
      structure table, agents table, checks 1–17), xai-design.md (§§1.2, 2, 3, 4.3, 4.8, 6.3, 7.7, 7.9, 11, 12, 14,
      17), delphi-protocol.md (§14, §16), claims-ledger.md (all), topic-criteria.md (K1–K7, §7), curriculum-survey.md,
      scripts/lit/* usage, 10 seeds (meta + empty notes), materials/searches/*, supervisor library
      (bibliography-apa.md, docs/research/ai-in-cs-education.md refs, ukrainian-context refs),
      regulation-requirements REG-04/05/07/51–62/69, Q-11..Q-13, kdpu-master.sty, main.tex biblatex config,
      kpi-thesis-dstu.cbx/.bbx, Мінтій template dash/cite usage.
- [x] Harvested [cand: …] across specs (scratch: scratchpad/cand_brackets.txt; regenerate with the grep in
      "Findings" if the scratchpad was cleared).
- [x] Spot-check existence of key candidates (OpenAlex/Crossref/arXiv) — 2026-11-27; raw TSV in scratchpad
      (lookup_out.tsv, lookup_cr.tsv; script lookup.py / crossref_lookup.py). OpenAlex hit 429 after ~100 queries
      (shared rate limit); the rest done via Crossref. Results will be the plan's appendix (metadata check only).
- [x] Advisor call before writing (advice: persist lookup evidence in repo; freeze keys per add_source regex;
      code-dependent sources in batch 1; coverage from script; counting rules; version policy; notes mechanism
      `% src: key#ID` + ID column; check rendered citation forms; FP IDs only + alternatives; no thresholds in glossary).
- [x] Lookup evidence saved: `materials/searches/2026-11-27-spec-literature-metadata.md` (119 rows + addendum of 7
      methodology-note candidates via Crossref).
- [x] Checked new repo state: lesson-methodology.md (new pedagogy candidates: PRIMM sentance2019, Lee 2011 UMC,
      Lister 2004, Chi 1989, Atkinson 2000, Kalyuga 2003, Sweller 1998, Biggs & Tang 2011, CAST 2018 UDL, UNESCO 2024,
      Lee 2025 CHI); Project/content/curriculum.json uses placeholders cand:qian-lehman-2017, cand:du-boulay-1986,
      cand:becker-et-al-2019, cand:denny-luxton-reilly-tempero-2014, cand:kohn-2019, cand:altadmri-brown-2015,
      cand:keuning-jeuring-heeren-2018 (WP2b replaces them; software-spec V-C-12, test_content_citekeys).
      sections.yaml own keys already aligned by main (f63de9f).
- [x] Rendered citation forms (built PDF p. 11): `\cite{k}` → [2]; `\cite[с.~3]{k}` → [3, с. 3]; 3 keys → [1–3];
      appendices → А/Б; `\eqref` → (1.1.). KDPU AI policy dated 31.08.2026 → key kdpu-ai2026.
- [x] Write literature-plan.md (in parts: header+rules → clusters one by one → coverage → keys → batches → gate)
  - [x] Part 1 written (§0 summary, §1 counting, §2 rules, §3 workflow + notes format, §4 ownership); file ends with
        marker `<!-- CLUSTERS-BELOW -->` — append each cluster by replacing the marker (marker kept at the end).
        Law 4742-IX adopted 18.12.2025 (recent).
  - [x] §5.1 self, 5.2 norm-ua, 5.3 reg-intl, 5.4 ua-sci written
  - [x] §5.5 age-novice (target raised to 11: 9 must + ≥2 recent school-age; summary table §0.1 fixed: age-novice 11, total 112, recency ≈44 %), 5.6 its-sm, 5.7 methods, 5.8 software
        (Pyodide v0.26.4, flask>=3.0, Python 3.14; software keys provisional by year) written
  - [x] §5.9 llm-cs, 5.10 xai-core, 5.11 xaied (+L-GAP), 5.12 pedagogy, 5.13 delphi written
  - [x] §6 coverage table, §7 key map (+WP2b content map, seeds), §8 batching, §9 gates, §10 open issues written;
        §0 summary fixed (age-novice 11, total 112, must 103; recency ≈44 %). Consistency script: must counts match,
        no key in two clusters, all 164 keys pass common.KEY_RE. **literature-plan.md DONE (draft v1).**
- [x] Write glossary.md — DONE (draft v1): §1 abbreviation policy (LLM recommended, reasons), §1.3 перелік list,
      §2–§8 term tables (UA | EN | working definition | avoid | source key), §9 curriculum, §10 system names,
      §11 avoid list (incl. вірний→правильний, рішення→розв’язок), §12 open decisions (баєс, LLM, AI Act label,
      provisional renderings, identifier families).
- [x] Write style-guide.md — DONE (draft v1; §0 checklist … §14 open questions). Conventions decided (from the Мінтій KDPU template + project checks): тире `~–`
      (Unicode en dash, nbsp before), ranges «7–9» unspaced; quotes «…» outer „…“ inner (Unicode, no `<<>>`);
      apostrophe ’ U+2019; foreign names in Latin with initials («H.~Bicen та H.~Uzunboylu»), «та ін.» for 3+;
      `~\cite[с.~N]{key}`; percent «95\%» without space (KDPU precedent; flag); claims→notes `% src: key#ID`;
      writers never edit notes.md (plan §3.1 fixed). Fixed glossary «тест-ретест».
- [x] AI-use log line → docs/logs/ai-use/spec-literature.jsonl (2026-11-27T14:04Z; review pending)
- [x] Table structure check of the three specs: 0 bad rows (scratch tablecheck.py)
- [x] Advisor call #2 (before done) → blocking fixes requested; IN PROGRESS:
  - [x] status-in-Ukraine tables after §5.2 and §5.3 tables; old-draft rows added (norm-ua, reg-intl, its-sm,
        llm-cs, pedagogy, age-novice, ua-sci year note); A-TXT-1 strings; lister2004; batch-1 notes line; §10 items
        11/16; Appendix A (A.1 harvest, A.2 old-draft 50-entry disposition, A.3 supervisor library) — DONE
  - [x] style guide: `\,–\,` row (between named items) + reword "never ` -- `"
  - [x] harvest completeness: OLD DRAFT reference list (materials/legacy/draft-accepted.txt l. 228–278, ~50 entries)
        → disposition appendix + new rows: norm-ua mon-ai2025 (лист МОН 29.09.2025 № 1/20386-25, AI guidance), zakon463,
        zakon2145, kmu167r2021; reg-intl euomnibus2026 (Reg. (EU) 2026/1744 Digital Omnibus on AI, per old draft),
        holmes2022 (IJAIED ethics, Crossref OK); its-sm crow2018, abdelrahman2023 (Crossref OK), anderson1995,
        woolf2009, brusilovsky2007, bloom1984; llm-cs oreopoulos2026 = «One Click Away: AI Tutoring with Khanmigo…»
        EdWorkingPaper 26-1551 / NBER 35620, DOI 10.26300/kner-hv33 (Crossref 404), ji2023; pedagogy unesco2024 →
        miao2024 (DOI 10.54675/jkjb9835 OK, no authors in Crossref); morze2004 year 2003 (old draft) vs 2004 (library);
        A-TXT-1 plain-language search strings (age-novice); docs/specs/delphi/ has no [cand]. Search log addendum 2 written.
  - [x] cross-file key consistency check (§6, §7, glossary, style guide vs §5)
  - [x] batch-1 notes-format line; copy lookup scripts to scripts/lit/ + update log tool line
  - [x] mark DONE; final report ≤300 words via SubagentHandback

## Findings / decisions (costly to rediscover)
- Harvest command: `grep -n -o -E "\[cand[^]]*\]" docs/specs/*.md docs/plans/2026-11-26-master-plan.md`;
  sections.yaml `required_keys` hold `cand:` placeholders per section; xai-design §17 and delphi-protocol §16 are
  the consolidated candidate lists of those specs; claims-ledger names only literature *areas* (no keys).
- Seeds (verified meta, EMPTY notes.md): conati2018 (arXiv 1807.00154), corbett1995 (UMUAI 4(4):253–278, DOI
  10.1007/BF01099821; specs say "1994" — reconcile: Crossref says 1995, vol. 4 is 1994/95), doshi-velez2017
  (arXiv), kharchenko2026 (= A, Educational Dimension, DOI 10.31812/ed.1061), kharchenko2026b (= B, Discover
  Education 5:59, DOI 10.1007/s44217-025-01079-0; Crossref year 2025), khosravi2022 (CAEAI, DOI
  10.1016/j.caeai.2022.100074; no OA PDF, snapshot is a cookie banner), miller2019 (AIJ, PDF = arXiv preprint),
  okoli2004, rudin2019 (PDF = arXiv accepted version), swamy2022 (arXiv; LAK 2023 version exists).
  sections.yaml placeholders own:kharchenko2026ed / own:kharchenko2026de map to keys kharchenko2026 / kharchenko2026b.
- Spec-delphi already recorded Crossref metadata (not yet stored as sources): von der Gracht 2012 TFSC
  79(8):1525–1536 doi:10.1016/j.techfore.2012.04.013; Jünger et al. 2017 Palliative Medicine 31(8):684–706
  doi:10.1177/0269216317690685; Argyle 2023 arXiv 2209.06899 (DOI 10.1017/pan.2023.2, journal to confirm);
  Wang, Morgenstern & Dickerson arXiv 2402.01908; Panickssery 2024 arXiv 2404.13076; Sharma 2023 arXiv
  2310.13548; Bertolotti & Mari 2025 arXiv 2502.21092; Barrett et al. 2025 arXiv 2502.05791; Nóbrega et al. 2025
  AI 6(11):294 doi:10.3390/ai6110294; Lorenz & Fritz 2026 arXiv 2602.08889.
- OpenAlex seed search hits worth adding as candidates: Clancey & Hoffman 2021 (Applied AI Letters,
  10.1002/ail2.53); Putnam & Conati 2019 (CEUR); Conati et al. 2021 "Toward personalized XAI" (AIJ,
  10.1016/j.artint.2021.103503) — this is the spec's "Conati et al. 2021"; Lu et al. 2024 trustworthy KT (IEEE TLT).
- Supervisor library candidates (reference only, cite only after own verification): Bernstein et al. 2025 (Koli
  Calling '25, harms of GenAI in computing education, arXiv 2510.04443, DOI 10.1145/3769994.3770036); Lee et al.
  2025 (CHI '25, 10.1145/3706598.3713778); Nathaniel et al. 2025 (CAEAI 9:100460, single-group n=25); Prather et
  al. 2024 "The widening gap" (ICER, cited only indirectly there); Biggs (constructive alignment; HEA doc, year not
  printed); Морзе 2004 «Методика навчання інформатики. Ч. 1» (за ред. Жалдака); Спірін 2008 (дис.); Гришко Л. В.
  (дис., основи програмування); Sorva 2012 (dissertation, Aalto, OA); Sorva 2010 (Koli); Collins, Brown & Newman
  1989 (cognitive apprenticeship, indirect there); Perkins et al. 2024 (AI Assessment Scale, indirect there);
  CS2023 Version Gamma; Chung 2026 (arXiv 2601.17024); Grewe et al. 2026 (CSEDU); Mak et al. 2026 (arXiv
  2511.15768). Lessons from that library: several misattributions were found there — always verify against the
  full text.
- Citation rendering: kpi-thesis-dstu.cbx = numeric-comp, multicitedelim ", " → «[1–3, 7]»; autolang=other in the
  bbx, so write page postnotes explicitly as `\cite[с.~387]{key}` (non-numeric postnote → printed as is, always
  «с.»), as the skeleton (s1-1.tex) and the Мінтій template do. Avoid page-specific multi-cites in one bracket.
- Мінтій template conventions: тире = `~--` (non-breaking space + en dash), range between named items =
  `\,--\,` (TPACK\,--\,CoI); numeric ranges `7--9` / Unicode «7–9» unspaced; `~\cite`, `рис.~\ref{}`. Plan check 6
  flags `---`, straight `"`, `(~`, space before `\cite`, decimal points, `%` spacing, mixed apostrophes.
- kdpu-master.sty: icomma (decimal comma in math `$0,95$`), csquotes, babel ukrainian, captions «Рис. 1.2.» below,
  «Таблиця 1.2.» right + bold centred title above, `\tablecontinued{n}`, equations «(3.1.)», `pythoncode` env
  (piton; «Лістинг 2.1.»; label lst:), `\stub{}`, appendices via `\appendixsection{}` + `\label{app:…}`,
  `\chapterconclusions`, `\structchapter{}`; table text 12 pt; empty cells «–».
- Terminology decisions to propose: «баєсівське» (framing, task) vs «байєсівське» (claims ledger) → recommend
  «баєсівське»; flag ledger for the main session. Recommend LLM (not ВММ): used in approved framing, claims ledger,
  Delphi allowed wordings and FP regexes. «вірний» must never mean "correct" (→ «правильний»), because
  «вірність» = faithfulness.
- Regulation: REG-51 «[12, с. 387]»; REG-54 quotes «…», omissions «<…>», every quote cited; REG-55 alphabetical,
  Cyrillic first (D3); REG-57 ДСТУ patterns; Q-12 multi-cite form unspecified.

- Lookup discrepancies to carry into the plan: Denny, Luxton-Reilly & Tempero "All syntax errors are not equal" is
  ITiCSE **2012** (10.1145/2325296.2325318), not 2014 as in xai-design; Arrieta et al. online 2019 / vol. 58 2020;
  Steinberg TiCS online 2004 / 9(2) 2005; Collins, Brown & Newman 1989 only found as a 2018 Routledge reprint;
  Hevner 2004 OpenAlex DOI is an ACM DL pseudo-DOI (10.5555/…) — get the JSTOR/MISQ record; Hoffman 2018 is arXiv,
  published version Hoffman et al. 2023 Frontiers in Computer Science 10.3389/fcomp.2023.1096257; Swamy LAK 2023 =
  10.1145/3576050.3576147; Lim & Dey 2009 = UbiComp (10.1145/1620545.1620576), the CHI 2009 "why/why not" paper is
  Lim, Dey & Avrahami (10.1145/1518701.1519023); Scheibe et al. 1975 = chapter IV.C of Linstone & Turoff; Wang et al.
  = Nature Machine Intelligence 2025 (10.1038/s42256-025-00986-z); Argyle 2023 = Political Analysis
  (10.1017/pan.2023.2); Blakemore & Choudhury 2006 not confirmed (Crossref gave a 2018 abstract); Aher 2023 no DOI
  (ICML/PMLR); Oreopoulos & Low 2026 not found; Lehmann et al. = SSRN working paper 2024.
- REG-20 requires «аналізу вітчизняної і зарубіжної наукової літератури» → add a Ukrainian-scholarly cluster
  (ua-sci) with its own target.
- Planned cluster targets (final cited; sum 108): self 2, norm-ua 12, reg-intl 4, ua-sci 6, age-novice 11, its-sm 9,
  llm-cs 9, xai-core 16, xaied 11, pedagogy 7, delphi 16, methods 2, software 3. 72 unique keys are already required
  by sections.yaml (60 cand + 10 stored + 2 own).
- Key mismatches for the main session: sections.yaml cand:doshivelez2017 vs seed key doshi-velez2017;
  own:kharchenko2026ed/de → kharchenko2026/kharchenko2026b; cand:arxiv2502.21092 → bertolotti2025,
  cand:arxiv2502.05791 → barrett2025; cand:hoffman2018 → prefer hoffman2023; swamy2022 (arXiv seed) → swamy2023 (LAK).
- xai-design P-3 pupil-text stems include «байєс»; if «баєс» is adopted, add it to the stem list (software spec).

- FROZEN DESIGN (write exactly this): key regex `^[a-z][a-z0-9-]*\d{4}[a-z]?$` (add_source --key required).
  Clusters/bib files/targets (sum 109): self 2 (main), norm-ua 13 (lit-norm), reg-intl 4 (lit-norm), ua-sci 5
  (lit-ped), age-novice 10 (lit-novice), its-sm 9 (lit-its), methods 2 (lit-its), software 3 (lit-its), llm-cs 8
  (lit-llm), xai-core 16 (lit-xai), xaied 11 (lit-xaied + gap search L-GAP), pedagogy 7 (lit-ped), delphi 19
  (lit-delphi). Batches: 0 = main (seed re-cluster, key map, self notes, A/B indexing check); 1 = lit-novice, lit-its,
  lit-xai, lit-xaied; 2 = lit-norm, lit-ped, lit-llm; 3 = lit-delphi. Key map: ds898→kmu898-2020, mp-*→rivkind2023
  zavadskyi2023 morze2023 bondarenko2023 hromko2023 pasichnyk2023 (provisional), law4742/top1430-2026/
  mon-letter-2026/kmu1556r2020/zakon2297/euaiact2024/gdpr2016 unchanged, kdpu-ai-policy→kdpu-ai2026,
  doshivelez2017→doshi-velez2017, arrieta2020→barredoarrieta2020 (if Crossref family is «Barredo Arrieta»),
  limdey2009→lim2009 (+lim2009a CHI), phillips2021nist→phillips2021, hoffman2018→hoffman2023 (recommended),
  bullkay2016→bull2016, barriapineda2021→barria-pineda2021, unesco2023→miao2023 (if personal authors),
  arxiv2502.21092→bertolotti2025, arxiv2502.05791→barrett2025, swamy2022→swamy2023, denny 2014→denny2012.
  Notes format: header (Прочитано / версія / Обмеження / Використання) + table «ID | Твердження | Сторінка | Цитата»;
  writers put `% src: key#ID` after each cited sentence.

## Next steps
1. Quick existence checks (OpenAlex) for a handful of high-priority candidates lacking any identifier in the specs
   (e.g. Jacovi & Goldberg 2020, Turpin 2023, Liao 2020, Lim & Dey 2009, Phillips 2021 NIST IR 8312, Bull & Kay
   2016, Qian & Lehman 2017, Kazemitabaar 2024, Liffiton 2023, Bastani 2025, Pelánek 2017, Baker 2008). Record
   what was checked in the plan (identifiers only where confirmed).
2. Advisor call, then write the three files (plan first), updating this file after each.

## DONE (2026-11-27)
Final checks passed: tables 0 bad rows (4 files); 182 candidate rows, 186 keys in §5, no duplicates, all keys pass
common.KEY_RE; outside-§5 key tokens only deliberate fallbacks (arrieta2020, hoffman2018, unesco2023) and the retiring
seed swamy2022; harvest pass 203 pieces, 0 missing; scripts/tests/test_spotcheck_metadata.py 7 passed.
Outputs (uncommitted, for the main session): docs/specs/literature-plan.md, docs/specs/glossary.md,
docs/specs/style-guide.md, materials/searches/2026-11-27-spec-literature-metadata.md, scripts/lit/spotcheck_metadata.py,
scripts/tests/test_spotcheck_metadata.py, docs/logs/ai-use/spec-literature.jsonl (2 lines), this state file.
Main-session actions: plan §10 (key map §7, seed re-cluster §7.3, notes template, баєс/байєс, LLM confirm, Q-12,
REG-20 cluster approval, totals trim).
