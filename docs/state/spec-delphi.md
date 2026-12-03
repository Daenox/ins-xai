# State: spec-delphi (Phase 1 spec agent)

Status: DONE (2026-11-27) — awaiting main-session review and the G3 commit (no git writes by this agent)

## Task (as given)
Write `docs/specs/delphi-protocol.md` — the pre-registration of the simulated (LLM-based) Delphi
panel (gate G3: committed before any panelist runs; later changes = logged deviations). Also:
- `docs/specs/delphi/delphi-panelist.agent.md` (draft custom agent: tools Read, Write; neutral prompt)
- `scripts/delphi/schema/instrument.schema.json`, `scripts/delphi/schema/response.schema.json`
  (JSON Schema 2020-12) + one example each in `scripts/delphi/schema/examples/`; validate with jsonschema.
- No other files in `scripts/delphi/`. No git writes. No subagents/panelists. No Claude attribution.
- End: AI-use log line via `python scripts/logs/ai_log.py --actor spec-delphi --model claude-opus-5-5 --effort max --kind spec --inputs ... --outputs ...`
- Final report <= 300 words via SubagentHandback.

Required contents of the protocol: purpose/framing + AI-policy consequences; P1–P8 + explicit
round-structure decision (P8 needs real software output WP2–WP6); packet construction; instrument
(40–48 items, 5-pt доцільність scale with Ukrainian anchors, comment <= 600 chars, «головний ризик»,
«що змінити», new-item suggestions, ID scheme P3.4/P3.4v2, item-writing rules + 3–4 example items per
proposal); sentinels (3); panel N=12 (4 tiers x 3 groups; since 2026-11-29: 4 arms, fable replaced by opus/max, DEV-01) + 12 persona cards (Ukrainian, 80–120 words);
isolation (agent type, fresh spawn, packet dirs, shuffled instruments, state files, leakage/CLAUDE.md);
smoke test + pilot; rounds R1/R2/(R3) + feedback + stop rules; pre-registered criteria (consensus,
rejection, stability, Kendall W + tie correction + chi2, test–retest with quadratic weighted kappa);
records (revisions CSV, manifest.json, immutability test, deviations log); threats to validity;
literature candidates (arXiv 2502.21092, 2502.05791, MDPI AI 6(11):294, arXiv 2602.08889).

## Done
- 2026-11-26: orientation complete (inputs read, docs checked, seed abstracts read — see below).
- 2026-11-26: advisor consulted; design accepted with required additions (see "Decisions" below).
- 2026-11-27 (resumed after usage-limit stop): auto-memory dir
  ~/.claude/projects/C--Users-Daenox-Desktop-Kharchenko-thesis/memory/ is EMPTY (checked read-only);
  scripts/delphi/stats.py now exists (commit 8f6f60e) — align definitions with it.

- 2026-11-27: read stats.py (median, quantile_type7, iqr, distribution, item_consensus [rejection has no
  IQR condition = task wording], stability [equal N], is_stable, average_ranks, kendall_w [tie-corrected,
  degenerate W=0], weighted_kappa, within_one_agreement) and state files of delphi-stats (DONE),
  spec-framing, spec-xai-software (RQ-01..RQ-14; selector R-T,R-3,R-1,R-2,R-END; BKT params 1/5,1/10,1/5,
  1/10; theta 19/20; LLM schema {reply, used_evidence, explanation, hint_level, confidence}).
- 2026-11-27: wrote docs/specs/delphi-protocol.md skeleton with §0–§3 FILLED (control, wording table,
  departures, purpose/RQ-D1..3, AI-policy table, P1–P8 table, entry conditions, round-structure decision
  O3 + sequence + Track B contingencies). §4–§18 are `<!-- FILL ... -->` markers.

- 2026-11-27: §4 (packets: layout, template, derivation, limits, N1–N10, review, P8 scenario list
  SC01–SC12 + screenshots S1–S6) and §5 (instrument: structure, scale anchors, open fields, IDs, I1–I12,
  allocation 44 + 3 sentinels, example items for P1–P8, shuffle/seed/file-size, freeze) FILLED.

- 2026-11-27: §6 (sentinels S-A P7 data minimisation, S-B P5 unlabelled AI on uncalibrated confidence,
  S-C P3 raw parameters for grade 7; rules; flag; panel warning) and §7 (composition, tiers wording,
  model/effort rules, persona rules, 12 cards + PL1, PL2, S0) FILLED. Word counts checked by script:
  P01 96, P02 98, P03 94, P04 89, P05 88, P06 86, P07 86, P08 92, P09 91, P10 89, P11 89, P12 89,
  PL1 86, PL2 86 (all within 80–120).

- 2026-11-27: §8 FILLED (agent definition + per-panelist generation; access policy; L1 instructions /
  L2 guard requirements (main-session to-do) / L3 transcript audit; validity rule; spawn checklist;
  delegation prompt template; state files; leakage table; Mode B headless fallback).

- 2026-11-27: §9 (smoke S0: 12 panel agent types, canaries K1 denied file / K2 CLAUDE.md / K3 memory,
  image probe, O1–O7, isolation-mode decision rule, innerText with every P8 screenshot; pilot R0 and R0-B)
  and §10 (R1, between-round procedure incl. stimulus rule + new-item cap 2/proposal 8/round, feedback
  table, B = 90 000 chars with uniform k cap, stop rules, Track B, retest P01/P06/P11/P08 as no-feedback
  control, retries max 2 + N_valid >= 9) FILLED.

- 2026-11-27: §11 (criteria verbatim via stats.item_consensus; granularity examples verified with stats.py:
  (3,3,3,5x9) IQR 0.5 consensus; (3,3,3,4x4,5x5) IQR 1.25 none; rejection example IQR 1.75; stability one
  move 0.083, two 0.167; W objects/raters/formula/ceiling; per-proposal W descriptive; kappa + prevalence
  paradox; sensitivity S1 flagged, S2 blocked-attempt panelists; secondary a–f; co-primary R1 + final) and
  §12 (IDs, dispositions, risk coding, new-item groups) FILLED.

- 2026-11-27: §13 (layout, manifest fields, revision CSV columns, immutability test, deviations + run log,
  AI-use lines per spawn, disclosure, scripts to write), §14 (T1–T13 + can/cannot conclude + UA wording),
  §15 (tables T-D1..10, figures F-D1..4, macros, CREDES check), §16 (literature candidates with abstract-
  level notes only for items actually read), §17 (A1/A2 required contents), §18 (Q1–Q8) FILLED.
  => protocol text complete (all FILL markers replaced).

- 2026-11-27: wrote docs/specs/delphi/delphi-panelist.agent.md (template: name, description [explicit spawn
  only], tools Read, Write, omitClaudeMd true, maxTurns 40, PreToolUse hook Read|Write -> python
  ${CLAUDE_PROJECT_DIR}/scripts/delphi/panelist_guard.py [fails closed until the guard exists]; no model/
  effort; body = Ukrainian neutral system prompt, 9 rules, identical for all panelists and rounds).

- 2026-11-27: wrote scripts/delphi/schema/instrument.schema.json, response.schema.json,
  examples/instrument.example.json (R2-P03, P5: carried P5.2 + revised P5.3v2 + new P5.N1),
  examples/response.example.json. NOT YET VALIDATED.
- 2026-11-27 (resumed again after a usage-limit stop): coordinator asks to (1) reconcile requirement IDs
  with xai-design.md (RQ-01..RQ-13, not RQ-14); (2) define the P6 packet source (thesis-framing.md §3 /
  sections.yaml 3.1) and mark it pending. New specs present: xai-design.md, software-spec.md,
  thesis-framing.md, topic-criteria.md, curriculum-survey.md, my_thesis/specs/sections.yaml.

- 2026-11-27: read new specs. Findings: requirement list = RQ-01..RQ-13 in xai-design.md §2 (software-spec
  l.50–51 flags my RQ-14 as a discrepancy); working assumption Delphi clause is (в) (thesis-framing §3.5),
  not (б); Ch.3 = 3.1 methodology, 3.2 Delphi method, 3.3 results+discussion+limitations (old 3.4 merged);
  sections.yaml labels: tab:panel, tab:delphi-criteria, fig:delphi-design (3.2); tab:delphi-consensus,
  fig:delphi-distribution, tab:delphi-revisions, tab:limitations (3.3); xai-design wording matches my
  examples/sentinels (label «Згенеровано ШІ, може бути неточним»; no ймовірність/параметр/модель, no
  decimals for pupils; confidence teacher-only «самооцінка ШІ (некалібрована)»; θ = 0,95; hint levels 1–4);
  topics still PROVISIONAL (topic-criteria §7.1 recommends Розгалуження → Повторення → Списки);
  WP10 screenshots: dashboard, course-check-e4, why-task-e2, teacher-trace, about-ai, chat-labels; G2 needs
  WP3, WP4, WP5a, WP6, WP7a, WP7b, WP10 (WP10 depends on WP8).
- 2026-11-27: protocol edits done: P1 row -> RQ-01..RQ-13 (xai-design §2); P2 row provisional status; P6 row
  + new §2.4 (P6 sources defined, PENDING, design note required before A1, else deferral); P8 row + WP10.

- 2026-11-27: remaining reconciliation edits DONE: framing line + wording table (full form «на основі великих
  мовних моделей», «консенсус симульованої панелі»); clause (в) in §1.1 and §11.8; thesis refs 3.4 -> 3.3
  (§0.1, §6.4, §12.5, §13.5, §14.3); §3.4 Track B entry = G2 software state (WP3, WP4, WP5a, WP6, WP7a,
  WP7b, WP10; WP10 needs WP8); §4.7 S1–S6 mapped to WP10 file names + reuse demo_seed/capture_screens +
  WP10 caption wording; §15 table mapped to sections.yaml labels (tab:panel, tab:delphi-criteria,
  fig:delphi-design, tab:delphi-consensus, fig:delphi-distribution, tab:delphi-revisions, tab:limitations);
  Q1 (P6 pending, sources defined) and Q7 (G2/WP10 scheduling) updated; §4.3 note on open spec values.

- 2026-11-27: VALIDATED. Command (from repo root): `PYTHONUTF8=1 python -I
  "C:/Users/Daenox/AppData/Local/Temp/claude/b8c2531c7825f149/e11f8bfc-0872-47d7-bc0a-8a303ea28083/scratchpad/validate_delphi_schemas.py"
  "C:/Users/Daenox/Desktop/Kharchenko_thesis"` -> jsonschema 4.26.0; check_schema OK for both; 5 positive
  cases accepted (both examples, derived R1 instrument, S0 smoke response, R0 pilot response); 17 negative
  cases rejected (sentinel/claims fields, R1 with feedback, ID S1, limit 500, R2 without feedback, PL1 in
  panel round, scale order, revised w/o note, rating 6, missing/short main_risk, 4 new items, pilot_feedback
  in R2, S0 w/o smoke_report, extra field, 601-char comment); example stats match stats.py. Exit 0.
  Recorded in protocol §13.9.

- 2026-11-27: consistency pass OK: 0 FILL markers, 0 RQ-14, no appendix letters, "families" only in forbidden
  contexts, every internal § reference resolves (§3.5 refs are to thesis-framing.md), agent frontmatter
  parses (no model/effort). Protocol: 1405 lines, ~125k chars.

- 2026-11-27: advisor final review -> 2 blocking fixes APPLIED: (1) deferred proposals' items are written
  after their source is approved and frozen in A2 (items-A2.json), with disclosure (§2.3, §2.4, §3.1, §3.3,
  §5.7, §5.9, §9.2, §17 A2 items 5–6); (2) packets pinned between rounds: next packet = previous + logged
  changes only; change types [design]/[wording]/[implementation]/[editorial]; editorial changes never
  version items; diff check maps every hunk to a change ID (§4.3, §10.2 steps 4–5, 8; §13.3). Non-blocking:
  maxTurns 80 (agent file + §8.1), pilot turn counts recorded, final value in A1 (item 12). §0.3 departures
  11–12 added. Re-check: 0 FILL, 0 RQ-14.

- 2026-11-27: AI-use log line appended (docs/logs/ai-use/spec-delphi.jsonl, human_review pending).

## In progress
- Nothing. Hand-off to the main session.

## Hand-off for the main session (next steps, not done by this agent)
1. Review + commit G3 (protocol, agent template, schemas, examples, this state file, AI-use log); run
   scripts/git/git_guard.py first.
2. Main-session to-dos before S0: scripts/delphi/panelist_guard.py + tests (§8.3 L2); build_prompts.py
   (per-panelist agent definitions); audit_transcripts.py; validate.py (+ port the 17 negative schema cases
   from the scratchpad validator into scripts/tests/test_delphi_validate.py).
3. Answer open questions Q1–Q8 (§18) before A1; P6 PENDING (methodology design note needed), P2 waits for
   the approved topic choice.
4. Unverified until the smoke test: omitClaudeMd effect, agent_type in hook input, guard blocking inside
   subagents, Mode B CLI behaviour, effort support per tier, image reading per tier.

## Next steps
1. Read stats.py (function names/definitions) and docs/state/{delphi-stats,spec-framing,spec-xai-software}.md.
2. Write docs/specs/delphi-protocol.md skeleton, then fill section by section (update state after each).
3. Persona cards (check 80–120 words with a script), example items, sentinels.
4. Agent draft docs/specs/delphi/delphi-panelist.agent.md (no model/effort in frontmatter; omitClaudeMd).
5. JSON Schemas + examples; validate with jsonschema; record command + result here.
6. Advisor final check; AI-use log line; mark DONE; SubagentHandback (<= 300 words).

## Decisions (binding for the draft; from my analysis + advisor 2026-11-26)
- Round structure: Track A = P1–P7 at spec level (R1 -> R2 -> optional R3); Track B = P8 (+ any
  proposal whose source spec is not approved at R1, e.g. P6) as a separate mini-Delphi with the same
  panel (R1-B -> R2-B -> optional R3-B) once WP2–WP6 output exists. ALL items (incl. P8) + the P8
  scenario list are frozen in amendment A1 before Track A R1. A1 also fixes the P8 cutoff date.
- Sentinels: all 3 in Track A R1 (look like ordinary items, e.g. P4.6; key in a guard-denied path);
  repeated unchanged every round; never revised; comments not revision triggers; flag from R1 carries
  to Track B. Written as an option in the item stem; no false system descriptions in packets.
- Carry-over: all R1 items go to R2. R3 only for unstable items + items first rated in R2 (v2/new);
  stable non-consensus closes as "stable dissensus" (refines the plan's wording). If R3 is cut,
  v2/new items are reported as single-round.
- Criteria verbatim from the task; extras labelled secondary. R1 (independent) and final round are
  co-primary. Consensus count = ceil(0.75 * N_valid) (9 of 12); min N_valid = 9.
  Stability on the paired panelist set, proportions; <= 15 % = at most one net category move at N=12.
  W: round-level over all substantive items (ranks within panelist, ties averaged, tie correction,
  chi2 df n-1); per-proposal W descriptive only; cross-round W on unchanged items only.
- No abstain option (forced 1–5). Shuffle: proposal order, then items within each block; seed =
  int(sha256("<master_seed>|<round>|<panelist>")[:8], 16); master seed fixed in A1.
- Retries only for schema-invalid/missing output or audited procedural breach; max 2; new filename;
  first valid response counts; no panelist replacement (N drops).
- Test–retest panelists: P01 (haiku), P06 (sonnet), P11 (opus), P08 (opus/max since DEV-01, was fable); if cut to 2: P01, P11.
- Isolation: agent with tools Read, Write; omitClaudeMd: true; no model/effort in frontmatter;
  PreToolUse path guard (deny-all-except allowlist; Windows path normalisation; must be shown to block a
  denied read in the smoke test) — guard script is a MAIN-SESSION TO-DO (I may not write it);
  per-panelist scoping via generated per-panelist agent definitions if Claude Code loads them, else
  round-level guard + transcript audit; transcripts copied into materials/delphi/<round>/transcripts/;
  canary inserted by the main session only while no other agents run; delegation prompt verbatim +
  hashed; neutral Agent description; clean tree + neutral commit subjects before each batch;
  fallback = headless per-panelist sessions in a neutral directory outside the repo.
- R2 feedback overflow rule: fixed text budget; uniform per-list cap k with seeded random subset.
- Feedback: dedupe exact match on normalised strings only; anonymise by stripping IDs only; panelists
  are told not to name their role in comments.
- Schemas carry R2/R3/Track B fields (feedback block, version/origin, image refs); no sentinel or claim
  fields; panelists are not asked to report their model.
- P6 has no source spec -> open question; "source spec approved" is an R1 entry condition per proposal.
- Hooks docs (code.claude.com/docs/en/hooks, read 2026-11-27): inside a subagent, PreToolUse input carries
  `agent_id` and `agent_type`; exit code 2 blocks (stderr = reason); frontmatter hooks run only while that
  subagent runs; project-subagent hooks need workspace trust; default hook shell = Git Bash on Windows;
  ${CLAUDE_PROJECT_DIR} usable. => per-panelist agent types `delphi-panelist-p01..p12, -pl1, -pl2`
  generated from ONE template (only `name` differs; body byte-identical) let the guard read the panelist
  id from agent_type. Smoke reuses the 12 panel agent types (ACTIVE_ROUND=S0) = exactly the 12 combos.
- Read tool size limits: keep each panelist-read file <= 50,000 chars / 1,500 lines; split personal
  instruments into part files if needed (schema has optional `part`). R2 verbatim budget 90,000 chars.
- Reproducibility note: LLM outputs are not re-generable; what is reproducible = procedure + analysis from
  immutable raw outputs (analyze.py --check).

## Costly findings / decisions
- Read so far: CLAUDE.md, docs/logs/decisions.md (D1–D14), docs/specs/ai-policy-requirements.md,
  master plan (Track D, C1–C11, Review Focus, amendments), docs/state/main.md, docs/state/curriculum.md
  (topics NOT chosen yet -> P2 example items must stay generic), scripts/logs/ai_log.py.
- Parallel specs (thesis-framing, topic-criteria, xai-design, software-spec, claims-ledger) NOT present yet
  at 2026-11-26 ~20:45; scripts/delphi/ has only an empty schema/ dir (stats.py not yet written).
- CLAUDE.md: no Delphi mentions (grep). No user-level ~/.claude/CLAUDE.md. No .claude/agents/ dir yet.
- Claude Code installed: 2.1.332. Env CLAUDE_CODE_EFFORT_LEVEL and CLAUDE_CODE_SUBAGENT_MODEL unset.
- Docs (code.claude.com/docs/en/sub-agents, read 2026-11-26):
  * frontmatter: name, description (required); tools (allowlist), disallowedTools, model
    (sonnet|opus|haiku|fable|full id|inherit), effort (low|medium|high|xhigh|max), permissionMode,
    `omitClaudeMd: true` (>= v2.1.271) = start WITHOUT user/project/local CLAUDE.md; hooks; maxTurns; etc.
    Unknown fields are silently ignored.
  * non-fork subagent context = own system prompt + appended environment details + task message +
    CLAUDE.md hierarchy (unless omitClaudeMd) + git status snapshot (skipped only by Explore/Plan).
  * per-invocation `model` accepts an alias only; per-invocation `effort` (>= v2.1.292) overrides the
    frontmatter effort; env CLAUDE_CODE_EFFORT_LEVEL overrides both (must be unset during rounds).
  * transcripts: ~/.claude/projects/{project}/{sessionId}/subagents/agent-{agentId}.jsonl (+ .meta.json),
    deleted after cleanupPeriodDays (30 days default) -> copy them into materials/delphi/ promptly.
  * frontmatter `hooks: PreToolUse` with a command script; exit code 2 blocks the tool call (can build a
    path guard). Windows: PowerShell or a python command.
- Local transcript check: meta.json has agentType, model (alias), effort, pickedEffortModel; transcript lines
  have message.model (actual id, e.g. claude-sonnet-5-5), effort, perTurnEffort, requestedModel, and
  tool_use blocks with inputs -> objective model logging and read-path audit are feasible.

## Sources actually read (URL, date) — abstracts/metadata only (WebFetch summaries, not full texts)
- https://code.claude.com/docs/en/sub-agents (2026-11-26; full page in two parts)
- `claude --help` (2026-11-26): flags --agent, --agents, --model, --effort, -p/--print, --setting-sources,
  --bare, --strict-mcp-config, --output-format, --no-session-persistence exist (headless fallback feasible).
- https://arxiv.org/abs/2502.21092 — Bertolotti & Mari, "An LLM-based Delphi Study to Predict GenAI
  Evolution", v1 28 Feb 2025 (LLM-run Delphi for forecasting; limits: knowledge cutoff, biases,
  sensitivity to initial conditions).
- https://arxiv.org/abs/2502.05791 — Barrett, Fox, Krook, Mondal, Mylius, Tlaie, "Assessing confidence in
  frontier AI safety cases", 9 Feb 2025 (introduces a purely LLM-implemented Delphi for probabilistic
  confidence assessments, for reproducibility/transparency).
- https://arxiv.org/abs/2602.08889 — Lorenz & Fritz, "Scalable Delphi: Large Language Models for Structured
  Risk Estimation", v1 9 Feb 2026, v2 1 Oct 2026 (personas, iterative refinement, rationale sharing;
  evaluated via necessary conditions on proxies; reports agreement with expert panels on most quantities).
- Crossref 10.3390/ai6110294 (MDPI page 403) — Nóbrega, Martinez, Marschhausen, Lima, de Almeida, Lyra,
  Barbosa, de Souza, "AI-Delphi: Emulating Personas Toward Machine–Machine Collaboration", AI 6(11):294,
  14 Nov 2025 (ChatGPT role-playing public figures; single-person validation 85 % agreement; authors say
  this is insufficient to generalise).
- https://arxiv.org/abs/2404.13076 — Panickssery, Bowman, Feng 2024, LLM evaluators recognize and favor
  their own generations (self-preference linked to self-recognition).
- https://arxiv.org/abs/2310.13548 — Sharma et al. 2023 (v4 2025), Towards Understanding Sycophancy in LMs.
- https://arxiv.org/abs/2402.01908 — Wang, Morgenstern, Dickerson, LLMs that replace human participants can
  misportray and flatten identity groups (accepted at Nature Machine Intelligence; page gives no full ref).
- https://arxiv.org/abs/2209.06899 — Argyle et al., Out of One, Many (silicon samples, "algorithmic
  fidelity"); related DOI 10.1017/pan.2023.2 (journal not named on the page -> verify).
- Crossref 10.1177/0269216317690685 — Jünger, Payne, Brine, Radbruch, Brearley 2017, CREDES, Palliative
  Medicine 31(8):684–706.
- Crossref 10.1016/j.techfore.2012.04.013 — von der Gracht 2012, Consensus measurement in Delphi studies,
  TFSC 79(8):1525–1536 (no abstract in the record).
All remain `[cand: ... — to verify]` until stored in materials/sources/ by Track L.
