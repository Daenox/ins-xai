# delphi-stats (Task 2.4) — state

Goal: scripts/delphi/stats.py (pure functions, stdlib+numpy/scipy) + scripts/tests/test_delphi_stats.py, TDD, known-value tests.
Rules: no git writes; do not touch scripts/delphi/schema/; PYTHONUTF8=1; final: full suite `-m "not network"`, then ai_log line, then SubagentHandback report.

## Status: DONE (39 tests green; full suite 71 passed, 2 deselected; ai_log line appended)
- [x] group 1 tests (seen failing: AttributeError on stub) + impl green (23 tests) incl. extra helper is_stable; test loads module by path as 'delphi_stats'
- [x] group 2 tests (failed AttributeError first) + impl green
- [x] full suite, ai_log line, report (pending only SubagentHandback)

## Decisions
- kendall_w degenerate (all raters constant): W=0, chi2=0, p=1 (no evidence of concordance), keys exactly {W,chi2,df,p,m,n}
- weighted_kappa: expected disagreement 0 only when both vectors are the same constant -> kappa=1.0
