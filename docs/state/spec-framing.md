# State: spec-framing (Phase 1 spec agent)

Status: **DONE** 2026-11-27 (started 2026-11-26; resumed 2026-11-27 after a usage-limit cut). Not committed (main session).

## Goal (as given)
Produce three decision-ready files for gate G1 (user approves the framing):
- A. `docs/specs/thesis-framing.md` — Вступ components (REG IDs + D2 additions), UA drafts of актуальність outline,
  об'єкт, предмет, мета, завдання (6–8, each → section id + exactly one conclusion item), гіпотеза/робоче припущення,
  методи, наукова новизна (no «уперше»), практичне значення, Публікації (A, B; no indexing claims, D11),
  Особистий внесок (D10), self-reuse statement (Art. 8 п. 6), ШІ paragraph spec (AIP-05..07, generated from log),
  Структура та обсяг (from counters), consistency checks, 2–3 working names for the system, «G1 decisions».
- B. `docs/specs/topic-criteria.md` — criteria K1–K7 (or justified other number) for choosing curriculum content that best
  demonstrates XAI decisions; definition, rationale, 0–3 scale, weights, decision rule; MON 2026/2027 letter 9th-grade line
  «робота з наборами однотипних об'єктів»; HTML/CSS scored honestly; provisional scoring table if curriculum survey ready,
  else TOPIC-TBD.
- C. `my_thesis/specs/sections.yaml` — section budget, 60–70 pp main text, words/page calc in YAML comment, explicit
  rebalancing with top-level `cuts:`; per-section fields (id, title, file, pages, words, min_unique_cites, required_keys,
  labels, forbidden_phrases, reuse_flag, tasks, claims); front matter, conclusions, bibliography, appendices; must parse.

Constraints: no git writes; no Claude attribution; no invented facts/sources ([cand: Author Year — to verify]);
appendices by label (D14); UA thesis wording with «» ’ –/—; PYTHONUTF8=1; AI-use log line at end; do not write
xai-design.md, software-spec.md, traceability.csv, claims-ledger.md, delphi-protocol.md, or LaTeX.

## Inputs read (all done 2026-11-26)
- [x] CLAUDE.md; docs/logs/decisions.md (D1–D14); docs/specs/regulation-requirements.md (REG-01..77, Q-00..22);
  regulation text.md pp. 17–19 (ВСТУП passage, l. 980–1150); docs/specs/ai-policy-requirements.md + AI policy text 6.3–7.6;
  master plan incl. amendments; docs/state/curriculum.md; materials/curriculum/ds898/informatics_app13-14.md;
  materials/curriculum/letter-mon-2026-informatics/text.md; publications/*.pdf (first pages, licences, difficulty passages);
  Project/db.py seed content; common/law.txt Art. 8; materials/legacy/draft-accepted.txt (old Вступ).
- [ ] docs/specs/curriculum-survey.md — NOT present as of 2026-11-27 start; re-check before finishing B.

## Done
- 2026-11-26: inputs read; findings below.
- 2026-11-27: advisor consulted (guidance below, applied).
- 2026-11-27: **A written** — `docs/specs/thesis-framing.md` (§1 changes vs plan; §2 Вступ components table with REG IDs;
  §3 UA drafts 3.1–3.16; §4 consistency checks; §5 names; §6 terms; §7 risks; §8 not decided here; §9 G1 decisions
  G1-1..G1-16, G1-1 = urgent title abbreviation).

- 2026-11-27: curriculum-survey.md appeared (00:46) and was read. Its own K1–K7 labels differ (its K7 «connection to
  web design» = favouritism → NOT adopted; mapping table in topic-criteria § 3.9).
- 2026-11-27: **B written** — `docs/specs/topic-criteria.md`: gates В1–В2; K1–K7 (K6 knock-out only); knock-outs K1≥2,
  K2≥2, K4≥2, K6≥2; S equal + S_xai/S_noK5/S_K6; two stages. Stage 1 (12 Додаток 13 lines): L5 Алгоритми і програми
  18 (pass), L9 ЕТ 15 (out: K6=1), L10 БД 13 (pass), L1 12 (out: K2), L11 Веб 11 (pass; K5=1 from own reviews A/B,
  K4=2 HTML one grade/CSS 3 progs). Stage 2: T-b розгалуження 18, T-c повторення 18, T-d списки 17, T-a змінні 16,
  T-e функції 13, T-f події/ГІ out. Provisional recommendation T-b → T-c → T-d (T-a entry nodes); fallback T-c + T-d.
  Arithmetic re-checked (fixed L4 S_xai 16, L6 S_xai 10); K4 scale tightened (revisited in ≥ half the programmes).
- 2026-11-27: thesis-framing aligned with xai-design.md (RQ-01..RQ-13; F1–F4; E4 validity ≠ faithfulness) and survey.

- 2026-11-27: **C written** — `my_thesis/specs/sections.yaml` (words-per-page calc in header comment incl. the 24.15 pt
  baseline assumption; key_prefixes own/stored/cand + stored_paths; enforcement levels; cuts; tasks; claims_index;
  41 forbidden-phrase entries (FP-01..FP-26 global + section-specific); 3 chapters; 25 section entries (front, main,
  back); 11 appendices with first_ref). Validated with scratch script
  (scratchpad/spec-framing/validate.py): PARSE OK; Σmin 60, Σmax 70; chapters 18–20 / 21–25 / 13–16; words recomputed;
  tasks 1–8 each in ≥ 1 body section and exactly one conclusion item (n = task); C1–C11 covered; every app: label
  referenced, first_ref matches, list order = first-reference order; labels unique; Latin file names; regexes compile.
  Forbidden rules run over the UA drafts of thesis-framing.md: 0 hits; 7 positive controls fire.

- 2026-11-27: AI-use log line appended (docs/logs/ai-use/spec-framing.jsonl, human_review pending).
- 2026-11-27: final advisor review applied:
  - FP-09 now matches noun forms only, at paragraph scope, limited to intro, abstract, 3.2, 3.3, ВР3 and ВИСНОВКИ;
  - `exempt_if_cited` added to FP-02..05, FP-10, FP-15, FP-16; the matching order is stated (cite detected before LaTeX strip);
  - FP-22 scoped to intro, abstracts, app:publications and ВИСНОВКИ; FP-15/16 exempt sec:conclusions;
  - in 3.2 «консенсус експертів» is now warn (Delphi theory); in 3.3 it is error;
  - topic-criteria: scales «frozen at G1 approval» (the K4 clarification is disclosed); Dec-1..4 rename; K4 equal across
    T-a..T-d noted;
  - framing G1-1: the KhAI association is marked as general knowledge, unverified;
  - sections.yaml 3.2/3.3 mention the two Delphi tracks (A: P1–P7, B: P8).
  - Re-validated: PARSE OK, ALL CHECKS PASS, FP-09 controls OK.
- Cross-file check: xai-design.md uses the same labels (sec:1-4, 2-2, 2-3, 2-4, 2-5) and RQ-01..RQ-13.
  delphi-protocol.md P2 = topic criteria ✓, but it says «e.g. RQ-01..RQ-14» (spec-delphi's file; report, don't edit).
  P6 has no source spec yet (delphi-protocol Q1). traceability.csv and claims-ledger.md were not present at the end.

## Open items for the main session (not done by this agent)
1. G1 with the user. G1-1 (title «ХАІ» vs REG-07; faculty extract ≤ 30.11, order ≤ 07.12) is urgent.
2. The topic choice: provisional T-b → T-c → T-d (topic-criteria § 7.1).
3. Reconcile «RQ-01..RQ-14» in delphi-protocol.md with RQ-01..RQ-13 in xai-design.md.
4. P6 (methodology) needs a source spec before Delphi R1.
5. traceability.csv `thesis_labels` must use the sec:/app: labels of sections.yaml.
6. Unverified: every `cand:` source; K5 (PROV); novelty bases N2/N3 (fallback «обґрунтовано»); AI Act framing;
   in-browser SQL feasibility (L10 K6); name uniqueness; the § 3.13 sentence on the supervisor's role; macro names.

## In progress
- (none)

## Next steps (exact)
1. Advisor call (before writing).
2. Write `docs/specs/thesis-framing.md` (design below).
3. Write `docs/specs/topic-criteria.md` (design below; check for curriculum-survey.md first).
4. Compute words with a scratch script (pages × 275 × text_share, round to 10) and write `my_thesis/specs/sections.yaml`;
   validate: `python -c "import yaml; yaml.safe_load(open('my_thesis/specs/sections.yaml', encoding='utf-8'))"` + sums check.
5. AI-use log line (`python scripts/logs/ai_log.py --actor spec-framing --model claude-opus-5-5 --effort max --kind spec ...`).
6. Advisor call (final), mark DONE, SubagentHandback (≤ 300 words).

## Costly findings (verified from files)
### Regulation (text.md pp. 17–19)
- ВСТУП order (p. 17–18): Актуальність теми (MUST) → Мета і завдання (MUST) → об'єкт і предмет («можуть», MAY) →
  Матеріал дослідження (за потреби) → Методи дослідження (за потреби) → Практичне значення одержаних результатів (MUST) →
  апробація/публікації («може») → Структура роботи (MUST, closing: chapters, sources count, appendices count).
- **No «гіпотеза», no «наукова новизна», no «анотація» anywhere in the regulation** (grep). REG-05 / law Art. 8 ч. 2:
  assumptions and unproven statements must be marked → «робоче припущення» is consistent; a hypothesis is not required.
- p. 18: «Формулювання завдань … стають назвами розділів і параграфів» → section titles must echo task wordings.
- p. 19: Висновки «мають містити відповіді на всі завдання»; «обґрунтувати їх достовірність»; recommendations optional.
- p. 18 Практичне значення: «вказують, що це дає (… дидактичний чи виховний ефект тощо)» → must NOT claim measured effects.
- Regulation term is «ПЕРЕЛІК УМОВНИХ СКОРОЧЕНЬ» (not «позначень»). Chapter-conclusion title unspecified (Q-10).
- REG-07 (MUST): no non-generally-accepted abbreviations in the title. тема.txt = «розробка інтелектуальної навчальної
  системи на основі хаі для навчання інформатики учнів 7-9 класів» (all lowercase). «ХАІ» is not a standard UA
  abbreviation (and is widely associated with the Kharkiv Aviation Institute). REG-75: faculty extract to НМВ by 30 Nov,
  rector's order by 07 Dec → flag at G1 as urgent (D4 is the user's decision; do not override).
- Q-02: where "main text" starts is unspecified → define scope = ВСТУП..ВИСНОВКИ inclusive (conservative).
### Law № 4742-IX, Art. 8 (common/law.txt l. 174–196)
- ч. 4: AI-generated object → state it «із зазначенням методики генерування та/або посилання на відповідну комп’ютерну
  програму чи її опис». ч. 5: name other persons who took part (consulting, editing …) with the nature of their
  contribution. ч. 6: reuse of own published results must be stated. (UA legal usage: «частина шоста статті 8».)
### AI policy (materials/regulations/kdpu-ai-policy/text.md l. 205–256)
- 7.1 declare generation/substantial transformation; 7.2 not for spell-check; 7.3 form = Додаток 1; 7.4 fields: name/type
  of AI system, purpose, stage, character of use, other info; 7.5 also state it in the work itself; 6.6 AI not an author;
  6.7 still state other people's contribution.
### Publications (read from publications/*.pdf)
- A: Kharchenko O. Ye., Semerikov S. O. «Teaching web design in secondary schools through HTML and CSS: A systematic
  synthesis of research evidence and pedagogical implications». Educational Dimension, 2026, Vol. 14, pp. 374–388.
  https://doi.org/10.31812/ed.1061. CC BY 4.0. Received 18-07-2025, Accepted 16-01-2026, Published 18-01-2026,
  Version of record 15-06-2026. Eight studies 2007–2023; syntax difficulties in 5 of 8 studies (tag closure, nesting,
  attributes); real-time visual feedback, worked examples, progressive scaffolding as strategies.
- B: Kharchenko O. Ye., Semerikov S. O. «A systematic review of research on teaching web design to secondary school
  students through HTML and CSS». Discover Education, (2026) 5:59. https://doi.org/10.1007/s44217-025-01079-0.
  © The Author(s) 2025, CC BY-NC-ND 4.0 (authors keep copyright; reuse = paraphrase + cite; co-author consent for
  verbatim/adapted tables). PRISMA; nine studies 2007–2024; «nascent state»; mostly vocational schools, 10th grade.
- A and B are HTML/CSS reviews, NOT XAI → «Публікації» must not say they reflect the thesis's main results.
### Curriculum (verified files)
- DS 898 Додаток 14 results relevant to XAI: 6 ІФО 1.3.1-3 («якщо, то», «що треба зробити, щоб» — counterfactual
  template); 9 ІФО 1.3.1-6 (limits of models); 9 ІФО 1.3.2-1 (cause–effect in a ready model); 9 ІФО 2.1.1-2 (ops with
  logical/string data); 2.1.1-3 (nested structures, iteration); 2.1.1-4 (search & sort algorithms); 2.1.2-1 (predict
  effect of changes); 2.1.2-2 (choose test data); 9 ІФО 2.2.2-1 (test data sets); **9 ІФО 2.2.2-2 (distinguishes syntax,
  logic and runtime errors)**; 2.3.2-1 functions; 2.4.3-4/5 spreadsheets; **2.4.3-7/8 hypertext** (HTML/CSS line);
  1.1.3-1 consequences of mass personal-data analysis; 4.1.2-3 data protection. Base knowledge «Веб-ресурси:
  автоматизовані засоби створення і публікації веб-ресурсів; мова гіпертекстової розмітки; ергономічне розміщення»;
  «Бази даних: … автоматизоване створення запитів» (GUI queries, not SQL writing); «Інтернет: … штучний інтелект».
- MON letter 2026/2027 (informatics excerpt): 9th-grade trajectory абстрагування і моделювання → структурування даних →
  алгоритмічне опрацювання → створення цифрового продукту → тестування, оцінювання та вдосконалення; «Основну увагу слід
  приділяти … відповідності моделі поставленій задачі та обґрунтуванню прийнятих рішень»; cross-cutting line «робота з
  наборами однотипних об’єктів» (spreadsheet rows; DB records; list/array elements; ops: відбір за умовою, пошук,
  упорядкування, підсумки); students should «пояснити послідовність дій, перевірити правильність результату»; AI: two
  modes (самостійна робота без ШІ / відкрита й регламентована робота із ШІ), uncontrolled code generation may hinder
  algorithmic thinking; never give personal data to AI systems; teachers pick tools not requiring personal data.
- Hours (curriculum.md, order № 1430): informatics min load 1, 1, 1, 1.5, 1.5 h/week in grades 5–9.
- Model programmes (materials/curriculum/mp-*/notes.md, written by the curriculum agent, page refs inside; survey file
  still absent 2026-11-27): ALL SIX are language-agnostic (none names Python; Hromko p. 34 «не орієнтується на … певну
  мову програмування»). Programming in every grade. **HTML in all six** (Hromko g8 HTML+CSS p. 20; Zavadskyi g9 HTML+CSS+CMS
  pp. 21–22; Morze p. 21 g7 automated tools + p. 42 g9 HTML page (overview table says 8/9); Bondarenko g8 HTML p. 12;
  Pasichnyk g8 HTML+CSS+flexbox pp. 24–27; Rivkind g8 HTML pp. 18–19, no CSS). Data structures g9: Hromko «Структури даних»
  pp. 29–30 (lists/arrays/tuples, search, sums, simple sorting, test data); Zavadskyi g9 «Колекції даних». Hromko g7
  «Основи програмування» includes syntactic/logic/runtime errors. Hours rec 70/70/52.5 (7/8/9).
  → HTML/CSS K4 = 3 (honest); programming lines K4 = 3; others TBD until the survey.
- Grade-7 programming is TEXT-based in all six (checked in text.md 2026-11-27): Hromko l. 870ff «Мови програмування»;
  Rivkind l. 395ff «Консольні проєкти … Розгалуження»; Bondarenko l. 608ff «процедурного програмування … розгалуження,
  повторення»; Pasichnyk l. 887ff «Графічне програмування» = shapes «за допомогою програмного коду», «в обраній мові
  програмування», debugging on test data, peer error hunting; Zavadskyi l. 564 «Поняття про текстову мову програмування»;
  Morze l. 833ff «Мова програмування … розгалужених та циклічних алгоритмів». Lists/arrays: Morze g8 l. 1329ff
  (списки, масиви, кортежі; sums, counts, min/max, sorting); Hromko g9; Zavadskyi g9.

## Advisor guidance (2026-11-27) — applied
- B: TWO-STAGE scoring (Stage 1 = the 12 DS 898 base-knowledge lines like-for-like; Stage 2 = sub-topics inside the
  winning line). K6 = knock-out only (not scored; architecture-neutral wording: browser-based, no server-side execution,
  no build step), plus sensitivity rankings (equal / XAI-weighted / without K5 / with K6). Mark K5 (cand) and K4 (notes,
  not survey) PROVISIONAL; table PROVISIONAL / TOPIC-TBD; main session chooses. Re-check curriculum-survey.md at the end.
- A: name the base of each «дістала подальшого розвитку» item (cand Khosravi 2022 / Liao 2020; Dalkey & Helmer 1963 /
  CREDES Jünger 2017) or fall back to «обґрунтовано»; title risk = first, urgent G1 item and first in handback; ignore
  materials/searches/2026-11-26-self-indexing.md (D11); clause (в) refers to the Delphi protocol's criteria, no numbers.
- C: note the 24.15 pt baseline assumption (REG-32 line-count check on first build must confirm); enforcement levels
  (total warn > 70; chapters warn; sections guide ±1 p.); key-prefix scheme at top; run checks: Σmin 60, Σmax 70, tasks
  1–8 in ≥ 1 section and exactly one ВИСНОВКИ item, C1–C11 covered, each app: label referenced by ≥ 1 section.
- Project seed content: grade-9 Python course: «Основи Python», «Умови», «Цикли», «Списки», «Алгоритми».
### Words per page (measured 2026-11-26)
- PyMuPDF + C:/Windows/Fonts/times.ttf, 14 pt, sample = 56 prose paragraphs (2674 words, 20 762 chars) of
  materials/legacy/draft-accepted.txt: 7.76 chars/word incl. space; mean word+space width 48.06 pt; text width
  170 mm = 481.9 pt → **10.0 words (77.9 chars) per full line**. Word 1.5 spacing for TNR = 1.5 × 1.15 × 14 = 24.15 pt
  ≈ 8.52 mm → 257/8.52 = 30.2 → 30 lines. Gross 300 words/page; paragraph loss −8 % → **275 words per pure-text page**;
  plan = 275 × text_share.

## Design decisions taken (to write into the deliverables)
- 8 tasks, each within ONE chapter, each → one conclusion item:
  T1 1.1 curriculum/age/difficulties; T2 1.2 ITS/learner models/LLM tutors + opacity risks; T3 1.3–1.4 XAI concepts +
  XAI in education + norms → requirements for explanations; T4 2.1 criteria K1–K7 + content choice; T5 2.2–2.4
  explanation model + interpretable learner model/selection/diagnosis + grounded LLM tutor; T6 2.5–2.6 implementation +
  technical validation (tests, synthetic learners); T7 3.1 methodology; T8 3.2–3.3 simulated Delphi + limits.
- Budget (pages min–max; Σmin 60, Σmax 70): Вступ 5–6; 1.1 4; 1.2 3; 1.3 5–6; 1.4 5–6; ВР1 1; 2.1 3–4; 2.2 5–6; 2.3 4;
  2.4 3; 2.5 3–4; 2.6 2–3; ВР2 1; 3.1 5–6; 3.2 4–5; 3.3 3–4; ВР3 1; ВИСНОВКИ 3. Ch1 18–20, Ch2 21–25, Ch3 13–16.
- Cuts: 1.4+1.5 merged; requirements R1–R13 moved to end of 1.4; feedback theory moved 1.1→1.4; E4 detectors merged into
  2.3; Delphi results+discussion+limitations merged (3.3); curriculum tables → app:curriculum; error catalogue →
  app:errors; per-round tables → app:delphi-results; screenshots full-page/appendix; Вступ 5–7 → 5–6.
- Working assumption («робоче припущення», not «гіпотеза»): (а) faithful-by-construction explanations of deterministic
  decisions (tests + synthetic simulation, replay equality); (б) LLM replies referencing absent evidence are rejected or
  marked (tests with mocked replies); (в) proposals reach consensus in the simulated Delphi per pre-registered criteria;
  explicit non-claims (learning outcomes, motivation, trust, real teachers).
- Novelty (3): обґрунтовано критерії вибору змісту; дістала подальшого розвитку модель пояснень (E0–E5 × адресат ×
  джерело × гарантія вірності); дістали подальшого розвитку методичні засади симульованої дельфійської експертизи.
- Names: «Поясни» (recommended), «Чому так?», «Прозорий тьютор»; uniqueness not checked.
- Topic criteria: gates В1 (mandatory 9 ІФО result), В2 (placed in grades 7–9); scored K1 objective checkability of
  performance tasks, K2 rule-diagnosability of typical errors, K3 prerequisite structure & granularity, K4 curriculum
  weight & current MON emphasis, K5 misconception literature, K6 feasibility in in-browser Pyodide/KISS, K7 didactic
  value of explanations (links to 9 ІФО results); knock-outs K1≥2, K2≥2, K6≥2, K4≥2; equal weights primary, XAI-weighted
  (K1,K2,K3,K7 ×2) sensitivity; select top-3 under both + prerequisite coherence. Provisional (K4 TBD): branching 18,
  loops 18, lists/sets of homogeneous objects 17, variables 16, functions 14, binary coding 14, DB 13, spreadsheets 13
  (K6=1 knock-out), HTML/CSS 11 (K5=1 per own reviews), events/GUI 7, models 10, creative products ~4–5, knowledge
  lines ~8–9. Provisional recommendation: розгалуження → повторення → списки (with variables as entry prerequisites).
- Appendices (order by first \ref): app:publications, app:ai-use (both from Вступ), app:curriculum, app:errors,
  app:explanations, app:code, app:artefacts, app:traceability, app:lessons, app:delphi, app:delphi-results.
