"""Генератор docs/specs/traceability.csv і docs/specs/claims-ledger.md з однієї таблиці CLAIMS.

Таблиця нижче — джерело правди для ідентифікаторів тверджень і українських формулювань, тож обидва файли
збігаються за побудовою. Після зміни таблиці: перегенерувати й перевірити
  PYTHONUTF8=1 python scripts/spec/make_claims.py
  PYTHONUTF8=1 python scripts/spec/check_claims.py      (те саме перевіряє scripts/tests/test_claims_specs.py)
Статус твердження задає поле "status" у CLAIMS (типово planned; життєвий цикл planned -> implemented -> verified,
див. claims-ledger.md, п. 5); файли вручну не редагують: змініть таблицю й перегенеруйте.
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CSV_PATH = ROOT / "docs" / "specs" / "traceability.csv"
LEDGER_PATH = ROOT / "docs" / "specs" / "claims-ledger.md"
COLUMNS = ["claim_id", "claim_ua", "requirement_ids", "features", "modules", "tests",
           "delphi_proposal", "thesis_labels", "priority", "status"]
PT = "Project/tests/"

CLAIMS = [
    {
        "id": "C1",
        "title": "Interpretable mastery estimate with a faithful explanation (BKT; E1, E3)",
        "claim_ua": "Оцінку опанування кожного поняття обчислює інтерпретована модель учня (баєсівське відстеження знань) з журналу спроб, а пояснення цієї оцінки (E1) і відповідь на запитання «що зробити, щоб опанувати» (E3) формуються з того самого обчислення та відтворюють його.",
        "req": ["RQ-01", "RQ-02", "RQ-04", "RQ-05"],
        "features": ["attempts log as the only source of progress", "observation roles (A-OBS-1)",
                     "BKT trace with the per-attempt decomposition (evidence + learning)",
                     "level labels derived from k", "E1 why / why-not", "E3 forward simulation",
                     "teacher trace view"],
        "modules": ["Project/db.py", "Project/student_model.py", "Project/explain.py", "Project/app.py"],
        "tests": [PT + "test_student_model.py::test_trace_matches_worked_example",
                  PT + "test_student_model.py::test_trace_deltas_sum_to_estimate",
                  PT + "test_student_model.py::test_estimate_is_after_transition",
                  PT + "test_student_model.py::test_attempts_to_mastery_minimal",
                  PT + "test_student_model.py::test_correct_never_decreases_wrong_never_increases",
                  PT + "test_explain.py::test_e1_faithful_to_trace",
                  PT + "test_explain.py::test_e1_direction_word_matches_delta_sign",
                  PT + "test_explain.py::test_e1_why_not_k_matches_attempts_to_mastery",
                  PT + "test_xai_integration.py::test_check_response_explanations_match_replayed_state",
                  PT + "test_xai_integration.py::test_no_derived_state_stored",
                  "scripts/tests/test_simulate_learners.py::test_replay_equality_is_total",
                  "scripts/tests/test_simulate_learners.py::test_counterfactual_accuracy_is_total",
                  "scripts/tests/test_bkt_worked_example.py::test_deltas_telescope_exactly"],
        "delphi": ["P1", "P3", "P4"],
        "labels": ["sec:1-3", "sec:2-2", "sec:2-3", "sec:2-6", "eq:bkt-correct", "eq:bkt-incorrect",
                   "eq:bkt-transition", "tab:bkt-params", "tab:test-summary", "tab:sim-faithfulness",
                   "app:code", "app:explanations"],
        "priority": "Must",
        "status": "verified",
        "evidence": ["design artefact (xai-design.md §4)", "tests (pytest)",
                     "synthetic simulation (WP9; labelled «синтетичні учні»)",
                     "literature on BKT (candidates, Track L)",
                     "simulated Delphi P3, P4 (labelled «симульована (на основі LLM)»)"],
        "strongest": "Пояснення оцінки опанування є вірним за побудовою, тобто відтворює фактичне обчислення моделі учня: сума змін за зарахованими спробами дорівнює підсумковій оцінці, що підтверджено автоматизованими тестами та симуляцією із синтетичними учнями (кількість — \\SimLearners, збіг відтворення — \\SimReplayEq).",
        "qualifiers": ["«вірне за побудовою» завжди з уточненням «тобто відтворює обчислення системи»; ніколи — про реальні знання учня",
                       "параметри моделі — «апріорні значення (припущення)», а не оцінені за даними",
                       "симуляція — лише «із синтетичними учнями»"],
        "forbidden": ["система точно визначає рівень знань учня",
                      "оцінка опанування відповідає реальним знанням учня",
                      "модель учня валідовано",
                      "параметри моделі визначено емпірично",
                      "пояснення доводять, що учень опанував тему",
                      "вірність пояснень підтвердили учні"],
    },
    {
        "id": "C2",
        "title": "Contrastive and counterfactual recommendations (selector; E2, E3)",
        "claim_ua": "Наступне завдання рекомендують прозорі правила селектора, а пояснення рекомендації формується лише із запису рішення: контрастивне («чому це завдання, а не інше») — для будь-якого іншого завдання курсу, контрфактичне («скільки ще розв’язаних завдань потрібно») — точне в межах моделі учня.",
        "req": ["RQ-01", "RQ-02", "RQ-04"],
        "features": ["selector rules R-T, R-3, R-1, R-2, R-END", "decision record decision/1 (every task considered or excluded with a reason)",
                     "E2 main line and foils", "F4 perturbation checks", "E3 k"],
        "modules": ["Project/selector.py", "Project/explain.py", "Project/app.py"],
        "tests": [PT + "test_selector.py::test_partition_every_task_once",
                  PT + "test_selector.py::test_replay_identical_record",
                  PT + "test_selector.py::test_counterfactual_unlock_removes_lock_reason",
                  PT + "test_selector.py::test_r3_precedes_r1",
                  PT + "test_explain.py::test_e2_contrastive_from_record_only",
                  PT + "test_explain.py::test_e2_foil_reason_matches_exclusion",
                  PT + "test_explain.py::test_e3_k_matches_record",
                  "scripts/tests/test_simulate_learners.py::test_contrastive_perturbations_hold",
                  "scripts/tests/test_simulate_learners.py::test_counterfactual_accuracy_is_total"],
        "delphi": ["P1", "P3", "P4"],
        "labels": ["sec:2-2", "sec:2-3", "sec:2-6", "fig:selector-decision", "fig:screen-why-task",
                   "tab:sim-faithfulness", "app:explanations"],
        "priority": "Must",
        "status": "verified",
        "evidence": ["design artefact (xai-design.md §5)", "tests (pytest)",
                     "synthetic simulation (WP9; labelled «синтетичні учні»)",
                     "literature on contrastive and counterfactual explanations (candidates)",
                     "simulated Delphi P3, P4 (labelled)"],
        "strongest": "Кожне контрастивне пояснення рекомендації ґрунтується на причині, вирішальній у межах правил (зміна лише цієї умови змінює рішення), а контрфактичне пояснення є точним у межах моделі учня, що перевірено тестами та симуляцією із синтетичними учнями (\\SimContrastiveOk, \\SimCfAccuracy).",
        "qualifiers": ["контрфактичні твердження — лише «у межах моделі учня»",
                       "«рекомендація», а не «призначення»: учень може обрати будь-яке завдання",
                       "симуляція — лише «із синтетичними учнями»"],
        "forbidden": ["оптимальна траєкторія навчання",
                      "персоналізація підвищує результати навчання",
                      "система прогнозує, коли учень опанує тему",
                      "контрфактичне пояснення гарантує опанування теми",
                      "адаптивний порядок завдань ефективніший за фіксований"],
    },
    {
        "id": "C3",
        "title": "Transparent, literature-based error diagnosis (detectors; E4)",
        "claim_ua": "Типові помилки учнів діагностують детерміновані правила з каталогу, кожне з яких має ідентифікатор, доказ (фрагмент коду або виводу) і джерело; пояснення помилки (E4) формується з результату правила й називає клас помилки — синтаксична, помилка виконання чи логічна.",
        "req": ["RQ-01", "RQ-02", "RQ-06", "RQ-13"],
        "features": ["misconception catalogue in content/curriculum.json", "detector registry",
                     "parse_code (ast.parse only; code is never executed)", "diagnose (priority order)",
                     "output diff classes without revealing the expected output", "E4 renderer",
                     "teacher «Типові помилки» from diagnoses"],
        "modules": ["Project/misconceptions.py", "Project/content.py", "Project/content/curriculum.json",
                    "Project/explain.py"],
        "tests": [PT + "test_misconceptions.py::test_parse_code_never_executes",
                  PT + "test_misconceptions.py::test_m_assign_01_positive_if_single_equals",
                  PT + "test_misconceptions.py::test_m_assign_01_negative_comparison",
                  PT + "test_misconceptions.py::test_m_range_01_positive_missing_last",
                  PT + "test_misconceptions.py::test_m_range_01_negative_middle_line",
                  PT + "test_misconceptions.py::test_m_out_01_hidden_test_does_not_leak_expected",
                  PT + "test_misconceptions.py::test_diagnose_deterministic",
                  PT + "test_content.py::test_catalogue_matches_detector_registry",
                  PT + "test_explain.py::test_e4_renders_top_diagnosis_with_class_label",
                  PT + "test_explain.py::test_e4_no_diagnosis_honest_message",
                  "scripts/tests/test_content_citekeys.py::test_citekeys_resolve_to_verified_sources"],
        "delphi": ["P1", "P3"],
        "labels": ["sec:2-1", "sec:2-3", "sec:2-6", "tab:detectors", "app:errors"],
        "priority": "Must",
        "status": "verified",
        "evidence": ["design artefact (xai-design.md §6; catalogue in app:errors)", "tests (± examples per detector)",
                     "literature on novice programming errors (candidates; one source per rule)",
                     "simulated Delphi P3 (labelled)"],
        "strongest": "Пояснення помилки відтворює правило, що спрацювало, і його доказ; кожне правило каталогу перевірено на дібраних позитивних і негативних прикладах.",
        "qualifiers": ["правильність діагнозу перевірено лише на дібраних прикладах, не на помилках реальних учнів",
                       "«типові помилки з каталогу», а не всі помилки",
                       "сервер лише розбирає код (ast.parse) і ніколи його не виконує"],
        "forbidden": ["система виявляє всі помилки учнів",
                      "діагностика помилок є точною",
                      "система розуміє причину помилки",
                      "сервер виконує код учня",
                      "каталог охоплює всі хибні уявлення учнів"],
    },
    {
        "id": "C4",
        "title": "LLM tutor grounded, labelled, references validated, no complete solutions (E5)",
        "claim_ua": "Відповіді LLM-тьютора заземлено на пакет доказів системи й марковано як згенеровані ШІ; посилання на докази перевіряє сервер (відповіді з неіснуючими посиланнями відхиляються або позначаються), а запобіжник замінює відповіді з ознаками повного розв’язку підказкою системи.",
        "req": ["RQ-07", "RQ-08", "RQ-12"],
        "features": ["evidence packet packet/1 (system facts; no identifiers)", "response/2 schema",
                     "server-side validation V-1..V-3 with the reject / mark policy", "hint ladder and allowed level",
                     "output guard G-1..G-3", "prompt-injection delimiting", "labels «Згенеровано ШІ, може бути неточним»",
                     "uncalibrated self-confidence shown to teachers only"],
        "modules": ["Project/ai_tutor.py", "Project/guards.py", "Project/explain.py", "Project/app.py"],
        "tests": [PT + "test_ai_tutor.py::test_unknown_refs_dropped_and_flagged",
                  PT + "test_ai_tutor.py::test_invalid_line_ref_rejected",
                  PT + "test_ai_tutor.py::test_hint_level_exceeded_rejected",
                  PT + "test_ai_tutor.py::test_full_solution_replaced_by_rule_hint",
                  PT + "test_ai_tutor.py::test_answer_leak_replaced",
                  PT + "test_ai_tutor.py::test_injection_text_stays_inside_delimiters",
                  PT + "test_ai_tutor.py::test_e5_labels_always_present",
                  PT + "test_ai_tutor.py::test_student_response_has_no_confidence",
                  PT + "test_guards.py::test_solution_guard_similar_to_reference",
                  PT + "test_guards.py::test_validate_refs_splits_valid_invalid_dedup_order",
                  PT + "test_guards.py::test_allowed_hint_level_table"],
        "delphi": ["P1", "P5"],
        "labels": ["sec:2-4", "sec:2-6", "fig:tutor-pipeline", "tab:evidence-packet", "tab:guards",
                   "app:explanations"],
        "priority": "Must",
        "status": "verified",
        "evidence": ["design artefact (xai-design.md §7)", "tests with mocked model replies (no network)",
                     "literature on LLM tutors, guardrails and unfaithful self-explanations (candidates)",
                     "real logged LLM samples only if a key is provided (WP11; descriptive only)",
                     "simulated Delphi P5 (labelled)"],
        "strongest": "У тестах з імітованими відповідями моделі всі відповіді з неіснуючими посиланнями відхилено або позначено, а всі відповіді з еталонним розв’язком замінено підказкою системи; поведінку реальної моделі в цих випадках не досліджували.",
        "qualifiers": ["відповіді тьютора — «заземлені й марковані», ніколи не «вірні»",
                       "запобіжник «зменшує ризик» (евристика), а не унеможливлює повні розв’язки",
                       "результати перевірки — лише «у тестах з імітованими відповідями моделі»"],
        "forbidden": ["пояснення ШІ-тьютора є вірними",
                      "тьютор ніколи не дає готових розв’язків",
                      "тьютор захищений від маніпуляцій промптами",
                      "LLM пояснює, як він сформував відповідь",
                      "впевненість моделі показує точність відповіді",
                      "відповіді тьютора завжди правильні"],
    },
    {
        "id": "C5",
        "title": "Audience-specific explanations (pupil / teacher)",
        "claim_ua": "Пояснення диференційовано за адресатом: учень отримує стислі пояснення простою мовою з перевірюваними обмеженнями (не більше двох речень у компоненті й 25 слів у реченні, без термінів «ймовірність», «параметр», «модель», без десяткових чисел і відсотків), а вчитель — числові значення, параметри моделі й повне трасування рішень.",
        "req": ["RQ-03"],
        "features": ["audience renderers (student / teacher)", "check_student_text (P-1..P-5)",
                     "level labels with a bar", "teacher trace view"],
        "modules": ["Project/explain.py", "Project/templates/"],
        "tests": [PT + "test_explain.py::test_student_texts_respect_limits",
                  PT + "test_explain.py::test_forbidden_stems_ignore_quoted_titles",
                  PT + "test_explain.py::test_check_student_text_flags_decimals_and_percent",
                  PT + "test_explain.py::test_plural_uk",
                  PT + "test_explain.py::test_teacher_view_shows_full_trace",
                  PT + "test_xai_integration.py::test_dashboard_has_no_numbers_for_students",
                  "scripts/tests/test_simulate_learners.py::test_no_student_text_violations"],
        "delphi": ["P1", "P3"],
        "labels": ["sec:1-3", "sec:2-2", "sec:2-6", "tab:audience-rules", "fig:screen-course",
                   "app:explanations"],
        "priority": "Must",
        "status": "verified",
        "evidence": ["design artefact (xai-design.md §9)", "tests (formal plain-language limits)",
                     "synthetic simulation (all generated pupil texts; labelled)",
                     "literature on audience-specific explanations (candidates)",
                     "simulated Delphi P3 (labelled)"],
        "strongest": "Усі пояснення для учня, згенеровані в тестах і в симуляції із синтетичними учнями, відповідають заданим формальним обмеженням простоти (порушень — \\SimTextViolations).",
        "qualifiers": ["«формальні обмеження простоти», а не «зрозумілість»: розуміння пояснень учнями не досліджували"],
        "forbidden": ["пояснення зрозумілі учням 7–9 класів",
                      "учні розуміють пояснення системи",
                      "пояснення підвищують довіру учнів",
                      "пояснення перевірено на учнях"],
    },
    {
        "id": "C6",
        "title": "Transparency and human oversight (E0 /about-ai, notice, teacher evidence view, override)",
        "claim_ua": "Система повідомляє користувачів про використання ШІ (повідомлення з підтвердженням; сторінка «Як працює ШІ», сформована з поточних налаштувань) і надає вчителеві засоби нагляду: перегляд доказів кожного рішення щодо учнів його класів та, як бажану функцію, перевизначення рекомендації.",
        "req": ["RQ-10", "RQ-11"],
        "features": ["AI notice with acknowledgement", "/about-ai (E0) from live constants, invariant-backed statements, config hash",
                     "teacher trace view", "teacher override (should)", "CSV export (should)"],
        "modules": ["Project/app.py", "Project/explain.py", "Project/db.py", "Project/templates/about_ai.html",
                    "Project/templates/ai_notice.html", "Project/templates/teacher_student.html"],
        "tests": [PT + "test_transparency.py::test_first_login_redirects_to_ai_notice",
                  PT + "test_transparency.py::test_ack_sets_timestamp_and_unblocks",
                  PT + "test_transparency.py::test_about_ai_renders_live_threshold",
                  PT + "test_transparency.py::test_about_ai_shows_llm_disabled_without_models",
                  PT + "test_transparency.py::test_e0_statements_backed_by_invariants",
                  PT + "test_transparency.py::test_config_hash_shown_and_in_decision_record",
                  PT + "test_transparency.py::test_override_first_and_explained",
                  PT + "test_xai_integration.py::test_teacher_trace_view_lists_all_attempts_with_roles"],
        "delphi": ["P1", "P3", "P7"],
        "labels": ["sec:1-4", "sec:2-2", "sec:2-5", "sec:3-1", "tab:norms-requirements",
                   "fig:screen-teacher-trace"],
        "priority": "Must",
        "status": "verified",
        "evidence": ["design artefact (xai-design.md §§8, 10)", "tests (pytest)",
                     "normative documents (candidates; sec:1-4; no compliance claim)",
                     "simulated Delphi P3, P7 (labelled)"],
        "strongest": "Сторінку «Як працює ШІ» формують поточні налаштування системи, а її якісні твердження спираються на перевірені інваріанти моделі; учитель бачить для кожного рішення той самий запис, з якого сформовано пояснення для учня.",
        "qualifiers": ["жодних тверджень про відповідність законодавству (AI Act, GDPR)",
                       "повідомлення про ШІ — захід прозорості, а не юридична згода",
                       "перевизначення рекомендації вчителем — бажана функція (should), реалізована й покрита тестом; не подавати його як гарантію нагляду"],
        "forbidden": ["система відповідає вимогам AI Act",
                      "система забезпечує повну прозорість",
                      "повідомлення є згодою на обробку даних",
                      "учитель контролює всі відповіді ШІ"],
    },
    {
        "id": "C7",
        "title": "Privacy and security by design",
        "claim_ua": "Захист даних і безпеку закладено в проєкт системи: до зовнішньої LLM не надсилаються ідентифікатори учнів, форми захищено від CSRF, вихід здійснюється методом POST, учитель має доступ лише до учнів власних класів, секретний ключ і режим налагодження задаються налаштуваннями середовища, довжину введення обмежено; бажані функції — евристичне маскування персональних даних і обмеження частоти запитів до чату — також реалізовано.",
        "req": ["RQ-12"],
        "features": ["WP1 security list S-01..S-18", "packet without identifiers (NEVER_SENT)",
                     "PII redaction (should)", "chat rate limit (should)"],
        "modules": ["Project/app.py", "Project/db.py", "Project/ai_tutor.py", "Project/guards.py",
                    "Project/templates/"],
        "tests": [PT + "test_security.py::test_secret_key_is_random_when_env_missing",
                  PT + "test_security.py::test_post_form_without_csrf_is_rejected",
                  PT + "test_security.py::test_post_json_without_csrf_header_is_rejected",
                  PT + "test_security.py::test_logout_get_is_405",
                  PT + "test_security.py::test_teacher_cannot_open_foreign_student_history_idor",
                  PT + "test_security.py::test_chat_message_too_long_is_400",
                  PT + "test_security.py::test_check_ok_must_be_boolean",
                  PT + "test_security.py::test_course_page_does_not_contain_expected_output",
                  PT + "test_ai_tutor.py::test_packet_has_no_identifiers",
                  PT + "test_guards.py::test_redact_pii_email",
                  PT + "test_transparency.py::test_chat_rate_limit_429"],
        "delphi": ["P1", "P7"],
        "labels": ["sec:1-4", "sec:2-5", "sec:2-6", "fig:architecture", "fig:er-model"],
        "priority": "Must",
        "status": "verified",
        "evidence": ["design artefact (software-spec.md SDD-4)", "tests (pytest)",
                     "AI policy AIP-11 and normative documents (candidates)", "simulated Delphi P7 (labelled)"],
        "strongest": "Перелічені заходи захисту реалізовано й перевірено автоматизованими тестами; юридичну відповідність законодавству про захист персональних даних не оцінювали.",
        "qualifiers": ["прототип не розгорнуто в закладі освіти; юридичного аудиту не було",
                       "маскування персональних даних — евристика (бажана функція)"],
        "forbidden": ["система повністю захищена",
                      "система відповідає GDPR",
                      "система відповідає Закону України «Про захист персональних даних»",
                      "персональні дані учнів не обробляються",
                      "маскування гарантує відсутність персональних даних у запитах"],
    },
    {
        "id": "C8",
        "title": "Works without the LLM (rule-based tutor)",
        "claim_ua": "Без ключа чи налаштованих моделей LLM, у разі збою всіх моделей, некоректної відповіді або спрацювання запобіжника система продовжує працювати: відповідає детермінований тьютор на правилах, пояснення якого відтворює використані правила.",
        "req": ["RQ-09"],
        "features": ["rule-based tutor (rule_reply) on the same packet and hint ladder", "fallback reasons",
                     "LLM-disabled state on /about-ai", "start-up warning"],
        "modules": ["Project/ai_tutor.py", "Project/app.py", "Project/explain.py"],
        "tests": [PT + "test_ai_tutor.py::test_rule_fallback_without_key",
                  PT + "test_ai_tutor.py::test_rule_fallback_when_no_models_configured",
                  PT + "test_ai_tutor.py::test_rule_fallback_when_all_models_fail",
                  PT + "test_ai_tutor.py::test_bad_json_or_non_object_uses_rules",
                  PT + "test_ai_tutor.py::test_history_skips_rule_and_legacy_replies",
                  PT + "test_transparency.py::test_about_ai_shows_llm_disabled_without_models"],
        "delphi": ["P1", "P5"],
        "labels": ["sec:2-4", "sec:2-5", "sec:2-6", "fig:tutor-pipeline"],
        "priority": "Must",
        "status": "verified",
        "evidence": ["design artefact (xai-design.md §7.10)", "tests without network", "simulated Delphi P5 (labelled)"],
        "strongest": "Усі функції системи, крім генерування відповідей LLM, працюють без доступу до зовнішньої моделі, що перевірено тестами без мережі.",
        "qualifiers": ["тьютор на правилах не розуміє вільних запитань: він підказує лише щодо поточного завдання"],
        "forbidden": ["тьютор на правилах рівноцінний LLM-тьютору",
                      "тьютор на правилах розуміє запитання учня",
                      "без LLM якість підказок не змінюється"],
    },
    {
        "id": "C9",
        "title": "Curriculum-aligned content chosen by explicit criteria",
        "claim_ua": "Навчальний зміст для демонстрації пояснюваних рішень (теми «Розгалуження», «Повторення», «Опрацювання списків») відібрано за явними критеріями K1–K7 та узгоджено з обов’язковими результатами навчання Державного стандарту («9 ІФО …»); структуру контенту (граф передумов, посилання на результати, достатність завдань, еталонні розв’язки) перевіряє валідатор.",
        "req": ["RQ-13"],
        "features": ["content/curriculum.json (concepts, prerequisites, tasks, tests, hints, catalogue, curriculum refs)",
                     "validated loader V-C-01..V-C-14", "topic criteria (topic-criteria.md)"],
        "modules": ["Project/content.py", "Project/content/curriculum.json", "Project/db.py"],
        "tests": [PT + "test_content.py::test_real_curriculum_json_is_valid",
                  PT + "test_content.py::test_rejects_prereq_not_earlier",
                  PT + "test_content.py::test_rejects_bad_curriculum_ref",
                  PT + "test_content.py::test_min_tasks_enforced_only_for_final",
                  PT + "test_content.py::test_reference_solutions_produce_expected_output",
                  PT + "test_content.py::test_sync_is_idempotent",
                  "scripts/tests/test_content_citekeys.py::test_citekeys_resolve_to_verified_sources"],
        "delphi": ["P1", "P2"],
        "labels": ["sec:1-1", "sec:2-1", "tab:criteria", "tab:topic-scores", "fig:concept-graph",
                   "app:curriculum"],
        "priority": "Must",
        "status": "verified",
        "evidence": ["normative and curriculum documents (stored in materials/curriculum/)",
                     "design artefact (topic-criteria.md; content file)", "tests (loader, reference solutions)",
                     "literature on typical difficulties (candidates)", "simulated Delphi P2 (labelled)"],
        "strongest": "Контент обраних тем узгоджено з обов’язковими результатами навчання Державного стандарту, а всі еталонні розв’язки проходять тести своїх завдань.",
        "qualifiers": ["теми обрано на G1 (рішення D18; topic-criteria.md §7.1)",
                       "«обрані теми», а не весь зміст інформатики 7–9 класів",
                       "оцінки за критеріями — судження автора, підготовлені з допомогою ШІ й оцінені симульованою панеллю"],
        "forbidden": ["система охоплює зміст інформатики 7–9 класів",
                      "контент повністю відповідає навчальній програмі",
                      "контент перевірено вчителями",
                      "критерії підтвердили експерти"],
    },
    {
        "id": "C10",
        "title": "The methodology uses explanations as learning objects",
        "claim_ua": "Методика використання системи передбачає роботу з поясненнями як з об’єктами навчання — їх обговорення, перевірку й критичне оцінювання, зокрема відповідей ШІ-тьютора, — а сторінки учня й учителя підтримують кроки сценаріїв уроків.",
        "req": ["RQ-01", "RQ-03", "RQ-10", "RQ-11"],
        "features": ["lesson scenarios (app:lessons)", "student dashboard (E1–E3)", "check panel (E4)",
                     "AI labels (E5)", "/about-ai (E0)", "e2e smoke (should)"],
        "modules": ["Project/templates/student.html", "Project/templates/course.html",
                    "Project/templates/about_ai.html", "docs/specs/lesson-methodology.md"],
        "tests": [PT + "test_xai_integration.py::test_dashboard_shows_labels_and_reasons",
                  PT + "e2e/test_smoke.py::test_student_flow_shows_explanations"],
        "delphi": ["P1", "P6"],
        "labels": ["sec:3-1", "tab:lesson-flow", "tab:ai-modes", "fig:explanation-learning-cycle", "app:lessons"],
        "priority": "Must",
        "status": "verified",
        "evidence": ["design artefact (lesson scenarios; methodology in sec:3-1)",
                     "literature on feedback and AI literacy (candidates)", "tests of the supporting pages",
                     "simulated Delphi P6 (labelled)"],
        "strongest": "Сценарії уроків спираються лише на реалізовані й протестовані функції системи; методику оцінено симульованою (на основі LLM) експертизою, а уроків із системою в закладах освіти не проводили.",
        "qualifiers": ["методику «розроблено» й «запропоновано»; жодних тверджень про її вплив"],
        "forbidden": ["методика підвищує ШІ-грамотність учнів",
                      "методика розвиває критичне мислення учнів",
                      "методику апробовано на уроках",
                      "учні навчилися критично оцінювати рішення ШІ"],
    },
    {
        "id": "C11",
        "title": "Simulated (LLM-based) Delphi consensus, labelled as simulated",
        "claim_ua": "Запропоновані рішення (P1–P7) оцінено за попередньо зареєстрованим протоколом симульованої (на основі LLM) дельфійської експертизи; для кожного пункту встановлено, чи досягнуто консенсусу доцільності за критеріями протоколу; пропозицію P8 (тексти пояснень та інтерфейс у реалізованому вигляді) не оцінювали.",
        "req": ["AIP-09", "AIP-10"],
        "features": ["Delphi protocol (delphi-protocol.md, pre-registered)", "panelist agent with Read/Write only",
                     "instrument, feedback and analysis scripts", "immutable raw responses + manifest"],
        "modules": ["scripts/delphi/stats.py", "scripts/delphi/", "docs/specs/delphi/delphi-panelist.agent.md"],
        "tests": ["scripts/tests/test_delphi_stats.py::test_consensus_exactly_75_percent_agree_counts",
                  "scripts/tests/test_delphi_stats.py::test_stability_boundary_015_is_stable",
                  "scripts/tests/test_delphi_stats.py::test_kendall_identity_w_equals_chi2_over_m_n_minus_1",
                  "scripts/tests/test_delphi_immutability.py",
                  "scripts/tests/test_delphi_guard.py"],
        "delphi": ["P1", "P2", "P3", "P4", "P5", "P6", "P7"],
        "labels": ["sec:3-2", "sec:3-3", "fig:delphi-design", "tab:panel", "tab:delphi-criteria",
                   "tab:delphi-consensus", "tab:delphi-revisions", "app:delphi", "app:delphi-results"],
        "priority": "Must",
        "status": "verified",
        "evidence": ["simulated Delphi (labelled «симульована (на основі LLM)»; raw data immutable)",
                     "literature on the Delphi method and on LLMs as participants (candidates)"],
        "strongest": "За попередньо зареєстрованими критеріями симульованої (на основі LLM) дельфійської експертизи консенсусу доцільності досягнуто щодо \\delphiAnalysisATrackRoundOneConsensus{} пунктів із \\delphiAnalysisATrackRoundOneItemCount{} у першому раунді та щодо \\delphiAnalysisATrackFinalRoundConsensus{} із \\delphiAnalysisATrackFinalItems{} в останньому; це попередня перевірка правдоподібності проєктних рішень, а не думка людей-експертів і не доказ навчального ефекту.",
        "qualifiers": ["числа лише з макросів \\delphiAnalysisATrack…, які пише report_tex.py (delphi-protocol.md §15.3)",
                       "обидва співпервинні результати (перший і останній раунд) звітувати разом",
                       "завжди «симульована (на основі LLM)»; учасники — «учасники симульованої панелі»",
                       "моделі — «моделі Claude трьох рівнів (tiers) одного постачальника»",
                       "пункти без консенсусу звітувати як такі (delphi-protocol.md §0.2)",
                       "P8 не оцінювали (трек Б не проводили, DEV-11); не писати, що оцінено всі пропозиції",
                       "«попередня реєстрація» — з уточненням «внутрішня, без зовнішнього реєстру»; без хешів комітів "
                       "(D54 (3), D51)"],
        "forbidden": ["експерти підтвердили",
                      "експерти схвалили",
                      "експерти оцінили",
                      "доведено доцільність",
                      "доведено ефективність",
                      "пропозиції валідовано",
                      "валідовано експертами",
                      "незалежні експерти",
                      "моделі різних родин",
                      "доказ ефективності",
                      "підтвердження навчального ефекту"],
    },
]


def write_csv():
    with open(CSV_PATH, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(COLUMNS)
        for c in CLAIMS:
            w.writerow([c["id"], c["claim_ua"], "; ".join(c["req"]), "; ".join(c["features"]),
                        "; ".join(c["modules"]), "; ".join(c["tests"]), "; ".join(c["delphi"]),
                        "; ".join(c["labels"]), c["priority"], c.get("status", "planned")])


HEADER = """# Claims ledger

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
   - `\\Sim…` from WP9;
   - `\\n…` from `gen_macros.py`;
   - `\\Delphi…` from `report_tex.py`.

   All macro names are proposals until the generators fix them (thesis-framing §0 convention `\\nX`).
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

"""


def write_ledger():
    out = [HEADER, "## Claims\n"]
    for c in CLAIMS:
        out.append(f"### {c['id']} — {c['title']}\n")
        out.append(f"- **Claim (UA):** {c['claim_ua']}")
        out.append("- **Evidence type:**")
        out.extend(f"  - {e}" for e in c["evidence"])
        out.append(f"- **Strongest allowed wording (UA):** {c['strongest']}")
        out.append("- **Required qualifiers:**")
        out.extend(f"  - {q}" for q in c["qualifiers"])
        out.append("- **Forbidden wordings (UA):**")
        out.extend(f"  - {fw}" for fw in c["forbidden"])
        out.append(f"- **Thesis labels:** {', '.join(c['labels'])}")
        out.append(f"- **Delphi proposals:** {', '.join(c['delphi'])}")
        out.append(f"- **Status:** {c.get('status', 'planned')} (priority {c['priority']})")
        out.append("")
    LEDGER_PATH.write_text("\n".join(out), encoding="utf-8")


if __name__ == "__main__":
    write_csv()
    write_ledger()
    print("written:", CSV_PATH, LEDGER_PATH)
    sys.exit(0)
