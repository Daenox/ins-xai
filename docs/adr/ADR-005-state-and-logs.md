# ADR-005 — Working state on disk and the AI-use log

- Status: accepted (2026-11-27). Rules in `CLAUDE.md` (mandatory sections).

## Context
Work is done by a main Claude Code session and many subagents; sessions are cut off by usage limits (this happened twice on 2026-11-26/27). The academic-integrity law (Закон № 4742-IX, Art. 8 п. 4) and the KDPU AI policy (AIP-05..07) require stating where and how AI was used.

## Decision
- Every actor keeps `docs/state/<actor>.md` (goal, done with paths and commits, in progress, exact next steps, costly findings), updated after each meaningful step; interrupted agents are resumed from their transcripts and state files.
- Every AI-produced artefact is logged as one JSON line in `docs/logs/ai-use/<actor>.jsonl` (`scripts/logs/ai_log.py`); the Вступ paragraph «Використання технологій ШІ», the AI-use appendix and the declaration (Положення_ШІ, Додаток 1) are generated from this log.
- Decisions go to `docs/logs/decisions.md` (D-numbers) and ADRs; agents never commit — the main session verifies, runs `scripts/git/git_guard.py` and commits, without Claude attribution.

## Consequences
- The repository is a complete audit trail for the supervisor and for the author's verification checklists.
- `human_review` in the log stays `pending` until the author has checked the artefact; the final declaration requires the author's confirmation.
