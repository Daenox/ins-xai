# Criteria for choosing the curriculum content that demonstrates explainable ITS decisions

> **Decision (2026-11-27, D18):** the user chose the § 7.1 recommendation: T-b «Розгалуження» → T-c «Повторення» → T-d «Опрацювання списків як наборів однотипних об’єктів», with T-a concepts as entry nodes; HTML/CSS = first extension.


- Status: **approved at G1 (D18, 2026-11-27)** (method: G1-10; relabelled 2026-12-01 from «DRAFT for G1»). The scoring tables in § 6–7 are **final per D18**: the topic choice was made (T-b → T-c → T-d, § 7.1). The only values still marked PROV are K5 values without evidence in the stored sources (see the legend and § 7.2); no score was changed by the relabelling.
- Author of the draft: the spec-framing agent (claude-opus-5-5, effort max), 2026-11-27.
- Role in the thesis:
  - task T4 and section 2.1 (`sec:2-1`);
  - novelty item N1 («обґрунтовано критерії…», `thesis-framing.md` § 3.8);
  - claim C9;
  - **simulated Delphi proposal P2** (the panel rates the criteria, the rule and the choice; `delphi-protocol.md` writes the items).
- Inputs:
  - `docs/specs/curriculum-survey.md` (facts, 2026-11-27);
  - `materials/curriculum/*` (stored documents);
  - `publications/*.pdf` (A, B);
  - `docs/specs/xai-design.md` (decisions E0–E5);
  - the master plan.
- Labels:
  - `[cand: Author Year — to verify]`: an unverified candidate source;
  - **stored**: a document in the repository;
  - **PROV**: a provisional value that must be re-checked before 2.1 is written. (relabelled 2026-12-01: it stays on the K5 values for which the stored sources give no evidence.)
  - **VER**: a K5 value that was PROV because it rested on candidate sources and was re-checked on 2026-12-01 against the stored and verified sources (`materials/sources/<key>/`; the evidence table «D-K5» in `docs/state/lit-novice.md`). The value itself is unchanged.

## 1. What the criteria are for

The thesis demonstrates explainable decisions of an intelligent tutoring system (ITS). The decisions that must be explained come from `xai-design.md`, in the master-plan numbering E0–E5:

| System decision (named Dec-n here so they are not confused with project decisions D1–D14) | Explanation | What the content must allow |
|---|---|---|
| Dec-1 mastery estimate (BKT over the attempts log) | E1 «чому вважаю, що ти (не) опанував X», E3 «що зробити, щоб опанувати» | many short attempts with an objective correct/incorrect outcome |
| Dec-2 next-task selection (prerequisite graph + mastery) | E2 «чому це завдання, а не інше» | an explicit prerequisite order between concepts |
| Dec-3 error diagnosis (rule detectors) | E4 «чому розв’язок неправильний» | typical errors that deterministic rules can detect and name, with sources |
| Dec-4 tutor reply (LLM, grounded) | E5 «чому тьютор так відповів» | an evidence packet from Dec-1 to Dec-3 |
| — global | E0 «як працює система» | (content-independent) |

The question these criteria answer is therefore **not** "what is most important in informatics 7–9". It is: **which content lets the ITS make decisions that can be explained faithfully, usefully and in a curriculum-relevant way, and can be built and checked in the project's architecture**. A line that scores low here is not judged less valuable for teaching.

## 2. Eligibility gates (pass/fail, applied before scoring)

| Gate | Condition | Evidence |
|---|---|---|
| В1 обов’язковість | The content is a base-knowledge group of Додаток 13 of the State standard, and its performance tasks can be linked to at least one 7–9 outcome «9 ІФО x.y.z» of Додаток 14 | stored: `ds898/informatics_app13-14.md` |
| В2 вікова доречність | At least one MON-approved model programme places the content in grades 7–9, so it is intended for ages 12–15. The tasks used must not exceed what the Standard and the programmes expect for those grades. | `curriculum-survey.md` § 4–6 |

Age appropriateness is a **gate**, not a score. All 7–9 curriculum content is by definition intended for this age, so as a score it would not discriminate. What remains age-dependent is how explanations are worded for students; `xai-design.md` (student view) handles that.

## 3. Criteria K1–K7

Seven criteria. **K6 is used only as a knock-out threshold and is not added to the score** (see K6 below). Every criterion uses a 0–3 scale.

**Status of the scales.**
- The scales are **frozen at G1 approval**.
- While this draft was written, one wording (K4, level 3) was clarified after a first provisional pass over the tables. The scores in § 6–7 were then re-checked against the clarified wording.
- The final scoring for 2.1 is redone against the frozen scales, ideally by the independent second scorer of § 5 item 5.
- Any later change to a scale is logged as a deviation, with the reason.

### K1. Перевірюваність результатів діяльнісних завдань (objective checkability)
- **Definition.** The performance tasks that the Standard expects for this content («складає», «створює», «розробляє») have results that can be checked **automatically and deterministically** (values, outputs, test cases, structural properties), without human judgement. Recall quizzes do not count.
- **XAI rationale.**
  - E1 and E4 are faithful only if the evidence they rest on can be replayed. A deterministic check makes each attempt a reproducible observation `[cand: Jacovi & Goldberg 2020 — to verify]`.
  - BKT consumes binary correct/incorrect observations `[cand: Corbett & Anderson 1995 — to verify]`.
  - Subjective grading would make the mastery explanation rest on a hidden human judgement.
- **Scale.**
  - 0: the core outcomes are products judged by quality or aesthetics, or are behaviours and attitudes.
  - 1: some structural properties are checkable; the core outcome needs judgement.
  - 2: the core outcome is checkable for structure-level tasks, but a substantial part (design, ergonomics, open modelling) is not.
  - 3: typical performance tasks have deterministic expected results.

### K2. Діагностованість типових помилок прозорими правилами (rule-diagnosability)
- **Definition.** A substantial share of the typical errors can be detected **and named** by deterministic rules, each traceable to evidence in the attempt. Examples of rules:
  - syntax or structure patterns;
  - runtime error types;
  - output-difference patterns;
  - matching against a library of known wrong answers.
- **XAI rationale.**
  - E4 is faithful by construction only when the diagnosis *is* a transparent rule plus its evidence (C3).
  - Automated feedback on programming tasks is commonly built from such detectors `[cand: Keuning et al. 2018 — to verify]`.
  - Error categories are also curricular content, so a named diagnosis is itself something students are expected to learn: «9 ІФО 2.2.2-2 розрізняє синтаксичні, логічні помилки і помилки часу виконання…» (stored); `mp-pasichnyk` PDF p. 21 «Створення каталогу синтаксичних та семантичних помилок у програмах…» (survey § 7).
- **Scale.**
  - 0: typical errors are conceptual or creative, and no rule can name them.
  - 1: only a few, mostly formal, errors are rule-detectable.
  - 2: a substantial share is detectable (syntax or structure errors, error codes), but logic or design errors mostly are not.
  - 3: most typical errors are detectable and nameable by rules.
- **Operationalisation.**
  - Now: a reasoned judgement.
  - When the error catalogue exists (`app:errors`): the share of catalogue entries that have a rule detector, with < 25 % → 1, 25–60 % → 2, > 60 % → 3.

### K3. Структура передумов і гранулярність (prerequisite structure and granularity)
- **Definition.**
  - The content decomposes into concepts with an explicit prerequisite order (an acyclic graph).
  - Each concept admits many short, independent practice items.
- **XAI rationale.**
  - E2 is contrastive («чому це завдання, а не інше»), and a contrastive answer needs an explicit alternative and a reason it was excluded, usually an unmastered prerequisite `[cand: Miller 2019 — to verify]`.
  - E3 is counterfactual («ще k правильних»), which needs repeated opportunities per concept `[cand: Wachter et al. 2018 — to verify]`.
  - Knowledge tracing needs several observations per skill `[cand: Pelánek 2017 — to verify]`.
  - Prerequisite structures of a domain are the object of knowledge-space theory `[cand: Doignon & Falmagne 1999 — to verify]`.
- **Scale.**
  - 0: flat or unordered content, few practice opportunities.
  - 1: weak or partial ordering, or coarse units.
  - 2: a clear order, but few concepts or few short items per concept.
  - 3: a prerequisite graph of ≥ 6 concepts with depth ≥ 3 and many short items per concept.

### K4. Нормативна вага та актуальний пріоритет (curriculum weight and current emphasis)
- **Definition.** Breadth of the content across the six MON-approved model programmes for grades 7–9 (survey § 4–6), across grades, and explicit priority in the current MON letter for 2026/2027 (stored: `letter-mon-2026-informatics`).
  - Example priorities: the 9th-grade cross-cutting line «робота з наборами однотипних об’єктів»; «обґрунтуванню прийнятих рішень»; the base skills «читати та пояснювати програмний код; тестувати програму, знаходити й виправляти помилки».
  - Hours per topic are not given by the programmes (survey § 3), so presence across programmes and grades is the available proxy for weight.
- **XAI rationale.** A demonstration built on marginal content has little practical value for teachers. Explanations that rest on content taught everywhere can be reused widely.
- **Scale.**
  - 0: in fewer than half of the programmes and not prioritised.
  - 1: in about half of the programmes.
  - 2: in at least 5 of 6 programmes, **or** explicitly prioritised in the letter.
  - 3: in all six programmes **and** (revisited in more than one grade in at least half of the programmes **or** explicitly prioritised in the letter).

### K5. Наявність досліджень типових труднощів і помилок (misconception literature)
- **Definition.** Published empirical research documents the typical errors and misconceptions of novices for this content, preferably of school age.
- **XAI rationale.**
  - Each E4 diagnosis and each catalogue entry must cite a source (C3).
  - Feedback that targets documented misconceptions is better founded than ad-hoc messages `[cand: Qian & Lehman 2017 — to verify]`, `[cand: Sorva 2013 — to verify]`.
  - Detectors should target errors that real learners make.
- **Scale.**
  - 0: no empirical research found.
  - 1: scattered studies (roughly < 10 empirical studies) or mostly non-school-age samples.
  - 2: a body of studies including school-age learners, or at least one systematic review.
  - 3: an extensive literature with systematic reviews and catalogues of misconceptions, including school-age novices.
- **Status (relabelled 2026-12-01): PROV for every line except Веб-ресурси and the programming line L5 («Алгоритми і програми»; topics T-a to T-d), whose K5 values are VER.** At the first draft the only verified evidence was A and B (stored); the novice-programming sources were stored and verified afterwards (`qian2017`, `sorva2013`, `duboulay1986`, `ettles2018`, `altadmri2015`, `kohn2019`, `radakovic2024`, `swidan2018`, `grover2017`; `docs/state/lit-novice.md`, D-K5). They support L5 and T-a to T-c = 3 and T-d = 2, with two stated caveats: the review `qian2017` is a snowballing review, not a PRISMA-type one, and for T-a the school-age evidence is partly from Scratch. No school-age study on lists was found (T-d). For all other lines (L1–L4, L6–L10, L12, T-e, T-f) no sources were stored (`panko1998`, `taipalus2018` and others are not processed), so those values stay PROV. The survey confirms that the curriculum documents name error categories but not documented misconceptions (§ 7, § 8). Track L must confirm the other values; § 6.3 shows the choice does not depend on K5.

### K6. Технічна здійсненність у браузерній архітектурі (feasibility; **knock-out only**)
- **Definition.** Tasks can be practised and checked in a browser-based web application under the project's constraints:
  - no server-side execution of student code;
  - no build step and no heavy new components (KISS, `CLAUDE.md`);
  - within the time budget of a December 2026 defence.
- **XAI rationale.** Explanations must be produced from **real, logged attempts** in the running system (G2), not described hypothetically. Content that cannot be practised in the system cannot demonstrate its explanations. Feasibility is a standard criterion for design artefacts `[cand: Hevner et al. 2004 — to verify]`.
- **Scale.**
  - 0: needs external desktop software.
  - 1: needs a heavy new in-browser component, for example a spreadsheet grid with a formula engine, or a GUI toolkit for programs.
  - 2: needs a moderate new component, for example DOM-based checks of a page in a sandboxed frame, or an in-browser SQL engine.
  - 3: runs in the existing in-browser execution path with content added.
- **Why not scored.** Level 3 rewards whatever `Project/` already does (status-quo bias). For code-based content, K1, K2 and K6 also rise together, so scoring K6 would count the same advantage a third time. K6 therefore acts only as the threshold K6 ≥ 2. Both HTML/CSS and databases pass it. § 6.3 adds a ranking *with* K6 to show that leaving it out changes nothing.

### K7. Дидактичний потенціал пояснень (explanations as learning objects)
- **Definition.** The system's explanations for this content correspond to specific mandatory outcomes, so that reading or questioning an explanation is itself work towards those outcomes and towards AI literacy (C10).
- **XAI rationale.**
  - An explanation is useful when its recipient can act on it and when it serves the recipient's goal `[cand: Hattie & Timperley 2007 — to verify]`.
  - Open learner models treat the system's model of the learner as something to inspect and discuss `[cand: Bull & Kay 2016 — to verify]`.
  - The Standard (stored) expects exactly such reasoning:
    - «якщо, то» / «що треба зробити, щоб» (6 ІФО 1.3.1-3);
    - причинно-наслідкові зв’язки в готовій моделі (9 ІФО 1.3.2-1);
    - обмеженість моделей (9 ІФО 1.3.1-6);
    - error types (9 ІФО 2.2.2-2);
    - predicting the effect of changes (9 ІФО 2.1.2-1);
    - choosing test data (9 ІФО 2.1.2-2, 2.2.2-1).
- **Scale.**
  - 0: no correspondence.
  - 1: an indirect correspondence.
  - 2: correspondence to 1–2 specific outcomes.
  - 3: correspondence to ≥ 3 specific outcomes, including at least one on error types, debugging, cause and effect, or justification.

### 3.8 Knock-out thresholds (non-compensatory)
- K1 ≥ 2, K2 ≥ 2: without an objective check and rule diagnosis, E1 and E4 cannot be faithful.
- K6 ≥ 2: without feasibility, nothing can be demonstrated on real logged data.
- K4 ≥ 2: the content must be broadly taught.

A line that fails any threshold is excluded whatever its score. Its score is still reported, so that exclusions for feasibility are visible.

### 3.9 Reconciliation with the labels in `curriculum-survey.md` § 7

The survey sorted facts under its own provisional labels. They are mapped here, and this file's definitions are binding:

| Survey label | Criterion here |
|---|---|
| K1 formalisable tasks with automatic checking | K1 |
| K2 prerequisite structure | K3 |
| K3 documented typical errors/misconceptions | K5 (literature) and K2 (rule-diagnosability) |
| K4 measurable mastery | K1 (observable correctness) and K3 (granularity) |
| K5 relevance to grade and hours; K6 presence across programmes | K4 |
| K7 connection to web design (HTML/CSS) | **not adopted.** It would write the author's publication area into the decision rule. Instead the web line is compared like-for-like with the other lines (Stage 1), and A and B are used where they are evidence (K5 for the web line; the error catalogue and methodology of a future extension). |

## 4. Weights and score

- **Primary: equal weights** over the six scored criteria: S = K1 + K2 + K3 + K4 + K5 + K7 (0–18). There is no empirical basis for unequal weights, and equal weights are the hardest to tune towards a wanted result.
- **Sensitivity variants** (the choice must hold under all of them):
  - S_xai: K1, K2, K3, K7 × 2, the rest × 1 (0–30). The criteria that make explanations faithful, contrastive or didactic count double, because XAI is the main effect of the thesis.
  - S_noK5: S without K5 (0–15), because K5 is PROV for most lines (as of 2026-12-01 only L5 / T-a to T-d and the web line are evidenced; see the legend).
  - S_K6: S + K6 (0–21), to show that leaving K6 out of the score does not drive the result.

## 5. Decision rule (two stages)

Programming would occupy several rows if its sub-topics were compared with whole lines such as «Електронні таблиці». The comparison is therefore made at **equal granularity**.

1. **Stage 1, lines.**
   - Rows are the 12 base-knowledge groups of Додаток 13, the Standard's own division.
   - Apply gates В1–В2, score K1–K7, and apply the knock-outs.
   - Rank by S.
   - The winning line must be first under S, S_xai, S_noK5 and S_K6. If no line wins in all four, the top two lines go to Stage 2.
2. **Stage 2, topics inside the winning line(s).**
   - Rows are sub-topics taken from the Standard's own enumeration for the line (Додаток 13).
   - Score them the same way, with grade placement and programme coverage from the survey.
   - Apply the knock-outs, then rank.
3. **Selection.**
   - Choose **2–3 topics** that are in the top three under all four variants **and** form one connected chain in the prerequisite graph, so that E2 has cross-topic decisions to explain.
   - Prerequisite concepts outside the chosen topics become entry nodes of the graph, with a short diagnostic set; they are not full topics.
   - Ties are broken by K4, then K7.
4. **Records.**
   - Every score has a one-line rationale and its evidence (document and page, or a candidate source marked as such).
   - The tables go to 2.1 (summary) and `app:curriculum` (full).
   - The criteria, rule, scores and choice form Delphi proposal P2. Changes after the Delphi rounds are logged in the revisions file (plan, Track D).
5. **Optional robustness check** (should).
   - A second, independent scoring by a separate agent that has not seen these scores, with weighted κ reported and labelled as AI-generated.
   - This checks the consistency of the scoring. It does not validate the criteria.

## 6. Stage 1: scores of the 12 lines (final per D18; K5 marks as in the legend)

Facts are from `curriculum-survey.md` (section numbers in the rationale) unless stated otherwise. K5 values marked PROV rest on candidate sources (no stored evidence yet); VER marks a K5 value re-checked against stored sources (2026-12-01).

### 6.1 Scores

| # | Line (Додаток 13) | K1 | K2 | K3 | K4 | K5 | K7 | S | K6 (KO) | Knock-out | S_xai | S_noK5 | S_K6 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L1 | Інформаційні процеси і системи (дані, кодування, моделі) | 2 | 1 | 2 | 3 | 1 PROV | 3 | 12 | 3 | **out (K2)** | 20 | 11 | 15 |
| L2 | Комп’ютер (пристрої, мережі) | 1 | 1 | 1 | 2 | 1 PROV | 1 | 7 | 2 | out (K1, K2) | 11 | 6 | 9 |
| L3 | Програмне забезпечення, інформаційна безпека | 1 | 1 | 1 | 2 | 1 PROV | 2 | 8 | 2 | out (K1, K2) | 13 | 7 | 10 |
| L4 | Інтернет (пошук, безпека, критичне оцінювання, ШІ) | 1 | 1 | 1 | 3 | 1 PROV | 3 | 10 | 2 | out (K1, K2) | 16 | 9 | 12 |
| **L5** | **Алгоритми і програми** | 3 | 3 | 3 | 3 | 3 VER | 3 | **18** | 3 | pass | **30** | **15** | **21** |
| L6 | Комп’ютерна графіка (2D, 3D, анімація) | 1 | 0 | 1 | 3 | 1 PROV | 1 | 7 | 1 | out (K1, K2, K6) | 10 | 6 | 8 |
| L7 | Текстові документи | 1 | 1 | 1 | 2 | 1 PROV | 1 | 7 | 1 | out (K1, K2, K6) | 11 | 6 | 8 |
| L8 | Комп’ютерні презентації | 0 | 0 | 1 | 1 | 0 PROV | 1 | 3 | 1 | out | 5 | 3 | 4 |
| L9 | Електронні таблиці | 3 | 2 | 2 | 3 | 2 PROV | 3 | 15 | **1** | **out (K6 only)** | 25 | 13 | 16 |
| L10 | Бази даних | 3 | 2 | 2 | 2 | 2 PROV | 2 | 13 | 2 | pass | 22 | 11 | 15 |
| L11 | Веб-ресурси (HTML, CSS) | 2 | 2 | 2 | 2 | 1 | 2 | 11 | 2 | pass | 19 | 10 | 13 |
| L12 | Мультимедіа | 0 | 0 | 1 | 2 | 0 PROV | 1 | 4 | 1 | out | 6 | 4 | 5 |

### 6.2 Rationale (one line per score, for the lines that pass or nearly pass)

**L5 Алгоритми і програми**
- K1 3: outputs and test cases are deterministic. «Консольні проєкти» (`mp-rivkind` PDF p. 7); «добирає набори даних для перевірки…» (9 ІФО 2.1.2-2).
- K2 3: syntax and runtime error types plus output-difference and code-pattern rules cover most typical errors. The error categories are curricular content (9 ІФО 2.2.2-2; `mp-hromko` PDF p. 14; `mp-pasichnyk` PDF p. 21).
- K3 3: the Standard enumerates a chain «змінні … лінійні алгоритми; алгоритми з розгалуженнями; алгоритми з повтореннями; вкладені … ; базові алгоритми опрацювання різних структур даних» (Додаток 13), and the programmes order it across grades (§ 5).
- K4 3: in all six programmes, in every grade (§ 5). The MON letter names lists and arrays in the 9th-grade cross-cutting line and lists the base skills «читати та пояснювати програмний код; тестувати програму, знаходити й виправляти помилки» (§ 7).
- K5 3 VER (relabelled 2026-12-01; the value is unchanged): a large literature on novice programming misconceptions exists. The sources are now stored and verified: the review `qian2017` (a snowballing review), `sorva2013`, `duboulay1986`, and school-age studies `radakovic2024` (age 15), `kohn2019` (grades 9–12, Python), `swidan2018`, `grover2017` (`docs/state/lit-novice.md`, D-K5).
- K7 3: 9 ІФО 2.1.1-2/-3/-4, 2.1.2-1/-2, 2.2.2-1/-2.
- K6 3: Python runs in the existing in-browser worker. The programmes do not prescribe a language (§ 5; `mp-hromko` PDF p. 34), so Python is compatible with all six.

**L9 Електронні таблиці** (second-highest S, excluded for feasibility only)
- K1 3: computed cell values.
- K2 2: error values and relative/absolute addressing errors are rule-detectable; the choice of a model is not.
- K3 2: cells → formulas → addressing → functions → sorting and filters.
- K4 3: in every programme, in several grades (§ 7, Cluster E), and part of the MON cross-cutting line.
- K5 2 PROV: research on spreadsheet errors exists, mostly on adult end-users (`[cand: Panko 1998 — to verify]`).
- K7 3: 9 ІФО 2.4.3-4/-5, 1.2.5-x; the letter's cross-environment operations.
- **K6 1**: a spreadsheet grid with a formula engine is a heavy new component under the no-build-step constraint.
- Report it as a strong candidate for future work.

**L10 Бази даних**
- K1 3: query results are deterministic.
- K2 2: query syntax errors and wrong selection conditions are detectable through result differences.
- K3 2: table → field and record → key → filtering and sorting → queries.
- K4 2: a grade-9 topic in at least four programmes (§ 4), and part of the MON cross-cutting line.
- K5 2 PROV: research on SQL errors exists, mostly at university level (`[cand: Taipalus et al. 2018 — to verify]`).
- K7 2: the letter's mapping filter ↔ query ↔ selection; generic 9 ІФО 2.4.2.
- K6 2: an in-browser SQL engine is a moderate component (to verify).
- **Caveat:** Додаток 13 says «автоматизоване створення запитів», so writing SQL text may exceed what grades 7–9 expect (gate В2 risk for SQL-writing tasks).

**L11 Веб-ресурси (HTML, CSS)**: the author's own area, scored with the same rules
- K1 2: element structure, attributes and links can be checked through the DOM, but the outcomes the line also expects, «ергономічне розміщення відомостей», design and composition, cannot be checked deterministically (`mp-rivkind` PDF p. 18–19 «ергономіка, композиція, кольористика»).
- K2 2: the typical errors that A reports are rule-detectable by a parser: tag closure, nesting, attribute syntax, which «appearing in five of eight studies» (A, stored). Browsers repair malformed markup silently, so the system needs an explicit validator. `mp-pasichnyk` itself teaches «Валідація сторінок» (§ 6). Layout and visual errors are not rule-detectable.
- K3 2: tags and attributes → document structure → links, lists, tables, forms → styles → flexible blocks → layout (`mp-pasichnyk` order, § 7, Cluster D). The order is clear, but many tags are independent of each other.
- K4 2: HTML is in all six programmes but in **one** grade each (grade 8 in four, grade 9 in two). CSS is in only three. The letter mentions a «вебресурс» only as one possible digital product, not as a priority (§ 6, § 7).
- **K5 1 (verified, not PROV)**: the author's own systematic reviews found only eight (A) and nine (B) empirical studies, B calling the field nascent and reporting mostly vocational schools and grade 10.
- K7 2: 9 ІФО 2.4.3-7/-8; accessibility changes (9 ІФО 4.2.2-3) partly rule-checkable.
- K6 2: pages render natively in a sandboxed frame; checks need a new DOM-based checker.

**L1 Інформаційні процеси і системи**
- K2 1: only its coding part (number conversion, code length; Cluster F) is rule-diagnosable through a library of known wrong answers. Modelling and process explanation are not.
- Note: the coding part alone would pass the knock-outs and is a reserve candidate, but the Stage-1 rows are the Standard's groups and are not split.

**Excluded knowledge-centred and product-centred lines (L2–L4, L6–L8, L12)**
- Their performance tasks are behaviours, judgements or creative products: K1 ≤ 1, K2 ≤ 1.
- L4 has high K4 and K7 (AI, personal data, critical evaluation are MON priorities). It is used in the **methodology** (3.1) as the context for AI-literacy discussions of the system's explanations, not as practice content.

### 6.3 Stage-1 result
- **L5 «Алгоритми і програми» is first under every variant**, with a margin of at least 5 points under S.
- Lines that pass all knock-outs: L5 (18), L10 Бази даних (13), L11 Веб-ресурси (11).
- L9 Електронні таблиці (15) is excluded only by K6.
- Robustness:
  - If L11 had K4 = 3 and K5 = 2, its S would be 13. If L10's PROV K5 dropped to 1, its S would be 12.
  - Neither change reaches L5.
  - The ranking does not depend on the PROV values (S_noK5: 15 vs 11 vs 10) or on leaving K6 out (S_K6: 21 vs 15 vs 13).

## 7. Stage 2: scores of topics inside «Алгоритми і програми» (final per D18; K5 marks as in the legend)

The rows are the Standard's own enumeration (Додаток 13), grouped into six topics. Placement and coverage are from survey § 5.

| # | Topic | Grade placement (survey § 5) | K1 | K2 | K3 | K4 | K5 | K7 | S | K6 | KO | S_xai | S_noK5 | S_K6 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T-a | Змінні, типи даних, введення/виведення, лінійні програми | 7 (all six) | 3 | 3 | 2 | 3 | 3 VER | 2 | 16 | 3 | pass | 26 | 13 | 19 |
| **T-b** | **Розгалуження та логічні вирази** | 7 (all six); logical operations 8 in `mp-rivkind` | 3 | 3 | 3 | 3 | 3 VER | 3 | **18** | 3 | pass | **30** | **15** | **21** |
| **T-c** | **Повторення та вкладені алгоритмічні структури** | 7 in five programmes (`mp-zavadskyi`, `mp-morze`, `mp-hromko`, `mp-pasichnyk`, `mp-bondarenko` — corrected 2026-12-02, see note below the table); 8 in `mp-rivkind` | 3 | 3 | 3 | 3 | 3 VER | 3 | **18** | 3 | pass | **30** | **15** | **21** |
| **T-d** | **Опрацювання наборів однотипних об’єктів: списки/масиви (відбір за умовою, підсумки, пошук, упорядкування)** | 9 in five programmes; 8 in `mp-morze`; lists already in 7 in `mp-bondarenko` (arrays in 9) | 3 | 3 | 3 | 3 | 2 VER | 3 | **17** | 3 | pass | **29** | **15** | **20** |
| T-e | Підпрограми (функції), декомпозиція, модулі | 7 `mp-rivkind`; 8 `mp-zavadskyi`, `mp-hromko`; modules and libraries elsewhere | 3 | 2 | 2 | 2 | 2 PROV | 2 | 13 | 3 | pass | 22 | 11 | 16 |
| T-f | Об’єкти, події, графічний інтерфейс програм | 8 in four programmes; 9 `mp-morze`; none in `mp-pasichnyk` | 1 | 1 | 2 | 2 | 1 PROV | 2 | 9 | **1** | out (K1, K2, K6) | 15 | 8 | 10 |

> **Correction (2026-12-02, main session; found by agent editor-ch2-final):** the grade placement of T-c omitted `mp-bondarenko`, whose grade-7 section «Алгоритми та програми» covers repetition (PDF p. 9) and lists (PDF p. 10); arrays are in grade 9 (PDF p. 22) (`materials/sources/bondarenko2023/notes.md` rows 6–8). No score changes: K4 = 3 for T-c and T-d already. The simulated-Delphi packets were derived from the earlier text; this is a post-study factual correction, not a change of any rated design decision.

Rationale (selected).
- **K4 does not discriminate among T-a to T-d.** All four score 3 by the same level-3 condition:
  - they are present in all six programmes (survey § 5; T-d in grade 9 or 8);
  - programming is explicitly prioritised in the letter («читати та пояснювати програмний код; тестувати програму, знаходити й виправляти помилки»), and for T-d also through the 9th-grade line.
  - The ranking among them is therefore decided by K3, K5 and K7.
- **T-b.**
  - K2: «=» vs «==», missing colon or indentation (syntax errors), boundary errors such as «>» vs «>=» found by test-case differences, the order of `elif` branches found by code patterns.
  - K7: logical operations (9 ІФО 2.1.1-2), choosing boundary test data (2.1.2-2), error types (2.2.2-2), «якщо, то» reasoning (6 ІФО 1.3.1-3 → 9 ІФО 1.3.2-1).
- **T-c.**
  - K2: off-by-one loop bounds, non-terminating loops (timeout in the worker), an accumulator re-initialised inside the loop (code pattern), output inside instead of after the loop (output pattern).
  - K7: iterative computations (2.1.1-3), predicting the effect of changes (2.1.2-1), error types.
- **T-d.**
  - K2: index errors at runtime, off-by-one index loops, a minimum or maximum initialised with 0 instead of the first element, changing a list while iterating, confusing index and value.
  - K4: present in all six programmes and named in the MON 9th-grade cross-cutting line (survey § 4, § 5).
  - K5: 2 VER (relabelled 2026-12-01; the value is unchanged), because misconceptions about lists and arrays are less covered than basic control flow. The stored evidence is `ettles2018` and `duboulay1986` (not Python, not school-age); no school-age study on lists and no review specific to lists was found (`docs/state/lit-novice.md`, D-K5).
  - K7: «пояснює основні алгоритми пошуку і сортування» (2.1.1-4), comparing algorithms (2.1.2-3), test data (2.2.2-1), and the letter's mapping of the same operations to spreadsheets and databases.
- **T-a** is first in every prerequisite chain, but has fewer concepts of its own (K3 2) and fewer explanation-relevant outcomes (K7 2).
- **T-e.**
  - K4 2 is borderline: functions are explicit in three programmes (`mp-rivkind`, `mp-zavadskyi`, `mp-hromko`), while the others mention only modules or libraries (survey § 5). A value of 1 would fail the K4 knock-out, and the topic is not selected either way.
  - K2 2: a missing `return`, printing instead of returning, and wrong argument counts are rule-detectable; the quality of a decomposition is not.
- **T-f.** Program behaviour after events is not checkable by outputs (survey § 7, Cluster C, K1). GUI toolkits are not available in the in-browser execution path (K6 1).

### 7.1 Recommendation (accepted at G1, D18, 2026-11-27)
- **Three topics forming one prerequisite chain:**
  - «Розгалуження» (T-b, grade 7);
  - «Повторення» (T-c, grade 7; grade 8 in `mp-rivkind`);
  - «Опрацювання списків як наборів однотипних об’єктів» (T-d, grade 9; grade 8 in `mp-morze`).
  - The concepts of T-a (змінні, типи, введення/виведення) are entry nodes of the graph with a short diagnostic set.
- Why this choice:
  - The three are the top three under all four variants.
  - They form one chain T-a → T-b → T-c → T-d, which gives E2 cross-topic decisions to explain.
  - They span grades 7–9.
  - They instantiate the MON 9th-grade line (T-d), whose operations (відбір за умовою, підсумки, упорядкування) map to spreadsheet filtering and database queries. Methodology 3.1 can use that mapping.
  - The current seed course in `Project/` (Умови, Цикли, Списки) already follows this chain. This is noted, not used as a criterion.
- **Two-topic fallback** if the budget is tight: T-c + T-d, with the T-b concepts as entry nodes. This keeps the cross-cutting line and the prerequisite reasoning.
- **Web (HTML/CSS) honestly placed.**
  - It passes every knock-out and is the third line overall.
  - It is not selected because the evidence for an error catalogue is thin (K5 = 1, from the author's own reviews) and part of its outcomes cannot be checked deterministically (K1 = 2), not because of its curricular weight.
  - It is the recommended **first extension**. A and B would then inform its error catalogue (tag closure, nesting, attributes) and its methodology.

### 7.2 Limits of this scoring
- The scores are the author's reasoned judgements, prepared with AI assistance. Mitigations:
  - a rationale and evidence for every score;
  - fixed scales;
  - four sensitivity variants;
  - the simulated Delphi (P2);
  - an optional second scorer.
- K1 and K2 are correlated for code-based content. This is why equal weights are primary and K6 is not scored.
- K5 (relabelled 2026-12-01): VER for L5 and T-a to T-d (stored sources, `docs/state/lit-novice.md`, D-K5); verified from the author's own reviews for the web line; **PROV (still open, no evidence stored) for L1–L4, L6–L10, L12, T-e and T-f.**
- K4 rests on six 2023 programme texts from osvita.ua mirrors. MON's own list of programmes and later programmes were not obtained (survey, «Limits of the source base»). If further programmes are found, re-score K4.
- The Python choice fits all six programmes, which name no language, but teachers who use another language would need translated tasks. This is a limitation, not a criterion.

## 8. What 2.1 must contain (acceptance for `sec:2-1`)
- The gates and the seven criteria with their XAI rationale, as a compact table (`tab:criteria`).
- The Stage-1 summary (`tab:topic-scores`), with the full tables in `app:curriculum`.
- The Stage-2 choice and the prerequisite graph of the chosen topics (`fig:concept-graph`).
- A summary of the error catalogue, with the full catalogue and sources in `app:errors`.
- The HTML/CSS paragraph, citing A and B (reuse flag).
- The limits of § 7.2, plus a statement that the criteria and the choice were rated by the **simulated** panel (P2), with results in 3.3.
