# delphi-r1-riskcode — state

**Task** (plan `docs/plans/2026-11-30-delphi-r2.md` Task 17): inductive coding of R1 «Головний ризик» entries (84) per proposal P1–P7.
Codes `P<k>-K<nn>` with Ukrainian «Назва: визначення» in `materials/delphi/analysis/R1-risk-codebook.csv`; assign codes in `materials/delphi/analysis/R1-risk-codes.csv` (`reviewed_by` empty); then `qual.py codebook-lot --round R1`; then `qual.py check --round R1 --next R2 --stage freeze`.
Read only section «5. Головні ризики (RISK)» of each worksheet. No commits. Edit only the two CSVs and this file.

## Status: DONE (2026-12-01)

## Done
- Read plan Task 17, Global Constraints, A-09, run-log pre-spec entry.

## Per proposal
(filled as coded)

## Open questions / hard entries

## Next steps
- P1 … P7: read RISK section, define codes, assign.

### P1 (coded, draft; CSVs written at end)
- K01 Підробка результатів у браузері: 01,03,04,05,06,07,12
- K02 Вимоги без учасників: 01,03,04,06,10,12
- K03 Навантаження на шкільну інфраструктуру: 04,07,08,10
- K04 Зрозумілість і доступність поза вимогами: 01,02,11
- K05 Перерахунок без версіонування: 01,07,08
- K06 Ролі й правова основа обробки даних: 09
- K07 Методичний супровід учителів: 10

### P2 (coded, draft)
- K01 Один оцінювач і попередні бали: 01,02,03,04,05,07,09,10,11
- K02 Неперевірені нормативні джерела: 01,07,08
- K03 Вузьке охоплення курсу: 01,04,07,09,10
- K04 Потреби вчителів і умови школи: 01,03,04,07
- K05 Вікова доречність для учнів: 06
- K06 Доступність змісту: 12
- K07 Дані учня між навчальними роками: 05

### P3 (coded, draft)
- K01 Вірне пояснення хибного висновку (оцінка або діагноз): 02,05,08,09,10
- K02 Неперевірена зрозумілість текстів для учнів: 01,02,03,05,06,11,12
- K03 Позначки походження не помічають: 01,02,09,10,11
- K04 Числа й параметри для учнів 7 класу: 04,07,12
- K05 Обсяг і технічність пояснень для вчителя: 01,05
- K06 Доступність учнівських пояснень: 06
- K07 Доступ учня й батьків до повного запису: 04

### P4 (coded, draft)
- K01 Неперевірені апріорні параметри: 02,03,04,05,06,07,08,09,10,11,12
- K02 Неврахований контекст спостережень (завищення): 01,03,08,10
- K03 Модель без забування: 02,04,06,07,08
- K04 Рівень сприймають як факт або оцінку: 02,05,06,07,08
- K05 Демотивація від зниження рівня: 03,07,09,10
- K06 Достовірність і обхід спостережень: 11
- K07 Однакова модель для різних учнів: 12

### P5 (coded, draft)
- K01 Обхід сторожа відповідей: 01,02,03,04,06,08,10
- K02 Надмірна довіра до відповіді ШІ: 02,04,06,07,10,11
- K03 Зняття позначки за некаліброваною самооцінкою: 07,11,12
- K04 Ліміти зовнішнього сервісу на уроці: 01,02,03,10
- K05 Драбина підказок (обхід, роздратування): 01,04,05,08,09
- K06 Однакові умови й доступність: 09
- K07 Передача даних учня сторонньому сервісу: 12

### P6 (coded, draft)
- K01 Режим без ШІ без технічного вимикача: 01,04,05,06,07,08,10,11,12
- K02 Щільний неперевірений план уроку: 01,02,05,06,07,08,11,12
- K03 Учні, які не встигають або вразливі: 02,03
- K04 Надмірна довіра вчителя до рівнів і позначки «застряг»: 04,05,09
- K05 Формальність прогнозу й обговорення: 05,06,11
- K06 Підготовка вчителя й матеріали: 07,08
- K07 Технічні збої та ліміти сервісу на уроці: 07,08,10,12

### P7 (coded, draft)
- K01 Неповне приховування особистих даних у чаті: 01,02,04,05,08,10,12
- K02 Невизначені правова основа, умови сервісу й зберігання: 01,02,03,04,06,07,10
- K03 Технічний захист прототипу: 03,04,06
- K04 Ім'я й клас у запитах до сервісу (P7.5): 07,08,09
- K05 Повна видимість листування для вчителя: 01,02,05,07,09,11
- K06 Формальне підтвердження повідомлення про ШІ: 01,02,05
- K07 Непередбачені ролі й ситуації: 05,11
- CSVs written (49 codes, 84 rows; separator ";") via scratchpad riskcode/write_risk.py. Next: codebook-lot, freeze check, AI log.

## Final results
- codebook-lot: «written R1-risk-codebook.csv: 49 codes with example_id», exit 0.
- check --stage freeze: exit 1, 84 problems, all «reviewed_by кодів ризику не заповнено» (expected; author fills at Gate B). No other problems.
- AI-use line: docs/logs/ai-use/delphi-r1-riskcode.jsonl.
- Hard entries: P1-01 (comprehensibility merged into K04 accessibility), P1-07 (server load folded into K05 recompute), P2-03 (technical suitability vs teacher needs → K04), P3-10 (detector misdiagnosis folded into K01), P4-01 (no "unvalidated params" wording → K02 only), P5-09 (K05+K06), P6-02 (public exposure folded into K03), P7-06/10 (approval by administration folded into K02).
- Not committed (subagent rule). Files changed: the two analysis CSVs, this state file, the AI-use log.
