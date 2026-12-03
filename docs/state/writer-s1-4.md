# writer-s1-4 — state

Status: DONE (2026-11-30) — reported to main session

## Task
Write section 1.4 «Пояснюваний штучний інтелект в освіті та вимоги до пояснень рішень інтелектуальної навчальної системи»
(`my_thesis/chapters/ch1/s1-4.tex`, id s1-4). 1100–1320 words, ≥16 unique cites; required keys khosravi2022, bull2016,
conati2021, barria-pineda2021, ooge2022, abdi2020, holstein2019, hattie2007, shute2008, euaiact2024, gdpr2016, unesco2023,
kmu1556r2020, zakon2297, mon-letter-2026. Labels sec:1-4, tab:xaied-approaches, tab:norms-requirements, tab:requirements.
Task 3; claims C6, C7. Gap statement only from materials/searches/2026-11-27-gap.md and 2026-11-28-gap.md.
Ownership: only s1-4.tex, this file, AI-use log line. No git writes.

## Done
- state file created; read style guide (all), writer-s1-3 state.

## Next steps
1. read glossary, sections.yaml s1-4, framing, xai-design §1-2, decisions, claims ledger C6/C7, gap searches, notes
2. outline; 3. draft; 4. build + check; 5. word count; 6. cite audit; 7. AI log; 8. DONE

## Progress 2026-11-29
- Read: glossary, sections.yaml s1-4 (+ global FP list), framing A5/A7, xai-design §1–2, claims C6/C7, gap logs
  (2026-11-27-gap.md results + may/may-not claim; macros \GapSources=353, \GapQueries=16), notes of all required keys
  + conati2018, zhang2020, swamy2023, jacovi2020, phillips2021, miller2019, wachter2018, corbett1995, pelanek2017,
  qian2017, kmu898-2020, turpin2023, kazemitabaar2024, liffiton2023, aleven2016 (all verified, in bib).
- Findings: barria-pineda2021, abdi2020 abstract-only (cite [анотація], descriptive only); conati2021 = preprint read,
  G-2 not passed → section locators «розд. N»; ooge2022 rows 1–4 only (abstract VoR). S7-06 borderline undecided →
  use wording «не виявлено дослідження, у якому предметом навчання була б інформатика чи програмування» (holds either way).
  AI Act regex: never «обов’язков…/застосов… в Україні» within 120 chars after «AI Act»/«Регламент (ЄС) 2024/1689».
  mon-letter locators are «PDF с. N» → cite as с.~N (report).
- Outline: intro → \subsection approaches (XAI-ED, OLM, recommendations, hints, teacher) + tab:xaied-approaches →
  \subsection trust + feedback (hattie/shute bridge) → \subsection gap → \subsection norms + tab:norms-requirements →
  \subsection requirements tab:requirements (RQ-01..13) + no-compliance sentence.
- 2026-11-29 (after usage reset): resumed; checkpoint 66d04e4; s1-4.tex still the stub. Writing draft 1 now.
- Draft 1 written (s1-4.tex: 5 subsections, 3 tables). Next: build + check.
- Build OK (52 pp) after waiting for concurrent builds; check: fixed '& \cite' x9, FP-20 «унікальн», spelling аплета/ступінчасті.
- liffiton2023 → \cite[с.~1] (VoR, row 1 «с. 1 (анотація)»), per coordinator. '& \cite' fixed.
- Draft 2: prose cut to ~1295 (was 1370); rebuilding.
- Build OK. check s1-4: 0 fail; only C10 «міжсайтової». FINDING (class, main owns): subsection placement-start-code
  \needspace{3\baselineskip} in kdpu-master.sty pushes run-in subsections to the next page leaving ~1/3 page blank
  (pp. 28, 29); scratch build without it: no gaps (tested in scratchpad/th). Report to main.
- Section spans ~6.5–7 pp (budget 5–6): trimming prose (~1260) and compressing table cites.
- Concurrent builds by other agents corrupt my_thesis/build (aux interleaved); use scratchpad/th copy for layout tests.
- Draft 3: prose ~1218, norms table → longtable (float order fix), RQ table compressed.
- 2026-11-30 resumed after reset (checkpoint f51271e; file = draft 3, prose 1186, tables 415; nosp span p.25 y571 → p.32 y179 ≈ 6.5 pp). Next: further trims, remeasure in scratchpad/th.
- Trim 4: prose 1159, tables 405 (swamy row dropped from table; GDPR/abdi/req-para condensed). Scratch nosp build: 1.4 p.25 y571 → ends p.31 (y718); concl p.32 → C12 length 7 = hi+tol (pass); with class needspace bug concl → p.33 (8, flagged).
- Audit fixes: abdi «могло позитивно впливати», conati self-reported trust, zhang as authors' remark, RQ-13 → kmu898#4 п.18, src rows added.

## Final (2026-11-30)
- prose 1166 words (band 1100–1320), tables 405 words; 30 unique cites (all 15 required + 15).
- check_thesis --mode draft --section s1-4 --no-build: 0 fail; 1 warn C10 «міжсайтової» (glossary term for CSRF; whitelist).
- scratch build (scratchpad/th, class as is): no errors, no undefined refs/cites; 1.4 from p.25 (y523) to p.32 top
  (Висновки до розділу 1 at p.32 y179) ≈ 6.5 pp; without the subsection 
eedspace: ≈ 6.3 pp (concl p.32 top).
  C12 length = 7 = max 6 + tolerance 1 → passes.
- AI-use log appended (docs/logs/ai-use/writer-s1-4.jsonl, review pending).

## Cite → notes audit (each sentence re-read against its row)
| Sentence / row | Rows | Locator | Note |
|---|---|---|---|
| XAI-ED six aspects | khosravi2022#1 | с. 19 | ok |
| interpretable models majority | khosravi2022#13 | с. 6 | ok |
| OLM most established | khosravi2022#4 | с. 2 | ok |
| OLM definition; metacognitive purposes | bull2016#1, #2, #6 | с. 294; 316 | ok |
| negotiated OLM evidence | conati2018#8 | с. 23 | non-PR workshop |
| ERS black box; OLM justification; mixed effects | abdi2020#1, #2, #4, #5 | анотація | ABSTRACT ONLY |
| Java explanations, semester study | barria-pineda2021#1–3 | анотація | ABSTRACT ONLY |
| 37 adolescents RCT, trust | ooge2022#2–4 | анотація (VoR abstract) | submitted version rows 5–8 not used |
| ACSP hints, 72 campus, trust, personalisation | conati2021#1–3, #5–7 | розд. 5.1, 7.2, 8 | PREPRINT ONLY (arXiv v4; G-2 not passed) |
| Lumilo; «why not just what»; transparency | holstein2019#4, #5, #7, #9 | с. 28, 32, 46 | ok |
| educators disagree | swamy2023#1, #2, #4 | анотація | AAM read; abstract rows |
| trust ≠ reliability; pitfalls | khosravi2022#16, #8–10 | с. 18; 8 | ok |
| trust calibration; confidence not calibrated | zhang2020#1, #6, #4 | анотація; розд. 3.1, 5.1 | AAM, adults (MTurk) |
| confident wrong answers | kazemitabaar2024#12 | розд. 6.3.4 | ok |
| feedback purpose, three questions | hattie2007#2, #3 | с. 86 | own translation of questions |
| formative feedback; guidelines | shute2008#1, #4, #6, #7, #10 | с. 154, 176, 177–178 | ok |
| gap statement | gap log + ooge2022#2, holstein2019#4, conati2021#2, barria-pineda2021#1 | — | holstein «математика» from gap log (VoR pp. 28, 32, 46), not a notes row |
| AI Act binding in MS; Annex III 3(b); 6(3); 13(1); 14(4)(d); 50(1) | euaiact2024#11, #12, #14, #1, #6, #8 | статті | ok |
| GDPR 5(1)(c), 25, rec. 38, 12(1) | gdpr2016#1, #11, #12, #13, #6 | статті | ok |
| UNESCO labelling, accountability | unesco2023#9, #13 | с. 22, 25 | ok |
| Закон 2297 ст. 6, 8 | zakon2297#4, #6 | ст. 6, 8 | ok |
| КМУ 1556-р principles | kmu1556r2020#1–3, #9 | розд. «Мета, принципи…» | ok |
| MON letter | mon-letter-2026#1, #9, #15, #16 | с. 1, 48, 49 | «PDF с. N» (no printed page numbers) |
| RQ table | see % src per row | — | RQ-09 partly author's reasoning; RQ-13 kmu898#4 п. 18 |
