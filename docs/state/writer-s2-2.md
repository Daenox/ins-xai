# writer-s2-2 — state

Agent: writer-s2-2 (claude-opus-5-5, xhigh). Started 2026-11-30 (resumed after usage-limit reset; no earlier state existed, section file was still the stub).

## Task
Write section 2.2 «Модель пояснень рішень інтелектуальної навчальної системи», file `my_thesis/chapters/ch2/s2-2.tex`.
- Spec `sections.yaml` s2-2: 960–1160 prose words; 5–6 pages; ≥ 8 unique citations; required keys liao2020, lim2009, miller2019, khosravi2022, phillips2021, jacovi2020, bull2016; labels sec:2-2, tab:explanation-model, tab:audience-rules, fig:explanation-pipeline; refers to app:explanations; claims C1, C2, C5, C6.
- Content: E0–E5 matrix (question × audience × source × faithfulness × UI); F1–F4; audience rules (pupil limits xai-design §9.2 as in explain.py); labelling policy; NIST mapping (phillips2021 back-ref to 1.3); TikZ fig `my_thesis/figures/tikz/explanation-pipeline.tex`; real examples from running explain.py; extra examples in a note for app:explanations (do not edit appendix).
- Forbidden: guaranteed-faithfulness wording for E5.
- Division: 2.3 = computations E1–E4; 2.4 = E5 internals; refer forward. Map E0–E5 to RQ-IDs (tab:requirements, 1.4).
- Procedure: `docs/plans/2026-11-30-writer-brief-ch2-ch3.md`. Scratch build dir: `C:\Users\Daenox\AppData\Local\Temp\claude\b8c2531c7825f149\e11f8bfc-0872-47d7-bc0a-8a303ea28083\scratchpad\th-s2-2`. No commits.

## Reading list
- [ ] CLAUDE.md (done in prompt)
- [ ] docs/specs/style-guide.md
- [ ] docs/specs/glossary.md
- [ ] sections.yaml s2-2 + global forbidden
- [ ] thesis-framing.md, claims-ledger.md (C1, C2, C5, C6), traceability.csv
- [ ] xai-design.md (§3, §9.2, F1–F4, labelling, NIST)
- [ ] software-spec.md (relevant parts)
- [ ] Project/explain.py, app.py build_state, tests
- [ ] ch1 s1-3, s1-4 (tab:requirements)
- [ ] notes.md of cited keys

## Done
- Reading done (2026-11-30): brief, style guide, glossary, sections.yaml s2-2, claims C1/C2/C5/C6 + traceability, xai-design §§1–3, 7.8–11, s1-3, s1-4, explain.py, app.py (compute_state/build_state/check/student/teacher), notes of liao2020, lim2009, lim2009a, miller2019, khosravi2022, phillips2021, jacovi2020, bull2016 (+ rows of conati2021, holstein2019, turpin2023, hattie2007, unesco2023, rudin2019, zhang2020, euaiact2024).
- Findings:
  - Ledger status column says `planned` for all claims, but CLAUDE.md/WP state say WP1–WP8 implemented; G2 checked by running Project pytest (result below).
  - phillips2021 NIST principles already quoted verbatim in 1.3 (itemize) → 2.2 refers back, no re-quote.
  - 1.4 maps feedback questions (hattie2007) to E0/E1/E2–E3 already («Куди я йду?» etc.) → 2.2 uses the table column, refers back.
  - lim2009 vs lim2009a: «why / why not / what if / how to» list = lim2009a; lim2009 = users ask such questions themselves, why-not demand limited, implementing all types excessive (rows 7, 9).
  - Macros: \SimTextViolations=0, \SimReplayEq, \SimContrastiveOk, \SimCfAccuracy, \SimLearners, \TestCount.
  - explain.py student checks: MAX_SENTENCES=2, MAX_WORDS=25, FORBIDDEN_STEMS (8 stems), decimals/percent, level codes (P-5). E0 notice/about_ai in explain.py too.
  - TikZ: package without libraries (kdpu-master.sty:60); style copied from figures/tikz/faithfulness.tex.

- G2: `cd Project && PYTHONUTF8=1 python -m pytest -q -p no:cacheprovider` → 516 passed (77 s), 2026-11-30.
- Real examples generated (2026-11-30). Command:
  `cd <scratch>/th-s2-2-gen && PYTHONUTF8=1 PYTHONIOENCODING=utf-8 python gen_examples.py .`
  (script `C:\Users\Daenox\AppData\Local\Temp\claude\b8c2531c7825f149\e11f8bfc-0872-47d7-bc0a-8a303ea28083\scratchpad\th-s2-2-gen\gen_examples.py`;
  outputs examples.json / examples.txt there). What it does: temp DB (INS_DB_PATH), real content curriculum.json,
  GEMINI key/models empty + ai_tutor._get_client raises (no network); seed student logs in via Flask test client;
  attempts posted to the real `/api/check` with per-test results computed by local CPython (`python -I -X utf8 -c code`,
  stdin per test, 5 s timeout) as the Pyodide worker does; teacher views = same calls as `/teacher/student/<id>`
  (`build_state` + `explain.*(…, "teacher")`); E0 = `explain.about_ai(app.live_config(), …)`; E5 = `/api/chat` with
  the rule-based fallback. Scenario (synthetic): attempts #1–#9 reference solutions for the first 3 tasks of
  «Виведення та змінні», «Введення і типи даних», «Розгалуження if та else»; #10 «Від 1 до n» off-by-one
  `for i in range(1, n)` (fail); #11 same task, reference (pass); #12 «Зворотний відлік» (pass); #13 «Парні числа до n»
  `range(2, n, 2)` (fail) + chat «Чому моя програма не виводить останнє число?». P-1..P-5 violations on all shown
  pupil components: 0. config_hash ecaa2ede.
- Figure drafted: `my_thesis/figures/tikz/explanation-pipeline.tex`.
- Note: the stray outputs of the first run landed in Project/ (cwd); moved out to scratch; Project/ left clean.

- Draft 1 written (`my_thesis/chapters/ch2/s2-2.tex`): 5 subsections (типи; операційна вірність; подання для учня й учителя; маркування й межі знань; NIST), longtables tab:explanation-model, tab:audience-rules (rules + E1 example of one record, pupil vs teacher), fig:explanation-pipeline.
- Build 1 (scratch th-s2-2): exit 0, no undefined refs/cites, no overfull, no missing chars. Span 7 pages (p39–p45), words 1149 → trimmed.
- Check 1 (`check_thesis.py --mode draft --section s2-2 --no-verapdf`): 0 fail; C06 2× em dash (verbatim system output «розв’язано — 2, не розв’язано — 0»); C10 unknown words (P-3 stems; «рендерер» → removed).
- Word counter: `PYTHONUTF8=1 python <scratch>/wc22.py my_thesis/chapters/ch2/s2-2.tex` (detex of the section without comments, longtable/table/figure and headings).
- Decision: quote system strings verbatim inside tables (inner «» kept, no outer quotes), in prose with outer «…» and inner „…“; ✓/✗ glyphs are missing in Times New Roman/Consolas → teacher's sentence «Спостережень: 2 (✓ 2, ✗ 0).» omitted with «<…>».
- Spec–code mismatch found: xai-design §9.2 says check_student_text «runs on every system-generated pupil component»; in code it is called only by tests and the WP9 simulation (scripts/sim/sim_metrics.py), not at request time. Text describes the code.
- Process slip: one figure-coordinate change was made by a Python string replace (no backslashes touched); file re-read and intact. All later TeX edits with Edit only.

- Drafts 2–5: tab:explanation-model reduced to 5 columns (audience inside the first column), RQ lists comma-separated (ranges broke at «RQ-»), lexicon row lists whole words (no stems → no unknown words), «рендерер» removed, self-assessment row moved to prose, figure compressed (rows at 0/−1.75/−3.5/−5.25/−7.4/−9.35), a few sentences trimmed; E5 sentence corrected (server checks references and guards, not only references); turpin2023#6 wording narrowed to chain-of-thought explanations.
- Scratch build note: another writer's in-progress `chapters/ch2/s2-6.tex` uses \TestsProjectPassed etc. (defined in generated/test_macros.tex, not yet \input by main.tex) and stops the build; in the scratch copy only, s2-6.tex was replaced by `git show HEAD:my_thesis/chapters/ch2/s2-6.tex` (stub). Shared files untouched.
- FINAL build (scratch, 2026-11-30): exit 0; no undefined refs/cites, no overfull, no missing characters. sec:2-2 p.38 (top) → sec:2-3 p.44 (47 % down): ≈ 6.4 pages; C12 metric (label page diff) = 6.
- FINAL check (`check_thesis.py --mode draft --section s2-2 --no-verapdf`): 0 fail; C06 warn ×2 = em dash «—» inside verbatim explain.py output (table row «Чому», pupil); everything else pass.
- FINAL prose words 1100 (range 960–1160); unique citations 12 (bull2016, euaiact2024, jacovi2020, khosravi2022, liao2020, lim2009, lim2009a, miller2019, phillips2021, rudin2019, turpin2023, unesco2023); all 7 required keys present.
- AI-use log line appended: docs/logs/ai-use/writer-s2-2.jsonl (review pending).

## Note for app:explanations (real output; same run as above, synthetic pupil, LLM disabled)
Source: `/api/check` JSON of the real app (pupil) and `explain.*(…, "teacher")` on `build_state` (teacher); config hash ecaa2ede; full dump in scratch `th-s2-2-gen/examples.json` / `examples.txt`. Re-run the command above to regenerate.
- E1 pupil, «Виведення та змінні» after #1: «Тема «Виведення та змінні»: Ще вчуся ↑.» / «Враховано 1 завдання теми «Виведення та змінні»: розв’язано — 1, не розв’язано — 0. Найбільше оцінку підвищило завдання «Привіт, світе».» / «Ще не «Опановано»: потрібно розв’язати ще 2 завдання.»; E3: «Розв’яжи ще 2 завдання цієї теми, кожне — не більше ніж за 3 спроби, і тему буде опановано.»
- E1 pupil, mastered (after #3): «Якщо наступне завдання не вийде, тема стане «Майже вдається».»; E3: «Можна переходити до наступної теми.»
- E1 pupil, not started («Кілька гілок з elif»): «У цій темі ще немає врахованих завдань.» / «Почни із завдання «Рівень навчальних досягнень».»
- E2 pupil R-1 (after #1): «Рекомендоване завдання: «Сума двох змінних».» / «Тему «Виведення та змінні» ще не опановано, тому продовжуємо її: це наступне нерозв’язане завдання.» / «Чому не «Привіт, світе»? Це завдання вже розв’язано.» / «Чому не «Привітання за іменем»? Спершу варто опанувати тему «Виведення та змінні», бо «Введення і типи даних» спирається на неї.»
- E2 pupil R-2 (after #9): «Тема «Кілька гілок з elif» — наступна неопанована в програмі, а все потрібне для неї вже опановано.» / «Чому не «Число в проміжку»? Тема «Кілька гілок з elif» іде раніше в програмі й ще не опанована.»
- E4 pupil (#10 and #13): «Логічна помилка: цикл виконався на один раз менше, ніж потрібно. Перевір межі range у рядку 2.» / «Перевір, з якого числа починається і на якому закінчується range.»
- E4 teacher (#10): «Діагнозів: 2; учню показано M-RANGE-01 (Логічна помилка).» rows: M-RANGE-01 «Межі range», logic, priority 40, evidence `test_index = 0; kind = missing_last; line = 2; range_calls = [{"line": 2, "segment": "range(1, n)"}]`, sources ettles2018, radakovic2024, qian2017, design assumption «Джерела описують помилки меж циклу «на одиницю» в C і C#; те, що range(a, b) у Python не містить b, — інтерпретація автора.»; M-OUT-01 «Вивід не збігається», priority 90, sources keuning2018, ettles2018.
- E2 teacher (after #13): «Спрацювало правило R-1: завдання «Парні числа до n» (#29), поняття «Цикл for і range».»; rules checked R-T no_override, R-3 trailing_failures_below_n (trailing_failures = 1; n = 5), R-1 current_concept_unmastered (estimate = 0,87); foil «Чому не «Сума від 1 до n» (#31): concept_locked — «Сума й лічильник у циклі» заблоковано; бракує передумов: «Цикл for і range» (P(L) = 0,87 < θ)»; note «… θ = 0,95, STUCK_N = 5. Хеш конфігурації: ecaa2ede.»
- E1 teacher trace rows («Цикл for і range»): #10 try ✗; #11 obs_correct ✓ prior 0,20 posterior 0,53 after 0,58 Δev +0,33 Δlearn +0,05 Δ +0,38; #12 obs_correct ✓ 0,58 → 0,86 → 0,87 (+0,28, +0,01, +0,30); #13 try ✗.
- E5 pupil, rule-based fallback (chat «Чому моя програма не виводить останнє число?» on «Парні числа до n»): components «Логічна помилка: цикл виконався на один раз менше, ніж потрібно. Перевір межі range у рядку 2.» / «З якого числа починаються парні числа і з яким кроком ідуть?» / «Розв’яжи ще 1 завдання цієї теми, …» / label «Підказка системи (без ШІ)» / «Підказку сформовано правилами системи: результат перевірки, підказка до завдання, твій прогрес у темі.» / «Без ШІ тьютор не розуміє запитання, але підказує до поточного завдання.»
- E0 notice (LLM disabled): «Ця система може використовувати штучний інтелект.» «Зараз ШІ-тьютор вимкнено: підказки в чаті дає система за правилами.» «Оцінки й рекомендації теж формують правила, які можна перевірити.» «Докладніше — на сторінці «Як працює ШІ».»
- P-1..P-5 violations over all pupil components shown in the run: 0.

## Open items for the main session
- Em dash «—» in explain.py UI strings vs style guide § 3 (no U+2014): verbatim quote in tab:audience-rules gives 2 C06 warnings (fail in final mode). Options: accept as verbatim-output exception, or change the UI strings in explain.py to «–» (code change, regenerate example).
- ✓/✗ glyphs are absent from Times New Roman and Consolas: teacher text «Спостережень: 2 (✓ 2, ✗ 0).» omitted with «<…>»; any appendix quoting teacher views will hit lost characters.
- Spec–code: xai-design §9.2 says check_student_text runs on every pupil component; code runs it only in tests and WP9 simulation.
- First use of «Поясни» in the thesis is now in 2.2 (the Вступ may need «(робоча назва)», D17).
- Identifier families defined in 2.2: E0–E5 (tab:explanation-model), F1–F4 (list), P-1–P-5 (tab:audience-rules) → перелік decision (glossary § 12 item 5).
- main.tex does not \input generated/test_macros.tex while s2-6.tex already uses \TestsProjectPassed (breaks the full build).

## Status: DONE (2026-11-30). No commits made.

## Next steps
1. Reading list.
2. Generate real examples with explain.py; record commands here.
3. Outline, draft, figure.
4. Scratch build, render pages, check_thesis.
5. AI log line, report.
