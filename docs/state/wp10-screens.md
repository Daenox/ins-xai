# wp10-screens (WP10: demo data and screenshots)

Goal: implement WP10 from docs/specs/software-spec.md test-first: scripts/screens/demo_seed.py, scripts/screens/capture_screens.py, scripts/tests/test_demo_seed.py, Project/tests/e2e/test_smoke.py, my_thesis/figures/screens/*.png + captions.json. No app code changes. No commits.

## Status
- [x] state file created
- [x] read app code
- [x] tests for demo_seed written (red) scripts/tests/test_demo_seed.py
- [x] demo_seed.py (3 tests green, ~30s)
- [ ] capture_screens.py written, first run pending (helpers running_app/login/open_task_and_check reused by e2e)
- [x] e2e smoke (INS_E2E=1, 2 passed)
- [x] full tests green (scripts 854, Project 516+2 skipped), AI log done. DONE

## Notes
- first capture run done; revising crops (element screenshots, teacher clip 1750px, dashboard pupil Учень 2, captions quote real label)
- e2e test written Project/tests/e2e/test_smoke.py (gated by INS_E2E=1); chat screenshot clip 520px; next: run e2e + capture + full tests + AI log
- screenshots final regenerated; running full tests
STATUS: DONE
