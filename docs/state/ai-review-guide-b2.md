# ai-review-guide-b2 — state

## Task (given by main, 2026-12-03)
Write `docs/reviews/ai-use-author-review-b2.md`: the author's review guide for Sitting B2, covering every AI-use log entry not yet approved (29 open of 357 at start). Model: `docs/reviews/ai-use-author-review-b1.md`. Themes with tables, wordings to read (file:line), «Your look at» points (main text length, hypothesis clause (б) vs no_refs in ai_tutor.py, quoted Gemini replies verbatim, D59 khajah2016, A-39 conformity index), answer sheet. Log own AI-use line. No commits, no approvals, no edits to my_thesis/.

## Done
- state file created

## In progress (superseded, see Progress 2)
- gathering open entries (author_review.py status / digest)

## Next
- read b1 guide, earlier guides; map entries to themes; verify claims; write guide; log AI-use line; mark DONE

## Progress 1 (2026-12-03)
- 29 open entries listed (scratch open.txt via own dump script; digest in scratch). All `commit` fields empty; mapped by git blame:
  main:84,86,87,89 -> 938584e; main:90, writer-abstracts -> a25a970; main:91 -> d710183; main:97-101 -> dec58bd; main:102 -> c46f12a;
  main:103-105 -> 71bf24c; main:106, writer-ch12-t9c -> 972342b; main:107 -> a072a13; r1-code-lane -> 13bdc6c; table-style:2 -> 0bc7658;
  editor-ch2-final -> c2e187a; writer-app-delphi, writer-ch3-fixes -> a0830c8; writer-ch3-concl -> 938584e; writer-ch3-t9b -> 7c3e0de;
  writer-conclusions -> 4e2522e; writer-s3-3 -> 3ced949; writer-summaries -> 07f3719 (first pass in 07d4e19).
- Clause (б) intro.tex:53 (HEAD a072a13); same wording conclusions.tex:31, ch2/conclusions.tex:16. Code ai_tutor.py:416-430: empty used_evidence -> flag no_refs,
  NOT rejected, shown with label «Тьютор не послався на дані системи» (test_no_refs_flagged_and_labelled). s2-4:35, :53 and tab:guards row correctly say so.
  Real run 2: 1 labelled (line 37, invalid_refs hint:4, partial), 1 replaced (line 38, hint level); no all-invalid, no no_refs case occurred.
- Only one real Gemini reply quoted: tab:expl-llm (app-explanations.tex:222-227) = run 2 line 35; verified verbatim by me.
- khajah2016 printed pages verified in file.pdf: p.94 «pretty much impossible», p.96 «200 free parameters», «roughly 250,000».
- A-39 values verified in track-A-summary.json (152 pairs, 3 changes, 3 toward, index 1.0).
- C12: chapter over budget = "expected" -> FAILS in final mode (ch3 19 > 18); main text 80 > 70 only warns.
- Project test suite run started (bg).

## Progress 2 — DONE (2026-12-03)
- Project suite re-run: 550 passed, 6 skipped (no INS_E2E).
- Page map at HEAD: intro 7, ch1 23, ch2 27, ch3 19 (>18, fails in final), ВИСНОВКИ 4 (88–91), main 80.
- Guide written: docs/reviews/ai-use-author-review-b2.md (themes 1–6: 7+6+5+1+8+2 = 29; §7 look-at points 1–9; §8 inconsistencies; §9 answer sheet).
- AI-use line: docs/logs/ai-use/ai-review-guide-b2.jsonl (open; listed in theme 6).
- Inconsistencies: main:106 omits jacovi2020 notes row 14 + s1-3 src marker; register.csv status edits (13bdc6c, a072a13) in no log line; main:102 spans 0bc7658+c46f12a; main:100 superseded; all commit fields empty.
- No commits, no approvals, no edits outside guide, own log line and this state file.

Status: DONE
