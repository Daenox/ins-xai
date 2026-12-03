# ai-author-review-tool — state

Status: DONE incl. follow-up (2026-12-01; full suite 1095 passed, 7 skipped). Follow-up was: (1) remove the legacy «approved by user» rule everywhere
(approved ONLY by sha256 in the approvals file; test that such an entry is NOT approved); (2) digest gets
«Вхідні дані (inputs, без повторів):» before outputs. Then regenerate, full suite, one more ai_log line.

## Goal (as given)
Author-approval workflow for the AI-use log (law 4742-IX Art. 8 п. 4):
1. `scripts/logs/author_review.py` (stdlib only) + `scripts/tests/test_author_review.py`:
   entry_id `<stem>:<line>`, sha256 of canonical JSON; approvals file
   `docs/logs/ai-use-approvals.jsonl` (append-only, outside the log dir); packages
   = file stem, `main/<kind>` and `delphi-panel/<kind>`; API load_entries /
   load_approvals / approval_state; legacy rule human_review starts «approved by user»;
   CLI status [--json], digest --out, approve --package/--entry --basis [--recorded-by].
2. `scripts/thesis/gen_appendices.py` (+ tests in test_gen_appendices.py): review_class
   uses approvals; Вступ sentence (all approved vs `\stub{...}`); appendix line likewise.
3. `scripts/thesis/checks/meta.py` check_ai (C14): finding when unapproved remain,
   non-blocking in draft, FAIL in final (+ tests in test_checkers.py).
Rules: TDD; never write the real approvals file / never run approve on real log; no git.

## Done
- Step 1 DONE: `scripts/logs/author_review.py` + `scripts/tests/test_author_review.py` (20 tests green,
  written first, failed on missing module). Real log: `status` works (236 entries, 1 approved by legacy rule
  main:1, 88 packages); `digest --out <scratchpad>/digest.md` works. Real approvals file NOT created.

- Step 2 DONE: gen_appendices.py: load_log now via author_review.load_entries (adds `_sha256`),
  review_class(value, approved=False), aggregate_ai(records, approved=set) -> new keys approved/unapproved/
  review_field, load_ai(log_dir, approvals_path), unapproved_stub(agg), build_outputs(root, approvals=None),
  CLI --approvals. Intro + appendix sentences per spec. Tests (test_gen_appendices.py): replaced
  test_ai_intro_counts_from_log by test_ai_intro_unapproved_entries_are_a_stub, test_ai_intro_all_entries_approved;
  new test_aggregate_ai_author_approvals_by_hash_and_legacy, test_aggregate_ai_edit_voids_approval,
  test_load_ai_reads_the_approvals_file, test_render_ai_use_author_approval_state; word budget covers both forms.

- Step 3 DONE: meta.py author_approval(ctx) called from check_ai: level `expected` (warn draft / fail final),
  message «AI-use log: K of N entries not yet approved by the author (python scripts/logs/author_review.py
  status)». Tests: test_ai_unapproved_entries_warn_in_draft_fail_in_final,
  test_ai_approved_entries_pass_and_an_edit_voids_the_approval. Fixture file added:
  scripts/tests/fixtures/thesis/mini/docs/logs/ai-use-approvals.jsonl (approves the fixture's single entry, so
  test_mini_fixture_passes stays green in final mode).
- Coordinator extra item DONE: render_ai_use date line = `Дата: \thesisaideclarationdate` (macro in
  my_thesis/front/thesisdata.tex); test_render_ai_use_signed_with_author_signature extended; removed the
  «date stub» assert from test_render_ai_use_form_and_privacy.
- Regenerated real my_thesis/generated/ai_use_intro.tex + ai_use_appendix.tex: intro shows the \stub form
  (235 of 237 unapproved at the time).

- Full suite (after all changes): 1086 passed, 13 skipped, 5 deselected (`-m "not network"`).
- AI-use log line: docs/logs/ai-use/ai-author-review-tool.jsonl; generated files regenerated after it
  (intro: \stub{… 237 із 239 записів журналу}).

- Follow-up DONE: legacy rule removed (author_review.LEGACY_PREFIX / is_legacy_approved deleted; gen_appendices
  review_class approves only by hash; REVIEW_FIELD_UA author override removed; meta.py had no use). Tests:
  test_state_without_approvals_nothing_is_approved (renamed), test_self_asserted_human_review_is_not_an_approval
  (both test files), test_aggregate_ai_author_approvals_by_hash_only (renamed), counts adjusted in approve/status/
  digest tests. Digest: «Вхідні дані (inputs, без повторів):» before outputs; test
  test_digest_lists_inputs_deduplicated_before_outputs. Second ai_log line added; regenerated: 243 of 243 unapproved.
  Self-asserted entries for the main session to approve from the user's messages: main:1, main:56, main:58.

## Next steps (main session)
- Commit (git_guard first). Collect the author's answers per package (`author_review.py digest`), record with
  `author_review.py approve --package … --basis "…"`, then rerun gen_appendices.py.
