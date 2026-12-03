# editor-ch2-final — state

**Task:** Task 15 of `docs/plans/2026-12-01-delphi-reporting-and-final-sections.md` (with D44: no trimming; only the float spill into ch2 conclusions). Brief: `docs/plans/2026-12-01-writer-brief-final-sections.md`.
Owns `my_thesis/chapters/ch2/*.tex`; TT-6 marker only in `my_thesis/appendices/app-curriculum.tex`.

## Status: DONE (2026-12-02; resumed after usage-limit stop; checkpoint a0830c8 by main)

## Done
- s2-1: l.41 TT-6 (grade per programme), l.94 TT-5 (replaces «Частина оцінок K5 попередня…»; K4 sentence kept as l.95), l.98 P2 result (Proposal-Two macros), l.99 F-P2-1
- s2-3: l.45–47 P4 stub replaced (P4.2/P4.4 «стабільна відсутність консенсусу», P4.N1 «нестабільно після трьох раундів», P4 not «підтримана», ProposalFour macros, pointer 3.3)
- s2-5: l.68–69 TT-23 (deployment conditions, no HTTPS check, backups = author's recommendation)
- s2-6: l.36 \input{generated/sim_tables} moved up after its referencing paragraph (layout fix); l.42 TT-14
- app-curriculum.tex l.235: `% TT: TT-6` on caption of tab:curr-stage2-why (only change)
- final scratch build th-E: exit 0, no overfull, no missing chars, no undefined refs; ch2 41–69 (29 pp, baseline 28); concl 68–69 (baseline 66–68), no floats inside; p.67 float page with both sim tables (~3/4 full)
- variants tried: A (tables at end), B (before «Межі»), C (local floatpagefraction), F (topfraction+floatpagefraction) — no gain; the two tables (~0.75 page) exceed topfraction, so the scoped hack was dropped
- section checks s2-1, s2-3, s2-5, s2-6, ch2-concl: 0 fail 0 warn; check_thesis_paths exit 0
- AI-use line: docs/logs/ai-use/editor-ch2-final.jsonl

## Findings (reported)
- GAP: tab:curr-stage2-why l.254 «Повторення» and topic-criteria §7 T-c omit Бондаренко; mp-bondarenko text.md l.624–629, 676 (PDF p.9–10, grade 7) names «розгалуження, повторення». 2.1 says «у 7-му в п’яти програмах». Bondarenko also has lists in grade 7 (PDF p.10) besides arrays in grade 9.
- tab:sim-sensitivity is only in generated/sim_tables_extra.tex, never \input (file also has tab:sim-policies, unexplained adaptive-vs-fixed numbers). TT-14 sentence has no table reference.
- Sensitivity grid = pure model computation (sim_metrics.sensitivity_cell), not synthetic learners as the CSV says; «рекомендації до сітки не входять» read as: the grid does not cover selector recommendations (cf. P4.N1).
