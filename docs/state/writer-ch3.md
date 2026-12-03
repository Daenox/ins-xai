# writer-ch3-t9b — state: DONE (2026-12-02)

## Task
T9b: chapter-3 and Delphi-appendix fixes (items 1–15 from main's brief: D51 no commit refs, item 7 гіпотеза,
R1-003, R1-005, R1-008, R1-011, R1-016, R1-022, R1-024, R1-028, R1-040, R1-041, R1-042, C15 A-38, overfull box).
Owned files: my_thesis/chapters/ch3/s3-1.tex, s3-2.tex, s3-3.tex; my_thesis/appendices/app-delphi.tex,
app-delphi-results.tex, app-lessons.tex. No commits.

## Word counts (wc -w) before
s3-1 1988; s3-2 1594; s3-3 1486; app-delphi 4078; app-delphi-results 651; app-lessons 2927; total 12724

## Progress
- [ ] reading context
- [x] context read (register, hostile reports, decisions D51–D57, meta.py C15 check, macros, protocol §8.8)
- Findings: no macro for retest-panelist conformity counts (3 of 152, track-A-summary.json
  secondary.conformity_first_to_second_retest_panelists); Opus share of 4–5 via tab:delphi-tiers (no macro needed);
  «шість учасників» Opus is a design count (already in words in DEV-01 row).
- Next: edit s3-1, s3-2, s3-3, app-delphi, app-lessons; build; checks; ai_log.
- [x] edits applied to all items (1–15) except verification; body words (comments stripped, HEAD -> now):
  s3-1 1845->1741; s3-2 1371->1391; s3-3 1302->1361 (ch3 total 4518->4493); app-delphi 3982->4040; app-delphi-results 598->598; app-lessons 2814->2814
- Dropped from s3-3 the retest-panelist index 1,00 (no count macros; figure fd3 still shows it).
- Next: build, checks (background), ai_log, report.
- [x] build: latexmk exit 0, 225 pp., no errors, no undefined refs, overfull>1pt = 0 (was 1, 163 pt)
- [ ] checks running in background (draft, --no-build)
- [x] AI-use log line: docs/logs/ai-use/writer-ch3-t9b.jsonl (new entry => \AiLogEntries macro stale until gen_macros.py)
- small post-build edit in s3-3 («Не є незалежними й ... оцінок учасників»); rebuild after checks.
- [x] checks (draft, --no-build): C01 pass, C05 pass, C15 pass (A-38 disclosed), C17 pass (no FP hits); C12 warn: ch2-concl ~3 pp (not mine), main text 79 pp (planned 60–70); C14 warn 22/350 unapproved; C16 warn (not implemented)
- [x] final rebuild after last edit: latexmk 0, 225 pp, no errors/undefined refs, overfull>1pt 0
- Final body words: s3-1 1741, s3-2 1391, s3-3 1360 (ch3 4518->4492); app-delphi 4040
- Item locations: s3-1:9 (R1-003), :23 (Hattie), :106 (LLM-тьютор), :118 (R1-016); s3-2:16 (R1-005), :29 (D51/D54(3)), :47 (R1-011), :90-91 (R1-042 split), :97 (R1-028); s3-3:15 (R1-022/R1-040), :29 (shortened), :30-31 (R1-008), :38 (R1-024), :42-44 (item 7, R1-042), :47-48 (R1-042), :64 (R1-011 row), :67 (R1-028 row); app-delphi:44 (overfull), :101, :125, :131, :179 (A-38); app-lessons:79-80 (R1-041)
- For main: no macro for retest-panelist conformity counts (3 of 152) -> index 1,00 dropped from s3-3; «шість учасників» Opus written in words (design count, DEV-01).
DONE
