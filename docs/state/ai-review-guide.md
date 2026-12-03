# State: ai-review-guide

Status: DONE (2026-12-02)

## Task
Plan 2026-12-02-author-revisions §4.3 Sitting A. Regenerate `docs/reviews/ai-use-digest.md`
(author_review.py digest), write `docs/reviews/ai-use-author-review-final.md` (English, ≤ 4 themes,
every unapproved package in exactly one theme; per theme: packages + entry ids, artefacts + commits,
what to check (PDF pages of my_thesis/build/main.pdf, diffs), open R1 findings blocking approval,
suggested verdict). No approvals, no thesis edits, no git add/commit, no .env / sentinels.private.
Log one AI-use line (actor ai-review-guide, kind review) at the end.

## Done
- (nothing yet)

## Next
- status + digest; read old guide; map packages; find PDF pages; register.csv; write guide; log; DONE.

## Progress 1
- status: 326 entries, 265 approved, 61 unapproved in 33 packages; digest regenerated (docs/reviews/ai-use-digest.md).
- Theme mapping: A Delphi reporting/checks/sim/bib housekeeping (12 pkgs, 24 entries: delphi-report-a/b/c, delphi-tt-map,
  review-delphi-report, sim-policy-report, thesis-checks-final, bib-c02, layout-floats, main/code, main/analysis,
  main/delphi-procedure); B final-sections text (12 pkgs, 24: writer-s3-3, writer-app-delphi, writer-ch3-fixes,
  writer-ch3-concl, writer-conclusions, writer-abstracts, editor-ch2-final, thesis-fixes-1, review-final-sections,
  review-final-summaries, main/text, main/text-edit); C public copy/LLM run/docs (3 pkgs, 7: public-copy, llm-real-run,
  main/docs); D reviews+plans (6 pkgs, 6: hostile-r1-x3, plan-author-revisions, plan-final, main/review).
- PDF map (build 8a54f05, 221 pp): анот 3, abstract 4, Вступ 12–18, s1-1 19, s1-2 23, s1-3 27, s1-4 33, ch1c 40, s2-1 42,
  s2-2 46, s2-3 53, s2-4 57, s2-5 59, s2-6 63, ch2c 66, s3-1 68, s3-2 74, s3-3 80, ch3c 85, Висновки 86–88, bib 89–102,
  А 104, Б 109, В 122, Г 127, Д 133, Е 141, Ж 150 (Ж.4 sim 153), З 157, И 160, К 169, Л 198–221.
- Register R1: 43 findings all status open; llm-real-run still in progress (phase 2: D55 guard fixes + repeat run).

## Progress 2
- Checks run by me: analyze.py --track A --check exit 0; report_tables.py --check exit 0; simulate_learners --check (bg b8nxgbqyj, slow);
  pytest of tooling test files (bg brj9ug5yo). Not run: report_app --check --key (private key; main only).
- Commit map: delphi-report-a dc760dd/490ca63; -b:1 b035851, -b:2 38cd7a8+8e88352; -c:1 a05d7c2, -c:2 dab4066; tt-map 526830e(+dc760dd), dab4066;
  thesis-checks-final a486159, 38cd7a8/2b6d2f8; bib-c02/main:86 0f7816d; layout-floats 3b50748; sim-policy/main:88 58d8bce; main:85 a90ee88;
  main:92 1dc2245; main:77 8e88352; main:80 a0830c8; main:76 ec59770+6c6c41a; main:70 182c3d5+8e4cfc3; main:72 526830e; main:74 9c06f77;
  writer-s3-3 3ced949; writer-app-delphi 1918752 (draft a0830c8); writer-ch3-fixes a0830c8; editor-ch2-final c2e187a; writer-ch3-concl/main:87 938584e;
  writer-conclusions 4e2522e; writer-abstracts a25a970; review-final-summaries/main:91 d710183; thesis-fixes-1/main:68 d32ec8d; main:69 8e4cfc3;
  main:71 dafe2c7; main:73 0451bf1; main:82 c2e187a; main:83 1918752; main:81 69521c3; public-copy ec7c6f2, d5b9c14; main:75 536b11c; main:67 2314505;
  main:78 c2c7749; hostile x3 + main:93 fd3103e; plan-final 623ee08; plan-author-revisions 71b1e60; llm-real-run 306f33e, c663bdb (phase 2 WIP uncommitted).
- Verdict policy: text packages with open MAJOR R1 findings -> approve in Sitting B with T9 fix lines; tooling/records/reviews -> ready.
- Next: write docs/reviews/ai-use-author-review-final.md.

## Done (final)
- Guide written: docs/reviews/ai-use-author-review-final.md (4 themes A–D, 33 packages / 61 entries, coverage verified by script).
- Checks: analyze --check 0; report_tables --check 0; simulate_learners --check OK; 373 tooling tests: 372 pass, 1 fail
  (test_delphi_thesis_statements::test_evidence_lines_exist: TT-9 pointer Project/explain.py:817 drifted to l.838 by
  llm-real-run phase-2 uncommitted edits; passes at HEAD) -> flagged for main.
- New entry layout-audit:1 appeared during work (T3) -> noted as Sitting B; digest kept as 61-entry snapshot.
- AI-use line logged: docs/logs/ai-use/ai-review-guide.jsonl (2026-12-02T19:03Z).
- No approvals, no git add/commit, no thesis edits.
