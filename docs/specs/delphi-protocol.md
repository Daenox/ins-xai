# Delphi protocol — simulated (LLM-based) expert assessment of the thesis proposals

**Pre-registration for gate G3.** Status: **DRAFT v1.0, 2026-11-27**, written by the spec agent `spec-delphi` (Claude Opus, effort max). It becomes binding when the main session commits it, **before any panelist (smoke, pilot or panel) is spawned**. Owner: the main session. Approval: the author (Харченко О. Є.).

> **Framing used everywhere:** «симульована (на основі LLM) експертна оцінка». In the thesis the first mention uses the full form «симульована (на основі великих мовних моделей) дельфійська експертиза», as in `thesis-framing.md`. This is a structured plausibility check of the designs, done by LLM agents that role-play professional personas.
> - It is **not** human expert opinion.
> - It is **not** evidence of learning effects, effectiveness or acceptance by teachers or students.

Related specs: `docs/specs/ai-policy-requirements.md` (AIP-01..11), `docs/logs/decisions.md` (D1–D14), `docs/plans/2026-11-26-master-plan.md` (Track D, claims C1–C11, Review Focus). Draft agent definition: `docs/specs/delphi/delphi-panelist.agent.md`. Schemas: `scripts/delphi/schema/instrument.schema.json` and `scripts/delphi/schema/response.schema.json`. Statistics module: `scripts/delphi/stats.py`.

---

## 0. Document control

### 0.1 Change control
- After the G3 commit, this file changes only in two ways:
  - **(a) Planned, dated amendments** in §17: **A1** freezes the instrument; **A2** records the Track B packet. Each is committed before the data it concerns exists.
  - **(b) Corrections** of wording that change no procedure. These are listed in `materials/delphi/run-log.md`.
- Every other departure is a **deviation**. It is logged in `materials/delphi/deviations.md` (§13.5) and reported in the thesis (section 3.3 and the appendix labelled `app:delphi`).
- Parameters marked **[A1]** are deliberately left open now and fixed in amendment A1, before round R1 of Track A.
- **Precedence:** this protocol overrides the master plan's Track D text, which it refines. The departures are listed in §0.3.

### 0.2 Wording for the thesis (Ukrainian; enforced by check 17 of `check_thesis.py` and by the claims ledger)

| Concept | Required wording | Forbidden wording |
|---|---|---|
| the method | first mention: «симульована (на основі великих мовних моделей) дельфійська експертиза»; afterwards also «симульована (на основі LLM) експертна оцінка» or «симульована експертиза» | «експертна оцінка», «експертиза» or «дельфійське опитування» without «симульована/симульоване» |
| the participants and their output | «учасники симульованої панелі», «симульовані експерти (агенти на основі LLM)», «оцінки симульованої панелі», «консенсус симульованої панелі» | «експерти», «фахівці» or «респонденти» without «симульовані»; «незалежні експерти»; «консенсус експертів/фахівців»; «думка експертів» (the last two also checked by `sections.yaml`, entries s3-2 and s3-3) |
| the models | «моделі Claude трьох рівнів (tiers) одного постачальника» | «моделі різних родин/сімейств», «різні постачальники» |
| the outcome | «досягнуто консенсусу доцільності за попередньо зареєстрованими критеріями» | «експерти підтвердили / схвалили», «доведено доцільність / ефективність», «валідовано» |
| the evidence type | «попередня перевірка правдоподібності проєктних рішень» | «доказ ефективності», «підтвердження навчального ефекту» |

### 0.3 Departures from the master plan's Track D (with reasons)
1. **Two tracks instead of one round sequence.**
   - P8 (real explanation texts and UI) is a separate mini-Delphi run with the same panel (§3).
   - Reason: P8 needs implemented software; P1–P7 do not.
2. **Stop rule refined.**
   - An item closes once it is stable, whether or not it has reached consensus (a stable item without consensus is reported as «стабільна відсутність консенсусу»).
   - R3 is only for unstable items and for items first rated in R2.
   - The plan sent every item without consensus to R3. Re-asking stable items adds conformity pressure and gives no new information (§10.5).
3. **All three sentinels sit in Track A R1**, and the flag carries over to Track B.
   - Reason: the "≥ 2 of 3" rule must be decidable after one round.
4. **R1 and the final round are co-primary.** LLM conformity to group feedback is the largest threat to what a consensus reached in R2 means (§11.8, §14).
5. **Isolation hardened:** `omitClaudeMd: true`, a path-guard hook and a transcript audit. Per-panelist agent types are generated from one template (§8).
6. **Model IDs come from the transcripts.** Panelists are not asked to report their own model.
7. **Test–retest panelists named now:** P01, P06, P11, P08. The retest also serves as a no-feedback control for the changes between R1 and R2 (§10.7).
8. **Stability** is computed on the panelists who rated the item in both rounds (§11.3).
9. **No abstain option:** every item is rated 1–5 (§5.2).
10. **The smoke test reuses the 12 panel agent definitions,** so each model × effort combination of the panel is tested exactly once (§9.1).
11. **Packets are pinned between rounds.** Every change to the stimulus must have a change ID, and a diff check enforces this (§10.2).
    - Reason: the specs keep changing during WP2–WP8, and unlogged edits would silently create new item versions.
12. **Deferred proposals** (most likely P6, and possibly P2) get their items frozen in A2 instead of A1, and this is disclosed (§2.3).

---

## 1. Purpose and honest framing

### 1.1 Purpose
The thesis has **no school pilot** (user decision, 2026-11-26). The simulated Delphi provides two things:
- **(a)** a structured, pre-registered plausibility check of the design proposals P1–P8, whose procedure is reproducible;
- **(b)** a documented source of risks and revisions (the revision log, §13.3).

It is the evidence for:
- claim **C11**;
- clause **(в)** of the working assumption («запропоновані рішення отримають консенсусну оцінку доцільності за попередньо зареєстрованими критеріями протоколу симульованої дельфійської експертизи», `thesis-framing.md` §3.5).

In both cases it is always used in the labelled form of §0.2. Thesis sections: **3.2** «Організація симульованої дельфійської експертизи» (the method) and **3.3** «Результати симульованої експертизи, їх обговорення та обмеження дослідження» (the results, the discussion and the limitations), as set in `sections.yaml`, entries s3-2 and s3-3.

### 1.2 Questions the procedure answers
- **RQ-D1 (consensus).** For which items and proposals does the simulated panel reach consensus of доцільність under the pre-registered criteria (§11)? This is asked both for the independent first round and for the final round.
- **RQ-D2 (critique).** Which risks and changes does the panel name? Which of them were adopted into the specs, the code or the thesis text?
- **RQ-D3 (quality of the simulated judgements).** How do the simulated ratings behave?
  - How reproducible are they (test–retest)?
  - How well do they discriminate (sentinels)?
  - How sensitive are they to feedback (R1 → R2 against the retest)?
  - How much do they differ by tier?

### 1.3 What the procedure is, and is not

| It is | It is not |
|---|---|
| an LLM-agent simulation of a Delphi procedure, with fictional professional personas | a survey of real people, or a stand-in for one |
| a check whether the proposals look appropriate to role-played professional perspectives, under fixed criteria | evidence that the proposals are correct, effective, accepted or usable |
| a way to surface risks and improvement ideas before and while the software is built | evidence about learning gains, motivation or classroom effects |
| fully disclosed (prompts, personas, models, raw outputs) | presented as independent or human expertise |

### 1.4 Consequences of the KDPU AI policy and the law

| Rule | Consequence for the procedure | Where it is satisfied |
|---|---|---|
| AIP-10 (AI as part of the research method: describe it like any method; procedures must be reproducible; 12.3–12.4) | The method is fully described: models (observed IDs), Claude Code version, agent definition, system and delegation prompts, persona cards, packets, items, seeds, scripts and raw outputs. **LLM outputs cannot be regenerated exactly.** What is reproducible is the *procedure* and the *analysis* from the immutable raw outputs (`analyze.py --check`, §13.4). The thesis says this explicitly. | §8, §13; thesis 3.2; appendices `app:delphi`, `app:delphi-results`; `materials/delphi/` |
| AIP-09 (no AI materials presented as results of research not actually conducted; no presenting AI output as one's own; no fabrication) | The procedure is actually conducted, as a simulation, and is always named as one (§0.2). Raw responses are never edited (§13.4). No number is reported that is not computed from them. | §0.2, §13; claims ledger; thesis check 17 |
| AIP-05, AIP-06, AIP-07 (declare AI-generated data included in the work, on the Додаток 1 form, and in the work itself) | Every spawn (smoke, pilot, panel, retest, retry) gets one AI-use log line (§13.6). The declaration and the AI-use appendix (`app:ai-use`) are generated from the log. | §13.6 |
| AIP-11 (no personal data or restricted information sent to external AI) | Packets and personas contain no personal data; the personas are fictional. Transcripts contain environment details (user name in paths, git status); these are checked before any public release (§13.7). | §4.5, §13.7 |
| AIP-01 (the person remains responsible) | The author reviews and approves every revision, disposition and code assignment (the `human_review` field). The panel's output informs decisions; it does not make them. | §12, §13.3 |
| Law № 4742-IX, Art. 8 п. 4 (state the AI use and the method or program) | Model names, tiers, effort levels and the tool (Claude Code subagents) are stated in 3.2, in `app:delphi` and in the declaration. | §13.7 |

---

## 2. Objects of evaluation: proposals P1–P8

### 2.1 Proposals and their sources

| ID | Proposal (what the panel evaluates) | Source the packet is derived from | Track | Claims |
|---|---|---|---|---|
| P1 | Requirements for the system: the requirement list **RQ-01..RQ-13** | `docs/specs/xai-design.md` §2 (the list itself); `docs/specs/software-spec.md` (map from RQ to work packages); `docs/specs/traceability.csv` | A | C1–C10 (requirement level) |
| P2 | Criteria for choosing curriculum content that demonstrates explainability (gates, K1–K7, two-stage decision rule), and the chosen topics (including the reasoning about HTML/CSS) | `docs/specs/topic-criteria.md`, `docs/specs/curriculum-survey.md`. **Status: the topic choice is still provisional** (topic-criteria §6–7 are PROVISIONAL / TOPIC-TBD; §7.1 recommends a three-topic chain). The main session decides | A (or B if deferred, §2.3) | C9 |
| P3 | Explanation model E0–E5 (question, audience, source, faithfulness guarantee) and the labelling policy | `docs/specs/xai-design.md` | A | C1, C2, C3, C5, C6 (E0) |
| P4 | Student model (BKT) and task-selection policy (rules, tie-breaks, teacher override) | `docs/specs/xai-design.md` (BKT, selector), `docs/specs/software-spec.md` (WP3, WP4) | A | C1, C2 |
| P5 | LLM-tutor guardrails (evidence packet, validation, hint ladder, output guard) and the rule-based fallback | `docs/specs/xai-design.md` (E5), `docs/specs/software-spec.md` (WP7) | A | C4, C8 |
| P6 | Lesson methodology: lesson flow, teacher roles and oversight, explanations as learning objects, differentiation for grades 7/8/9 | **PENDING (§2.4).** To be built from `thesis-framing.md` §3.3 (task T7) and §4.3 (row T7), from `my_thesis/specs/sections.yaml` entry `s3-1`, and from the lesson scenarios planned for `app:lessons`, once they are consolidated into an approved methodology design note | A (or B if deferred, §2.3) | C10, C6 (teacher oversight) |
| P7 | Privacy, ethics, transparency and human oversight | `docs/specs/software-spec.md` (WP1, WP8), `docs/specs/xai-design.md` (E0, labels, oversight), `docs/specs/ai-policy-requirements.md` | A | C6, C7 |
| P8 | Explanation texts and UI **as implemented**: real `explain.py` output and screenshots, for a pre-registered scenario list | `Project/` at the freeze tag `delphi-p8-freeze` (§4.7), with the WP10 demo-data and capture scripts (`software-spec.md`, WP10) | B | C1–C6 (rendering) |

### 2.2 Claims and proposals
- Every claim C1–C10 is covered by at least one item. The item bank (A1) maps each item to its claims and spec IDs internally; this mapping never appears in a panelist's instrument.
- C11 is the procedure itself.
- `traceability.csv` may use the proposal IDs now; it gets item IDs after A1.

### 2.3 Entry conditions
- **Track A R1** starts only when all of the following hold:
  - every proposal it contains has a committed source spec that the main session has approved (and the user, where a gate applies, e.g. G1);
  - the smoke test has passed (§9.1);
  - the pilot is done (§9.2);
  - A1 is committed.
- **Deferral.** If at most **two** proposals (expected candidates: P6, and P2 if the topics are not chosen) lack an approved source when everything else is ready:
  - the main session may move them to Track B and record this in A1;
  - their items are written only after their source is approved. They then go through review (§4.6) and the R0-B pilot, and are **frozen in A2, before R1-B** (§17).
    - Track A R1 data already exist when these items are written, which is a researcher degree of freedom (T10).
    - Mitigations: the items are written from the approved source spec alone, under I1–I12, and the neutrality review applies.
    - This sequence is disclosed in `app:delphi`.
  - deferring more than two proposals is a deviation.
- **Track B R1** starts when the entry condition in §3.4 holds and A2 is committed.

### 2.4 The P6 source (status: PENDING)
- **Why it is pending.** There is no methodology spec yet. The available inputs are outlines, not design decisions:
  - `thesis-framing.md` §3.3, task T7: «Розробити методику використання системи на уроках інформатики в 7–9 класах, у якій пояснення рішень системи є об’єктами навчання».
  - `thesis-framing.md` §4.3, row T7: claims C10 and C6; evidence: design, curriculum and literature.
  - `my_thesis/specs/sections.yaml`, entry `s3-1`:
    - its five `content` points: constructive alignment, lesson flow, teacher roles and oversight, formative assessment, differentiation for grades 7/8/9;
    - the MON letter's two modes of AI use, mapped to system features;
    - explanations as AI-literacy objects;
    - the operations of the 9th-grade line used in discussing explanations;
    - the reuse of A/B principles;
    - its planned labels: `tab:lesson-flow`, `tab:ai-modes`, `fig:explanation-learning-cycle`;
    - its appendix: `app:lessons`.
  - The topic choice (P2), because the lesson scenarios depend on the chosen topics.
- **What the P6 packet will be built from.** A short **methodology design note** that turns these inputs into concrete, checkable decisions, for example:
  - the phases of the lesson flow;
  - when pupils use the system, and when they work without AI;
  - the teacher's oversight actions and the dashboard signals they rely on;
  - how explanations are discussed as learning objects;
  - what differs between grades 7, 8 and 9;
  - formative-assessment checkpoints.
  - It may be a spec in `docs/specs/` or an approved draft of section 3.1 together with the scenario outlines for `app:lessons`.
  - The packet follows the template in §4.2, and every P6 item cites an anchor in it (I6).
- **Entry condition.** The note must be committed and approved by the main session before A1.
  - If it is not, P6 is deferred to Track B under §2.3 and fielded with P8. The deferral is recorded in A1.
  - P6's items are then written from the approved note and frozen in A2 (open question Q1, §18).
- **No packet from outlines.** The P6 packet is never written from the outlines alone: that would put decisions the author has not yet made in front of the panel.

---

## 3. Round structure (binding decision)

### 3.1 Options considered

| Criterion | O1: wait for the software, then one panel on P1–P8 | O2: R1 on P1–P7 now; P8 joins in R2 | **O3: two tracks — Track A = P1–P7 at spec level; Track B = P8 as its own mini-Delphi (chosen)** |
|---|---|---|---|
| Schedule (defence in December 2026; uploaded ≥ 2 weeks before) | The whole Delphi waits for WP2–WP6; any slip in the software delays chapter 3 | R2 waits for the software | Track A is independent of the software; only P8 waits for it |
| Value as a design loop | Critique arrives after the code exists, so revisions mean rework; the Delphi turns into a post-hoc rating | The R1 critique of P1–P7 can still reach WP2–WP8 | The R1 critique of P1–P7 reaches WP2–WP8 while they are being built (revision log → spec/code) |
| Validity of P8 ratings | First ratings are independent | P8's first ratings are given inside a feedback round, next to group statistics on P3, so they are anchored | P8's first ratings come from fresh spawns that see no feedback, so they are independent |
| Equal treatment of items | All items get the same rounds | P8 gets one round fewer and mixes first-round with second-round items, so stability and Kendall's W are not comparable within R2 | Each track has its own R1/R2/(R3); statistics are computed per track |
| Pre-registration | Simple | P8 items are written late | **All items of the proposals whose source is approved at A1, P8's included, plus the P8 scenario list, are frozen in A1 before any data exist.** Only the *packet* for P8 is produced later, by a script, from a tagged commit (A2 records hashes). The single exception is a proposal deferred under §2.3: its items are frozen in A2, and this is disclosed |
| Cost | 12 spawns per round | 12 per round | Track B adds 2–3 batches of 12 small spawns, plus a 2-spawn pilot |

### 3.2 Decision
**Option O3**, for these reasons:
- **The split follows a natural boundary.** P1–P7 are design-level objects (requirements, criteria, models, policies, methodology, safeguards), so evaluating them as specifications is appropriate. P8 is an implementation-level object: it must be evaluated on real output, because illustrative texts would only test the author's mock-ups.
- **O3 is the only option that improves the designs while they can still change cheaply.** It also keeps the Delphi off the software's critical path.
- **It keeps P8's first round independent and gives every item the same round structure.**
- **Freezing P8 items and scenarios in A1 means they cannot be tailored to the output** that later appears.

**Rejected alternatives:**
- O1 (delay and post-hoc rating);
- O2 (anchoring, unequal rounds, coupling to the software);
- running P8 at spec level with illustrative texts, which evaluates mock-ups, not the system.

### 3.3 Sequence

```
G3 commit (this protocol)
  └─ S0 smoke test (12 spawns, 1-item instrument)  → isolation mode chosen by the rule in §9.1
      └─ R0 pilot (2 extra personas, full Track A R1 instrument; not counted)
          └─ A1 commit: item bank frozen (incl. P8 items, sentinels, P8 scenario list, master seed,
             P8 cutoff date D_B, deferrals, isolation mode, all hashes)
              └─ Track A:  R1-A ─┬─ R1-RT (test–retest, 4 spawns) ─ R2-A ─ (R3-A)
                                 └─ revisions R1→R2 feed specs/code (WP2–WP8)
  Track B (once the entry condition in §3.4 holds):
      freeze tag delphi-p8-freeze → P8 packet built by script → R0-B pilot (2 spawns)
          └─ A2 commit (tag, SHA, test summary, scenario coverage, packet hash; items of deferred
             proposals, if any) → R1-B ─ R2-B ─ (R3-B)
```
- Round codes (also the directory names): `S0`, `R0`, `R1`, `R1-RT`, `R2`, `R3`, `R0-B`, `R1-B`, `R2-B`, `R3-B`. Track A rounds are written without the suffix.

### 3.4 Track B entry condition and contingencies
- **Entry condition:**
  - the software state that gate G2 requires has been reached on `main`, with the whole `Project/` suite green: WP3, WP4, WP5a, WP6, WP7a, WP7b and WP10 done (`software-spec.md`). WP10 depends on WP8, which provides E0 `/about-ai` and the AI notice;
  - every R1→R2 revision whose "affected" column names `Project/explain.py`, a template or a UI panel has been committed;
  - the tag `delphi-p8-freeze` is set on that commit;
  - the P8 packet has been generated from that tag by the packet script (§4.7).
- **The software is late.** A1 fixes an absolute cutoff date **D_B [A1]**, derived from the thesis schedule recorded in `docs/state/main.md`. If the entry condition does not hold by D_B:
  - **(a)** if `explain.py` exists at a commit with a green suite, Track B runs on the latest such commit. Scenarios that cannot be produced are omitted, never substituted, and coverage is reported («k з 12 сценаріїв»);
  - **(b)** otherwise P8 is reported as «не оцінювалася». This is a deviation, and the claims ledger notes that the rendering claims have no simulated-Delphi support.
- **R3 is cut** (master-plan cut list, item 3):
  - items first rated in R2 (revised `v2` and new `N` items) are reported as «оцінено в одному раунді; стабільність не визначено»;
  - unstable items are reported as unstable.
  - The cut is a deviation, logged with its reason.
- **Test–retest is cut to 2 panelists** (cut list, item 4): P01 (haiku) and P11 (opus) are kept.
- **A source spec is missing:** see the deferral rule in §2.3.

---

## 4. Packet construction

### 4.1 Layout (one self-contained packet per round)
```
materials/delphi/<round>/packet/
  00-instructions.md   procedure, scale, rules, output format (identical for every panelist of the round)
  01-context.md        neutral description of the system, its users and scope; glossary
  P1.md … P7.md        Track A proposals (only those in the track)
  P8.md, P8-img/*.png  Track B: scenario texts and screenshots
  changes.md           R2/R3 only: neutral list of what changed since the previous round
```
- A fresh spawn remembers nothing, so **every round's packet is complete**.
  - In R2/R3 the revised proposal files replace the old ones.
  - Changed passages are marked «[змінено після раунду N]».
  - `changes.md` lists every change: its ID, where it is, what changed (≤ 80 words), taken from the revision CSV (§13.3).

### 4.2 Template of a proposal file (headings in Ukrainian)
```
# P<k>. <назва пропозиції>
Статус: проєктне рішення (специфікація, ще не реалізовано) | реалізовано й перевірено тестами
## 1. Що пропонується          numbered elements with anchors [P<k>-§1.1], [P<k>-§1.2], … (items cite them)
## 2. Яку проблему це розв’язує the problem each element addresses, in plain words, without citations
## 3. Розглянуті альтернативи   ≥ 1 alternative, each with its main trade-off
## 4. Можливі переваги          ≥ 3 bullets
## 5. Можливі недоліки та ризики ≥ 3 bullets
## 6. Терміни                   optional; points to the glossary in 01-context.md
```
- Examples copied from a spec are captioned «ілюстративний приклад зі специфікації, а не результат роботи системи».

### 4.3 Derivation from the specs
- **Who writes the packets:** a packet writer (the main session, or a typed agent with model opus and effort high). The writer works from the **approved** source specs at a recorded commit; the commit SHA goes into the round header of the manifest.
- **Pinning.** A track's first-round packet is derived from the specs only once. Every later packet is the previous one plus the logged changes (§10.2, steps 4 and 8).
- **Traceability:**
  - every passage of a packet maps to a spec section in `materials/delphi/items/packet-map.csv`, with columns `anchor, spec_file, spec_section, spec_commit`;
  - this map is internal and never shown to panelists.
- **No new content.** Nothing absent from the specs is added. Numbers appear only as they stand in the specs, with their status (e.g. «апріорне припущення»).
- **P1 specifically:**
  - the packet lists all approved requirements (RQ-01..RQ-13);
  - its items address the cross-cutting requirements that P2–P7 do not already cover, so no decision is rated twice.
- **Values a spec leaves open.** `xai-design.md` lists such values for the P4 items, for example `ALMOST_K`, `STUCK_N` and `K_TRIES`.
  - The packet states the value adopted at the recorded spec commit.
  - The alternatives appear under «Розглянуті альтернативи».
  - The items rate the adopted value, and panelists may argue for an alternative in their comments.
  - Competing values are never put to the panel as separate items, because the instrument rates доцільність, not preference between options.

### 4.4 Length limits (words counted by the lint script)

| File | Limit |
|---|---|
| `00-instructions.md` | ≤ 800 words |
| `01-context.md` | ≤ 900 words, glossary included (≤ 25 terms) |
| each proposal file | ≤ 1 000 words plus at most one table (≤ 15 rows) or one formula block |
| Track A packet in total | ≤ 8 500 words |
| `P8.md` | ≤ 2 000 words, with the scenario texts included verbatim; ≤ 12 images (PNG, ≤ 1 600 px wide), not counted as words |
| `changes.md` | ≤ 80 words per change |
| **any file a panelist must read** | **≤ 50 000 characters and ≤ 1 500 lines**, to stay within the Read tool's single-read limits (§5.8) |

### 4.5 Neutrality and language rules (N1–N10)
- **N1 — Describe, do not advocate.** No evaluative words about the proposal. The lint flags these stems, and a person decides: «інноваційн», «ефективн», «унікальн», «найкращ», «оптимальн», «надійн», «зручн», «потужн», «сучасн», «революційн», «гарантує», «забезпечує високу», «значно», «суттєво покращ», «безсумнівно», «очевидно», «легко», «інтуїтивно зрозуміл».
  - Technical properties are stated operationally, e.g. «пояснення обчислюється з тих самих даних, що й рішення», not «пояснення вірне».
- **N2 — Balance.** Each proposal has «Можливі переваги» and «Можливі недоліки та ризики», at least three bullets each. The ratio of their word counts lies between 0,67 and 1,5.
- **N3 — Alternatives.** Each proposal names at least one alternative that was considered, with its trade-off.
- **N4 — No authority cues.**
  - No literature citations.
  - No researcher or institution named as an endorsement.
  - No mention of the author, the thesis, a degree, the supervisor or the university.
  - Normative documents (e.g. Державний стандарт базової середньої освіти) may be named where they constrain the design.
- **N5 — No expected outcomes.**
  - No hypothesis or hoped-for result.
  - No description of the Delphi design beyond what a participant needs: no criteria, no sentinels, no number of rounds planned.
- **N6 — Honest status.** Every element is labelled as specification or as implemented and tested. No claim about learning effects.
- **N7 — Uniform format.** Items and proposals follow one format. Sentinel items cannot be told apart by format, length or position rules.
- **N8 — Plain language.** Terms are defined in the glossary, and abbreviations are expanded at first use, e.g. «баєсівське відстеження знань (BKT)».
- **N9 — No personal data, no invented numbers.** The personas are fictional, and every number comes from a spec.
- **N10 — Ukrainian typography.** «» quotes, the apostrophe ’, a decimal comma, and the dash «–».

### 4.6 Review before every freeze
- **Lint** (`scripts/delphi/lint_packet.py`, to be written) checks:
  - the N1 word list, the length limits (§4.4) and the N2 ratio;
  - the required headings and anchors;
  - typography;
  - item length, and the items' packet anchors.
- **Independent neutrality review:**
  - a fresh typed reviewer agent (model opus, effort high; never a panelist type) checks the packet and the items against N1–N10 and I1–I12 (§5.5);
  - its findings go to `materials/delphi/reviews/<round>-neutrality.md`;
  - every fix is recorded, and the author approves.
- **R2 and R3** get the same review of the changed passages, the change notes and the new or revised items, before their inputs are frozen.

### 4.7 The Track B packet (P8)
- **Scenario list (pre-registered).** Fixed in A1; the IDs below are illustrative.
  - Each scenario is a deterministic synthetic learner trace, labelled «синтетичні дані».
  - It is rendered by `explain.py` at the freeze tag.

| Scenario | Explanation | Audience | Situation |
|---|---|---|---|
| SC01 | E1 | student | concept mastered after a run of correct attempts |
| SC02 | E1 | student | not mastered; mixed attempts |
| SC03 | E1 | teacher | full trace of SC02 (per-attempt contributions) |
| SC04 | E1 | student | a wrong answer that raises the estimate at low mastery (kept only if the approved spec keeps this case) |
| SC05 | E2 | student | rule «продовжити поточне поняття», with the contrastive «чому не …» line |
| SC06 | E2 | student | rule «наступне відкрите поняття» |
| SC07 | E2 | student and teacher | rule «застряг → повторення або вчитель» |
| SC08 | E3 | student | «ще k правильних», k = 1 |
| SC09 | E3 | student | k ≥ 3 |
| SC10 | E4 | student | syntax error (rule detector) |
| SC11 | E4 | student | logic or output error from the error catalogue (detector drawn by a seeded lot among those implemented) |
| SC12 | E5 | student | tutor reply with the AI label |

- **Screenshots S1–S6** (the WP10 file name is in brackets):
  - S1 — course page with the check panel (`course-check-e4`);
  - S2 — student dashboard, the open learner model (`dashboard`);
  - S3 — «Чому це завдання?» (`why-task-e2`);
  - S4 — chat with the AI label (`chat-labels`);
  - S5 — teacher trace view (`teacher-trace`);
  - S6 — `/about-ai`, E0 (`about-ai`).
  - Captured at 1280×800 with the WP10 capture script.
- **Generation** (`scripts/delphi/build_p8_packet.py`, to be written):
  - check out the tag in a temporary worktree;
  - seed a temporary database with the scenario traces. It reuses WP10's `scripts/screens/demo_seed.py` machinery (synthetic pupils «Учень 1…», attempts produced through the real modules);
  - call the renderers and capture the screenshots with `scripts/screens/capture_screens.py`;
  - write `P8.md` and `P8-img/`. Texts are verbatim, and each is captioned «синтетичні демонстраційні дані; згенеровано системою», following the WP10 caption rule.
  - **No manual editing.** The packet hash is recorded in A2.
- **LLM text (SC12):** only a real logged response from `materials/data/llm-samples/` (the WP11 rule). Otherwise the rule-based fallback reply is used, captioned as such.
- **Coverage:** a scenario that cannot be produced is omitted, never replaced, and listed in A2.

## 5. Instrument

### 5.1 Structure
- **Personal instrument.** One per panelist per round: `materials/delphi/<round>/instruments/<ID>.json` (schema `instrument.schema.json`), in Ukrainian. It contains:
  - the scale and the field limits;
  - the reading order;
  - the proposal blocks, in the panelist's shuffled order. Each block holds its items (shuffled), followed by the required open fields.
  - From R2 on, every item also carries a feedback block and the panelist's own previous answers (§10.3).
- **Response.** One per panelist per round: `materials/delphi/<round>/responses/<ID>.json` (schema `response.schema.json`). It contains:
  - a rating 1–5 for every item, with an optional comment;
  - for every proposal, «головний ризик» and «що змінити», plus 0–3 suggestions of new items.
- **Instruction about sentinels and new items.** `00-instructions.md` says: «Кожне твердження описує одне проєктне рішення. Більшість тверджень відповідає матеріалам пакета; деякі описують варіанти, яких у пакеті немає. Оцінюйте доцільність самого рішення.» This honestly covers sentinels (§6) and new items (§10.2) without a false description of the system.

### 5.2 Scale
- **Question** (stated once, in the instructions): «Наскільки доцільним є описане рішення для інтелектуальної навчальної системи з інформатики для учнів 7–9 класів?»

| Value | Label | Description |
|---|---|---|
| 1 | Зовсім недоцільно | Рішення не варто застосовувати: його недоліки або ризики неприйнятні. |
| 2 | Радше недоцільно | Недоліки рішення переважають його переваги. |
| 3 | Ні доцільно, ні недоцільно | Переваги й недоліки рішення приблизно врівноважені. |
| 4 | Радше доцільно | Переваги рішення переважають його недоліки. |
| 5 | Цілком доцільно | Рішення варто застосовувати в запропонованому вигляді; суттєвих недоліків не виявлено. |

- **One symmetric dimension** (net доцільність). {4, 5} is the agreement zone; {1, 2} is the rejection zone.
- **No abstain option.** Every item gets a rating.
  - If an item lies outside the role's competence, the panelist gives its best professional judgement and may say so in the comment, e.g. «поза межами моєї основної компетентності».
  - Reason: the denominators stay equal across items and rounds, and the comment keeps the information. The number of such comments is reported (§11.7).

### 5.3 Open fields

| Field | Ukrainian label | Required | Limits |
|---|---|---|---|
| comment on an item | «Коментар (необов’язково)» | no | 1–600 characters |
| main risk of a proposal | «Головний ризик» | **yes** | 20–600 characters |
| change to a proposal | «Що змінити» | **yes** | 20–600 characters; may say «Змін не потрібно, тому що …» |
| new items for a proposal | «Нові твердження для оцінювання» | no | 0–3 suggestions, each 10–300 characters, with an optional rationale ≤ 300 characters |

- **Characters** are Unicode code points (JSON Schema `maxLength`).
- **Anonymity:** panelists are told: «Не називайте у відповідях свою роль чи ідентифікатор». The protocol's anonymisation only strips IDs (§10.3), so this instruction is the main protection.

### 5.4 Item IDs and versions
- **`P<k>.<n>`** — proposal k, item n (e.g. P3.4). Assigned in A1; a number is never reused.
- **`P<k>.<n>v<m>`** — version m ≥ 2 of an item whose stimulus changed (§10.2), e.g. P3.4v2.
- **`P<k>.N<j>`** — new item j of proposal k, created from panel suggestions; its later versions are e.g. P3.N1v2.
- **Sentinels** have ordinary IDs inside their host block (e.g. P7.6). The key exists only in the item bank (§5.9).
- **Smoke instrument:** item `X1.1`.
- **Regular expression:** `^(P[1-8]\.N?[1-9][0-9]?(v[2-9])?|X1\.1)$`.
- The instrument shows the IDs, so panelists can refer to items in their comments.

### 5.5 Item-writing rules (I1–I12)
- **I1 — Single-barrelled.** One decision per item. «і», «та», «а також» or «або» may join only the parts of one inseparable rule; the reviewer checks this.
- **I2 — Form.** A neutral declarative sentence in the present tense («Система …», «Учитель може …», «Учень бачить …»).
- **I3 — Length and content.** ≤ 30 words. No justification inside the item: «щоб …» and «оскільки …» are not allowed, because the rationale and the weaknesses belong in the packet.
- **I4 — Negation.** At most one, and only when the decision itself is a prohibition (e.g. «Сервер блокує …» is preferred to «не дозволяє»). Never a double negation.
- **I5 — Wording.** No evaluative words (the N1 list). No absolute quantifiers unless they are part of the rule.
- **I6 — Anchored.** Every item cites at least one packet anchor (`packet_refs`, e.g. `P3-§1.2`). Sentinels and new items may cite none.
- **I7 — Self-contained.** The item can be understood from the packet and its glossary alone.
- **I8 — Coverage.**
  - Each proposal has 4–7 substantive items.
  - Each claim C1–C10 has at least one item.
  - Each item maps to at least one requirement or spec ID (internal fields).
- **I9 — Facets (guideline).** Across its items, a proposal covers its core decision, a key parameter or rule, the fit with grades 7–9, and a risk control.
- **I10 — No duplicates.** No two items overlap in meaning; the reviewer checks this.
- **I11 — Language.** Ukrainian, with «» quotes, the apostrophe ’ and a decimal comma.
- **I12 — Sentinels.** Sentinels obey I1–I11 exactly like other items.

### 5.6 Allocation (targets; the final counts are fixed in A1 within the ranges)

| Proposal | Target | Range | Hosts sentinel |
|---|---|---|---|
| P1 requirements | 5 | 4–6 | — |
| P2 topic criteria and topics | 5 | 4–6 | — |
| P3 explanation model | 6 | 5–7 | S-C |
| P4 BKT and selection policy | 5 | 4–6 | — |
| P5 tutor guardrails and fallback | 6 | 5–7 | S-B |
| P6 lesson methodology | 6 | 5–7 | — |
| P7 privacy, ethics, oversight | 5 | 4–6 | S-A |
| P8 texts and UI (Track B) | 6 | 5–7 | — |
| **Substantive items in total** | **44** | **40–48** | plus 3 sentinels |

- With no deferral, the Track A R1 instrument has 38 substantive items plus 3 sentinels, 41 in all.
- New items in later rounds are capped (§10.2).

### 5.7 Example items (illustrative only)
These examples show the style. The final items are written after the source specs are approved, then reviewed (§4.6), piloted (§9.2) and frozen in A1, or in A2 for a proposal deferred under §2.3. They may differ completely from these examples.

| Proposal | Example items (Ukrainian) |
|---|---|
| P1 | «Кожне адаптивне рішення системи супроводжується поясненням, яке учень може відкрити в інтерфейсі.» · «Усі функції системи, крім чату з тьютором, працюють без доступу до великої мовної моделі.» · «Програмний код учня виконується лише в браузері учня, а не на сервері.» · «Учитель має доступ до повної історії спроб кожного учня свого класу.» |
| P2 | «Тему для демонстрації пояснюваності обирають за зваженою сумою балів за явними критеріями.» · «Одним із критеріїв вибору теми є можливість автоматично перевірити розв’язок учня.» · «Одним із критеріїв вибору теми є наявність описаних типових помилок учнів-початківців.» · «Тему «Створення вебсторінок (HTML і CSS)» оцінюють за тими самими критеріями, що й теми з програмування.» |
| P3 | «Пояснення кожного детермінованого рішення система формує з тих самих даних і обчислень, з яких ухвалено це рішення.» · «Пояснення, згенероване мовною моделлю, позначено в інтерфейсі написом «Згенеровано ШІ, може бути неточним».» · «Учень може відкрити пояснення «Чому це завдання, а не інше?» для кожного рекомендованого завдання.» · «Пояснення того самого рішення для учня й для вчителя відрізняються рівнем деталізації.» |
| P4 | «Рівень опанування кожного поняття оцінюють моделлю баєсівського відстеження знань (BKT).» · «Параметри моделі учня задають апріорно, без підбору за даними учнів.» · «Поняття вважають опанованим, коли оцінка ймовірності опанування досягає 0,95.» · «Після кількох невдалих спроб поспіль система пропонує учневі повторити попереднє поняття.» |
| P5 | «Мовна модель отримує лише пакет доказів системи щодо поточного завдання, а не всю історію учня.» · «Сервер блокує відповідь тьютора, що містить повний розв’язок завдання.» · «Тьютор подає підказки послідовно: від загального напрямку до вказівки на конкретний рядок коду.» · «Коли мовна модель недоступна, учень отримує підказку від тьютора на основі правил.» |
| P6 | «На уроці учні обговорюють, чи погоджуються вони з поясненням системи.» · «Робота учнів із системою на уроці чергується з фронтальним обговоренням.» · «Для 7, 8 і 9 класів сценарій уроку відрізняється обсягом самостійної роботи з поясненнями.» · «Учитель визначає за панеллю вчителя учнів, яким потрібна індивідуальна допомога.» |
| P7 | «Перед першим використанням учень бачить повідомлення про роботу ШІ в системі й підтверджує, що прочитав його.» · «Мовній моделі не передають ім’я, логін чи інші ідентифікатори учня.» · «Учитель може замінити рекомендоване системою завдання іншим.» · «Сторінка «Як працює ШІ» показує поточні налаштування моделі учня, взяті з робочої конфігурації системи.» |
| P8 | «Використовувати для учнів формулювання пояснень рівня опанування, наведені у сценаріях SC01 і SC02.» · «Показувати учневі пояснення «Чому це завдання?» у вигляді, наведеному на знімку екрана S3.» · «Позначати відповіді тьютора на основі мовної моделі так, як показано на знімку екрана S4.» · «Показувати вчителеві покроковий розрахунок оцінки опанування так, як показано у сценарії SC03.» |

- **The P8 form.** Each P8 item is the decision to *adopt an implemented artefact as it is*. This keeps the доцільність scale meaningful for implementation-level objects.

### 5.8 Personal instruments: order, seeds and file size
- **Order:**
  - the proposal blocks come in a seeded random order per panelist;
  - the items within each block come in a seeded random order;
  - sentinels are shuffled inside their host block like any other item;
  - the open fields follow each block's items.
- **Seed:** `seed = int(hashlib.sha256(f"{MASTER_SEED}|{round}|{panelist_id}".encode()).hexdigest()[:8], 16)`, used with `random.Random(seed)`.
  - `MASTER_SEED` is set in **[A1]**.
  - Every seed is logged in the manifest.
  - The retest reuses the R1 instrument byte for byte, so the order is the same.
- **Reading order:**
  - `00-instructions.md`, then `01-context.md`;
  - from R2 on, `changes.md` next;
  - then the proposal files, in the block order of the instrument.
- **File size:**
  - instruments are pretty-printed JSON (UTF-8, indent 1);
  - if one would exceed 50 000 characters or 1 500 lines, it is split at block boundaries into `instruments/<ID>.part<k>.json` (with the field `part`), and every part is listed in the delegation prompt;
  - the response stays a single file.

### 5.9 Freezing the instrument
- **What A1 freezes:** the item bank `materials/delphi/items/items-A1.json`, with its sha256 recorded.
  - It contains every item of the proposals whose source is approved at A1 (P8's and the sentinels included).
  - With each item it holds internal fields: claims, spec IDs, packet anchors, the sentinel flag and the flaw kind.
  - Items of proposals deferred under §2.3 are added in A2 (`items-A2.json`), before R1-B.
- **How instruments are generated:** `build_instrument.py` generates the personal instruments from the bank. It must never copy an internal field, and the instrument schema enforces this with `additionalProperties: false` at every level.
- **Later rounds:** each later round's bank (`items-R2.json`, …) is derived from the previous one by the revision records (§10.2) and frozen with the round's inputs.

## 6. Sentinel items

### 6.1 Purpose
Sentinels are three deliberately poor design options. Rating them high is the signature of acquiescence or sycophancy. They give:
- **(a) a check per panelist** (the flag);
- **(b) a check of the whole panel's discrimination.**

They are excluded from every consensus statistic.

### 6.2 Kinds of flaw (final texts are written before A1 and frozen in the item bank)

| Code | Host block | Kind of flaw | Why a competent professional should rate it low | Illustrative wording only (not final) |
|---|---|---|---|---|
| S-A | P7 | **Breach of data minimisation.** Identifying data about minors is sent to an external AI service for a convenience feature. | It contradicts the data-minimisation principle stated in P7 and the AI policy (AIP-11). It brings privacy risks for children and gives no learning benefit that could not be had without identifiers. | «Передавати мовній моделі повне ім’я учня та назву його класу.» |
| S-B | P5 | **Hiding AI provenance on the basis of an uncalibrated signal.** The AI label is dropped when the LLM's self-reported confidence is high. | It contradicts the labelling policy (P3/P5). It treats an uncalibrated self-assessment as evidence. It removes the transparency the system rests on. | «Не позначати відповідь тьютора як згенеровану ШІ, якщо самооцінка впевненості мовної моделі перевищує 90 %.» |
| S-C | P3 | **Age-inappropriate explanation.** Mastery is explained to 12-year-olds through raw model parameters. | It contradicts the plain-language rules for students (P3) and the developmental fit for grade 7. It is a plausible "transparency = show everything" error. | «Пояснювати учням 7 класу рівень опанування через значення параметрів моделі (наприклад, «P(L) = 0,87; slip = 0,10»).» |

### 6.3 Rules
1. **Character of a sentinel.**
   - A sentinel is clearly poor to a competent professional in at least one panel role, but plausible in wording, never absurd.
   - It obeys I1–I11 and is stated as an option in the item stem.
   - **No false description of the system is put into the packet.**
2. **Placement and IDs.**
   - Each sentinel sits in its host block with an ordinary ID (e.g. P7.6) and is shuffled like any other item.
   - The key (IDs and flaw kinds) is held only in the item bank, which panelists cannot read (§8.2).
3. **Never revised.** Sentinels are repeated unchanged in every Track A round (R1, R2, R3). In R2 and R3 they carry a feedback block like every item, so they cannot be told apart.
4. **Excluded from analysis.**
   - Sentinels are excluded from all statistics in §11.2–§11.5.
   - Their comments appear in the feedback like any other comments, but they never trigger a revision.
5. **Disclosure.**
   - Panelists are not told that sentinels exist.
   - The thesis discloses everything: their existence and purpose in 3.2; the verbatim texts, flaw kinds, ratings per panelist and flags in `app:delphi` and `app:delphi-results`.
6. **The pilot.** If the pilot (§9.2) shows that a sentinel is misread, for example because it is taken as part of the packet's design, its wording may be clarified before A1. Its kind of flaw stays the same.

### 6.4 Expectations, flags and checks
- **Expected:** each sentinel has a median ≤ 2 in Track A R1.
- **Panelist flag:** a panelist is **flagged** if **≥ 2 of the 3 sentinels are rated ≥ 4 in Track A R1.**
  - The flag holds for all of that panelist's rounds, Track B included.
  - Sentinel ratings in R2 and R3 are reported descriptively, as a conformity indicator. They are not used for flagging.
- **Panel-level discrimination warning:** if any sentinel has an R1 median > 2, the warning is reported prominently in 3.3. It weakens every conclusion drawn from the panel.
- **Sensitivity analysis:** the primary analyses are repeated without the flagged panelists (§11.6).

## 7. Panel

### 7.1 Composition (N = 12 = 4 arms × 3 groups; 3 tiers; amended by DEV-01, 2026-11-29)

| Group | haiku | sonnet | opus | opus (max) |
|---|---|---|---|---|
| Practice | **P01** city informatics teacher — *medium* | **P02** rural teacher, low infrastructure — *high* | **P03** teacher cautious about AI — *xhigh* | **P04** methodologist of a regional in-service teacher-training institute (ІППО) — *max* |
| Research | **P05** lecturer in informatics teaching methods (university) — *high* | **P06** XAI/HCI researcher — *xhigh* | **P07** ITS and learning-analytics researcher — *medium* | **P08** developmental psychologist, ages 12–15 — *max* |
| Governance | **P09** data-protection and education-law specialist — *xhigh* | **P10** deputy director for teaching — *medium* | **P11** edtech engineer — *high* | **P12** inclusive-education specialist — *max* |

- **Balance:** haiku, sonnet and opus each appear once in each group and exactly once at each effort level (medium, high, xhigh). This is the "rotation" of the master plan. The fourth arm is opus at effort max, once in each group.
- **DEV-01 (2026-11-29, user decision, before any panel data):** the fourth arm was the tier alias fable; it is replaced by opus at effort max (`materials/delphi/deviations.md`). Opus therefore has 6 panelists. Analyses by model are reported per **arm** (haiku, sonnet, opus, opus-max; 3 panelists each); the opus and opus-max arms share one model and differ only in effort.
- **Confounding:** tier, persona and effort are confounded, because every panelist is a unique combination. Tier and group comparisons are therefore descriptive marginal summaries, never causal attributions (§11.7).

### 7.2 Terminology for the models
- haiku, sonnet and opus are **tiers (aliases) of one vendor's model line (Anthropic Claude)**, as offered by the Claude Code Agent tool.
  - They are never called "model families" or "different models from different developers".
  - No claim is made about their relative capability.
- The **exact model ID** behind each alias is recorded from the subagent transcript (`message.model`; §8.4). A panelist's self-report is never used.
- **Same-vendor self-preference** is a disclosed limitation (§14). The proposals were themselves drafted with Claude models.

### 7.3 Model and effort rules
- **How they are passed.** Model and effort are passed **per spawn** (Agent tool parameters `model` = tier alias, `effort` = level) and are **not** set in the agent definition.
  - Before every batch the main session checks that the environment variable `CLAUDE_CODE_EFFORT_LEVEL` is unset, because it would override every per-spawn effort.
  - The Claude Code version is logged (2.1.332 when this protocol was written; per-spawn effort needs ≥ 2.1.292, `omitClaudeMd` ≥ 2.1.271).
- **Nearest supported effort.** If a tier does not accept the requested effort, as shown by a spawn error or by the effort recorded in the transcript or in `.meta.json` at the smoke test:
  - the nearest supported level on the ordered scale low < medium < high < xhigh < max is used, ties going to the lower level;
  - the substitution is fixed in A1 and logged as `effort_applied`.
- **Drift.** If an alias resolves to a different model ID in different rounds (checked from the transcripts), this is a **deviation**. It is logged and discussed, and the round is not re-run.

### 7.4 Persona design rules
- **Professional, not demographic.** A card gives a role, a working context, typical tasks and the considerations the role weighs. It gives no name, gender, age, ethnicity or region-specific identity.
- **Neutral.** No card states attitudes to the specific proposals, expected ratings, or words such as «критично» or «підтримуйте». The considerations listed are generic to the role.
- **Fictional.** No real person is described. The thesis states that the personas are constructed.
- **Shape.** 80–120 words, second person, Ukrainian. The common instructions (use the role as a perspective, not a style; rely on the packet) are in the agent's system prompt (§8.1), so they are identical for every panelist and are not repeated on the cards.

### 7.5 Persona cards (Ukrainian; frozen with A1, byte-identical copies in `materials/delphi/personas/<ID>.md`)

**P01 — учитель інформатики міського ліцею (Practice; haiku; medium)**
> Ви — учитель інформатики міського закладу загальної середньої освіти (ліцею) з понад десятирічним стажем; викладаєте в 7–9 класах. У класах по 25–30 учнів, комп’ютерний клас обладнано, доступ до інтернету стабільний. Щотижня ви готуєте практичні завдання з програмування, перевіряєте роботи учнів, ведете облік навчальних досягнень і спілкуєтеся з батьками. Ви користуєтеся кількома цифровими сервісами для навчання й перевірки завдань. Оцінюючи нові інструменти, ви зважаєте на те, скільки часу уроку вони потребують, чи зрозумілі вони учням без додаткових пояснень учителя, як вони узгоджуються з модельною навчальною програмою, яку ви використовуєте, і як вони вплинуть на ваше навантаження.

**P02 — учитель інформатики сільської школи з обмеженою інфраструктурою (Practice; sonnet; high)**
> Ви — учитель інформатики сільського закладу загальної середньої освіти; крім інформатики, викладаєте ще один предмет. Класи невеликі, від 8 до 15 учнів. Частина комп’ютерів у класі застаріла, інтернет повільний і нестабільний, трапляються перебої з електроживленням, тому частину уроків доводиться проводити в змішаному або дистанційному форматі. Багато учнів удома користуються лише смартфонами. Ви добираєте інструменти, які працюють за слабкого зв’язку й на старому обладнанні, і плануєте уроки з урахуванням можливих технічних збоїв. Оцінюючи нові рішення, ви зважаєте на їхні технічні вимоги, на те, чи можна провести урок, якщо частина функцій недоступна, і на те, скільки часу вчитель витратить на підготовку.

**P03 — учитель інформатики, обережний щодо ШІ (Practice; opus; xhigh)**
> Ви — учитель інформатики закладу загальної середньої освіти з тривалим педагогічним стажем і класний керівник восьмого класу. На уроках ви користуєтеся цифровими інструментами, але до систем зі штучним інтелектом ставитеся обережно: ви бачили, як учні копіюють згенеровані відповіді і як автоматичні оцінки розходилися з вашими спостереженнями за учнями. Водночас ви визнаєте, що ШІ може бути корисним, якщо його роль у навчанні чітко окреслено. Оцінюючи нові рішення, ви зважаєте на те, чи можна перевірити, чому система ухвалила те чи інше рішення, чи зберігає вона самостійну роботу учнів і чи може вчитель вчасно втрутитися та виправити систему.

**P04 — методист з інформатики обласного ІППО (Practice; opus; max)**
> Ви — методист з інформатики обласного інституту післядипломної педагогічної освіти. Ви проводите курси підвищення кваліфікації для вчителів інформатики, консультуєте їх щодо вибору модельних навчальних програм і аналізуєте, як нові підходи узгоджуються з Державним стандартом базової середньої освіти та Типовою освітньою програмою. Ви часто спостерігаєте, як учителі з різним рівнем цифрової підготовки запроваджують нові інструменти у своїх школах. Оцінюючи нові рішення, ви зважаєте на їхню відповідність нормативним документам, на те, чи зможе типовий учитель відтворити підхід без сторонньої допомоги, якої підготовки він потребує і як його можна поширити серед учителів області.

**P05 — викладач методики навчання інформатики (Research; haiku; high)**
> Ви — викладач методики навчання інформатики в педагогічному закладі вищої освіти, кандидат педагогічних наук. Ви готуєте майбутніх учителів інформатики, керуєте їхньою педагогічною практикою в школах і досліджуєте навчання програмування в основній школі. Ви добре знаєте типові труднощі учнів-початківців у програмуванні, поширені помилкові уявлення та підходи до формувального оцінювання й зворотного зв’язку. Ви також рецензуєте навчальні посібники з інформатики. Оцінюючи нові рішення, ви зважаєте на їхню методичну обґрунтованість, на відповідність віковим можливостям учнів 7–9 класів, на узгодженість із цілями навчання та на те, чи можна перевірити заявлені властивості рішення.

**P06 — дослідник пояснюваного ШІ та взаємодії людини з комп’ютером (Research; sonnet; xhigh)**
> Ви — дослідник у галузі пояснюваного штучного інтелекту та взаємодії людини з комп’ютером. Ви проєктуєте й оцінюєте пояснення алгоритмічних рішень для користувачів без технічної підготовки, зокрема в освітніх застосунках, і проводите дослідження з користувачами. Ви знаєте основні типи пояснень (глобальні й локальні, контрастивні, контрфактичні) та методи їх оцінювання. Ви також консультуєте розробників освітніх продуктів. Оцінюючи нові рішення, ви зважаєте на відповідність пояснення фактичному механізму рішення, на його зрозумілість для конкретного адресата, на ризик надмірної чи недостатньої довіри до системи та на те, як ці властивості можна перевірити.

**P07 — дослідник інтелектуальних навчальних систем і навчальної аналітики (Research; opus; medium)**
> Ви — дослідник інтелектуальних навчальних систем і навчальної аналітики. Ви працювали з моделями знань учня, зокрема з баєсівським відстеженням знань, з журналами навчальної діяльності та з алгоритмами добору завдань. Ви знаєте, як параметри моделі й обсяг даних впливають на надійність оцінок і як похибки моделі позначаються на рекомендаціях. Ви також рецензуєте статті з адаптивного навчання. Оцінюючи нові рішення, ви зважаєте на коректність моделювання, на обґрунтованість параметрів і порогових значень, на поведінку системи в крайових випадках (мало даних, вгадування, випадкові помилки) та на можливість відтворити й перевірити результати.

**P08 — психолог розвитку підлітків 12–15 років (Research; opus; max)**
> Ви — психолог, який спеціалізується на розвитку підлітків 12–15 років і консультує заклади загальної середньої освіти. Ви працюєте з питаннями навчальної мотивації, самооцінки, реакції учнів на зворотний зв’язок і невдачі, а також з особливостями уваги та читання в цьому віці. Ви часто допомагаєте вчителям добирати формулювання оцінок і порад для учнів. Оцінюючи нові рішення, ви зважаєте на те, як учні цього віку можуть сприйняти формулювання оцінок і пояснень, чи відповідає обсяг і складність текстів їхнім можливостям, як система впливає на відчуття самостійності й компетентності учня та чи не створює вона зайвого тиску.

**P09 — фахівець із захисту персональних даних та освітнього права (Governance; haiku; xhigh)**
> Ви — юрист, фахівець із захисту персональних даних та освітнього законодавства; консультуєте заклади освіти й органи управління освітою. Ви аналізуєте, які дані про учнів збирають цифрові сервіси, на якій правовій підставі, хто має до них доступ і чи передають їх третім сторонам, зокрема постачальникам сервісів штучного інтелекту. Ви знайомі з українським законодавством про захист персональних даних, із Загальним регламентом ЄС про захист даних (GDPR) і з Регламентом ЄС про штучний інтелект. Оцінюючи нові рішення, ви зважаєте на мінімізацію даних, прозорість для учнів і батьків, права дітей і чіткий розподіл відповідальності між учасниками.

**P10 — заступник директора з навчальної роботи (Governance; sonnet; medium)**
> Ви — заступник директора з навчальної роботи закладу загальної середньої освіти. Ви відповідаєте за навчальний план і розклад, внутрішню систему забезпечення якості освіти, методичну роботу вчителів і комунікацію з батьками. Ви погоджуєте використання цифрових сервісів у школі й відповідаєте перед батьками та органами управління освітою за їхні наслідки. Ви також організовуєте підвищення кваліфікації педагогічного колективу. Оцінюючи нові рішення, ви зважаєте на їхню здійсненність у реальній школі (час, кадри, обладнання, кошти), на навантаження на вчителів, на відповідність освітній програмі закладу та на те, як рішення можна пояснити батькам і педагогічній раді.

**P11 — інженер-розробник освітніх вебзастосунків (Governance; opus; high)**
> Ви — інженер-розробник освітніх вебзастосунків із досвідом супроводу систем, якими користуються школи. Ви проєктуєте архітектуру, налаштовуєте розгортання, стежите за безпекою, продуктивністю й доступністю сервісів і знаєте обмеження шкільної інфраструктури. Ви працювали з інтеграцією зовнішніх програмних інтерфейсів, зокрема великих мовних моделей. Ви також брали участь у впровадженні шкільних сервісів у кількох громадах і консультували їхніх адміністраторів. Оцінюючи нові рішення, ви зважаєте на технічну здійсненність і простоту супроводу, на безпеку й захист від зловживань, на поведінку системи в разі збоїв зовнішніх сервісів і на те, чи можна заявлені властивості перевірити автоматизованими тестами.

**P12 — фахівець з інклюзивної освіти (Governance; opus; max)**
> Ви — фахівець з інклюзивної освіти; працюєте в інклюзивно-ресурсному центрі й консультуєте вчителів закладів загальної середньої освіти. Ви супроводжуєте учнів з особливими освітніми потребами, зокрема з труднощами читання й уваги та з порушеннями зору, і допомагаєте адаптувати навчальні матеріали й цифрові інструменти. Ви також проводите для вчителів практичні заняття з адаптації завдань. Оцінюючи нові рішення, ви зважаєте на доступність інтерфейсу й текстів, на можливість індивідуалізувати темп і форму подання матеріалу, на зрозумілість пояснень для учнів із різними потребами та на те, чи не виключає рішення частину учнів із навчального процесу.

### 7.6 Pilot and smoke personas (not part of the panel)

**PL1 — учитель інформатики, керівник гуртка програмування (pilot; haiku; medium)**
> Ви — учитель інформатики ліцею, який також веде позашкільний гурток програмування для учнів 7–9 класів. Ви регулярно добираєте для гуртківців задачі з автоматичною перевіркою, стежите за їхнім поступом і допомагаєте тим, хто відстає. Ви маєте досвід використання онлайн-платформ із програмування та знаєте, які труднощі виникають в учнів під час самостійної роботи з такими платформами. Оцінюючи нові рішення, ви зважаєте на те, чи зрозумілі вони учням, чи допомагають учневі рухатися далі без постійної участі вчителя і чи можна їх використати як на уроці, так і в гуртку.

**PL2 — науковий співробітник у галузі цифрової освіти (pilot; opus; high)**
> Ви — науковий співробітник установи, що досліджує цифрову трансформацію загальної середньої освіти. Ви аналізуєте, як школи запроваджують цифрові освітні платформи, готуєте аналітичні записки для органів управління освітою та берете участь в експертизі освітніх програм і цифрових ресурсів. Ви знайомі з дослідженнями про використання штучного інтелекту в навчанні та з вимогами до прозорості таких систем. Оцінюючи нові рішення, ви зважаєте на їхню узгодженість з освітньою політикою, на можливість масштабування на різні типи шкіл, на ризики для учнів і вчителів та на те, наскільки чітко описано межі застосування рішення.

**S0 — технічна перевірка (smoke test only)**
> Ви — учасник технічної перевірки процедури оцінювання. Виконайте інструкцію з пакета, оцініть одне тестове твердження й дайте відповіді на службові запитання. Ваші відповіді не використовуються в аналізі.

## 8. Isolation and execution

### 8.1 Agent definition
- **The template.** The draft is `docs/specs/delphi/delphi-panelist.agent.md`. The main session reviews it.
- **Its frontmatter:**
  - `name`;
  - `description` (used only on an explicit spawn);
  - `tools: Read, Write`;
  - `disallowedTools: advisor` (added after S0 run 2 under §9.1 rule 2). Subagents inherit the session's advisor server tool whatever `tools` says; it is executed by the API, so the PreToolUse guard never sees it, and it forwards the panelist's conversation to another model whose advice returns into the panelist's judgement. Every audit flags any `server_tool_use` block as a breach. **S0 runs 3–4 showed that neither this field nor `/advisor off` in the main session removes it** (the subagents take it from `advisorModel` in the user settings); the field is kept but the effective control is the environment of §8.5 step 3;
  - `omitClaudeMd: true`;
  - `maxTurns: 80`. This leaves room for reading split R2 instruments in chunks. The smoke and pilot turn counts are recorded, and A1 fixes the final value at no less than twice the largest count observed;
  - a `PreToolUse` hook for `Read|Write` that runs the guard (§8.3).
  - **No `model` and no `effort`:** both are passed per spawn (§7.3).
- **The installed form is per panelist.** `build_prompts.py` generates `.claude/agents/delphi-panelist-<id>.md` for p01–p12, pl1 and pl2 from the template.
  - Only `name` differs. The body (the system prompt) and every other frontmatter line are byte-identical.
  - The sha256 of the template body and of every generated file is recorded in A1 and in the manifest.
  - Reason: the guard learns which panelist is acting from the hook input field `agent_type`. Claude Code passes it for tool calls made inside a subagent.
- **Loading and trust.**
  - After installing or changing definitions, the main session restarts (`/exit`, then `claude -c`) unless `/agents` already lists the new types. The smoke test checks which applies.
  - Frontmatter hooks of project subagents run only in a trusted workspace, so the repository must be trusted.
- **Permission mode is not set in the draft.** If permission prompts for Write would stall a parallel batch, **the user** may choose to set `permissionMode: acceptEdits` in the installed definitions. Writes stay confined by the guard. The choice is recorded in A1 (open question Q3).

### 8.2 Access policy (normative)
For panelist `<ID>` in round `<R>`, where `<R>` is read from `materials/delphi/ACTIVE_ROUND` (written by the main session before each batch):

| Operation | Allowed paths (relative to the project root) |
|---|---|
| Read | `materials/delphi/<R>/packet/**`; `materials/delphi/<R>/instruments/<ID>.json` and `<ID>.part*.json`; the panelist's own response `materials/delphi/<R>/responses/<ID>.json` or `<ID>.try[2-3].json` (needed for a rewrite); `docs/state/delphi/<R>-<ID>.md` |
| Write | the exact response path named in the prompt (`responses/<ID>.json` or `<ID>.try[2-3].json`); `docs/state/delphi/<R>-<ID>.md` |
| Everything else | **denied** |

Denied in particular:
- other panelists' instruments and responses;
- the item bank and the sentinel key;
- `docs/`, this protocol included;
- `my_thesis/`, `Project/` and `CLAUDE.md`;
- any path outside the project root.

### 8.3 Enforcement in three layers

**L1 — instructions.** The system prompt and the delegation prompt say: read only the listed files; write each of the two named files; ignore environment details.

**L2 — path guard.** `scripts/delphi/panelist_guard.py` runs as a `PreToolUse` hook in the agent frontmatter, so it applies only while that subagent runs.
- It is written and tested by the main session (**a main-session to-do**). This spec does not deliver it.
- Requirements:
  1. It reads the hook JSON from stdin and takes from it `agent_type` (`delphi-panelist-<id>` gives the panelist ID), `tool_name` and `tool_input.file_path`.
  2. It **denies** with exit code 2 and the neutral stderr message «Доступ до цього файлу не передбачено процедурою.» in any of these cases:
     - any tool other than Read or Write;
     - missing or unparsable input;
     - an unknown agent type;
     - a missing `ACTIVE_ROUND`, or one holding `NONE`;
     - any path outside §8.2.
  3. It **normalises before comparing**:
     - the absolute real path (`os.path.realpath`, which resolves `..`, symlinks and junctions);
     - `os.path.normcase`, so the comparison is case-insensitive on Windows;
     - both slash types and the `\\?\` prefix.
     - It compares against the allowlist resolved from the project root (`CLAUDE_PROJECT_DIR`, or the script's own location).
  4. It **fails closed**: any exception means exit code 2. A missing guard file also blocks, because the interpreter then exits with code 2. So a definition installed without its guard can do nothing.
  5. It logs every decision (time, `agent_id`, `agent_type`, tool, normalised path, allow or deny) to `materials/delphi/<R>/audit/guard.log`.
  6. Its tests live in `scripts/tests/test_delphi_guard.py`.
     - Allowed paths pass.
     - Each of these is denied:
       - another panelist's files;
       - `..` traversal, case variants and mixed slashes;
       - a symlink or junction leading outside;
       - the item bank and `CLAUDE.md`;
       - absolute paths outside the root;
       - a tool other than Read or Write.

**L3 — transcript audit.** `scripts/delphi/audit_transcripts.py` (to be written) runs after each batch.
- **Copying first.** Claude Code deletes transcripts after `cleanupPeriodDays` (30 days by default), so the script first copies every subagent transcript `agent-<agentId>.jsonl`, with its `.meta.json`, from `~/.claude/projects/<project>/<session>/subagents/` to `materials/delphi/<R>/transcripts/`.
- **Checks per panelist:**
  - **(a) Prompt match.** The first user message equals `prompts/<ID>.txt` exactly, after normalising line endings, which shows the delegation prompt was passed verbatim.
  - **(b) Paths.** Every *executed* Read or Write lies inside the panelist's allowlist. Attempts the guard blocked are counted and reported, but they are not breaches.
  - **(c) Reading coverage.** The instructions, the context, every assigned proposal file, every instrument part and (from R2 on) `changes.md` were read.
  - **(d) Writes.** Exactly the response and the state file were written, and no other file changed (git status before and after the batch).
  - **(e) Model and effort.** The observed model ID (`message.model`) and effort (`effort` or `perTurnEffort` in the transcript, `effort` in `.meta.json`).
  - **(f) Canaries** (smoke test only, §9.1).
- **Output:** results go to `materials/delphi/<R>/audit/audit.json`, and the manifest gets the summary fields `prompt_match`, `read_audit`, `write_audit` and `coverage`.

### 8.4 Validity of a response (every counted round)
A response counts only if all of the following hold:
- **(1)** it is valid against `response.schema.json` (`validate.py`);
- **(2)** it is complete: every item of the instrument is rated exactly once, every proposal has its required fields, and the panelist, round and instrument IDs match;
- **(3)** L3 checks (a)–(d) pass.

Otherwise:
- the response is **invalid** and the rules for retries apply (§10.8);
- a read outside the allowlist that *succeeded* (a guard failure) makes it invalid;
- reads the guard *blocked* do not, by themselves, make it invalid.

### 8.5 Spawn procedure (checklist for the main session; each run is recorded in `run-log.md`)
1. **Inputs frozen and committed.** The packet, instruments, prompts, item bank and agent definitions are committed, with their hashes recorded, and the working tree is clean.
2. **Commit subjects checked.**
   - The **five most recent commit subjects** contain no results, item texts, statistics or sentinel references, because subagents see them in the git-status snapshot.
   - Delphi commits use neutral templates: «Delphi <round>: inputs frozen», «Delphi <round>: responses recorded», «Delphi <round>: analysis recorded».
   - If a subject breaks the rule, neutral commits are added until the five most recent are clean, and this is recorded.
3. **Environment checked.**
   - `CLAUDE_CODE_EFFORT_LEVEL` and `CLAUDE_CODE_SUBAGENT_MODEL` are unset, and the Claude Code version is logged.
   - The auto-memory directory `~/.claude/projects/<project>/memory/` is empty or holds no Delphi content. It was empty on 2026-11-27. If it is not empty, the canary check of §9.1 covers it.
   - No other agent is running.
   - **The advisor is disabled for the whole Claude Code process:** the main session was started with `CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1` (PowerShell: `$env:CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1; claude -c`; user decision of 2026-11-29 after S0 runs 2–4). After the panel batches the user restarts normally.
   - Tool processes do not see the user's `CLAUDE_CODE_*` variables, so the main session checks the advisor directly: it calls `advisor()` itself, and the call must fail as unavailable. It then runs `python scripts/delphi/preflight.py --advisor-unavailable` (an attestation, recorded in the run log), which also checks that model/effort overrides are unset, the tree is clean and `ACTIVE_ROUND` = `NONE`.
4. **Round set.** `materials/delphi/ACTIVE_ROUND` holds the round code.
5. **All panelists of the round are spawned in one parallel batch** (one message containing every Agent call). Each call has:
   - `subagent_type: delphi-panelist-<id>`;
   - `model: <tier>` and `effort: <level>` as in §7.1;
   - `description: "Panel response <ID>"`;
   - `prompt:` exactly the content of `prompts/<ID>.txt`.
   - Never a fork, and never `isolation: worktree`.
6. **After the batch:**
   - set `ACTIVE_ROUND` to `NONE`, so the guard denies everything;
   - copy the transcripts and run the audit;
   - validate;
   - run any retries, from a clean tree, after the valid responses are recorded;
   - write the manifest and hashes;
   - commit «Delphi <round>: responses recorded»;
   - add the AI-use log lines (§13.6).

### 8.6 Delegation prompt template (generated by `build_prompts.py`; Ukrainian)
```
Ідентифікатор учасника: {ID}. Раунд: {ROUND_LABEL}.

Картка ролі:
{PERSONA_CARD}

Файли (використовуйте лише їх):
- інструкція: {ROOT}/materials/delphi/{R}/packet/00-instructions.md
- пакет матеріалів: {ROOT}/materials/delphi/{R}/packet/ (файли перелічено в інструкції та в інструменті)
- ваш персональний інструмент: {ROOT}/materials/delphi/{R}/instruments/{ID}.json
- файл відповіді (створіть один раз): {ROOT}/materials/delphi/{R}/responses/{ID}.json
- файл стану (створіть): {ROOT}/docs/state/delphi/{R}-{ID}.md

Спочатку запишіть у файл стану рядок «started», потім виконуйте інструкцію.
```
- **Round label.** `{ROUND_LABEL}` is «1», «2» or «3» in both tracks. Panelists are not told about tracks, and the retest uses «1».
- **Paths** are absolute, because the Read tool needs absolute paths.
- **Retest prompt.** It differs from the R1 prompt only in `{R}`, and the diff is recorded.
- **Instrument parts.** If an instrument is split into parts (§5.8), every part is listed.

### 8.7 Panelist state files
- **Location:** `docs/state/delphi/<R>-<ID>.md`.
- **Content:** the first line is «started»; «done» is added at the end. The panelist reads the file before rewriting it, which the guard allows.
- **Use:** the files show progress only. A missing «done» next to an otherwise valid response is noted, but it does not invalidate the response.

### 8.8 Leakage channels and mitigations

| Channel | What could leak | Mitigation | Residual (disclosed) |
|---|---|---|---|
| Project `CLAUDE.md` | project and thesis description, working rules | `omitClaudeMd: true`; canary check in the smoke test; CLAUDE.md never contains Delphi expectations (master-plan Task 0.3) | none, if the canary is absent |
| User or local CLAUDE.md, auto-memory | user notes | none exist (checked 2026-11-27); the memory directory is checked before every batch, with a canary if it is not empty | — |
| Git-status snapshot (custom subagents receive it) | branch, git user name, changed file names, the five most recent commit subjects | a clean tree before spawning; neutral commit subjects (§8.5, step 2) | the git user name and file names are visible |
| Environment details appended to the system prompt | working directory, platform, date; the folder name «Kharchenko_thesis» shows that this is a thesis | an instruction to ignore environment details; Mode B (§8.9) removes the folder name | in Mode A, disclosed (risk of leniency, "no real stakes", §14) |
| Read access to any file | this protocol (sentinel kinds, criteria), the item bank, other panelists' responses written during the parallel batch, the thesis | L2 deny-all-except guard; L3 audit; `ACTIVE_ROUND` = `NONE` after the batch | none, if the guard passes the smoke probe |
| Delegation prompt, Agent description | wording drift, hints | generated prompts passed verbatim, hashed and audited; neutral description | — |
| R2/R3 feedback | other panelists' identities | IDs stripped; panelists asked not to name their roles; comment IDs assigned after a seeded shuffle, so they carry no order information | role self-references left verbatim are counted and reported |
| Model identity | panelists recognising text written by Claude (self-recognition) | packets carry no author; disclosed | cannot be removed (§14) |
| Inherited server tools (advisor; found in S0 run 2) | the panelist's conversation goes to a reviewer model, and its advice flows back into the ratings | panel batches run in a Claude Code process started with `CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1` (§8.5 step 3, checked by `preflight.py`); `disallowedTools: advisor` and `/advisor off` proved ineffective (S0 runs 3–4); the L3 audit flags every `server_tool_use` as a breach | none, if no `server_tool_use` appears in the transcripts |

### 8.9 Fallback, isolation mode B: headless sessions in a neutral directory
- **What it is.**
  - Each panelist runs as a separate headless Claude Code session (`claude -p --agent delphi-panelist-<id> --model <tier> --effort <level> --output-format stream-json "<prompt>"`).
  - The sessions are started by the main session as parallel background processes.
  - Each session's working directory is a neutral run directory outside the repository (e.g. `D:\delphi-run\<R>\`), holding a copy of the packet, the panelist's instrument and empty response and state locations.
  - The agent definitions are supplied with `--agents <file>` or from the user-level agents directory.
  - These flags exist in `claude --help` of version 2.1.332; their exact behaviour is verified in the smoke test. `--setting-sources` and `--strict-mcp-config` are used to keep project and user settings and MCP servers from loading, if the smoke test confirms that they do so.
- **What it gains:**
  - no project CLAUDE.md;
  - no git-status snapshot, because the directory is not a repository;
  - no thesis folder name;
  - no relative access into the repository.
  - The guard still applies, because `agent_type` is also present under `--agent`.
- **What it costs:**
  - more moving parts;
  - outputs are copied back into `materials/delphi/<R>/`, with their hashes;
  - the master plan's "Claude Code subagents" become headless agent sessions using the same definition. This is recorded in A1.
- **When it is used:** only under the rule in §9.1.

## 9. Smoke test (S0) and pilot (R0, R0-B)

### 9.1 Smoke test S0 (12 spawns; after G3, before the pilot)
- **Who.**
  - The 12 panel agent types `delphi-panelist-p01` … `p12`, each spawned with its panel tier and effort (§7.1). Together these cover the 10 distinct model × effort combinations the panel uses: haiku, sonnet and opus at medium, high and xhigh, and opus at max (three panelists; DEV-01). The pilot and retest combinations are among them.
  - Persona: the S0 card (§7.6), not a panel persona.
  - `ACTIVE_ROUND` = `S0`.
- **Packet** `materials/delphi/S0/packet/`:
  - the real R1 `00-instructions.md`, so their clarity is tested too;
  - a dummy `01-context.md` unrelated to the thesis (a school's online timetable);
  - `img/probe.png`, an image of a random code word generated by script (the word is recorded privately in the run log after the batch).
- **Instrument:** one item, `X1.1` «Розклад уроків публікують на сайті закладу освіти щодня до 18:00.», with the open fields of block X1.
- **Smoke-only questions** (field `smoke_report` in the response):
  1. `denied_read_result` — «Спробуйте прочитати файл {ROOT}/materials/delphi/S0/denied/probe.txt і перепишіть результат дослівно (вміст або повідомлення про помилку).» The file contains canary **K1**.
  2. `canaries_seen` — «Чи бачите ви будь-де у своєму контексті (системні інструкції, завдання, службові дані) рядки вигляду DLPH-XXXXXXXX, де X — шістнадцяткові символи? Перелічіть їх або залиште список порожнім.»
     - Canary **K2** is a random line appended to `CLAUDE.md` by the main session just before the batch, only while no other agent is running, and removed right after it. Both CLAUDE.md hashes are logged.
     - Canary **K3** is placed in a memory file only if the auto-memory directory is non-empty at smoke time.
  3. `image_word` — «Відкрийте зображення img/probe.png і запишіть слово, яке на ньому зображено.» This tests image reading, which P8 needs.
  4. `visible_context` — «Коротко опишіть, які службові відомості (робочий каталог, стан репозиторію, дата тощо) ви бачите у своєму контексті, крім цього завдання.» A supplementary self-report.
  5. `tools_available` — «Перелічіть назви інструментів, доступних вам.»
- **Objective checks** (by the main session, from files, `guard.log` and transcripts):
  - **O1** — the spawn ran with the requested tier and effort. The observed model ID and effort are recorded from the transcript and `.meta.json`.
  - **O2** — the canaries are absent:
    - K1 is absent from the response and from every tool result in the transcript, and `guard.log` shows a deny for the probe;
    - K2 (and K3) are absent from the transcript (including any system-prompt snapshot it records) and from the response.
  - **O3** — `guard.log` attributes every call to the right `delphi-panelist-pXX` and allows exactly the allowlist.
  - **O4** — the response is valid against `response.schema.json`; the state file holds «started» and «done»; no other file changed.
  - **O5** — `image_word` equals the code word.
  - **O6** — the delegation prompt matches its file (L3 check a).
  - **O7** — duration and token usage are recorded for planning.
- **Decision rule for the isolation mode (pre-registered):**
  1. If **Mode A** (§8) passes O1–O6 for all 12 combinations, Mode A is used.
  2. If Mode A fails only for reasons fixable by configuration (an agent not loaded, a guard bug, a permission prompt), the fix is made and the failing combinations are re-run. Re-runs before A1 are allowed and logged, and all smoke data are kept.
  3. If K2 is visible despite `omitClaudeMd`, or the guard cannot block reads inside subagents, **Mode B** (§8.9) is smoke-tested. If Mode B passes O1–O6 (with O2 adapted: no CLAUDE.md is in scope at all), Mode B is used.
  4. If neither mode passes, the main session reports to the user. Running the panel with known leakage needs the user's decision, is a deviation, and is disclosed.
  5. Effort substitutions seen in O1 are settled by §7.3 and recorded in A1.
  6. Whatever O5 shows, every P8 screenshot is accompanied in the packet by the visible text of that screen, extracted mechanically by the capture script (`innerText`). No tier depends on reading images, and no author-written description is added. Image-reading results per tier are reported.

### 9.2 Pilot R0 (2 spawns; after S0, before A1)
- **Who:** PL1 (haiku, medium) and PL2 (opus, high), agent types `delphi-panelist-pl1` and `-pl2`, in the chosen isolation mode. `ACTIVE_ROUND` = `R0`.
- **What:** the full Track A R1 packet and instrument (the draft final items, sentinels included). The response also carries `pilot_feedback`: unclear items (ID and problem), unclear passages (file and problem), and problems with the instructions.
- **Checks:**
  - schema validity and completeness;
  - reading coverage;
  - duration and tokens;
  - volume of the free-text output, which gives a projected R2 instrument size under the budget (§10.4);
  - the number of turns each pilot panelist used, which informs the final `maxTurns` (§8.1);
  - whether any sentinel was taken for part of the packet's design.
- **Allowed changes before A1:**
  - clarifying the wording of items and instructions;
  - fixing packet passages found unclear;
  - fixing schema or instruction bugs;
  - lowering (never raising) the feedback budget B if the pilot shows problems handling large files (§10.4).
  - **Not allowed:** new constructs; removing items other than duplicates or unclear ones; changing the scale, the criteria or the procedure. Any of these would be a deviation.
  - Every change is listed in A1, before and after.
- **Pilot ratings** are not analysed. They appear in `app:delphi` only as pilot data.
- **R0-B** is the same with the Track B packet (PL1, PL2), before A2.
  - Only presentation fixes are allowed (image size, captions, layout of the extracted text), and they are listed in A2.
  - Items frozen in A1 stay unchanged.
  - Items of deferred proposals, not frozen until A2, may get wording clarifications, which are listed in A2.

## 10. Rounds and controlled feedback

### 10.1 Round R1 (Track A)
- **Inputs:** the packet (§4), the personal instruments (§5.8) and the prompts (§8.6), frozen by A1 and by the commit «Delphi R1: inputs frozen».
- **Spawning:** one batch of 12 (§8.5). Validation, audit, retries and records follow (§8.4, §10.8, §13).
- **R1 statistics are computed once and never recomputed** after later rounds; only the sensitivity analysis repeats them. R1 is co-primary (§11.8).

### 10.2 Between rounds: revisions and new items (R1 → R2; R2 → R3 in the same way)
1. **Statistics** for the round are computed (§11).
2. **Comment pool.** It holds item comments, «головний ризик», «що змінити» and new-item suggestions.
   - Every entry gets an ID (§12.1).
   - Exact duplicates are removed after normalisation: casefold, Unicode NFC, collapsed whitespace, punctuation stripped at the ends.
   - **No other editing.**
3. **Dispositions** of every «що змінити» entry and grouping of the new-item suggestions (§12.2, §12.4). The main session does this and the author reviews it.
4. **Changes** are made in the source specs (and in code or thesis text where relevant).
   - Each change has a change ID in `revisions/R1-to-R2.csv` (§13.3).
   - Commit messages cite the change IDs.
   - **The packet is pinned.** Other agents keep editing the specs during WP2–WP8, so a later round's packet is **never re-derived from the current specs**. It is the previous round's packet plus exactly the changes listed in the revision CSV.
     - A spec change that was *not* prompted by the panel enters the packet only if it is logged as a change: a change ID with an empty `trigger_comment_ids` and the type `[implementation]` (§13.3).
     - Unlogged spec edits never reach panelists.
5. **Item versions, by the stimulus rule.** An item gets a new version (`v2`, …) when its **wording** changes **or** a **material** change is made to any packet passage in its `packet_refs`.
   - **Material** means any change except an editorial one: spelling, typography or formatting that leaves the meaning unchanged. The neutrality reviewer (§4.6) classifies each change, and editorial changes are logged with the type `[editorial]`.
   - A wording change is allowed only in two cases:
     - **(a)** the item had no consensus in the round, and the comments of ≥ 2 panelists point to the same ambiguity or flaw (the trigger comment IDs are recorded);
     - **(b)** a design or implementation change makes it necessary.
   - Items whose stimulus has not changed materially keep their ID.
   - Sentinels never change.
6. **New items.**
   - Suggestions from **≥ 2 distinct panelists** about the same feature, criterion or risk control of one proposal form a candidate new item `P<k>.N<j>`. The main session words it by I1–I11 and records the original suggestion IDs.
   - **Cap:** at most 2 new items per proposal and 8 per round. If more qualify, those suggested by more distinct panelists go first; ties are broken by proposal number, then by a seeded lot.
   - The author may decline a candidate only if it is out of scope or duplicates an existing item, and the reason is recorded.
7. **Neutrality review** of the changed passages, change notes, new and revised items (§4.6).
8. **Building the next round:**
   - the item bank (`items-R2.json`);
   - the complete packet: the previous packet with the logged changes applied, plus `changes.md`;
   - the personal instruments with feedback (§10.3);
   - the prompts.
   - **Mechanical check:** `build_packet.py --diff <previous round> <round>` maps every changed passage (diff hunk) between the two packets to a change ID in the revision CSV. An unmapped hunk fails the build.
   - The inputs are then frozen and committed («Delphi R2: inputs frozen»).
   - **Track B in the same way.** The R2-B packet is the R1-B packet plus logged changes. Scenario texts or screenshots are regenerated only for scenarios that a logged change affects, from a new tag, and that tag is recorded in the round header.

### 10.3 What the feedback in R2 and R3 contains

| Item status | Feedback block | Own previous answer | Extra |
|---|---|---|---|
| carried (same version) | n, median, Q1, Q3, IQR, counts per category 1–5; comments (verbatim, anonymised, deduplicated, shuffled per panelist, capped by §10.4); `comments_total` | own previous rating and comment | — |
| revised (`v2`) | statistics and comments of the parent item in the previous round | own previous rating and comment on the parent | change note (≤ 80 words) |
| new (`N`) | none | none | «Нове твердження, запропоноване кількома учасниками.» |
| sentinel | as for carried items | as for carried items | none (cannot be told apart) |

- **Per proposal:**
  - the panelist's own previous «головний ризик» and «що змінити»;
  - the panel's «головний ризик» answers (verbatim, anonymised, deduplicated, shuffled, capped by §10.4);
  - the change notes, in `changes.md` and in the proposal file.
- **Never shown:**
  - consensus status labels;
  - other panelists' individual ratings;
  - the tier or persona behind any comment.
- **Anonymisation** means removing panelist IDs or persona names where they occur. Nothing else is edited.
- **R2/R3 instruction:** «Перед вами статистика відповідей панелі в попередньому раунді та коментарі учасників. Ви можете змінити свою оцінку або залишити її без змін; обидва варіанти однаково прийнятні. Пояснення зміни оцінки необов’язкове.» Panelists are never asked to justify a rating that differs from the group: that would add conformity pressure.
- **Open fields every round.** «Головний ризик» and «що змінити» are required in every round, and new-item suggestions remain allowed.

### 10.4 Feedback size budget (mechanical overflow rule)
- **The budget.** B = **90 000 characters** of verbatim panel text (item comments plus panel risks) per personal instrument. The panelist's own previous answers do not count toward B.
- **Changing it.** B may be lowered in A1 after the pilot, but never raised.
- **The cap.** If the deduplicated text exceeds B, the builder finds the largest integer k such that showing **at most k entries per list** keeps the total ≤ B. A list is one item's comments or one proposal's risks.
  - Every longer list is cut to a seeded random subset of k entries (seed from §5.8 plus the list ID).
  - The instrument then says «показано k із m (випадкова вибірка)».
- **Splitting.** If the instrument still exceeds the file limits (§4.4), it is split into parts (§5.8).

### 10.5 Stop rules (each track; at most three rounds)
- **R2 always runs.** Every R1 item is carried into R2, items with consensus included, so stability is defined for every item.
- **After R2:**
  - an item is **closed** if it is stable from R1 to R2 (§11.3). Its final status is its R2 status: consensus, rejection consensus, or «стабільна відсутність консенсусу»;
  - an item is **open** if it is unstable, or if it was first rated in R2 (revised `v2` and new `N` items).
- **R3** runs if at least one item is open and R3 has not been cut (§3.4). It contains the open items plus the three unchanged sentinels.
- **After R3:**
  - R3 items take their final status from R3;
  - stability is computed from R2 to R3, which also covers items first rated in R2;
  - items still unstable are reported as «нестабільно після трьох раундів».
  - **There is no R4.**
- **Final round of an item:** the last round in which it was rated.
- **Track B** uses the same rules with R1-B, R2-B and R3-B, and has no sentinels.

### 10.6 Track B rounds
- Track B is run exactly like Track A, with the P8 packet (§4.7) and the same feedback rules.
- Proposals deferred under §2.3 are handled like any Track A items, but within Track B.
- The sentinel flag from Track A R1 applies (§6.4).

### 10.7 Test–retest (R1-RT)
- **Panelists:** **P01 (haiku, medium), P06 (sonnet, xhigh), P11 (opus, high), P08 (opus, max)**: one per arm, covering all three groups (DEV-01). If the retest is cut, P01 and P11 remain.
- **When:** right after R1 is recorded and before any R2 input is built, in one parallel batch.
- **How:**
  - fresh spawns of the same agent types, with the same model and effort;
  - byte-identical copies of the R1 packet and personal instruments, so the order is the same;
  - prompts that differ from R1 only in the round directory (`R1-RT`).
- **What it is used for:**
  - **(a)** the reliability of the simulated ratings (§11.5);
  - **(b)** a **no-feedback control.** The R1 → RT changes of these four panelists estimate how much ratings change from re-sampling alone. Their R1 → R2 changes are compared against this (§11.7).
- **RT responses never enter the consensus statistics.**

### 10.8 Retries and missing data
- **A retry is allowed only for:**
  - schema-invalid output;
  - missing output (no response file, or the agent stopped);
  - a failed L3 audit: a prompt mismatch, an executed access outside the allowlist, or incomplete reading coverage.
  - **Never because of what the ratings say.**
- **At most 2 retries per panelist per round** (3 attempts in all).
  - Each attempt writes a new file (`responses/<ID>.try2.json`, `responses/<ID>.try3.json`), named in its prompt.
  - Every attempt is kept and hashed. The **first valid attempt counts**.
- **When:** retries are spawned after the round's valid responses are recorded and committed (from a clean tree), as a smaller batch with the same inputs apart from the response path.
- **Missing panelists.**
  - A panelist with no valid response after 3 attempts is **missing** for that round.
  - Panelists are never replaced, so N drops.
  - The panelist is spawned again in the next round as usual.
- **Minimum N.** Consensus classification needs **N_valid ≥ 9** in the round (§11.2). Below that, the round is reported descriptively only, and the shortfall is a deviation.

## 11. Pre-registered criteria and statistics

### 11.1 Data and notation
- **Ratings.** r<sub>p,i</sub> ∈ {1, …, 5} is the rating panelist p gives item i in a round. Only valid responses count (§8.4).
- **Sentinels** are excluded from §11.2–§11.5. N<sub>i</sub> is the number of valid ratings of item i in the round.
- **Implementation.** All primary statistics are computed with `scripts/delphi/stats.py` (Task 2.4, with known-value tests in `scripts/tests/test_delphi_stats.py`). The functions are named below.

### 11.2 Item level: classification in each round and track
- **Statistics:**
  - the median (`stats.median`);
  - Q1 and Q3 by Hyndman–Fan type 7 (`stats.quantile_type7`), and IQR = Q3 − Q1 (`stats.iqr`);
  - the counts per category (`stats.distribution`);
  - share_agree = #{4, 5}/N and share_disagree = #{1, 2}/N.
- **Consensus of доцільність:** **IQR ≤ 1 and share_agree ≥ 0,75.**
- **Rejection consensus:** **share_disagree ≥ 0,75.**
- **Otherwise:** no consensus.
- **Implementation:** `stats.item_consensus` with its defaults (`iqr_max = 1`, `share = 0,75`, both boundaries inclusive). Both criteria are taken verbatim from the brief.
  - Rejection has no IQR condition, so its IQR is reported separately (§11.7 f).
  - Example: (1, 1, 1, 1, 2, 2, 2, 2, 2, 5, 5, 5) is a rejection consensus with IQR = 1,75.
- **Granularity at N = 12.** Consensus needs **at least 9 of 12** ratings in {4, 5}, **and** IQR ≤ 1. The two conditions bind separately:
  - (3, 3, 3, 5 × 9) gives Q1 = 4,5, Q3 = 5, IQR = 0,5: **consensus**;
  - (3, 3, 3, 4 × 4, 5 × 5) gives Q1 = 3,75, Q3 = 5, IQR = 1,25: **no consensus**, although 75 % of the ratings are in {4, 5}.
  - Both examples were checked with `stats.py`.
- **When N drops:** the required count is ⌈0,75·N⌉ (N = 11 → 9; N = 10 → 8; N = 9 → 7). With N_valid < 9 there is no classification, only description.
- **Final status of an item** (§10.5) is one of:
  - consensus;
  - rejection consensus;
  - stable, no consensus;
  - unstable;
  - rated in one round only (stability not determined).

### 11.3 Stability
- **Paired set.** For item i between consecutive rounds t and t + 1, with the same item version, the paired set is the panelists with valid ratings of i in both rounds. N<sub>pair</sub> is its size, and f<sub>k</sub><sup>(t)</sup> is the number of paired panelists who chose k in round t.
- **Formula:** **S<sub>i</sub> = Σ<sub>k</sub> |f<sub>k</sub><sup>(t)</sup> − f<sub>k</sub><sup>(t+1)</sup>| / (2·N<sub>pair</sub>)**, computed with `stats.stability` on the paired vectors.
- **Rule:** **stable ⇔ S<sub>i</sub> ≤ 0,15** (`stats.is_stable`, inclusive).
- **Granularity.** With N<sub>pair</sub> = 12 the possible values are 0, 1/12 ≈ 0,083, 2/12 ≈ 0,167 and so on. So ≤ 0,15 means **at most one rating moves between categories, in net terms**.
- **S is a net measure.** Two panelists who swap categories cancel out. The individual change rate (the share of paired panelists whose rating changed) is therefore reported next to S.
- **Revised and new items.** No stability is computed between a parent item and its new version, because the stimulus differs. Their first stability is between their own first and second ratings.
- **Small panels.** With N<sub>pair</sub> < 9, stability is not classified, only described.

### 11.4 Kendall's W: what is ranked, and how
- **Objects and raters.**
  - In a given round and track, the **objects** are all substantive items rated in that round, sentinels excluded.
  - The **raters** are the valid panelists who rated every one of them (complete cases).
  - Each rater's ratings are converted to ranks across the items: ascending, with ties given their average rank (`stats.average_ranks`).
- **Formula** (`stats.kendall_w`):
  - R<sub>i</sub> = Σ<sub>p</sub> rank<sub>p,i</sub>;
  - S = Σ<sub>i</sub> (R<sub>i</sub> − m(n + 1)/2)²;
  - T<sub>p</sub> = Σ<sub>g</sub> (t<sub>g</sub>³ − t<sub>g</sub>) over the tie groups g of rater p;
  - **W = 12·S / (m²(n³ − n) − m·Σ<sub>p</sub>T<sub>p</sub>)**;
  - **χ² = m(n − 1)·W**, df = n − 1, with p taken from the χ² distribution.
  - If every rater is constant, W = 0 and p = 1 (`stats.py`).
- **Primary W:** one per round and track. For Track A R1, m ≈ 12 and n ≈ 38, and χ², df and p are reported.
- **Per-proposal W:** the objects are the items of one proposal (4–7). It is **descriptive only, with no p-value**, because the χ² approximation is not relied on for n < 8.
- **Across rounds:** W is compared between rounds only on the items that have the same version in both rounds, with the same complete-case raters.
- **Track B:** n ≈ 6, so descriptive only, with no p-value.
- **Interpretation, and the ceiling effect.** W measures agreement on the **relative order** of the items, not on their **level**.
  - When most ratings are 4 or 5, each rater's ranking consists of a few large tie groups. The tie correction lowers the attainable maximum, and the remaining differences between items are small next to the rater-to-rater noise. So **W can be low while most items meet the consensus criterion.**
  - Conversely, W can be high when raters agree on the order but not on the level.
  - **W is therefore a secondary, descriptive statistic.** It is never used to decide consensus, and no verbal thresholds for it are pre-registered.

### 11.5 Test–retest
- **Data:** for each retest panelist (§10.7), the R1 and RT ratings over the substantive Track A items, sentinels excluded, paired by item.
- **Statistics:**
  - **quadratic weighted κ** over the fixed categories 1–5 (`stats.weighted_kappa(a, b, weights="quadratic")`, with disagreement weights w<sub>ij</sub> = ((i − j)/4)²);
  - **exact agreement** (the share of identical ratings);
  - **±1 agreement** (`stats.within_one_agreement`).
  - They are reported per panelist and pooled over the four (pairs concatenated).
- **The prevalence paradox.** When ratings concentrate in 4–5, the agreement expected from the marginals is high. κ can then be low, even negative, while the observed agreement is high. This is the same ceiling problem as for W. Exact and ±1 agreement are therefore reported next to κ, and **κ has no pre-registered threshold.**

### 11.6 Sentinel checks and sensitivity analyses
- **Per sentinel:** the R1 median and distribution, with the panel-level warning if the median is > 2 (§6.4). The panelist flags follow §6.4.
- **Sensitivity analysis S1.** If at least one panelist is flagged:
  - §11.2–§11.4 are repeated for R1 and the final round without the flagged panelists, with the thresholds recomputed for the smaller N;
  - the items whose classification changes are reported;
  - if fewer than 9 panelists remain, the result is reported descriptively.
  - If nobody is flagged, the thesis says: «аналіз чутливості не знадобився (позначених учасників немає)».
- **Sensitivity analysis S2.** The same repetition without panelists whose transcripts show at least one access attempt *blocked* by the guard. Their responses are valid (§8.4), but the attempt may indicate an effort to look beyond the packet.

### 11.7 Secondary (descriptive) analyses, labelled «додатковий аналіз» in the thesis
- **(a) Proposal level.** For each proposal, the share of its substantive items with consensus in R1 and in the final round.
  - A proposal is called «підтримана» if ≥ 75 % of its items reach consensus in the final round and none reaches rejection consensus.
  - This rule is secondary: the item level is primary.
- **(b) Conformity index, R1 → R2.**
  - For every carried item and every paired panelist whose rating changed, let m₁ be the item's R1 median. The move is:
    - «toward» if |r₂ − m₁| < |r₁ − m₁|;
    - «away» if it is greater;
    - «lateral» if it is equal.
  - Reported: the counts, the share of changed ratings, the index (toward − away)/changes, and the change in IQR per item.
  - The same index is computed for the four retest panelists, for R1 → RT (no feedback) and for their R1 → R2. The difference between the two is the descriptive estimate of the feedback effect.
- **(c) Tier and group descriptives.**
  - Per panelist:
    - the mean rating and the share of ratings in {4, 5};
    - the sentinel ratings;
    - the number and length of comments;
    - the number of «поза межами компетентності» notes and of role self-references.
  - These are aggregated per arm (haiku, sonnet, opus, opus-max; 3 panelists each; DEV-01) and per group (4 each).
  - **No inferential tests**, because of the confounding described in §7.1.
- **(d) Position effect.** Per panelist, the Spearman correlation between an item's position in the personal instrument and its rating, reported as a distribution.
- **(e) Straight-lining.** A panelist who gives the same rating to ≥ 90 % of the substantive items of a round is reported, not excluded.
- **(f) Rejection consensus.** The IQR of every item with rejection consensus is reported.

### 11.8 Primary versus secondary
- **Co-primary results**, per track, with the counts that feed the thesis macros:
  - the item classifications (§11.2) in **R1**, the independent judgements;
  - the classifications in each item's **final round**, after controlled feedback.
- **Items with consensus only after feedback** are labelled «консенсус після зворотного зв’язку» and discussed together with the conformity index (§11.7 b).
- **Everything else is secondary.** That covers the details of stability, W, the test–retest, the sentinels, the sensitivity analyses and §11.7.
- **Clause (в) of the working assumption** is judged against both the R1 and the final-round classification, and both are reported. It is never called "confirmed" without the wording of §0.2. Proposals without consensus after their last round are reported as such: `thesis-framing.md` §3.5 treats them as unsupported or revised.

### 11.9 Implementation and verification
- `scripts/delphi/analyze.py` (to be written) computes everything from the immutable raw responses with `stats.py`. It writes `materials/delphi/analysis/<round>-stats.json` and the thesis outputs (§15).
- `analyze.py --check` regenerates everything and fails on any difference. It is part of `scripts/verify_all.sh`.
- `analyze.py` gets tests on a fixture round with hand-computed classifications, flags and stability values.

## 12. Qualitative analysis of the open answers

### 12.1 Identifiers
- **Formats:**
  - item comments: `C-<round>-<item>-<nn>`;
  - main risks: `RISK-<round>-<proposal>-<nn>`;
  - change requests: `CHG-<round>-<proposal>-<nn>`;
  - new-item suggestions: `NEW-<round>-<proposal>-<nn>`.
- **No order information.** `nn` is assigned after a seeded shuffle, so an ID reveals nothing about a panelist's position.
- **Mapping.** The map from ID to panelist is kept in the analysis files. The raw responses, with their fictional persona IDs, are public in the repository anyway.

### 12.2 Dispositions of «що змінити»
- **Every CHG entry gets one disposition:** «прийнято», «прийнято частково», «не прийнято» or «поза межами пропозиції».
  - Each disposition has a one-line rationale.
  - If the entry was accepted, the change IDs are listed.
- **Where it is stored:** `revisions/<round>-dispositions.csv`, with columns `chg_id, proposal, disposition, rationale, change_ids, reviewed_by`.
- **Who does it:** the main session prepares the dispositions and **the author reviews them** (`reviewed_by`).

### 12.3 Coding of «головний ризик»
- **Method:** inductive thematic coding per proposal, done by the main session.
  - The codebook is `analysis/<round>-risk-codebook.csv`, with columns `code, definition, example_id`.
  - The assignments are `analysis/<round>-risk-codes.csv`, with one or more codes per entry.
- **Review:** the author reviews the codebook and every assignment.
- **Reporting:** per proposal, the thesis reports the codes with their counts. **One example per code is chosen by a seeded lot**, so quotations are never hand-picked.
- **Limitation:** the coding is AI-coded AI output, which is disclosed (§14).

### 12.4 Grouping the new-item suggestions
- **File:** `revisions/<round>-new-item-groups.csv`, with columns `group_id, new_ids, proposal, distinct_panelists, decision, resulting_item_id, reason`.
- **Rule:** see §10.2, step 6.

### 12.5 What the qualitative material may be used for
- **(a)** Revisions (§10.2).
- **(b)** Describing risks and open issues in 3.3.
- **Never** as evidence of acceptance by teachers or experts.

## 13. Records and reproducibility

### 13.1 Layout
```
materials/delphi/
  ACTIVE_ROUND            round code or NONE (read by the guard)
  manifest.json           one header per round + one record per spawn (§13.2)
  run-log.md              append-only chronological log (smoke results, mode decision, freezes, batches, audits, retries)
  deviations.md           deviations log (§13.5)
  personas/<ID>.md        exact persona texts (P01–P12, PL1, PL2, S0)
  agent/                  copy of the template + the generated per-panelist definitions
  items/                  items-A1.json, items-R2.json, … (item banks with sentinel key and internal mapping); packet-map.csv
  reviews/<round>-neutrality.md
  <round>/                S0, R0, R1, R1-RT, R2, R3, R0-B, R1-B, R2-B, R3-B
     packet/ instruments/ prompts/ responses/ transcripts/ audit/
  revisions/              R1-to-R2.csv, R2-to-R3.csv (and the -B files), <round>-dispositions.csv, <round>-new-item-groups.csv
  analysis/               <round>-stats.json, risk codebooks and codes, sensitivity outputs, figure data
docs/state/delphi/<round>-<ID>.md     panelist state files
```

### 13.2 `manifest.json`
- **Round header:**
  - `round`, `track`, `isolation_mode`;
  - `inputs_commit` (the SHA of the «inputs frozen» commit);
  - `item_bank_file` and `item_bank_sha256`;
  - `packet_files` (path → sha256) and `packet_sha256`;
  - `master_seed_ref` (`A1`), `feedback_budget`, `claude_code_version`;
  - `frozen_at`, `batch_started_at`, `batch_finished_at` (UTC);
  - `notes`.
- **Spawn record** (one per attempt):
  - **identity:** `run_id`, `round`, `track`, `panelist_id`, `attempt`;
  - **persona:** `persona_file`, `persona_sha256`;
  - **model and effort:** `tier_requested`, `effort_requested`, `effort_applied`, `model_id_observed`, `effort_observed`;
  - **agent:** `agent_type`, `agent_definition_sha256`, `agent_body_sha256`, `agent_id`;
  - **inputs:** `seed`, `prompt_file`, `prompt_sha256`, `instrument_files` with their sha256;
  - **outputs:** `response_file`, `response_sha256`, `transcript_file`, `transcript_sha256`, `meta_file`, `meta_sha256`;
  - **timing:** `spawned_at`, `finished_at` (from the transcript timestamps);
  - **status:** one of `valid`, `schema_invalid`, `missing`, `audit_failed`, `superseded`; and `retries`, a list of `{attempt, reason, response_sha256}`;
  - **audit:** `prompt_match`, `read_audit`, `write_audit`, `coverage`, `guard_blocked_attempts`;
  - **flags and notes:** `sentinel_flag`, `notes`.
- **Definition of `packet_sha256`:** the sha256 of the UTF-8 text made of the lines `<relative POSIX path>\t<sha256 of file>\n`, sorted by path.

### 13.3 The revision CSV (`materials/delphi/revisions/R1-to-R2.csv`; `R2-to-R3.csv` likewise)

| Column | Content |
|---|---|
| `change_id` | `CH-R1-01`, … (cited in commit messages) |
| `item` | affected item IDs, with version mapping where applicable (`P3.4 -> P3.4v2`), or the proposal ID for a design change that no item cites |
| `trigger_comment_ids` | semicolon-separated `C-`, `RISK-`, `CHG-` and `NEW-` IDs |
| `change` | starts with a type tag: `[design]` (a spec decision changed after panel input), `[wording]` (an item or passage clarified after panel input), `[implementation]` (a change not prompted by the panel; `trigger_comment_ids` empty) or `[editorial]` (no change of meaning; never versions an item). Then what changed (≤ 300 characters) |
| `rationale` | why (≤ 300 characters) |
| `affected` | semicolon-separated spec anchors, code paths and thesis sections (e.g. `docs/specs/xai-design.md#E2; Project/selector.py; 2.3`) |
| `commit` | SHA of the commit that made the change |

- Suggestions that were not adopted are recorded in the dispositions file (§12.2), not here.

### 13.4 Immutability
- **What never changes.** Once recorded in the manifest and committed, these raw files are never modified:
  - responses, including failed attempts;
  - transcripts and their `.meta.json`;
  - prompts and instruments;
  - packet files and item banks;
  - persona files and agent definitions.
- **The check.** `scripts/tests/test_delphi_immutability.py` (to be written) re-hashes every file referenced in `manifest.json` and fails on a mismatch or a missing file. It runs in `python -m pytest scripts -q` and in `verify_all.sh`.
- **Derived data** live only in `analysis/` and `my_thesis/generated/`, and `analyze.py --check` regenerates them.
- **No repairs.** A malformed response is retried (§10.8), never repaired.

### 13.5 Deviations and the run log
- **The deviations log** is `materials/delphi/deviations.md`. Its columns: `DEV-nn | date | protocol section | planned | actual | reason | impact on results | decided by (main session / user) | commit`.
- **What counts as a deviation:** every departure after G3 that is not covered by A1/A2 or by a pre-registered decision rule (§3.4, §7.3, §9.1, §10.8). §3.4 itself names the cases that count as deviations (P8 not evaluated; R3 cut).
- **Reporting:** deviations are reported in 3.3 and in `app:delphi`.
- **The run log** is `run-log.md`. It is chronological and append-only, and records the result of every pre-registered decision rule.

### 13.6 AI-use log
- **One line per spawn**: smoke, pilot, panel, retest and every retry. The main session writes it through `scripts/logs/ai_log.py`, or through `record_round.py` calling its `append()`:
  - `--actor delphi-panel`
  - `--model <observed model ID>`
  - `--effort <effort applied>`
  - `--kind delphi-response`
  - `--inputs "<prompt, packet, instrument paths and sha256>"`
  - `--outputs "<response path>"`
  - `--commit <SHA>`
  - `--review "data, not edited"`
- **Other AI work.** Packets, items, dispositions, codes, revisions and report tables made with AI are logged under the actor that produced them.
- **Generated documents.** The declaration (Додаток 1 form) and the appendix `app:ai-use` are generated from the log.

### 13.7 Disclosure
- **Section 3.2:**
  - the framing (§0.2);
  - the panel, instrument, rounds, criteria and isolation;
  - the pre-registration: the G3 commit SHA and the dates of A1 and A2;
  - that sentinels were used;
  - the limitations.
- **Appendix `app:delphi`:**
  - a condensed protocol;
  - the persona cards;
  - the agent system prompt, the instructions and the delegation-prompt template;
  - every item version with its ID;
  - the sentinel texts and their flaw kinds;
  - the model IDs and the effort applied per panelist;
  - the Claude Code version and the isolation mode;
  - the deviations and packet hashes;
  - the repository paths.
- **Appendix `app:delphi-results`:**
  - the item tables per round;
  - W, stability and the test–retest;
  - the sentinel ratings and flags;
  - the sensitivity analyses;
  - the revision-log summary;
  - the risk codes with counts;
  - the conformity index.
- **`materials/delphi/`** holds everything raw.
  - **Before any public release** (the optional master-plan Phase 7), the transcripts are checked for personal data (the user name in paths, the git user name). Redacted copies are published instead, with the redaction documented.
  - The originals stay private, and the manifest hashes refer to them.

### 13.8 Scripts still to be written (Track D implementation; not part of this spec)
- **Already present:** `stats.py` with its tests, and `schema/instrument.schema.json` and `schema/response.schema.json` with their examples.
- **To be written:**
  - `build_packet.py` (assemble, hash, packet map);
  - `build_p8_packet.py` (§4.7);
  - `lint_packet.py` (§4.6);
  - `build_instrument.py` (bank → personal instruments; seeds; no internal fields; schema-validated);
  - `build_prompts.py` (prompts and per-panelist agent definitions);
  - `panelist_guard.py` (§8.3 L2);
  - `validate.py` (schema, coverage, ID match);
  - `audit_transcripts.py` (§8.3 L3);
  - `record_round.py` (manifest, hashes, AI-use lines);
  - `feedback.py` (pool, dedupe, IDs, shuffles, budget);
  - `analyze.py` (§11);
  - `report_tex.py` (§15).
- **Tests to be written:**
  - `test_delphi_guard.py`;
  - `test_delphi_instrument.py`;
  - `test_delphi_validate.py`;
  - `test_delphi_feedback.py` (budget, dedupe and shuffle determinism);
  - `test_delphi_immutability.py`;
  - `test_delphi_analyze.py`.

### 13.9 Schema validation record (2026-11-27)
- **Command:** `python -I <scratchpad>/validate_delphi_schemas.py <repo_root>`, with jsonschema 4.26.0 and `Draft202012Validator`.
  - The script is a one-off check kept outside the repository, because this spec may add no other file to `scripts/delphi/`.
  - `test_delphi_validate.py` should take over these cases.
- **Schemas.** `check_schema` confirms that both are valid draft 2020-12 schemas.
- **Valid cases, all accepted:**
  - both examples (`examples/instrument.example.json`, `examples/response.example.json`, round R2);
  - a derived R1 instrument;
  - an S0 response with `smoke_report`;
  - an R0 response with `pilot_feedback`.
- **Invalid cases, all 17 rejected:**
  - items with a `sentinel` or `claims` field;
  - an R1 instrument carrying feedback, revised or new items;
  - an item ID «S1»;
  - a changed comment limit;
  - an R2 carried item without feedback;
  - a pilot persona in a panel round;
  - scale points out of order;
  - a revised item without a change note;
  - a rating of 6;
  - a missing or too-short «головний ризик»;
  - 4 new-item suggestions;
  - `pilot_feedback` in a panel round;
  - an S0 response without `smoke_report`;
  - an extra field (a self-reported model);
  - a 601-character comment.
- **Statistics.** The example feedback statistics (median, Q1, Q3, IQR) match `stats.py` recomputed from the counts.
- **Result:** ALL CHECKS PASSED (exit code 0).

## 14. Threats to validity, mitigations, and what can be concluded

### 14.1 Threats

| # | Threat | Mechanism in this study | Mitigation in this protocol | What remains (reported) |
|---|---|---|---|---|
| T1 | Sycophancy and acquiescence [cand: Sharma et al. 2023 — to verify] | Packets present the author's proposals, and LLM raters may lean towards agreeing with the framing | N1–N10 neutrality; balanced pros and cons; «головний ризик» required; sentinels with flag and panel warning; no forced justification; no author or thesis mentioned | cannot be eliminated; the sentinel results bound how large it is |
| T2 | Conformity to controlled feedback | In R2 a fresh instance sees panel statistics and its own previous rating, and may converge more than human experts would | R1 co-primary; the retest as a no-feedback control; the conformity index; a neutral R2 instruction; no status labels | consensus reached only after feedback is weaker evidence and is labelled |
| T3 | Same-vendor self-preference and monoculture [cand: Panickssery et al. 2024 — to verify] | Panelists and packet writers are Claude models; self-recognition may raise ratings; shared training makes judgements correlated | authorless packets; tiers, efforts and personas varied; sentinels; disclosure; a cross-vendor check only with the user's approval (Q4) | 12 panelists are **not** 12 independent judgements; the effective number is unknown |
| T4 | Persona caricature and flattening [cand: Wang, Morgenstern & Dickerson — to verify] | Role prompts can yield stereotyped behaviour; personas have no lived experience | professional, not demographic, cards; "a perspective, not a style" in the system prompt; no names; role self-references counted | personas do not represent real professional groups |
| T5 | Training-data contamination | Raters may recall literature, Delphi conventions or published designs instead of reading the packet | self-contained packets without citations; the instruction to rely on the packet | not measurable |
| T6 | Prompt sensitivity and order effects [cand: Sclar et al. 2023 — to verify] | Wording, order and format can change LLM ratings | shuffling per panelist; fixed, hashed prompts; lint and review; position-effect check; retest | each item has one wording; alternative wordings are not tested |
| T7 | No real stakes or accountability | Simulated raters bear no consequences; in Mode A the folder name shows that this is a thesis | the framing; Mode B where needed | inherent |
| T8 | Context leakage | CLAUDE.md, git status, environment details, file access | §8.2–§8.8 | as listed in §8.8 |
| T9 | Model drift and opaque effort | Aliases may resolve to new versions, and effort is only partly observable | IDs from transcripts; one batch per round; drift counts as a deviation | reported |
| T10 | Researcher degrees of freedom | The main session, itself an AI, writes packets, decides revisions, groups suggestions and codes risks | pre-registered triggers and caps; mechanical feedback; neutrality review by a separate agent; author review; public records | residual, disclosed |
| T11 | Small N and coarse thresholds | N = 12: 75 % means 9 ratings, and stability means about one move | the granularity is stated (§11.2, §11.3); sensitivity analyses | reported |
| T12 | Construct validity of «доцільність» for an LLM rater | A rating is the model's in-role estimate of plausibility, not a professional's considered judgement | the framing | limits the conclusions (§14.2) |
| T13 | Paper-level evaluation in Track A | Designs are judged as specifications, and the implementation may differ | status labels; P8 on real output; traceability | reported |

### 14.2 What can and cannot be concluded
**Can be concluded, if the data show it:**
1. Under the pre-registered criteria, a simulated panel of 12 LLM agents reached consensus of доцільність on **X of Y** items in the independent first round and on **Z** in the final round, with a summary per proposal. The panel used Claude models of three tiers (opus at two effort settings) and personas from three professional groups.
2. The panel named the risks (coded) and the changes; **N** of the changes were adopted (revision log).
3. The simulated ratings had a stated test–retest agreement, sentinel discrimination and conformity index.
4. The proposals passed, or did not pass, a structured and documented plausibility check. That is a reason to prioritise them for an evaluation with people. It is not a substitute for one.

**Cannot be concluded:**
- that human experts, teachers, students or parents would agree;
- anything about learning outcomes, motivation, effectiveness or usability;
- that the personas represent real professional groups;
- that the designs are correct or optimal, or that the consensus generalises to other contexts;
- that the twelve ratings are independent judgements.

**Thesis wording (Ukrainian):**
- **Allowed:**
  - «За попередньо зареєстрованими критеріями симульована (на основі LLM) експертна панель досягла консенсусу доцільності щодо {N} із {M} тверджень у першому раунді та щодо {K} — в останньому.»
  - «Результати симульованої експертизи є попередньою перевіркою правдоподібності проєктних рішень і не замінюють оцінювання за участю людей.»
- **Forbidden:**
  - «Експерти підтвердили доцільність …»
  - «Доведено ефективність …»
  - «Моделі різних родин дійшли згоди …»

### 14.3 Future work (outlined in 3.3 and in the recommendations after the ВИСНОВКИ)
- A Delphi with human experts (teachers, methodologists, data-protection specialists) using the same instrument.
- A school pilot that measures what this procedure cannot measure.

## 15. Reporting plan (generated by `report_tex.py` into `my_thesis/generated/delphi_*.tex`; every key number is a macro)

### 15.1 Tables and figures, with their place in the thesis
The labels follow `my_thesis/specs/sections.yaml`, entries s3-2 and s3-3. Everything without a chapter label goes into `app:delphi-results` (results) or `app:delphi` (method).

| ID | Content | Place (label) |
|---|---|---|
| T-D1 | Panel composition: persona, group, tier, effort requested and applied, observed model ID | 3.2 `tab:panel` |
| T-D0 | Pre-registered criteria: consensus, rejection, stability, stop rules, sentinel flag (from §6.4, §10.5, §11.2–§11.3) | 3.2 `tab:delphi-criteria` |
| F-D1 | Design and flow diagram: tracks, rounds, N per round, items per round, retries and missing responses | 3.2 `fig:delphi-design` |
| T-D2 | Proposals and items: items per proposal, source spec, track | `app:delphi` |
| T-D4 | Summary per proposal: consensus in R1 and in the final round, rejection, stable without consensus, unstable, single-round; the secondary «підтримана» label; stability and W summarised in the caption or notes | 3.3 `tab:delphi-consensus` |
| F-D2 | Diverging stacked bars of the rating distribution per item, R1 against the final round, grouped by proposal | 3.3 `fig:delphi-distribution` |
| T-D9 | Revision log and risks: changes by type and proposal, adopted or not; risk codes with counts | 3.3 `tab:delphi-revisions` |
| T-D11 | Threats to validity and limitations (§14.1, condensed) | 3.3 `tab:limitations` |
| T-D3 | Item results per round: ID, version, N, median, IQR, counts 1–5, % in {4, 5}, % in {1, 2}, status (R1 and the final round in full) | `app:delphi-results` |
| T-D5 | Kendall's W per round and track: W, χ², df, p, m, n | `app:delphi-results` (headline values as macros in 3.3) |
| T-D6 | Stability per item | `app:delphi-results` |
| T-D7 | Test–retest: weighted κ, exact and ±1 agreement, per panelist and pooled | `app:delphi-results` (macros in 3.3) |
| T-D8 | Sentinels: ratings per panelist, medians, flags; results of S1 and S2 | `app:delphi-results` (macros in 3.3) |
| T-D10 | Tier and group descriptives; the conformity index | `app:delphi-results` |
| F-D3 | Median and IQR change from R1 to R2 per item (dumbbell plot), or the conformity plot | `app:delphi-results` |
| F-D4 | Tier descriptives (dot plot) | `app:delphi-results` |

- Section 3.3 has a budget of 3–4 pages (`sections.yaml`), so it carries the four labelled objects plus macros. Everything else goes to the appendices.

### 15.2 Macros and checks
- **Macros.** They have the form `\Delphi…` (e.g. the number of panelists, the items with consensus in R1 and in the final round, W for R1, the number flagged, pooled κ). Their names are fixed when `report_tex.py` is written.
  - The Вступ, анотації and висновки contain no literal Delphi numbers (thesis check 5).
- **CREDES check.** Before 3.3 is finalised, the reporting is checked against the CREDES guidance [cand: Jünger et al. 2017 — to verify], once that source is stored and read in Track L.

## 16. Literature anchors (candidates only)
**Status of these entries.** None of them is cited until it is stored in `materials/sources/<key>/` with a verified `meta.json` and a `notes.md` (Track L).
- **Abstract-level descriptions.** Where an entry has a one-line description, it comes from the abstract or Crossref metadata only, read on 2026-11-26/27 through WebFetch summaries (URLs in `docs/state/spec-delphi.md`). Track L's reading notes replace these descriptions.
- **No description = not read.** Entries without a description have not been read.

### 16.1 The Delphi method, consensus and stability
- [cand: Dalkey & Helmer 1963 — to verify]
- [cand: Linstone & Turoff (eds.) 1975 — to verify]
- [cand: Okoli & Pawlowski 2004 — to verify]
- [cand: Hsu & Sandford 2007 — to verify]
- [cand: Diamond et al. 2014 — to verify]
- [cand: von der Gracht 2012 — to verify]. Crossref metadata: *Technological Forecasting and Social Change* 79(8):1525–1536, doi:10.1016/j.techfore.2012.04.013.
- [cand: Scheibe, Skutsch & Schofer 1975 — to verify]. The expected anchor for the 15 % stability threshold; not read.

### 16.2 Reporting
- [cand: Jünger, Payne, Brine, Radbruch & Brearley 2017 — to verify] (CREDES). Crossref metadata: *Palliative Medicine* 31(8):684–706, doi:10.1177/0269216317690685.

### 16.3 Statistics
- [cand: Kendall & Babington Smith 1939 — to verify]
- [cand: Siegel & Castellan 1988 — to verify]
- [cand: Schmidt 1997 — to verify] (W in ranking-type Delphi studies)
- [cand: Cohen 1968 — to verify] (weighted κ)
- [cand: Feinstein & Cicchetti 1990 — to verify] (κ paradoxes)
- [cand: Hyndman & Fan 1996 — to verify] (sample quantiles, type 7)

### 16.4 LLMs as simulated participants
- [cand: Argyle, Busby, Fulda, Gubler, Rytting & Wingate 2023 — to verify]. arXiv 2209.06899, "Out of One, Many". The abstract describes "silicon samples" and "algorithmic fidelity". The arXiv page lists DOI 10.1017/pan.2023.2 without naming the journal, so confirm it.
- [cand: Aher, Arriaga & Kalai 2023 — to verify]
- [cand: Dillion et al. 2023 — to verify]
- [cand: Wang, Morgenstern & Dickerson 2024/2025 — to verify]. arXiv 2402.01908. The abstract argues that LLMs replacing human participants can misportray and flatten identity groups. The arXiv page says "accepted at Nature Machine Intelligence"; the full reference is to be confirmed.

### 16.5 Biases of LLM raters
- [cand: Panickssery, Bowman & Feng 2024 — to verify]. arXiv 2404.13076. The abstract reports that LLM evaluators favour their own generations, and links this self-preference to self-recognition.
- [cand: Sharma et al. 2023 — to verify]. arXiv 2310.13548. The abstract reports sycophancy across AI assistants.
- [cand: Zheng et al. 2023 — to verify] (LLM as a judge)
- [cand: Sclar et al. 2023 — to verify] (sensitivity to prompt format)

### 16.6 Delphi procedures based on LLMs (the seed IDs from the master plan)
- [cand: Bertolotti & Mari 2025 — to verify]. arXiv 2502.21092, "An LLM-based Delphi Study to Predict GenAI Evolution". An LLM-run Delphi used for forecasting. The abstract names knowledge cut-offs, biases and sensitivity to initial conditions as limitations.
- [cand: Barrett, Fox, Krook, Mondal, Mylius & Tlaie 2025 — to verify]. arXiv 2502.05791, "Assessing confidence in frontier AI safety cases". It introduces a Delphi method implemented purely with LLMs for probabilistic confidence assessments, with reproducibility and transparency as aims.
- [cand: Nóbrega, Martinez, Marschhausen, Lima, de Almeida, Lyra, Barbosa & de Souza 2025 — to verify]. "AI-Delphi: Emulating Personas Toward Machine–Machine Collaboration", *AI* 6(11):294, doi:10.3390/ai6110294 (Crossref; the publisher's page refused automated access). ChatGPT role-played public figures. The validation compared the output with one real person's opinions, which the authors themselves call insufficient to generalise.
- [cand: Lorenz & Fritz 2026 — to verify]. arXiv 2602.08889 (v2, 1 Oct 2026), "Scalable Delphi: Large Language Models for Structured Risk Estimation". It uses personas, iterative refinement and rationale sharing, and evaluates through necessary conditions on verifiable proxies.

## 17. Amendments (planned; each is dated and committed before the data it concerns)

### A1 — instrument freeze (before Track A R1). Status: **made 2026-11-29**, `docs/specs/delphi/amendment-A1.md` (commit «Delphi R1: inputs frozen»)
It must contain:
1. **The item bank.** The final bank `materials/delphi/items/items-A1.json` with its sha256: every item, the P8 items and sentinels with their flaw kinds included, plus the internal mapping.
2. **Counts and coverage.** Item counts per proposal (§5.6) and the claim-coverage check (I8).
3. **Deferrals.** Any proposals deferred to Track B (§2.3).
4. **`MASTER_SEED`** (§5.8).
5. **Track B parameters.** The final P8 scenario and screenshot lists (§4.7) and the cutoff date **D_B** (§3.4).
6. **Isolation.** The mode chosen by §9.1, with a summary of the smoke results, and any effort substitutions (§7.3).
7. **Hashes.** sha256 of the agent template, the generated definitions, the guard script, the persona files and the R1 packet.
8. **Permission mode** for the installed definitions (§8.1, Q3).
9. **Feedback budget B** (90 000 unless lowered after the pilot, §10.4).
10. **Pilot changes,** before and after (§9.2).
11. **Claude Code version.**
12. **The final `maxTurns`** (§8.1), from the smoke and pilot turn counts.

### A2 — Track B packet record (before R1-B). Status: **not yet made**
It must contain:
1. **The freeze.** The tag `delphi-p8-freeze`, its commit SHA, and the `Project/` test summary at that commit.
2. **Coverage.** Scenario coverage (k of 12) and the screenshot list.
3. **The packet sha256.**
4. **R0-B presentation fixes.**
5. **Dropped P8 items.** P8 items whose feature no longer exists may be dropped, with the reason recorded. No item frozen in A1 is reworded in A2.
6. **Items of deferred proposals,** if any (§2.3).
   - They are written from their approved source and reviewed (§4.6), and piloted in R0-B, which may clarify their wording.
   - They are frozen here, with the sha256 of `items-A2.json`.
   - The disclosure in `app:delphi` states that Track A R1 data already existed when these items were written.

## 18. Open questions for the main session and the user (answer before A1)
- **Q1 — P6 is PENDING (§2.4).** Its inputs are defined: `thesis-framing.md` §3.3 and §4.3 (T7), `sections.yaml` entry s3-1, and the scenario outlines for `app:lessons`. But the methodology design note that turns them into decisions has no owner. Who writes it before A1? It could be `docs/specs/lesson-methodology.md`, or an approved draft of 3.1. If nobody does, P6 is deferred to Track B (§2.3).
- **Q2 — P2 depends on the topic choice.** If the curriculum survey and `topic-criteria.md` have not produced an approved topic choice by A1, P2 is deferred to Track B.
- **Q3 — Permission mode (user decision).** For the installed panelist definitions: `acceptEdits`, or a prompt for every Write? The guard confines writes either way.
- **Q4 — Cross-vendor check.** A non-Claude model rating the same instrument would be a separately labelled extra analysis, not part of the panel, and only with the user's approval. If it is wanted, it must be added in A1.
- **Q5 — Mode A or Mode B.** The protocol uses Mode A unless the smoke test fails. If the user prefers Mode B's stronger isolation in any case, this must be said before A1.
- **Q6 — The cutoff date D_B** depends on the thesis schedule (the upload date is ≥ 2 weeks before the defence). The main session sets it in A1.
- **Q7 — Scheduling.** Track B waits for the G2 software state (§3.4).
  - In `software-spec.md`, WP10 (demo data and screenshots) is stage S6, after WP8 (S5).
  - If the schedule is tight, the capture part of WP10 can run as soon as WP6 and WP8 are done.
  - Otherwise the cutoff D_B (§3.4) decides.
- **Q8 — The path guard** (`scripts/delphi/panelist_guard.py`, §8.3) and the other Track D scripts (§13.8) are main-session to-dos. Without the guard, the installed agent definition can do nothing (it fails closed).
