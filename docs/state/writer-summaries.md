# writer-summaries (T9a of docs/plans/2026-12-02-author-revisions.md)

Status: DONE (2026-12-02; both passes; not committed — main commits)

## Task
Revise intro.tex, conclusions.tex, ch1/ch2/ch3 conclusions.tex, front/abstract-uk.tex, front/abstract-en.tex
per author items 4-8, D54(1-5,7), D56, register R1-001,002,004,005,006,008,013,014,015,017,024,029,040,041.
Do NOT write real-LLM passages (R1-003, D52, D55) — list them here for second pass.
Build only in scratch copy: C:\Users\Daenox\AppData\Local\Temp\claude\b8c2531c7825f149\e11f8bfc-0872-47d7-bc0a-8a303ea28083\scratchpad\wsum\
Never commit / git add.

## Done
- Read all inputs (plan T9a, author list, D51/D54/D56, register rows, 3 hostile reviews, style guide,
  s3-1, s3-3, s1-1 §1.1.3, sections.yaml intro/summaries, C08 code, track-A-summary conformity).

- intro.tex EDITED (items 4, 5, 6, 7, 8; R1-001, 002, 004, 005, 006, 013, 014, 015, 041 [l.28 «вірно», l.62
  «заземлене»; supervisor-degree spelling gone with the deleted paragraph]).

- conclusions.tex EDITED (item 4 ref dropped; item 7 «гіпотеза»; R1-002, 004, 005 [toolkit clause], 006, 008,
  013, 014, 017, 024, 040).
- ch1/conclusions.tex EDITED (R1-013). ch2/conclusions.tex EDITED (R1-002 consistency: grounding wording).
- ch3/conclusions.tex EDITED (R1-006 qualifier, R1-008 counts, R1-040).

- abstract-uk.tex, abstract-en.tex EDITED (R1-002 wording, R1-005 novelty + toolkit, R1-006 qualifier, R1-029
  P4 non-consensus, R1-040 «в останньому раунді оцінювання кожного пункту»); en mirrors uk.

- Resumed after usage-limit cut-off (main checkpoint 07d4e19 contains my first-pass edits; word diffs must be
  taken against 7fd8f17, the commit before my edits).
- Full scratch build #1 (wsum, exit 0, no errors/undefined refs; `[label=\arabic*)]` compiles): анотація and
  abstract each spilled 3–5 lines onto a 2nd page. Fixed by compressing both (abstracts-only test doc
  `scratchpad/wsum/abs-test.tex`, helpers `scratchpad/make_abs_test.py`, `scratchpad/abs_pages.py`):
  uk now 29 lines on 1 page (= original, ZERO slack: last body line has ~10 free chars); en 28 lines (1 line
  slack, as before). Cuts: dropped «багатокритеріальне оцінювання» from methods (uk+en), toolkit clause from the
  abstracts' practical-significance sentence, «Прототип призначено…» merged into «Прототип «ІНС з XAI» для
  вчителів інформатики пройшов…» (uk; en keeps its own sentence), R1-029 as «(крім параметрів моделі учня й
  порогу опанування)», qualifier «(внутрішньо, без зовнішнього реєстру)», tutor «сервер перевіряє й маркує».

## LLM passages left for the second pass (await run-2 results + \LlmRun* macro names from main)
(line numbers as of the end of pass 1)
- intro.tex:55 status sentence «Пункти (а) і (б) … які перевіряють автоматизовані тести й симуляція» (add the
  real-model run for (б) if main wants).
- conclusions.tex:37 «… пункт (б)~– лише з імітованими відповідями моделі …» (R1-002/014 wording kept).
- conclusions.tex:40 «Сценарії уроків … спираються лише на реалізовані й протестовані функції.» (R1-003 loc.)
- conclusions.tex:56 «оцінити запобіжники тьютора на розмічених відповідях справжньої моделі» (further work).
- conclusions.tex:34 «Без зовнішньої LLM працюють усі функції, крім генерування її відповідей.» (likely stays).
- ch2/conclusions.tex:21 «… а шлях LLM перевірено лише з імітованими відповідями.»
- ch3/conclusions.tex:11 «Сценарії уроків … спираються лише на реалізовані й протестовані функції; …» (R1-003 loc.)
- abstract-uk.tex:22 «… шлях LLM перевірено лише з імітованими відповідями.» BUDGET: ~10 extra chars, or cut elsewhere.
- abstract-en.tex:24 «… the LLM path was tested only with mocked responses.» BUDGET: 1 extra line (~85 chars).

- Build #2 (full, exit 0): анотація p.3 and abstract p.4 one page each; ch3 concl spilled 3 lines to p.86;
  ВИСНОВКИ 87–90 (~3.6 pp; was exactly 3 pp, 86–88). Full check (--no-build, report to scratch): C04 warns only
  on the old component names (expected, T9m), C08 pass, C13 pass, C17 FP-24 warn (expected, T9m).
- SECOND PASS (main's message: run-2 macros \LlmRun* in generated/macros.tex, commit dcb9eb1) DONE:
  intro status sentence (тести; (а) + симуляція; (б) + прогін зі справжньою LLM); conclusions item 6 (run
  results with \LlmRunModels, \LlmRunDate, \LlmRunTotal, \LlmRunShown, \LlmRunLabelled, \LlmRunReplaced; no leak;
  gaps «усунуто посиленням перевірок» without numbers; limits: small, descriptive, grounded ≠ faithful);
  further-work «більшому розміченому наборі відповідей справжніх моделей»; ch2 concl run sentence; ch3 concl
  «(тьютор на основі LLM перевірено й у прогоні зі справжньою моделлю)»; abstracts «у прогоні зі справжньою LLM
  усі перевірки пройшли \LlmRunShown із \LlmRunTotal відповідей» / en mirror. Abstract test: uk 29 lines (1 p.,
  ~10 chars free), en 28 lines (1 line free).
- Trims to offset growth: conformity sentences compacted (index + counts only) in ВИСНОВКИ and ch3 concl;
  ch3 concl «За критеріями протоколу …» (pre-registration already named in the previous sentence); toolkit
  clause shortened; item-1 difficulties sentence shortened; abstract uk novelty «…, розвинуто модель пояснень».

- Build #3/#4: abstracts 1 p. each; page_map: ch3-concl 85–86 -> chapter 3 = 19 pp > max 18 (chapters have no
  tolerance -> C12 expected/fail in final). ВИСНОВКИ 87–90 = 4 pp (budget 3, ±1 tolerance -> ok, but grows main
  text 77 -> 79). ch3 concl trimmed further (dropped the run parenthetical there — run is reported in ch2 concl and
  ВИСНОВКИ; «LLM-тьютором», «над навчанням», «уроків у школах», «За критеріями протоколу консенсусу … досягнуто»,
  «тож P4…», «19 змін із 456», «а не оцінюванням за участю людей»). Qualifier unified to «(внутрішньо, без
  зовнішнього реєстру)» in ВИСНОВКИ, ch3 concl, анотація (Вступ keeps «(внутрішня реєстрація, без зовнішнього
  реєстру)» in the methods line).
- Word diffs vs 7fd8f17 (only 07d4e19 touched these files since): scratchpad/wsum-diffs/*.worddiff.

- Build #5 (full, exit 0, 0 errors): page_map — abstract-uk 1 p., abstract-en 1 p., intro 12–18 (unchanged),
  ch3-concl 85–85 (1 p.), chapter 3 18 pp (ok), ВИСНОВКИ 86–89 = 4 pp (budget 3, within ±1; was 3), main text
  78 pp (was 77). Last ВИСНОВКИ wording fix (+~15 chars) after build #5; p.89 has ~10 free lines.
- Checks: --section for all 7 ids exit 0; only intro C17 FP-24 warn (expected, T9m). Full no-build run: C04 warns
  on the old component names (expected, T9m), C08 pass, C13 pass.
- \cite commands and % src markers of intro.tex identical to 7fd8f17 (17/17); no literal key numbers.
- AI-use line appended: docs/logs/ai-use/writer-summaries.jsonl.

## Open points for main / author
- C08: closing sentence of «Особистий внесок» points to the AI paragraph instead of \ref{app:ai-use} (F1).
- ВИСНОВКИ now 4 pp (main text +1 p.): R1 additions; widen sections.yaml or trim if wanted.
- ch3 concl: run parenthetical dropped for the 1-page fit; run reported in ch2 concl and ВИСНОВКИ item 6.
- ВИСНОВКИ item 6 says the gaps exposed by the runs «усунуто посиленням перевірок» — true only once the F-C
  guard fix (D58) lands; add \LlmReplay… numbers when main has them.
- анотація has ~10 free characters on its last line: any later growth needs a cut elsewhere.
- Clause (б) wording follows D54(4) exactly; replies with NO references (flag no_refs) are labelled by the code
  but not named in (б) — author may want «або без посилань» (XD-03 variant).
- Вступ still says the repository is «оприлюднено» (R1-006/REC-03 tense point; D47 creates it at the end).
- Novelty «обґрунтовано методику …» and the abstract's «розвинуто модель пояснень» need the author's approval.

## Next steps
1. Edit files.
2. Build in scratch (wsum); check анотація/abstract = 1 page each; check_thesis --no-build --section per id.
3. Word diffs (git diff --word-diff) -> scratch wsum-diffs/; AI log line; mark DONE except LLM 2nd pass.

## Findings / decisions
- F1 (C08 conflict): `\ref{app:ai-use}` inside «Особистий внесок» (component 10) would make В referenced before Б
  (app:curriculum first ref is in component 11) -> REG-59/C08 order breaks (sections.yaml intro content line says
  publications, curriculum, ai-use in that order). Decision: closing sentence points to the paragraph
  «Використання технологій штучного інтелекту» (which refs app:ai-use) instead of a \ref. Main may override.
- F2 (R1-008): no macros exist for retest-panelist counts (3 of 152). Used the register's alternative: headline
  panel-level index with counts (\delphiAnalysisATrackConformityIndex, ...Changes 19, ...Pairs 456) vs control
  (...ControlIndex, ...ControlChanges 15, ...ControlPairs 164); track-A-summary: panel 15 toward / 4 away,
  control 7/7/1 lateral -> «здебільшого наближали» / «ненаправлені» are accurate.
- F3: `[label=\arabic*)]` verified by style-sty S2 under \DocumentMetadata (latex-lab-enumitem); main.tex uses
  \DocumentMetadata -> use it for the tasks list; confirm in scratch build.
- F4: R1-006 qualifier placed once per text: Вступ -> methods line; ВИСНОВКИ -> item 8; ch3 concl -> first
  sentence of 2nd paragraph; abstracts -> the consensus sentence.
- F5: Delphi novelty item moved to practical significance with its 4 cites and % src (dalkey1962#1,
  junger2017#2, bertolotti2025#1, barrett2025#1 rows support «Delphi method / CREDES / LLM Delphi»).
