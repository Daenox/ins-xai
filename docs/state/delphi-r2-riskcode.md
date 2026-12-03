# delphi-r2-riskcode — state

Status: DONE (2026-12-01)

## Task (as given)
Task 9b of `docs/plans/2026-12-01-delphi-r3.md`, interpretation A-25 (run-log 2026-12-01T11:20Z; A-09 lot rule in 2026-11-30T19:20Z):
- Apply the R1 codebook `materials/delphi/analysis/R1-risk-codebook.csv` to the R2 RISK entries; new code `P<k>-K<nn>` (continued numbering) with Ukrainian «Назва: визначення» only when no existing code fits.
- Fill `materials/delphi/analysis/R2-risk-codes.csv` (one code per entry, `reviewed_by` empty) and `materials/delphi/analysis/R2-risk-codebook.csv` (codes used in R2).
- Run `PYTHONUTF8=1 python scripts/delphi/qual.py codebook-lot --round R2` (A-09 risk-example).
- Read only §5 «Головні ризики (RISK)» of `materials/delphi/analysis/R2-worksheets/P<k>.md`. Never open raw responses, transcripts, R2-comment-pool.json, *private* files.
- Write only the two CSVs, this state file, AI-use log line. No git, no subagents.

## Steps
1. [x] Read R1 codebook, R1 codes, R1 method notes, skeletons, qual.py --help
2. [x] P1 … P7 coding (results below)
3. [x] Write CSVs (helper in scratchpad)
4. [x] codebook-lot
5. [x] AI-use log line
6. [x] DONE

## Per-proposal results
(see per-proposal sections below)

Notes: R1 precedent allows several codes per entry (sorted, joined by «;»); `codes` column split on «;» by codebook-lot. Files are UTF-8, LF. Following that precedent.

### P1 (12 entries; coded, draft — CSVs written at end)
01 K01;K02 | 02 K01;K02;K03;K04 | 03 K01;K06 | 04 K01;K05 | 05 K03;K05 | 06 K02;K03;K07 | 07 K01;K02;K04;K05 | 08 K04 | 09 K01;K03;K05 | 10 K01;K02;K04 | 11 K04 | 12 K01;K02;K03
No new codes. Hard: 09 server load folded into K05 (R1 precedent P1-07); 06 equipment/simultaneous classes → K03.

### P2 (12 entries; coded, draft)
01 K06 | 02 K01;K07 | 03 K01;K02;K03 | 04 K05 | 05 K01;K02;K03;K04 | 06 K01;K03;K04 | 07 K01;K02;K03;K04 | 08 K01;K03 | 09 K01;K04 | 10 K01;K02;K07 | 11 K01;K03 | 12 K01
No new codes. Hard: 06/07 «вчителі викладають іншою мовою програмування» → K03 (one language) with K04; 09 «припущення автора, а не потреби учнів і вчителів» → K04 added to K01; 10 retention of minors' records 3 yrs → K07.

### P3 (12 entries; coded, draft)
01 K01;K02;K03 | 02 K01 | 03 K02;K04;K07 | 04 K01;K02;K03;K05 | 05 K01;K02 | 06 K01;K02;K04 | 07 K02;K06 | 08 K01;K02;K03 | 09 K01;K02;K05 | 10 K01;K02;K03;K05;K06 | 11 K02;K04 | 12 K01;K02;K03;K04
No new codes. Hard: 05 word «оцінка» read as a school grade → K02 (ambiguous for pupils), «вирок про здібності» on unvalidated params → K01; 03 «числа як характеристика учня» → K04; 08 detector misdiagnosis → K01 (R1 precedent).

### P4 (12 entries; coded, draft)
01 K01;K03;K04;K05 | 02 K01;K03;K04;K05 | 03 K01;K03;K04 | 04 K01;K02;K03;K04 | 05 K01;K03;K04 | 06 K01;K06 | 07 K01;K02;K03;K04 | 08 K02 | 09 K01;K02 | 10 K01;K05 | 11 K01;K04;K05 | 12 K07
No new codes. Hard: 03 sticky label «Ще вчуся»/«застряг» and use beyond formative → K04; 08 guess param 0.20 vs multi-attempt success → K02 only (no "unvalidated" wording; cf. R1 P4-01); 09 drop after one failure stated without emotional effect → not K05; 12 uniform model → K07 only.

### P5 (12 entries; coded, draft)
01 K01;K04 | 02 K01;K02;K05 | 03 K01;K04;K05;K08 | 04 K02;K05 | 05 K03;K06 | 06 K01;K04;K08 | 07 K03;K07 | 08 K06 | 09 K01;K05 | 10 K02;K03 | 11 K01;K02;K04 | 12 K01;K02;K04
NEW P5-K08 «Немає вимикача ШІ для класу: учитель не може технічно вимкнути тьютора, тож етапи без ШІ тримаються лише на його вказівці» (entries 03, 06). Reason: no P5 R1 code covers the missing off-switch (the R1 code for it, P6-K01, belongs to P6; codes are per proposal).
Hard: 04 tutor remarks «це просто» → K02 (pedagogical soundness not guaranteed); 05 «вчитель не може змінити умови» → K06; 09 untested ladder formula / over-blocking → K01;K05; 08 simpler-language need → K06.

### P6 (12 entries; coded, draft)
01 K01;K03 | 02 K01;K02;K07 | 03 K01;K02;K05 | 04 K03 | 05 K02;K03 | 06 K01;K02;K03;K04;K05 | 07 K01;K02;K06;K07 | 08 K01;K02;K03 | 09 K01;K02;K03;K07 | 10 K04 | 11 K01;K02;K06;K07 | 12 K01;K02;K06;K07
No new codes. Hard: 01 data reaching the service in class without control folded into K01 (consequence of no switch), sharing pupils' data in frontal discussion → K03 (public exposure); 04 paper fallback without accessible formats → K03; «no reserve for login/loading» alone → K02, explicit failures/peaks → K07.

### P7 (12 entries; coded, draft)
01 K01;K02;K05 | 02 K01;K02;K03 | 03 K02;K03 | 04 K04;K05 | 05 K01;K04;K05 | 06 K02;K03 | 07 K01;K02 | 08 K01;K02 | 09 K01;K05;K06;K07 | 10 K05;K07 | 11 K02;K04;K05 | 12 K01;K02;K05;K06
No new codes. Hard: 04 «неприйнятна для погодження» as consequence of P7.5 → K04 only; 09 health/diagnosis not recognized → K01, notice accessibility → K06; 11 pupil/guardian right of access to the decision record folded into K02 (legal basis; P3-K07 is P3's code).
Next: write CSVs via scratchpad helper.

## Final results
- CSVs written via scratchpad helper `riskcode/write_r2.py` (csv module, UTF-8, LF): 84 rows, 50 codes used (all 49 R1 codes + new P5-K08); `reviewed_by` empty.
- `qual.py codebook-lot --round R2`: «written R2-risk-codebook.csv: 50 codes with example_id», exit 0 (e.g. P1-K01 → RISK-R2-P1-03, P5-K08 → RISK-R2-P5-06).
- AI-use line: docs/logs/ai-use/delphi-r2-riskcode.jsonl (2026-12-01T11:23:56Z).
- Not committed (subagent rule). Files changed: the two R2 analysis CSVs, this state file, the AI-use log.
