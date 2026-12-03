# Writer brief: the final sections (Tasks 12–19 of the reporting plan)

Main session, 2026-12-02. Plan: `docs/plans/2026-12-01-delphi-reporting-and-final-sections.md` (your task is in it). Each spawn prompt names your task, files and state file; this brief holds what applies to every writer. Where it conflicts with the style guide or the protocol, they win; report the conflict.

## 1. Read first
1. `CLAUDE.md` (state on disk, no commits, no Claude attribution, no invented facts, AI-use log).
2. `docs/plans/2026-11-30-writer-brief-ch2-ch3.md` §2–§5. **Still binding**, with two changes: the Delphi is finished, so §2's «Delphi results are not reported» no longer applies (report them as below), and the stub rule for Delphi ratings is replaced by §2 here.
3. `docs/specs/style-guide.md` (all; especially §3 typography, §8 labels, §9 `% src:`, §11 TeX), `docs/specs/glossary.md` §7 (Delphi terms).
4. `docs/specs/delphi-protocol.md` §0.2 (required and forbidden wording), §11.8 (co-primary results, clause (в)), §14 (threats, what can and cannot be concluded, future work).
5. Your entry in `my_thesis/specs/sections.yaml` and the global forbidden phrases there.
6. Records: `materials/delphi/run-log.md` (A-01…A-35, entries «Track A complete», «Reporting tooling in force», «Descriptive analyses»), `materials/delphi/deviations.md` (DEV-01…DEV-11), `docs/logs/decisions.md` (D28–D47).
7. `docs/specs/delphi-thesis-statements.csv` (the TT obligations, §4).

## 2. Delphi facts: macros only
**Every Delphi number is a macro from `my_thesis/generated/delphi_macros.tex` or sits in a generated table.** Never type a Delphi statistic as a literal; never compute one yourself. Open the macro file for the values. If a number you need has no macro, write `\stub{макрос: …}` and report it. Macro names use only letters; the prefix is `\delphiAnalysisATrack` (below shortened to `…`) or `\delphiRecords`.

| Meaning | Macros |
|---|---|
| Per round k ∈ {One, Two, Three}: valid panelists, items, consensus / rejection / none | `…Round<k>NValid`, `…Round<k>ItemCount`, `…Round<k>Consensus`, `…Round<k>Rejection`, `…Round<k>None` |
| **Co-primary 1: R1** (independent judgements) | `…RoundOneConsensus` of `…RoundOneItemCount`; `…RoundOneNone` |
| **Co-primary 2: final round of each non-superseded item** | `…FinalRoundConsensus` of `…FinalItems`; `…FinalRoundRejection`; `…FinalRoundNone` |
| Final statuses after three rounds | `…FinalConsensus`, `…FinalStableNoConsensus` («стабільна відсутність консенсусу»), `…FinalUnstableAfterThree` («нестабільно після трьох раундів»), `…FinalSuperseded` («замінено новою версією»), `…FinalAfterFeedback` («консенсус після зворотного зв’язку»), `…FinalRejection`, `…FinalOpen`, `…FinalSingleRound` |
| **New items (RV-02, never interchange)** | `…FinalNewItems` (all new items); `…FinalNewItemsConsensus` = new items whose **final status** is consensus; `…FinalNewItemsFinalRoundConsensus` = new items with consensus **in their final round** (P4.N1 is in the second, not the first) |
| Proposals | `…ProposalCount`, `…SupportedProposals` («підтримана», додатковий аналіз §11.7 a); per proposal n ∈ {One…Seven}: `…Proposal<n>ItemsFirst`, `…ConsensusFirst`, `…ItemsFinal`, `…ConsensusFinal`, `…Supported` (так/ні) |
| Kendall's W (descriptive; ceiling effect §11.4) | `…Round<k>W`, `…Round<k>WChiSquare`, `…Round<k>WDf`, **`…Round<k>WPText`** (prints «$p<0{,}001$»; never use `…WPValue`, which prints 0,000); on common items `…WCommon{OneTwo,TwoThree}{First,Second}` |
| Stability (S ≤ 0,15) | `…Stability{OneTwo,TwoThree}{Stable,Unstable,NotDetermined}` |
| Retest (R1 vs R1-RT) | `…RetestPanelists`, `…RetestPooledKappa`, `…RetestKappaMin`, `…RetestKappaMax`, `…RetestPooledExact`, `…RetestPooledWithinOne` (always report κ next to exact and ±1 agreement) |
| Conformity (§11.7 b) | R1→R2: `…ConformityIndex`, `…ConformityChanges` of `…ConformityPairs`; control R1→RT (no feedback): `…ConformityControlIndex`, `…ConformityControlChanges` of `…ConformityControlPairs`; retest panelists: `…ConformityRetestIndex`; R2→R3 (**A-23 label**): `…ConformitySecondToThirdIndex`, `…ConformitySecondToThirdChanges` of `…ConformitySecondToThirdPairs` |
| Sentinels | `…SentinelCount`, `…FlaggedCount`, `…SentinelPanelWarning` (так/ні) |
| Straight-lining (§11.7 e) | `…Round<k>StraightLining` |
| Records | `\delphiRecordsDispositionsRound<k>{Adopted,Partial,NotAdopted,OutOfScope}`, `…ChangeRowsOneTwo`, `…ChangeRowsTwoThree`, `…RevisedItems`, `…NewItemsFielded`, `…NewItemGroupsRound<k>`, `…RiskCodesRound<k>`, `…RiskEntriesRound<k>`, `…Retries`, `…Missing`, `…PanelSize`, `…Deviations` (all with prefix `\delphiRecords`) |

**Rules that come with the numbers:**
- **Clause (в) of the working assumption** (Вступ: «запропоновані рішення отримають консенсусну оцінку доцільності за попередньо зареєстрованими критеріями…») is judged against **both** R1 and the final round, and both are reported. Never «підтверджено»; use «досягнуто консенсусу доцільності за попередньо зареєстрованими критеріями». Items and proposals without consensus are reported as such (P4.2, P4.4 stable without consensus; P4.N1 unstable after three rounds; P4 not «підтримана»).
- **«консенсус після зворотного зв’язку»** wherever P6.3v2 (or such an item) is reported, next to the conformity index and its R1→RT control.
- **A-23**: anything from R2→R3 conformity is labelled «додатковий аналіз; не передбачено протоколом заздалегідь».
- **§11.7 c–e** (tiers and groups, position effect, straight-lining; `tab:delphi-tiers`, `fig:delphi-tiers`) are «додатковий аналіз»; tier, persona and effort are confounded in every panelist, so no effect of the model is claimed.
- **A-21 and D28 (sentinels)**: every sentinel was rated low by everyone (floor effect). The sentinels also differ from the other items in surface cues (position, length), accepted by construction; the blind test (D28) identified them by content. Say both: the sentinels show the panel rejects obviously poor proposals, not that it discriminates fine differences.
- **A-34 (TT-9)**: where TT-9 is reported, state the accurate version (the reminder is in the footer of every page and on the pupil page, but not in the E1 explanation itself), as the CSV row does; the approved disposition records stay as they are.
- **DEV-01…DEV-11 and A-01…A-35** are disclosed in `app:delphi` (C15 checks every ID; write ranges with both ends prefixed, e.g. «A-01…A-27», Latin letters only). 3.3 points to them; it does not list them.
- **P8 (D43, DEV-11)**: «пропозиція P8 (тексти пояснень та інтерфейс у реалізованому вигляді) не оцінювалася»; Track B was not run; the rendering-level claims have no simulated-Delphi support. Never write that eight proposals were rated.

## 3. Wording
- **Method, participants, models, outcome, evidence type**: the protocol §0.2 table, verbatim. First mention per section: «симульована (на основі великих мовних моделей) дельфійська експертиза» (or «… (на основі LLM) …»), «учасники симульованої панелі», «моделі Claude трьох рівнів (tiers) одного постачальника».
- **Allowed** (§14.2): «За попередньо зареєстрованими критеріями симульована (на основі LLM) експертна панель досягла консенсусу доцільності щодо … із … тверджень у першому раунді та щодо … — в останньому.» (with macros; тире «–»). «Результати симульованої експертизи є попередньою перевіркою правдоподібності проєктних рішень і не замінюють оцінювання за участю людей.»
- **Once in 3.3 and once in the ВИСНОВКИ** (style guide §8.2): «попередня перевірка правдоподібності проєктних рішень, а не думка людей-експертів і не доказ навчального ефекту».
- **Forbidden**: «експерти / фахівці / респонденти» without «симульовані»; «думка експертів», «консенсус експертів», «незалежні експерти»; «експерти підтвердили / схвалили», «доведено доцільність / ефективність», «валідовано»; «моделі різних родин / сімейств»; any learning effect, motivation, usability; «уперше» (FP-01, also in «уперше оцінено»).
- **System name**: «ІНС з XAI» (D45); never «Поясни» as a name.
- **English abstract**: integer-valued macros only (the decimal macros print a comma); no decimal statistics in it.
- **Typography**: тире «~–» (never «—» or `---`); «95\%» without a space; decimal comma; «» quotes; apostrophe ’.

## 4. Thesis statements (TT) and their markers
- Source: `docs/specs/delphi-thesis-statements.csv` (column `statement_uk` is a **working wording**; you may rephrase, but keep every fact and limit, and check the `evidence` lines yourself). `already_in_text` = yes / partial / no tells you whether the text already says part of it.
- **Marker**: put a LaTeX comment `% TT: <ID>` (several: `% TT: TT-2, TT-3`) on the line of the sentence or table row that states it, **in every target** of the row. C15 fails for each missing target. Use Latin letters (TT, not ТТ).
- Targets:
  - `sec:2-1`: TT-5, TT-6, F-P2-1;
  - `app:curriculum`: TT-6 (the appendix places the topics by grade in `tab:curr-lines` and `tab:curr-stage2-why`; check that each chosen topic has its grade in each of the six programmes, put the marker there, and report any gap instead of adding content);
  - `sec:2-5`: TT-23; `sec:2-6`: TT-14;
  - `sec:3-1`: TT-20; `app:lessons`: TT-20 (marker only, where the scenarios are);
  - `sec:3-3`: TT-2, TT-3, TT-4, TT-7, TT-9, TT-10, TT-11, TT-12, TT-13, TT-15, TT-16, TT-17, TT-18, TT-19, TT-21, TT-22, TT-24, TT-25, F-P2-1 — as grouped rows of the hand-written `tab:limitations` (A-32); the full list is generated in `app:delphi-results` (`tab:delphi-statements`).
- **F-P2-1** (D36 (2); 2.1 and 3.3): the P2 packet called the K5 scores «попередні», although `docs/specs/topic-criteria.md` marks K5 verified for the line «Алгоритми і програми» and the chosen topics; the discrepancy is disclosed; the packet was not changed.
- **TT-13 numbers** come from `materials/data/examples/s3-3-tt13.txt` (produced by `scripts/examples/s3_3_tt13_threshold_demo.py`, no code change): concept «Розгалуження if та else» has 5 tasks; after S, F, F on three of them P(L) goes 0,5765 → 0,2309 → 0,1325; k = 3 more correct solutions are needed but 2 tasks are left; the teacher sees `pool_short`, the pupil «Завдань… може не вистачити». These are illustrative system outputs, not Delphi statistics; name the file as the source.

## 5. Generated objects: `\input` them, never copy them
All files are in `my_thesis/generated/delphi/`; each carries its own caption and label. `\input{generated/delphi/<file>}` where your task says, and refer to it with `\ref` before it appears (C07).

| File | Label | Place |
|---|---|---|
| `td4-consensus` | `tab:delphi-consensus` | 3.3 |
| `fd2-distribution` | `fig:delphi-distribution` | 3.3 |
| `td9-revisions` | `tab:delphi-revisions` | 3.3 |
| `td3-r1`, `td3-r2`, `td3-r3` | `tab:delphi-items-r1/-r2/-r3` | Л |
| `td5-w`, `td6-stability`, `td7-retest`, `td8-sentinels` | `tab:delphi-w`, `tab:delphi-stability`, `tab:delphi-retest`, `tab:delphi-sentinels` | Л |
| `td10-tiers`, `fd4-tiers` | `tab:delphi-tiers`, `fig:delphi-tiers` | Л (додатковий аналіз) |
| `td9b-risk-codes`, `td9c-statements` | `tab:delphi-risk-codes`, `tab:delphi-statements` | Л |
| `fd2-items` | `fig:delphi-distribution-items` (`…-a`, `-b`, `-c` for the parts) | Л |
| `fd3-conformity` | `fig:delphi-conformity` | Л |
| `ta-panel-audit`, `ta-proposals`, `ta-items`, `ta-sentinels`, `ta-hashes` | `tab:delphi-panel-audit`, `tab:delphi-proposals`, `tab:delphi-item-texts`, `tab:delphi-sentinel-texts`, `tab:delphi-hashes` | К |
| `ta-personas`, `ta-texts` | (verbatim texts, no label) | К |

`tab:limitations` (3.3), `tab:delphi-deviations`, `tab:delphi-interpretations`, `tab:delphi-credes` (К) are hand-written. T-D0 and T-D1 stay in 3.2. The generated files are owned by the scripts: report a wrong cell to the main session instead of editing it.

## 6. Paths printed in the thesis
The thesis is not published, but the repository is (D45: https://github.com/Daenox/ins-xai, `\thesisrepo`). **Every path you print (`\texttt{…}`) must exist in the public copy**; check with `PYTHONUTF8=1 python scripts/git/check_thesis_paths.py` (expect exit 0). Never print `my_thesis/…`, `common/…`, `publications/…` or the old draft. Refer to appendices only by label (`дод.~\ref{app:…}`).

## 7. Ownership (one owner per file; D44: no trimming of approved text, layout-only fixes allowed)

| Task | Agent (model / effort) | Owns |
|---|---|---|
| 12 | writer-s3-3 (opus / xhigh) | `chapters/ch3/s3-3.tex` |
| 13 | writer-app-delphi (opus / high) | `appendices/app-delphi.tex`, `appendices/app-delphi-results.tex` |
| 14 | writer-ch3-fixes (opus / high) | `chapters/ch3/s3-1.tex`, `s3-2.tex`, `figures/tikz/delphi-design.tex`; markers only in `appendices/app-lessons.tex` (TT-20) |
| 15 | editor-ch2-final (opus / high) | `chapters/ch2/*.tex`; marker only in `appendices/app-curriculum.tex` (TT-6) |
| 17 | writer-ch3-concl (opus / high) | `chapters/ch3/conclusions.tex` |
| 18 | writer-conclusions (opus / xhigh) | `chapters/conclusions.tex` |
| 19 | writer-abstracts (opus / high) | `front/abstract-uk.tex`, `front/abstract-en.tex` |

Shared files (`sections.yaml`, `kdpu-master.sty`, `front/abbreviations.tex`, `spell-whitelist.txt`, `bib/*`, `main.tex`, `generated/*`, other sections) belong to the main session: list what you need in your report.

## 8. Caps (scratch build; prose words as counted by the section check)
- 3.3: ≤ 4 pp; prose 540–720 words (aim ≤ 650); `tab:limitations` ≤ about 1 page; ≥ 6 unique citations incl. `vondergracht2012`, `diamond2014`, `panickssery2024`, `dillion2023`, `junger2017` (optional where notes rows support them: `schmidt1997`, `kendall1939`, `sclar2024`, `nobrega2025`).
- К and Л: no page cap; one-sentence lead before each object; К's protocol summary about one page.
- 3.1 ≤ 6 pp; 3.2 ≤ 5 pp; F-D1 keeps its size.
- Chapter 2: statements only plus the float-spill fix in the chapter conclusions (3 pp → 1 p); no other trimming (D44).
- Chapter 3 conclusions: 240–260 words, macros only. ВИСНОВКИ: one `enumerate` of 8 items (item n answers task n, reusing the Вступ wording), then limitations and recommendations; 710–780 words, ≤ 3 pp, macros only. Анотація 180–260 words, abstract 170–250 words, 7 keywords each, ≤ 1 page each.

## 9. Build and checks
- Scratch build only (`rm -rf <scratch>/th-<id> && cp -r my_thesis <scratch>/th-<id> && rm -rf <scratch>/th-<id>/build`, then LuaLaTeX via latexmk with `/d/texlive/2026/bin/windows` on PATH). Never build in `my_thesis/build`.
- Require exit 0, no undefined references from your files, no overfull box over 1 pt, no lost characters; render your pages with PyMuPDF and look at them.
- Page spans: `PYTHONUTF8=1 python scripts/thesis/page_map.py --aux <scratch>/th-<id>/build/main.aux`.
- Section check: `PYTHONUTF8=1 python scripts/thesis/check_thesis.py --mode draft --section <id> --no-verapdf` from the repository root (0 fail). Also run `check_thesis_paths.py` (§6).

## 10. AI-use line and hand-over
- One line at the end: `PYTHONUTF8=1 python scripts/logs/ai_log.py --actor <agent> --model claude-opus-5-5 --effort <effort> --kind text --inputs "<specs, records, notes used>" --outputs "<files>" --review pending`.
- Do not commit or `git add`. Report: words and page span; citations; check results; TT markers placed (per target); stubs left and why; macros, abbreviations, whitelist words or sources needed; any record–code mismatch; open questions.
