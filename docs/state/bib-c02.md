# bib-c02 — state

Status: DONE (2026-12-02)

## Goal
C02 fails: 23 bib entries uncited. For each decide CITE (verified meta + notes row directly supports an existing thesis sentence; only insert `\cite`) or RETIRE. Read-only except this file.

Keys: abdelrahman2023, bazurin2017, beck2013, black1998, bull2010, crow2018, ec2026, euomnibus2026, hines2024, holmes2022, kaser2024, kendall1939, lanham2023, lipton1990, long2020, morze2022, ng2021, oreopoulos2026, schmidt1997, sentance2019, sentance2019a, steinberg2005, valko2022.

## Progress
- All 23 meta.json: verified=True (checked with Python).
- All 23 notes.md read; thesis grepped (ch1–ch3 sections, ch1/ch2 conclusions, intro, appendices; generated/** excluded).
- Every old fragment below verified to occur exactly once in its file (Python `str.count`, backslashes built with chr(92)); line numbers are as of 2026-12-02 working tree (s2-6.tex and s3-3.tex are modified/uncommitted by other agents — apply by fragment, not by line).
- Notes row number in `% src:` = the ID column of notes.md (thesis convention, e.g. `kmu898-2020#21`).

## Decisions

Confidence: H = direct match; M = defensible but the main session should judge (see Doubts).

| key | decision | file:line | exact old fragment | exact new fragment | src marker change | notes row # + quote + locator | reason |
|---|---|---|---|---|---|---|---|
| hines2024 | CITE (H) | my_thesis/chapters/ch2/s2-4.tex:42 | `лише обмежує його вплив, бо надійного захисту` | `лише обмежує його вплив~\cite[розд.~5.1]{hines2024}, бо надійного захисту` | `% src: greshake2023#1; owasp2025#5; owasp2025#4` → `% src: greshake2023#1; owasp2025#5; owasp2025#4; hines2024#4` | #4: "including also special delimiters can reduce ASR by about half." (розд. 5.1; рис. 3) | Sentence says delimiting untrusted content only limits its effect; hines measured exactly that (delimiters halve, not remove, attack success). |
| ec2026 | CITE (H) | my_thesis/chapters/ch1/s1-4.tex:116 (tab:requirements, RQ-11, column «Підстава») | `\cite[с.~25]{unesco2023} \\ \hline % src: euaiact2024#6; holstein2019#7; unesco2023#13` | `\cite[с.~25]{unesco2023}; \cite[с.~23]{ec2026} \\ \hline % src: euaiact2024#6; holstein2019#7; unesco2023#13; ec2026#7; ec2026#5` | append `; ec2026#7; ec2026#5` (included in new fragment) | #7: "Can I see clear examples of how decisions are made within the system (e.g. why one student receives a particular activity and another does not)?" (с. 23); #5: "can educators override or intervene in AI-generated decisions?" (с. 23) | RQ-11 = «учитель бачить докази кожного рішення і може перевизначити рекомендацію»; the two guideline questions state exactly these two points. Column lists sources, so no padding. |
| bull2010 | CITE (H/M) | my_thesis/chapters/ch1/s1-4.tex:34 (tab:xaied-approaches, row «Відкрита модель учня») | `учень, учитель, однолітки~\cite[с.~294]{bull2016} \\ \hline % src: conati2018#8; bull2016#1` | `учень, учитель, однолітки~\cite[с.~294]{bull2016}; \cite[анотація]{bull2010} \\ \hline % src: conati2018#8; bull2016#1; bull2010#2` | append `; bull2010#2` (included) | #2: "a suitable interface is created for use by learners, and in some cases for others who aid their learning, including peers, parents and teachers." (анотація) | Cell names the audiences of OLM (learner, teacher, peers); bull2010 abstract names exactly these. Abstract-only, but not sole support (bull2016 stays). |
| abdelrahman2023 | CITE (M) | my_thesis/chapters/ch2/s2-6.tex:27 | `а забування немає~\cite[с.~260]{corbett1995}. % src: pelanek2017#1; corbett1995#2` | `а забування немає~\cite[с.~260]{corbett1995}; \cite[розд.~2.1.3]{abdelrahman2023}. % src: pelanek2017#1; corbett1995#2; abdelrahman2023#4` | append `; abdelrahman2023#4` (included) | #4: "These early BKT models usually assume that there is no forgetting parameter." (розд. 2.1.3) | Sentence: synthetic learner follows BKT assumptions, no forgetting; survey states BKT assumes no forgetting. Section locator only (notes: preprint read, VoR not). |
| kaser2024 | CITE (M) | my_thesis/chapters/ch2/s2-6.tex:26 | `Властивості F1–F4 додатково перевірено в масштабі на синтетичних учнях (згенерованих даних; жоден учень участі не брав).` | `Властивості F1–F4 додатково перевірено в масштабі на синтетичних учнях~\cite[анотація]{kaser2024} (згенерованих даних; жоден учень участі не брав). % src: kaser2024#1` | new comment `% src: kaser2024#1` at line end (included; line had none) | #1: "simulated learners can be used for teacher training, for generating and evaluating hypotheses on human learning, for developing adaptive learning algorithms" (анотація) | Sentence introduces the use of simulated (synthetic) learners to test an adaptive system; source is the systematic review of exactly that practice. |
| black1998 | CITE (M) | my_thesis/chapters/ch3/s3-1.tex:40 | `є формувальним зворотним зв’язком, а не оцінкою:` | `є формувальним зворотним зв’язком~\cite[с.~7–8]{black1998}, а не оцінкою:` | line has no comment: append ` % src: black1998#2` after `тож оцінки вчитель виставляє за власними критеріями.` (fragment occurs once, line 40) | #2: "all those activities undertaken by teachers, and/or by their students, which provide information to be used as feedback to modify the" (с. 7–8) | Sentence classifies explanations as formative feedback, not a grade; row 2 gives the meaning of «формувальний» (information used as feedback to modify learning). |
| sentance2019 | CITE (M) | my_thesis/chapters/ch3/s3-1.tex:16 | `учень передбачає кількість повторень циклу і перевіряє прогноз запуском. % src: kmu898-2020#21` | `учень передбачає кількість повторень циклу і перевіряє прогноз запуском~\cite[розд.~4.1]{sentance2019}. % src: kmu898-2020#21; sentance2019#6` | append `; sentance2019#6` (included) | #6: "The task is for them to write down the output of the program. Our examples use Python" (розд. 4.1; claim: pupils predict output, then run to check) | Predict-then-run is PRIMM's Predict/Run phase, which row 6 describes. |
| bazurin2017 | RETIRE | | | | | | No sentence states 13 % of time, choice of PL as a psycho-pedagogical problem, IDE choice factors; s1-1:14 says the teacher chooses the language (other claim). |
| beck2013 | RETIRE | | | | | | Only candidate is rule R-3 (5 failed attempts) in s2-3:63 / s3-3:70, which is the project's own rule; notes say the Beck–Gong definition is abstract-only and must not be linked to it without full text. |
| crow2018 | RETIRE | | | | | | No sentence says programming ITS literature is mostly tertiary or describes ITS supplementary features; would need new text. |
| euomnibus2026 | RETIRE | | | | | | Thesis says nothing about the AI Act application timeline or its postponement (s1-4:62 cites Art. 113 only for direct effect); would need new text. |
| holmes2022 | RETIRE | | | | | | No sentence on AIED ethics dimensions/framework; would need new text. |
| kendall1939 | RETIRE | | | | | | notes.md has no claim rows (paper not read, hCaptcha). s3-2:87 (Kendall's W) would be the natural target if the PDF is obtained and rows added; W currently cited via okoli2004. |
| lanham2023 | RETIRE | | | | | | Only matching claim (faithfulness depends on model and task, rows 3–5) is s1-3:49, attributed by name «За даними A. Madsen та ін.» — adding lanham would misattribute. s2-4:79 / intro:19 already fully covered by turpin2023; adding would be padding. |
| lipton1990 | RETIRE | | | | | | Only row 1 (causal model of explanation, publisher extract); notes advise not citing it; contrastive sentences (s1-3:19, s2-2:23) are attributed to Miller and the fact–foil wording is not in the notes. |
| long2020 | RETIRE | | | | | | No sentence defines AI literacy or states its competencies; s3-1:97 only uses the term «ШІ-грамотність». |
| morze2022 | RETIRE | | | | | | No sentence on the survey, profile-level counts, teacher shortage, or over-theoretical programmes. |
| ng2021 | RETIRE | | | | | | No sentence on AI-literacy aspects; same as long2020. |
| oreopoulos2026 | RETIRE | | | | | | No sentence on Khanmigo, engagement, or scarcity of LLM-tutor RCTs; Bastani findings are cited from the primary source (row 11 is only a retelling). |
| schmidt1997 | RETIRE | | | | | | Rows only say the paper offers a nonparametric method for ranking-type Delphi; no thesis sentence states that, and the notes do not support W's meaning (s3-2:87). |
| sentance2019a | RETIRE | | | | | | No sentence on PRIMM's sociocultural basis, the quasi-experiment, or writing being harder than reading; the one predict–run sentence goes to sentance2019. |
| steinberg2005 | RETIRE | | | | | | Age section (s1-1:56–61) speaks of executive functions (tervo-clemmens2023, xu2013), not adolescence as a vulnerable or sensitive period. |
| valko2022 | RETIRE | | | | | | No sentence on stages of AI study in school, AAAI/CSTA themes, or cloud ML tools. |

## Summary
- 7 CITE (hines2024, ec2026, bull2010, abdelrahman2023, kaser2024, black1998, sentance2019), 16 RETIRE.
- meta.json `verified: true` for all 23; none unverified.
- Doubts for the main session:
  1. black1998 (s3-1:40): the source gives the meaning of "formative"; the claim that *these explanations* are formative feedback and not a grade is the author's own. Drop it if a definition-only cite counts as padding.
  2. kaser2024 (s2-6:26): the quoted row lists uses (teacher training, hypotheses, adaptive algorithms); "testing learning environments" is in the row paraphrase but not in the quote. Abstract-only.
  3. sentance2019 (s3-1:16): the sentence is about the outcome «9 ІФО 2.1.2-1»; the cite adds PRIMM as the source of predict-then-run. Natural, but it ties a curriculum sentence to a method source. Do not put the cite on the «передбач – запусти – поясни» table cell (s3-1:31) instead: "explain" is not a PRIMM phase.
  4. abdelrahman2023: notes say only the preprint was read; the bib entry is the ACM CSUR VoR. Section locators only, as the notes allow, but the open decision "get VoR or switch the entry to arXiv" still applies.
  5. bull2010 and kaser2024 are abstract-only sources. Neither is sole support for a number or a definition.
  6. If C02 should keep kendall1939 for s3-2:87, someone must download the Project Euclid PDF by hand and add notes rows first.
- s2-6.tex and s3-1.tex are not on the page-pressure list. No proposal touches s3-3 or the ch2 conclusions. ec2026 and bull2010 go into table cells in s1-4.
