# ADR-003 — Student model: Bayesian Knowledge Tracing with rule-based selection

- Status: accepted (2026-11-27). Details: `docs/specs/xai-design.md` (BKT section, DX-1..16), `docs/specs/software-spec.md` (WP3, WP4); worked example and test oracle `scripts/spec/bkt_worked_example.py`.

## Context
The thesis's main effect is explainability (D16): the system's adaptive decisions must be explained faithfully, i.e. the explanation must be computed from the same quantities that made the decision. Candidate student models: BKT, Elo/IRT-style ratings, deep knowledge tracing (DKT) and other neural models. There are no real learner data to fit parameters.

## Decision
- **Standard BKT per concept** (four parameters P(L0), P(T), P(G), P(S)), with a-priori parameters as labelled assumptions and candidate sources; one observation per task (correct if solved within 3 distinct submissions); mastery recomputed from the `attempts` log on every request (progress is derived, never stored).
- **Selection by explicit rules** (R-3 before R-1, then R-2, R-END) producing a decision record (considered/excluded with reasons, tie-break), from which the contrastive explanation E2 is rendered.
- A parameter-validity check (a wrong answer must always lower the estimate) so that the global explanation E0 stays true.

## Why not DKT/neural or fitted IRT
They need training data (none available without a pilot) and their decisions are not intrinsically interpretable; post-hoc explanations would not be faithful by construction. Elo-style ratings are interpretable but give no forward simulation as natural as BKT's «ще k розв’язаних завдань» (E3).

## Consequences
- Faithfulness is testable (replay equality; Δ decomposition sums to the estimate) — claims C1, C2.
- Validity of the a-priori parameters is not established; the thesis states this and names parameter fitting on real data as future work.
