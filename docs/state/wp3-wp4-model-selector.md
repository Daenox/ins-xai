# State: wp3-wp4-model-selector

**Task (as given):** WP3 `Project/student_model.py` (BKT, pure) then WP4 `Project/selector.py` (rule-based selector with
`decision/1` records, pure). TDD; tests in `Project/tests/test_student_model.py`, `Project/tests/test_selector.py` with the
spec's test names (docs/specs/software-spec.md SDD-5 WP3/WP4; docs/specs/xai-design.md §4, §5). No git writes. Own only
those 4 files. At the end: run both test files + whole suite, append AI-use log line (scripts/logs/ai_log.py), report.

**Status:** DONE (2026-11-27; awaiting main-session review/commit)

## Done
- Read specs (SDD-0/1/5/6, xai-design §1.3, §4, §5, §9.3–9.4, §13–14), oracle script + its test.
- WP3: Project/tests/test_student_model.py written (25 spec names + 4 property tests); red (ModuleNotFoundError);
  Project/student_model.py written; 29 passed.

- WP4: Project/tests/test_selector.py (19 spec names + test_invalid_input_rejected); red (ModuleNotFoundError);
  Project/selector.py written; 20 passed.
- Own files: 49 passed. Whole suite (`cd Project && python -m pytest -q`): 245 passed (an earlier run while other
  agents were mid-work showed 48 failures in test_misconceptions.py and 5 transient in test_baseline.py; both gone
  on rerun).
- AI-use log line appended: docs/logs/ai-use/wp3-wp4-model-selector.jsonl.

## Next steps
- None for this agent. Main session: review, run git_guard, commit.

## Open questions for the main session
- task_status for legacy-only tasks = "solved" (spec silent).
- `considered` holds only the chosen task (acceptance binds; the §5.3 example's [17, 18] contradicts it; the example
  should be corrected in xai-design §5.3).
- R-3 picks the weakest prerequisite among those that have tasks; R-T inactive if the override task is resolved or
  unknown (reasons override_task_resolved / override_task_unknown); selector raises ValueError on inconsistent input
  (unknown concept/prereq/status, missing estimate, duplicate ids); extra estimate keys are ignored.
- All-mastered requires at least one concept (no concepts -> no_candidates).

## Decisions / findings
- Float boundary: update(34/43) == 0.95 in floats, and also for nextafter(34/43, 0); so the "just below -> 2" test uses
  Fraction params (functions are arithmetic-generic) plus a float test at 34/43 - 1e-9.
- `observations()` processes attempts in the given order (glue sorts by (created_at, id)). Legacy and no_concept attempts
  do not touch per-task state.
- `task_status`: status from the task's observation (solved/failed_out); else legacy passed -> "solved" (legacy counts as
  completion, SDD-2.3); else any try/duplicate -> "in_progress"; tasks absent -> "new" (selector treats missing as new).
  No-concept tasks get statuses too (same K_TRIES logic) for the tabs. (Spec silent on legacy: reported as open question.)
- Selector: `considered` = (chosen task,) or (); all other tasks excluded (acceptance binds: the non-chosen in-progress
  sibling is `another_in_progress`, so the illustrative example's considered [17, 18] is not followed).
- Exclusion priority: no_concept > resolved_* > same concept as chosen (another_in_progress / later_in_concept; R-T:
  override_active; R-3: tasks of the stuck concept -> stuck_review) > concept_mastered > concept_locked > rule-relative
  (override_active / stuck_review / not_current_concept / later_concept).
- `rules_checked` stops at the winning rule (as in the §5.3 example).
