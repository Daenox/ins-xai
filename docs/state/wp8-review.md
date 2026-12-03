# wp8-review (state) — DONE

Task: read-only review of WP8 (transparency/oversight) committed code, `git diff 79058c7 a42a12a -- Project/`.
Outputs: docs/reviews/wp8-review.md, this file, one AI-log line.

## Done
- (start) state file created

## In progress
- reading diff

## Next
- read spec WP8, xai-design §8, C6/C7; trace bugs; run committed tests in scratch; write review; log.

## Progress log
- Read diff 79058c7..a42a12a (app.py, db.py, explain.py, ai_tutor.py, templates, tests), spec WP8, xai-design §5.2/5.8/8/9.2.
- Extracted a42a12a Project/ to scratchpad/wp8-review/Project via git archive; committed suite: 451 passed.
- Candidate findings so far: rate-limit race (check before save, Gemini call in between); override_as_of second-resolution ties;
  class_overview & export ignore override (overview flags); pupil-list `lists` not text-checked; assigning resolved task
  silently cancels previous override; teacher page shows "чинне" for resolved overrides; ai_tutor.py outside WP8 file list;
  PACKET_FIELDS not updated for tries_per_task/pool_short; about teacher claim "відтворюється зі збережених спроб" ignores overrides.
- Confirmed by scripts (scratchpad/wp8-review/race.py, tie.py): 15 concurrent /api/chat with slow tutor -> all 200 (limit 6);
  same-second check+override -> /api/check showed R-1, replay at same attempt shows R-T (F3 broken).
- Pupil-text checker over all E0 student sections (incl. lists) and the notice: 0 violations.
- E0 pupil line explain.py:795 «готового розв’язку тьютор не дає» contradicts xai-design §7.6 claims wording (major).
- compute_state passes theta live but not K_TRIES/ALMOST_K (defaults bound at import) -> live-K_TRIES test proves page only.
- Next: write docs/reviews/wp8-review.md, AI log line, mark DONE.
- Wrote docs/reviews/wp8-review.md (0 blocker / 3 major / 6 minor / 9 nit); AI-use log line appended.
## Status: DONE
