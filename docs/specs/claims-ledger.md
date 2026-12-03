# Claims ledger

**Status:** draft v1 for main-session review. Spec agent `spec-xai-software`, 2026-11-27.

**How this file is produced.** It is generated together with `traceability.csv` by `scripts/spec/make_claims.py` from one table (`CLAIMS`), so the claim IDs and the Ukrainian wordings are identical in both files.
- Consistency is checked by `scripts/spec/check_claims.py` and `scripts/tests/test_claims_specs.py`:
  - labels exist in `sections.yaml`;
  - every section's claims are covered;
  - every test name exists in `software-spec.md`;
  - the wordings are identical between this file and the CSV.
- To change a claim, edit the table and regenerate, or edit both files consistently. The test catches drift.

**Purpose.** This ledger holds the only allowed wordings of the thesis's claims about the system, the content, the methodology and the simulated Delphi. Thesis checks parse it:
- check 15 — traceability and the ledger are complete;
- check 17 — forbidden phrases.

**Inputs it aligns with:**
- the master plan's claims rule;
- `docs/specs/thesis-framing.md` §3.5 (робоче припущення) and §4.4;
- `docs/specs/delphi-protocol.md` §0.2 (Delphi wording);
- `my_thesis/specs/sections.yaml` (`claims_index`, `forbidden_phrases`).

## Rules
1. **Format (parseable).** Each claim:
   - starts with a heading `### C<n> — <title>`;
   - has exactly these fields, in this order:
     - `- **Claim (UA):**`
     - `- **Evidence type:**`
     - `- **Strongest allowed wording (UA):**`
     - `- **Required qualifiers:**`
     - `- **Forbidden wordings (UA):**`
     - `- **Thesis labels:**`
     - `- **Delphi proposals:**`
     - `- **Status:**`
   - Lists are nested bullets (`  - `). Each forbidden wording is one nested bullet, written as a case-insensitive phrase or a lemma.
2. **Claim IDs are C1–C11, unsplit.** They match `sections.yaml` (`claims_index` and the per-section `claims`) and `traceability.csv`.
3. **No literal key numbers.** Numbers in allowed wordings are macros:
   - `\Sim…` from WP9;
   - `\n…` from `gen_macros.py`;
   - `\Delphi…` from `report_tex.py`.

   All macro names are proposals until the generators fix them (thesis-framing §0 convention `\nX`).
4. **Evidence-type labels are mandatory in the text:**
   - synthetic simulation → «синтетичні учні» / «синтетичні дані»;
   - simulated Delphi → «симульована (на основі LLM)».

   Learning gains, motivation, trust or «ефективність» are never claimed (master plan; framing §4.4).
5. **The status lifecycle governs tense.**
   - `planned` → may be described only as designed («спроєктовано», «передбачено»);
   - `implemented` (feature merged, its tests green) → may be described in the present tense as a feature of the system (gate G2);
   - `verified` (the main session has checked the evidence and regenerated the macros) → may appear in the Вступ, анотації and висновки.
6. **Global forbidden phrases.** FP-01..FP-26 in `sections.yaml` apply everywhere; the lists below add claim-specific wordings.
   - A bare «експерт…» without «симульован…» is caught by FP-09 (`require_near`), so the lists below do not repeat it.
   - Field values are written without surrounding quotes, because many contain inner «…» quotes.
7. **Scope of claim-specific forbidden wordings.** They apply only in:
   - the claim's own `sec:*` and `app:*` labels (field «Thesis labels»);
   - the summary sections, where all claims are restated: `sec:intro`, `sec:abstract-uk`, `sec:abstract-en`, `sec:ch1-concl`, `sec:ch2-concl`, `sec:ch3-concl`, `sec:conclusions`.

   Elsewhere only FP-01..FP-26 apply. A sentence carrying a citation (reporting others' studies) is downgraded to a warning, as with `exempt_if_cited` in `sections.yaml`. Every entry is a phrase (or lemma sequence), never a single generic word, so legitimate technical language is not flagged — e.g. «валідатор» in C9.
8. **Faithful ≠ valid.** «Вірне за побудовою» always refers to explanation ↔ computation (`xai-design.md` §1.2), never to the pupil's real knowledge.


## Claims

### C1 — Interpretable mastery estimate with a faithful explanation (BKT; E1, E3)

- **Claim (UA):** Оцінку опанування кожного поняття обчислює інтерпретована модель учня (баєсівське відстеження знань) з журналу спроб, а пояснення цієї оцінки (E1) і відповідь на запитання «що зробити, щоб опанувати» (E3) формуються з того самого обчислення та відтворюють його.
- **Evidence type:**
  - design artefact (xai-design.md §4)
  - tests (pytest)
  - synthetic simulation (WP9; labelled «синтетичні учні»)
  - literature on BKT (candidates, Track L)
  - simulated Delphi P3, P4 (labelled «симульована (на основі LLM)»)
- **Strongest allowed wording (UA):** Пояснення оцінки опанування є вірним за побудовою, тобто відтворює фактичне обчислення моделі учня: сума змін за зарахованими спробами дорівнює підсумковій оцінці, що підтверджено автоматизованими тестами та симуляцією із синтетичними учнями (кількість — \SimLearners, збіг відтворення — \SimReplayEq).
- **Required qualifiers:**
  - «вірне за побудовою» завжди з уточненням «тобто відтворює обчислення системи»; ніколи — про реальні знання учня
  - параметри моделі — «апріорні значення (припущення)», а не оцінені за даними
  - симуляція — лише «із синтетичними учнями»
- **Forbidden wordings (UA):**
  - система точно визначає рівень знань учня
  - оцінка опанування відповідає реальним знанням учня
  - модель учня валідовано
  - параметри моделі визначено емпірично
  - пояснення доводять, що учень опанував тему
  - вірність пояснень підтвердили учні
- **Thesis labels:** sec:1-3, sec:2-2, sec:2-3, sec:2-6, eq:bkt-correct, eq:bkt-incorrect, eq:bkt-transition, tab:bkt-params, tab:test-summary, tab:sim-faithfulness, app:code, app:explanations
- **Delphi proposals:** P1, P3, P4
- **Status:** verified (priority Must)

### C2 — Contrastive and counterfactual recommendations (selector; E2, E3)

- **Claim (UA):** Наступне завдання рекомендують прозорі правила селектора, а пояснення рекомендації формується лише із запису рішення: контрастивне («чому це завдання, а не інше») — для будь-якого іншого завдання курсу, контрфактичне («скільки ще розв’язаних завдань потрібно») — точне в межах моделі учня.
- **Evidence type:**
  - design artefact (xai-design.md §5)
  - tests (pytest)
  - synthetic simulation (WP9; labelled «синтетичні учні»)
  - literature on contrastive and counterfactual explanations (candidates)
  - simulated Delphi P3, P4 (labelled)
- **Strongest allowed wording (UA):** Кожне контрастивне пояснення рекомендації ґрунтується на причині, вирішальній у межах правил (зміна лише цієї умови змінює рішення), а контрфактичне пояснення є точним у межах моделі учня, що перевірено тестами та симуляцією із синтетичними учнями (\SimContrastiveOk, \SimCfAccuracy).
- **Required qualifiers:**
  - контрфактичні твердження — лише «у межах моделі учня»
  - «рекомендація», а не «призначення»: учень може обрати будь-яке завдання
  - симуляція — лише «із синтетичними учнями»
- **Forbidden wordings (UA):**
  - оптимальна траєкторія навчання
  - персоналізація підвищує результати навчання
  - система прогнозує, коли учень опанує тему
  - контрфактичне пояснення гарантує опанування теми
  - адаптивний порядок завдань ефективніший за фіксований
- **Thesis labels:** sec:2-2, sec:2-3, sec:2-6, fig:selector-decision, fig:screen-why-task, tab:sim-faithfulness, app:explanations
- **Delphi proposals:** P1, P3, P4
- **Status:** verified (priority Must)

### C3 — Transparent, literature-based error diagnosis (detectors; E4)

- **Claim (UA):** Типові помилки учнів діагностують детерміновані правила з каталогу, кожне з яких має ідентифікатор, доказ (фрагмент коду або виводу) і джерело; пояснення помилки (E4) формується з результату правила й називає клас помилки — синтаксична, помилка виконання чи логічна.
- **Evidence type:**
  - design artefact (xai-design.md §6; catalogue in app:errors)
  - tests (± examples per detector)
  - literature on novice programming errors (candidates; one source per rule)
  - simulated Delphi P3 (labelled)
- **Strongest allowed wording (UA):** Пояснення помилки відтворює правило, що спрацювало, і його доказ; кожне правило каталогу перевірено на дібраних позитивних і негативних прикладах.
- **Required qualifiers:**
  - правильність діагнозу перевірено лише на дібраних прикладах, не на помилках реальних учнів
  - «типові помилки з каталогу», а не всі помилки
  - сервер лише розбирає код (ast.parse) і ніколи його не виконує
- **Forbidden wordings (UA):**
  - система виявляє всі помилки учнів
  - діагностика помилок є точною
  - система розуміє причину помилки
  - сервер виконує код учня
  - каталог охоплює всі хибні уявлення учнів
- **Thesis labels:** sec:2-1, sec:2-3, sec:2-6, tab:detectors, app:errors
- **Delphi proposals:** P1, P3
- **Status:** verified (priority Must)

### C4 — LLM tutor grounded, labelled, references validated, no complete solutions (E5)

- **Claim (UA):** Відповіді LLM-тьютора заземлено на пакет доказів системи й марковано як згенеровані ШІ; посилання на докази перевіряє сервер (відповіді з неіснуючими посиланнями відхиляються або позначаються), а запобіжник замінює відповіді з ознаками повного розв’язку підказкою системи.
- **Evidence type:**
  - design artefact (xai-design.md §7)
  - tests with mocked model replies (no network)
  - literature on LLM tutors, guardrails and unfaithful self-explanations (candidates)
  - real logged LLM samples only if a key is provided (WP11; descriptive only)
  - simulated Delphi P5 (labelled)
- **Strongest allowed wording (UA):** У тестах з імітованими відповідями моделі всі відповіді з неіснуючими посиланнями відхилено або позначено, а всі відповіді з еталонним розв’язком замінено підказкою системи; поведінку реальної моделі в цих випадках не досліджували.
- **Required qualifiers:**
  - відповіді тьютора — «заземлені й марковані», ніколи не «вірні»
  - запобіжник «зменшує ризик» (евристика), а не унеможливлює повні розв’язки
  - результати перевірки — лише «у тестах з імітованими відповідями моделі»
- **Forbidden wordings (UA):**
  - пояснення ШІ-тьютора є вірними
  - тьютор ніколи не дає готових розв’язків
  - тьютор захищений від маніпуляцій промптами
  - LLM пояснює, як він сформував відповідь
  - впевненість моделі показує точність відповіді
  - відповіді тьютора завжди правильні
- **Thesis labels:** sec:2-4, sec:2-6, fig:tutor-pipeline, tab:evidence-packet, tab:guards, app:explanations
- **Delphi proposals:** P1, P5
- **Status:** verified (priority Must)

### C5 — Audience-specific explanations (pupil / teacher)

- **Claim (UA):** Пояснення диференційовано за адресатом: учень отримує стислі пояснення простою мовою з перевірюваними обмеженнями (не більше двох речень у компоненті й 25 слів у реченні, без термінів «ймовірність», «параметр», «модель», без десяткових чисел і відсотків), а вчитель — числові значення, параметри моделі й повне трасування рішень.
- **Evidence type:**
  - design artefact (xai-design.md §9)
  - tests (formal plain-language limits)
  - synthetic simulation (all generated pupil texts; labelled)
  - literature on audience-specific explanations (candidates)
  - simulated Delphi P3 (labelled)
- **Strongest allowed wording (UA):** Усі пояснення для учня, згенеровані в тестах і в симуляції із синтетичними учнями, відповідають заданим формальним обмеженням простоти (порушень — \SimTextViolations).
- **Required qualifiers:**
  - «формальні обмеження простоти», а не «зрозумілість»: розуміння пояснень учнями не досліджували
- **Forbidden wordings (UA):**
  - пояснення зрозумілі учням 7–9 класів
  - учні розуміють пояснення системи
  - пояснення підвищують довіру учнів
  - пояснення перевірено на учнях
- **Thesis labels:** sec:1-3, sec:2-2, sec:2-6, tab:audience-rules, fig:screen-course, app:explanations
- **Delphi proposals:** P1, P3
- **Status:** verified (priority Must)

### C6 — Transparency and human oversight (E0 /about-ai, notice, teacher evidence view, override)

- **Claim (UA):** Система повідомляє користувачів про використання ШІ (повідомлення з підтвердженням; сторінка «Як працює ШІ», сформована з поточних налаштувань) і надає вчителеві засоби нагляду: перегляд доказів кожного рішення щодо учнів його класів та, як бажану функцію, перевизначення рекомендації.
- **Evidence type:**
  - design artefact (xai-design.md §§8, 10)
  - tests (pytest)
  - normative documents (candidates; sec:1-4; no compliance claim)
  - simulated Delphi P3, P7 (labelled)
- **Strongest allowed wording (UA):** Сторінку «Як працює ШІ» формують поточні налаштування системи, а її якісні твердження спираються на перевірені інваріанти моделі; учитель бачить для кожного рішення той самий запис, з якого сформовано пояснення для учня.
- **Required qualifiers:**
  - жодних тверджень про відповідність законодавству (AI Act, GDPR)
  - повідомлення про ШІ — захід прозорості, а не юридична згода
  - перевизначення рекомендації вчителем — бажана функція (should), реалізована й покрита тестом; не подавати його як гарантію нагляду
- **Forbidden wordings (UA):**
  - система відповідає вимогам AI Act
  - система забезпечує повну прозорість
  - повідомлення є згодою на обробку даних
  - учитель контролює всі відповіді ШІ
- **Thesis labels:** sec:1-4, sec:2-2, sec:2-5, sec:3-1, tab:norms-requirements, fig:screen-teacher-trace
- **Delphi proposals:** P1, P3, P7
- **Status:** verified (priority Must)

### C7 — Privacy and security by design

- **Claim (UA):** Захист даних і безпеку закладено в проєкт системи: до зовнішньої LLM не надсилаються ідентифікатори учнів, форми захищено від CSRF, вихід здійснюється методом POST, учитель має доступ лише до учнів власних класів, секретний ключ і режим налагодження задаються налаштуваннями середовища, довжину введення обмежено; бажані функції — евристичне маскування персональних даних і обмеження частоти запитів до чату — також реалізовано.
- **Evidence type:**
  - design artefact (software-spec.md SDD-4)
  - tests (pytest)
  - AI policy AIP-11 and normative documents (candidates)
  - simulated Delphi P7 (labelled)
- **Strongest allowed wording (UA):** Перелічені заходи захисту реалізовано й перевірено автоматизованими тестами; юридичну відповідність законодавству про захист персональних даних не оцінювали.
- **Required qualifiers:**
  - прототип не розгорнуто в закладі освіти; юридичного аудиту не було
  - маскування персональних даних — евристика (бажана функція)
- **Forbidden wordings (UA):**
  - система повністю захищена
  - система відповідає GDPR
  - система відповідає Закону України «Про захист персональних даних»
  - персональні дані учнів не обробляються
  - маскування гарантує відсутність персональних даних у запитах
- **Thesis labels:** sec:1-4, sec:2-5, sec:2-6, fig:architecture, fig:er-model
- **Delphi proposals:** P1, P7
- **Status:** verified (priority Must)

### C8 — Works without the LLM (rule-based tutor)

- **Claim (UA):** Без ключа чи налаштованих моделей LLM, у разі збою всіх моделей, некоректної відповіді або спрацювання запобіжника система продовжує працювати: відповідає детермінований тьютор на правилах, пояснення якого відтворює використані правила.
- **Evidence type:**
  - design artefact (xai-design.md §7.10)
  - tests without network
  - simulated Delphi P5 (labelled)
- **Strongest allowed wording (UA):** Усі функції системи, крім генерування відповідей LLM, працюють без доступу до зовнішньої моделі, що перевірено тестами без мережі.
- **Required qualifiers:**
  - тьютор на правилах не розуміє вільних запитань: він підказує лише щодо поточного завдання
- **Forbidden wordings (UA):**
  - тьютор на правилах рівноцінний LLM-тьютору
  - тьютор на правилах розуміє запитання учня
  - без LLM якість підказок не змінюється
- **Thesis labels:** sec:2-4, sec:2-5, sec:2-6, fig:tutor-pipeline
- **Delphi proposals:** P1, P5
- **Status:** verified (priority Must)

### C9 — Curriculum-aligned content chosen by explicit criteria

- **Claim (UA):** Навчальний зміст для демонстрації пояснюваних рішень (теми «Розгалуження», «Повторення», «Опрацювання списків») відібрано за явними критеріями K1–K7 та узгоджено з обов’язковими результатами навчання Державного стандарту («9 ІФО …»); структуру контенту (граф передумов, посилання на результати, достатність завдань, еталонні розв’язки) перевіряє валідатор.
- **Evidence type:**
  - normative and curriculum documents (stored in materials/curriculum/)
  - design artefact (topic-criteria.md; content file)
  - tests (loader, reference solutions)
  - literature on typical difficulties (candidates)
  - simulated Delphi P2 (labelled)
- **Strongest allowed wording (UA):** Контент обраних тем узгоджено з обов’язковими результатами навчання Державного стандарту, а всі еталонні розв’язки проходять тести своїх завдань.
- **Required qualifiers:**
  - теми обрано на G1 (рішення D18; topic-criteria.md §7.1)
  - «обрані теми», а не весь зміст інформатики 7–9 класів
  - оцінки за критеріями — судження автора, підготовлені з допомогою ШІ й оцінені симульованою панеллю
- **Forbidden wordings (UA):**
  - система охоплює зміст інформатики 7–9 класів
  - контент повністю відповідає навчальній програмі
  - контент перевірено вчителями
  - критерії підтвердили експерти
- **Thesis labels:** sec:1-1, sec:2-1, tab:criteria, tab:topic-scores, fig:concept-graph, app:curriculum
- **Delphi proposals:** P1, P2
- **Status:** verified (priority Must)

### C10 — The methodology uses explanations as learning objects

- **Claim (UA):** Методика використання системи передбачає роботу з поясненнями як з об’єктами навчання — їх обговорення, перевірку й критичне оцінювання, зокрема відповідей ШІ-тьютора, — а сторінки учня й учителя підтримують кроки сценаріїв уроків.
- **Evidence type:**
  - design artefact (lesson scenarios; methodology in sec:3-1)
  - literature on feedback and AI literacy (candidates)
  - tests of the supporting pages
  - simulated Delphi P6 (labelled)
- **Strongest allowed wording (UA):** Сценарії уроків спираються лише на реалізовані й протестовані функції системи; методику оцінено симульованою (на основі LLM) експертизою, а уроків із системою в закладах освіти не проводили.
- **Required qualifiers:**
  - методику «розроблено» й «запропоновано»; жодних тверджень про її вплив
- **Forbidden wordings (UA):**
  - методика підвищує ШІ-грамотність учнів
  - методика розвиває критичне мислення учнів
  - методику апробовано на уроках
  - учні навчилися критично оцінювати рішення ШІ
- **Thesis labels:** sec:3-1, tab:lesson-flow, tab:ai-modes, fig:explanation-learning-cycle, app:lessons
- **Delphi proposals:** P1, P6
- **Status:** verified (priority Must)

### C11 — Simulated (LLM-based) Delphi consensus, labelled as simulated

- **Claim (UA):** Запропоновані рішення (P1–P7) оцінено за попередньо зареєстрованим протоколом симульованої (на основі LLM) дельфійської експертизи; для кожного пункту встановлено, чи досягнуто консенсусу доцільності за критеріями протоколу; пропозицію P8 (тексти пояснень та інтерфейс у реалізованому вигляді) не оцінювали.
- **Evidence type:**
  - simulated Delphi (labelled «симульована (на основі LLM)»; raw data immutable)
  - literature on the Delphi method and on LLMs as participants (candidates)
- **Strongest allowed wording (UA):** За попередньо зареєстрованими критеріями симульованої (на основі LLM) дельфійської експертизи консенсусу доцільності досягнуто щодо \delphiAnalysisATrackRoundOneConsensus{} пунктів із \delphiAnalysisATrackRoundOneItemCount{} у першому раунді та щодо \delphiAnalysisATrackFinalRoundConsensus{} із \delphiAnalysisATrackFinalItems{} в останньому; це попередня перевірка правдоподібності проєктних рішень, а не думка людей-експертів і не доказ навчального ефекту.
- **Required qualifiers:**
  - числа лише з макросів \delphiAnalysisATrack…, які пише report_tex.py (delphi-protocol.md §15.3)
  - обидва співпервинні результати (перший і останній раунд) звітувати разом
  - завжди «симульована (на основі LLM)»; учасники — «учасники симульованої панелі»
  - моделі — «моделі Claude трьох рівнів (tiers) одного постачальника»
  - пункти без консенсусу звітувати як такі (delphi-protocol.md §0.2)
  - P8 не оцінювали (трек Б не проводили, DEV-11); не писати, що оцінено всі пропозиції
  - «попередня реєстрація» — з уточненням «внутрішня, без зовнішнього реєстру»; без хешів комітів (D54 (3), D51)
- **Forbidden wordings (UA):**
  - експерти підтвердили
  - експерти схвалили
  - експерти оцінили
  - доведено доцільність
  - доведено ефективність
  - пропозиції валідовано
  - валідовано експертами
  - незалежні експерти
  - моделі різних родин
  - доказ ефективності
  - підтвердження навчального ефекту
- **Thesis labels:** sec:3-2, sec:3-3, fig:delphi-design, tab:panel, tab:delphi-criteria, tab:delphi-consensus, tab:delphi-revisions, app:delphi, app:delphi-results
- **Delphi proposals:** P1, P2, P3, P4, P5, P6, P7
- **Status:** verified (priority Must)
