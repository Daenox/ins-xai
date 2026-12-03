# task2.2-checks (agent `thesis-checks`) — DONE (2026-11-28)

## Goal
Build `scripts/thesis/check_thesis.py` (17 checks, draft/final modes), `scripts/thesis/gen_macros.py` (D24),
`\kdpuplural` in `my_thesis/kdpu-master.sty`, wire generated files into `main.tex` via `\InputIfFileExists`,
tests in `scripts/tests/test_checkers.py`, `scripts/tests/test_gen_macros.py`, fixtures in `scripts/tests/fixtures/thesis/`.
Report: `docs/state/thesis-checks.md`. No commits. AI log: `docs/logs/ai-use/thesis-checks.jsonl`.

## Plan
1. Orientation (master plan, sections.yaml, specs, existing tools)
2. gen_macros.py + tests
3. \kdpuplural + test
4. check_thesis.py + checks package + tests
5. Wire main.tex, build, validate
6. Run draft/final, write report

## Done
- gen_macros.py + tests (8 passed): scripts/thesis/gen_macros.py, scripts/tests/test_gen_macros.py; real macros.tex generated; AI log entry 1 written.
- kdpuplural: block `% >>> kdpuplural`..`% <<< kdpuplural` appended to my_thesis/kdpu-master.sty; fixture scripts/tests/fixtures/thesis/kdpuplural/plural.tex; tests in test_gen_macros.py (10 passed, LuaLaTeX run).

## In progress
DONE (tests 110 passed: test_checkers 100 + test_gen_macros 10): checks package scripts/thesis/checks/{core,tex,text_checks,build_checks,sources,structure,spelling,meta}.py,
CLI scripts/thesis/check_thesis.py, fixtures scripts/tests/fixtures/thesis/mini/** and spell/mini.{dic,aff}. AI log entry 2 written.
DONE after resume #3 (checkpoint a42a12a): blank(fill) fixed; first real draft run -> only C05 drift failed (other agents' new
sources); fixed decimal-point false positive on TeX args ({1.15}); my_thesis/spell-whitelist.txt (промпт*);
main.tex \InputIfFileExists sim_macros + delphi_macros added. test_checkers 100 passed.
DONE: build_thesis.py --validate OK (31 pp, PDF/A-2b PASS); AI-log entry 3; gen_macros.py; full draft run (with build) EXIT 0;
final run --no-build exit 1 (fails: C02 67, C03 57, C04 14, C06 5, C08 9, C09 1, C13 11, C14 2, C15 42) appended to
docs/state/thesis-checks.md; full suite 772 passed, 5 deselected. Advisor review applied: section/chapter page budgets now expected (fail in final), main-text total warn only
(test_page_budget_levels); control-char scan clean (52 files); sim_macros confirmed loaded in main.log; --section smoke OK
(s1-1 exit 0, unknown id exit 2). Rerun: AI-log entry 4 -> gen_macros -> draft (build) exit 0 -> final --no-build exit 1
(C02 67, C03 57, C04 14, C06 5, C08 9, C09 1, C12 17, C13 11, C14 2, C15 42) -> report docs/state/thesis-checks.md (draft + final sections).
Tests: test_checkers 100 passed; full suite 771 passed, 5 deselected. Finding: a meta.json with cluster "retired" is verified and counted in \LitVerified (LitVerifiedRetired=1).
OLD NEXT: (3) build + --validate; (4) final AI-log entry -> gen_macros.py -> draft run (exit 0) -> final run; (5) report + state DONE.
Orientation DONE (2026-11-28). Probes: cited skeleton keys all verified+notes; check_claims.py OK; aux has UTF-8 letters
(`\newlabel{app:publications}{{А}{21}...}`). Advisor consulted. Now: checks package (core.py, tex.py, then checks) + test_checkers.py with fixture repo scripts/tests/fixtures/thesis/mini/.
Build decision: check_thesis always builds in draft mode (build_thesis.py without --final) and applies final severities itself (stubs -> C03 fail, overfull>1pt -> C01 fail), so aux/PDF exist for later checks.

## Design decisions (keep)
- checks package `scripts/thesis/checks/`: core.py (Finding/Result, levels fail|warn|expected; expected = warn in draft, fail in final),
  tex.py (strip comments, masks, detex, doc-order file walk), one function per check `check_xxx(ctx) -> Result`.
- Page budgets: follow sections.yaml `enforcement` (all WARN, never fail) — conflict with the brief noted in report.
- Forbidden phrases: level error fails BOTH modes (brief), warn = warn.
- Percent: no space before \% (style-guide §4, open item 14.4).
- Macros: integers bare digits; shares decimal comma; names letters only (`xai-core` -> `XaiCore`); no timestamp.
- main.tex: add `\InputIfFileExists{generated/sim_macros}{}{}` and `{generated/delphi_macros}` only (no tables in preamble).
- Drift flicker: final order = last AI-log append -> gen_macros.py -> draft run.

## Next steps
See plan.

## Findings
- sections.yaml: keys sections[] (id, file, labels, part, pages, words, min_unique_cites, required_keys with own:/stored:/cand: prefixes, refs_appendices, reuse_flag, components (intro), conclusion_items, forbidden_phrases per section), appendices[] (label, file, first_ref), forbidden_phrases.global FP-01..26 (types regex / require_near; keys scope, exempt, exempt_if_cited, context, near, level).
- build_thesis.py: tex_exe(), parse_log(), parse_blg(), problems(), build/report.json; --skip-build; --validate (veraPDF).
- meta.json has no peer_reviewed field -> omit \LitSharePeer with comment. Fields: cluster, verified, year, type.
- Gap: materials/data/gap/screening.csv 233 rows (TA exclude 211, TA duplicate 14, FT exclude 8). \GapSources = dedup TA-screened = rows not 'duplicate' (per gap log line 22).
- AI log: docs/logs/ai-use/*.jsonl (29 lines at start).
- Content: Project/content.py load_content(path) -> topics, concepts, tasks (tests list), misconceptions.
- Delphi: scripts/delphi/report_tex.py --out FILE (no --check); sim: scripts/sim/ empty yet (WP9 running).
- Percent: style guide says no space «95\%» (open item 14.4) -> check 6 flags a space before \%.
- spylls installed; dict D:/TeXstudio/dictionaries/uk_UK-Ukrainian.{dic,aff}; veraPDF present.
