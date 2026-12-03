# ADR-004 — Evaluation by a simulated Delphi panel of Claude subagents

- Status: accepted (2026-11-27). User decision (2026-11-26): no school pilot; proposals are evaluated by a simulated Delphi panel of Claude models acting as simulated experts, run as Claude Code subagents. Protocol: `docs/specs/delphi-protocol.md` (pre-registration, gate G3; items frozen by amendment A1).

## Decision
- 12 panelists = 4 arms of 3 model tiers of one vendor (haiku, sonnet, opus, and opus at effort max, which replaced fable on 2026-11-29 by user decision, protocol DEV-01) × 3 groups (practice, research, governance), persona cards, fresh spawn per panelist, a Read/Write-only panelist agent behind a path guard, personal shuffled instruments with logged seeds, immutable raw responses with sha256 manifest.
- Two tracks: Track A (P1–P7 at spec level, R1 → R2 → optional R3); Track B (P8 explanation texts and UI, mini-Delphi after gate G2).
- Pre-registered criteria (consensus IQR ≤ 1 and ≥ 75 % in {4,5}; stability ≤ 15 %; Kendall's W; test–retest κ_w), sentinels, sensitivity analysis.
- Reported everywhere as «симульована (на основі великих мовних моделей) експертна оцінка»: a plausibility check of designs, not human expert opinion and not evidence of learning effects; prompts, models, efforts and raw outputs are disclosed (AI policy AIP-09, AIP-10; Закон № 4742-IX Art. 8 п. 4).

## Consequences
- Limitations (same-vendor self-preference, sycophancy, persona caricature, prompt sensitivity, no real stakes) are part of 3.3 and the conclusions; a real Delphi and a pilot are future work.
- Tooling in `scripts/delphi/`; statistics tested against known values (`scripts/tests/test_delphi_stats.py`).
