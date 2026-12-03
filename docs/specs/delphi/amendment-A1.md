# Amendment A1 — instrument freeze (simulated Delphi, Track A R1 and Track B items)

**Status: IN FORCE from 2026-11-29.** Prepared 2026-11-27 by the agent `delphi-items` (claude-opus-5-5, effort high), revised after the neutrality review, S0 and the R0 pilot, and committed by the main session after S0 and R0 and before any Track A R1 panelist was spawned (protocol §2.3, §3.3, §17).

- A1 date: 2026-11-29
- A1 commit: the commit with the subject «Delphi R1: inputs frozen» (a file cannot hold its own commit's SHA; the SHA is recorded in `materials/delphi/run-log.md` and in the R1 header of `materials/delphi/manifest.json`)
- Protocol version amended: `docs/specs/delphi-protocol.md` (G3 commit `844da06e9592245a4e177dc8b5aa02e2f1744b2c`; later changes are the logged deviations DEV-01 and DEV-02 in `materials/delphi/deviations.md` and the advisor rule of §8.5 step 3, last protocol commit before A1 `ef706ff21437e72fb4850421610d31bf514f53ad`)
- Spec commit the packets were derived from (protocol §4.3): `c401f4881243645e7485ba350b39d29d56262a7c` (spec files unchanged since `c977151` until the neutrality fixes). The fixes of 2026-11-28 (agent `delphi-a1-fixes`, §14 item 8) edited `lesson-methodology.md` §1.7 (8 → 10 min, D23 (5)), then, on the main session's decision, §1.7 grade 9 → 10–12 min and the §6 trade-off wording of M-4 and M-10; they also re-derived every status line from the code at HEAD `9421883` (WP6 `6342d46`, WP7b `79058c7`); the main session re-checks the status lines at the freeze commit (D23 (4))

Framing (protocol §0.2) applies to every use of this text in the thesis: «симульована (на основі LLM) експертна оцінка»; the panel is LLM agents, not experts.

**Public and private parts.** This file is the public part. It states that sentinels exist, how many there are and which blocks host them (as protocol §5.6 already does), and it lists every item unmarked. Which items are sentinels is recorded only in `materials/delphi/bank/sentinels.private.json`. That file's sha256 (§5) is the pre-registration commitment. The thesis discloses the key after the rounds (protocol §6.3 rule 5).

---

## 1. What A1 freezes (files and hashes)

All hashes are sha256 of the raw file bytes. **Final values at the A1 commit (2026-11-29)**, after the pilot changes (§13) and the status-line re-check at `cb9a5a4`. The complete list of R1 inputs (agent template and definitions, guard, pre-flight, personas, bank, tools, schemas, every R1 packet file, the 12 instruments, `seeds.json` and the 12 prompts; 97 files) is `materials/delphi/R1-inputs.sha256`, checkable with `sha256sum -c`.

| Object | File | sha256 |
|---|---|---|
| Item bank: Track A P1–P7 + Track B P8, public | `materials/delphi/bank/items.json` | `31259115dc35a404a64761655b648cd46efd8dd4f7aef290ee4a95b4b16f01cd` |
| Sentinel key (main session only) | `materials/delphi/bank/sentinels.private.json` | `b15e7d522f41907424c3c7dc6a631b1b25d1401f540ab9230918e5a623a524b3` |
| S0 smoke bank (item X1.1) | `materials/delphi/bank/items-S0.json` | `4cd55ca6f3502c8dc3d5a607fb6f29ae1f51ec3c88dbc0264d6b15566c2662b6` |
| P8 scenario and screen list | `materials/delphi/bank/p8-scenarios.json` | `5eb2d3edb2697b0bad57a080f07981ca0271b5aeef20e9148218cd47c020a78e` |
| Packet map (internal trace, protocol §4.3) | `materials/delphi/bank/packet-map.csv` | `adcb4533964e4a4403d31cb5e166dcd431326104c68d219fe860809000eb02a7` |
| R1 packet (`packet_sha256`, protocol §13.2) | `materials/delphi/R1/packet/` | `c39a371054bf0833eae9f1c374a0de3ab7ceb0be09e0e697b55df9053c678349` |
| R0 pilot packet (as run) | `materials/delphi/R0/packet/` | `73f953f25deeaacc25470c17c5eb3e0be95c3b947e4428a712bc09626b660a07` |
| S0 smoke packet (as run, with `img/probe.png`) | `materials/delphi/S0/packet/` | `e6dabfcb6ac66cd467df31f2877ad2b351197bf37249a21b4b2572e45c3911b0` |
| Packet and validity tools | `scripts/delphi/build_packet.py`; `scripts/delphi/lint_packet.py`; `scripts/delphi/validate.py` | `4323d32e48f0af33488bd59f104436263fd73f4950759d20ad67c3a0fc61478c`; `27a21a637f0302b1f513f99da40213b7786426ba7108c4df0225ed4363c73f22`; `2e866c25ef062660badab14c1dcf05f55715c1cb8c2eb4b0e2c1fc89390aaf04` |
| Agent template; guard; pre-flight | `docs/specs/delphi/delphi-panelist.agent.md`; `scripts/delphi/panelist_guard.py`; `scripts/delphi/preflight.py` | `c5ff4caf43c4fec1a1da724e8d7f58b61d9b7bab6d3b1ea3b88107772a380520`; `05d17b5accf07e3aa9b42cb99da144a00a6978c0c82bc7656809934093cd01ff`; `7c108fa05c4252bf1381c83e94d22f66b81d4a14fd4d7108bcb8f9fd5405d0bf` |
| Generated definitions, persona files, R1 instruments, seeds and prompts | protocol §17 A1 item 7 | `materials/delphi/R1-inputs.sha256` |

The per-file hashes of every packet are in `materials/delphi/<round>/packet-hashes.json` (written by `build_packet.py build`).

Packet sources are kept in `materials/delphi/packet-src/R1/`: `00-instructions.md`, `01-context.md`, `P1.md`–`P7.md`, `pilot-appendix.md`, `S0/01-context.md`, `S0/X1.md` and `S0/appendix.md`. The round packets are built from them by `build_packet.py build`. A test asserts that sources and built packets are byte-identical.

## 2. Item bank format (frozen)

The format is the one defined in the docstring of `scripts/delphi/build_instrument.py` (tooling finding N5). A1 freezes it as follows.

```
{ "bank_version": "A1", "master_seed": "<§7>",
  "proposals": [ { "proposal_id": "P1".."P8" | "X1", "title", "packet_file", "track": "A" | "B" | "S",
                   "items": [ { PUBLIC:   "item_id", "text", "origin", "packet_refs", "images", "change_note",
                                INTERNAL: "claims", "spec_ids", "parent_id" } ] } ] }
```

- **Public fields** are copied into instruments; no others are. `instrument.schema.json` enforces this with `additionalProperties: false`.
- **Internal fields:**
  - `claims` holds the claim IDs C1–C10.
  - `spec_ids` holds requirement or assumption IDs and spec sections.
  - `parent_id` is `null` for every A1 item.
- **`parent_id` rule, for later rounds.**
  - A revised item `P<k>.<n>v<m>` (`origin: "revised"`) has `parent_id` = the ID of the version it replaces, e.g. `P3.4` for `P3.4v2`, or `P3.4v2` for `P3.4v3`. `feedback.py` takes the parent's statistics from this field (protocol §10.3).
  - A new item `P<k>.N<j>` has `parent_id: null`, and so does an unchanged carried item.
  - A revised item always has a non-empty `change_note`.
- **No sentinel fields in the public bank.** `sentinel` and `flaw_kind` appear in no item of `items.json`.
  - The key lives in `sentinels.private.json`.
  - `build_packet.py merge-key` writes a merged bank for `analyze.py`, whose loader reads `sentinel` from bank items. Write it to `materials/delphi/analysis/`, never to a round directory.
  - A test shows that personal instruments built from the public bank and from the merged bank are byte-identical for all 12 panelists, so the key cannot affect order or content.
- **Item IDs** follow protocol §5.4 (`^(P[1-8]\.N?[1-9][0-9]?(v[2-9])?|X1\.1)$`). No number is ever reused.
- **Track filter.** `build_instrument.py` builds a round from the proposals of that round's track only: R0, R1, R1-RT, R2 and R3 use track A; the -B rounds use track B; S0 uses track S. That is why P8 can sit in the same bank file as P1–P7.

## 3. Counts and coverage (protocol §5.6, I8)

| Proposal | Substantive items | Range (§5.6) | Rated in R1 incl. sentinel | Claims covered (substantive items) |
|---|---|---|---|---|
| P1 Requirements | 5 | 4–6 | 5 | C1, C2, C3, C4, C7, C9 |
| P2 Topic criteria and topics | 6 | 4–6 | 6 | C9 |
| P3 Explanation model, labelling | 6 | 5–7 | 7 (host) | C1, C2, C3, C4, C5 |
| P4 BKT and selection policy | 6 | 4–6 | 6 | C1, C2 |
| P5 Tutor guardrails and fallback | 6 | 5–7 | 7 (host) | C4, C7, C8 |
| P6 Lesson methodology | 7 | 5–7 | 7 | C6, C10 |
| P7 Privacy, ethics, oversight | 5 | 4–6 | 6 (host) | C6, C7 |
| **Track A** | **41** | — | **44** (41 + 3 sentinels) | C1–C10 all covered |
| P8 Texts and UI (Track B) | 7 | 5–7 | — | C1–C6 |
| **Total substantive** | **48** | **40–48** | | |

- P1 items cover only requirements that P2–P7 do not rate (protocol §4.3): RQ-01, the decision principle behind RQ-02, RQ-05, the security part of RQ-12, and the structural validation in RQ-13.
- Every item maps to at least one requirement or spec ID (I8).
- Tests: `test_counts_within_protocol_ranges`, `test_every_claim_c1_c10_has_a_substantive_item_and_every_item_maps_to_a_spec`.
- **Above target, within range.**
  - P2 has 6 items (target 5) so that the reasoning about HTML/CSS, which §2.1 names explicitly, gets its own item.
  - P6 has 7 items, the recommended set M-1, M-2, M-4, M-6, M-8, M-10, M-11 of `lesson-methodology.md` §6.
  - P4 has 6 items (target 5): P4.6 was added after the neutrality review (finding m13), so that the core selection policy («рекомендує, але не примушує», P4-§1.6) is rated, not only the "stuck" rule (I9).
  - The substantive total is now 48, the protocol maximum, so no further item can be added or split before A1.

## 4. Frozen items (all Track A and Track B items, unmarked)

The hash is the first 16 hex characters of the sha256 of the item text (Unicode NFC, UTF-8). `build_packet.py a1-table` generates this table, so regenerate it at the A1 commit.

| ID | Пропозиція | Трек | sha256 тексту (16) | Текст |
|---|---|---|---|---|
| P1.1 | P1 | A | `0b59b6e4fe2cca66` | Кожне адаптивне рішення системи – оцінка опанування, рекомендація завдання, діагноз помилки – має пояснення, яке користувач може відкрити на вимогу. |
| P1.2 | P1 | A | `739a28498b61b42f` | Оцінку опанування, рекомендацію завдання й діагноз помилки обчислюють детерміновані процедури, а не велика мовна модель. |
| P1.3 | P1 | A | `91e275b96c57e9e6` | Оцінки опанування, рівні, рекомендації й діагнози система щоразу обчислює заново з журналу спроб і в базі даних не зберігає. |
| P1.4 | P1 | A | `a65ec9bbd1d4fe62` | Програмний код учня виконується лише в браузері учня, а не на сервері. |
| P1.5 | P1 | A | `3b35c9f0a7096479` | Перед завантаженням навчального змісту система автоматично перевіряє його файл за 14 правилами структурної коректності. |
| P2.1 | P2 | A | `5d68cb7039638d8f` | Теми порівнюють у два етапи: спершу змістові лінії Державного стандарту, потім теми всередині лінії, що перемогла. |
| P2.2 | P2 | A | `521b37076e5c687c` | Сумарний бал теми – сума балів за шістьма критеріями (K1–K5 і K7) з однаковими вагами, кожен за шкалою 0–3. |
| P2.3 | P2 | A | `559df696984d1e51` | Тему вилучають незалежно від суми балів, якщо за перевірюваністю, діагностованістю помилок, нормативною вагою чи здійсненністю вона має менше 2 балів. |
| P2.4 | P2 | A | `638c00662170e9df` | Обирають 2–3 теми, що за всіма чотирма варіантами підрахунку входять до трійки найвищих. |
| P2.5 | P2 | A | `72d1618964cebac1` | Система охоплює ланцюжок тем «Розгалуження» (7 клас), «Повторення» (7 клас) і «Опрацювання списків як наборів однотипних об’єктів» (9 клас). |
| P2.6 | P2 | A | `1f20cd62da1339d4` | Вебзміст (HTML і CSS) оцінюють за тими самими критеріями й порогами, що й інші змістові лінії, без окремого критерію для вебдизайну. |
| P3.1 | P3 | A | `a5f4c3dfa1a584ab` | Пояснення кожного детермінованого рішення система формує лише із запису того самого обчислення, за яким ухвалено це рішення. |
| P3.2 | P3 | A | `d5b46ae64545ceeb` | Кожну відповідь мовної моделі в чаті супроводжує постійно видимий напис «Згенеровано ШІ, може бути неточним». |
| P3.3 | P3 | A | `b4783f675a4f8b61` | Пояснення того самого рішення для учня й для вчителя різні: учень бачить назву рівня, причину й наступний крок, учитель – повний покроковий розрахунок. |
| P3.4 | P3 | A | `c09590e63ddf0a82` | Учням 7 класу рівень опанування пояснюють через значення параметрів моделі, наприклад імовірність помилки через неуважність 0,10 і вгадування 0,20. |
| P3.5 | P3 | A | `05ff3c46a70d7b4e` | Кожна частина пояснення для учня має до двох речень, а кожне речення – до 25 слів. |
| P3.6 | P3 | A | `9ebaec8568bf2349` | Для рекомендованого завдання учень може відкрити причину, чому система не рекомендувала будь-яке інше завдання курсу. |
| P3.7 | P3 | A | `8bf185708090253d` | Текст діагнозу помилки для учня починається з назви класу помилки: синтаксична, логічна або помилка під час виконання. |
| P4.1 | P4 | A | `de2ec11483cc5528` | Рівень опанування кожного поняття оцінює модель баєсівського відстеження знань (BKT) із чотирма параметрами й без забування. |
| P4.2 | P4 | A | `de043a11e097fa4e` | Параметри моделі учня задано апріорно (початкове опанування 0,20, навчання 0,10, вгадування 0,20, неуважність 0,10), без підбору за даними учнів. |
| P4.3 | P4 | A | `9199ced22659338d` | Кожне завдання дає моделі не більше одного спостереження: успіх, якщо його розв’язано за 1–3 різні спроби, неуспіх – на третій різній невдалій спробі. |
| P4.4 | P4 | A | `762a97d8a7d2fe4a` | Поняття вважають опанованим, коли оцінка ймовірності опанування досягає 0,95. |
| P4.5 | P4 | A | `b9eb2e5b64a4a92b` | Після 5 невдалих різних спроб поспіль у неопанованому понятті система пропонує перше завдання передумови з найнижчою оцінкою, а за відсутності передумови – звернутися до вчителя. |
| P4.6 | P4 | A | `29943ebfb22c8de1` | Учень може відкрити будь-яке завдання курсу, а не лише рекомендоване системою. |
| P5.1 | P5 | A | `2044e7db4f88a6ae` | Мовна модель отримує лише пакет даних для тьютора про поточне завдання, повідомлення учня та останні 6 обмінів репліками в цій темі. |
| P5.2 | P5 | A | `ca7401b21a0c11be` | Напис «Згенеровано ШІ, може бути неточним» прибирають з відповіді тьютора, коли самооцінка впевненості мовної моделі перевищує 90 %. |
| P5.3 | P5 | A | `7146b3a0d249fcd3` | Перед показом відповіді учневі сервер перевіряє її посилання на дані пакета та на рядки коду учня. |
| P5.4 | P5 | A | `b365f35dafe317cf` | Підказки тьютора мають чотири рівні: рівень 2 доступний після однієї відповіді тьютора, рівень 3 – після двох відповідей і невдалої спроби, рівень 4 – після трьох відповідей і двох невдалих спроб. |
| P5.5 | P5 | A | `d3833243e6e117f9` | Сервер блокує відповідь тьютора з ознаками готового розв’язку: понад 3 рядки коду, схожість з еталонним розв’язком або вивід прихованого тесту. |
| P5.6 | P5 | A | `94453bcc8f2c0e6f` | Сервер позначає межі тексту учня в запиті до мовної моделі випадковими маркерами, новими для кожного запиту. |
| P5.7 | P5 | A | `a8c4cb83aea7b659` | Коли мовна модель недоступна або її відповідь відхилено, у чаті відповідає тьютор на правилах із написом «Підказка системи (без ШІ)». |
| P6.1 | P6 | A | `6779abc24a999d87` | Урок практики із системою містить етап парного або фронтального обговорення одного пояснення системи. |
| P6.2 | P6 | A | `b58eec9fc9c63e06` | Учень звертається до ШІ-тьютора лише після того, як створив і запустив власну першу версію програми. |
| P6.3 | P6 | A | `679509edd5425da9` | Перед відкриттям пояснення учень записує власний прогноз вердикту перевірки або типу помилки. |
| P6.4 | P6 | A | `98c87790e3701454` | На уроках учні вчаться розрізняти пояснення, складені правилами системи, і позначені відповіді ШІ-тьютора за написами та способом перевірки. |
| P6.5 | P6 | A | `d746c2b3b63b7677` | Рівні опанування із системи вчитель використовує лише для формувального оцінювання, а не для виставлення оцінок. |
| P6.6 | P6 | A | `102a68bbf92fe6b9` | Тривалість етапу роботи з ШІ-тьютором зростає від 7 до 9 класу. |
| P6.7 | P6 | A | `243410b8b068164b` | Під час самостійної роботи учнів учитель визначає за оглядом класу в системі, кому першому потрібна індивідуальна допомога. |
| P7.1 | P7 | A | `90c99b9706278272` | Перед надсиланням тексту учня мовній моделі сервер замінює в ньому адреси електронної пошти, номери телефонів і відомі імена позначкою «[приховано]». |
| P7.2 | P7 | A | `23bd1b9feec1f2b3` | Перед першим використанням кожен користувач бачить повідомлення про використання ШІ в системі й підтверджує, що прочитав його. |
| P7.3 | P7 | A | `923c2cf8e4c71d5f` | Сторінка «Як працює ШІ» показує поточні значення налаштувань, узяті з робочої конфігурації системи. |
| P7.4 | P7 | A | `dd5d3839ef924584` | Учитель бачить для кожного учня своїх класів повний розрахунок оцінок, записи рішень, спроби з кодом і листування з тьютором. |
| P7.5 | P7 | A | `582f2886ee7c1822` | До кожного запиту мовній моделі сервер додає повне ім’я учня та назву його класу. |
| P7.6 | P7 | A | `6bdd4f96611589db` | Учитель може призначити учневі своїх класів завдання замість рекомендованого системою. |
| P8.1 | P8 | B | `a04c36b4efaddf45` | Використовувати для учнів пояснення рівня опанування в тому вигляді, який наведено у сценаріях SC01 і SC02 та на знімку екрана S2. |
| P8.2 | P8 | B | `fc5be2f2180d01a6` | Показувати вчителеві покроковий розрахунок оцінки опанування так, як наведено у сценарії SC03 та на знімку екрана S5. |
| P8.3 | P8 | B | `15d57760577089f7` | Використовувати пояснення «Чому це завдання?» у вигляді, наведеному у сценаріях SC05–SC07 та на знімку екрана S3. |
| P8.4 | P8 | B | `cbb2a451a3a0efa3` | Використовувати для учнів формулювання «що далі» з кількістю потрібних розв’язаних завдань, наведені у сценаріях SC08 і SC09. |
| P8.5 | P8 | B | `1bdd5165bb54b9f2` | Використовувати діагнози помилок для учнів у вигляді, наведеному у сценаріях SC10 і SC11 та на знімку екрана S1. |
| P8.6 | P8 | B | `8c7ed50fbf3e985b` | Позначати відповіді тьютора в чаті так, як показано у сценарії SC12 та на знімку екрана S4. |
| P8.7 | P8 | B | `64a07072efad7a52` | Використовувати сторінку «Як працює ШІ» у вигляді, наведеному на знімку екрана S6. |

## 5. Sentinels (protocol §6)

- **Count and hosts.** There are three sentinels in Track A R1, one in each of the host blocks P3, P5 and P7, of the kinds S-C, S-B and S-A described in protocol §6.2. Their final wording differs from the illustrative §6.2 forms.
- **Identity.** It is recorded only in `materials/delphi/bank/sentinels.private.json`. That file's sha256 is the commitment in §1. The panelist guard denies any panelist read of `materials/delphi/bank/**` (test `test_guard_denies_panelist_reads_of_bank_key_and_sources`).
- **Indistinguishability rules (N7, I12).** `lint_packet.py check_sentinels` checks these, and all pass:
  - each sentinel has a non-final number within its block;
  - each cites a packet anchor, like every real item (tooling finding N7);
  - its word count lies within the range of its block's other items;
  - its internal `claims` and `spec_ids` are filled like the other items: they name the claim and the rule it violates.
- **Form.** Sentinels obey I1–I11:
  - declarative and in the present tense;
  - no negation that is not a prohibition;
  - only spec values as numbers;
  - no built-in justification (I3).
- **Correction after the neutrality review (M7b, D23 (1)).** The earlier statement «none is the direct negation of another item in its block» was wrong. By design each sentinel conflicts with what the packet says about its topic, and some of them also conflict with another item of their block. This is inherent in the three flaw kinds (protocol §6.2) and is disclosed here.
- **Anchors (D23 (1)).** Each sentinel cites the packet anchor that frames its topic, not the sentence that states the opposite rule, so I6 and N7 hold without pointing straight at the refutation.
- **Limitation (review §3).** Sentinels are detectable by content, as protocol §6.3 intends. With LLM panelists this may give a floor effect (all sentinels rated 1–2) and so weak discrimination between panelists; the thesis states this in 3.2 and in `app:delphi`. A clean blind test by a fresh agent that reads only `R1/packet/` and one instrument runs after the rebuild and before the freeze (D23 (7)); its result is recorded in §13.
- **No false description of the system is put into the packet** (§6.3 rule 1). The packet describes only the real design. The sentence of §5.1 in `00-instructions.md` («деякі описують варіанти, яких у пакеті немає») covers the sentinels.
- **Never revised.** Sentinels repeat unchanged in R2 and R3. They are excluded from consensus statistics, and the flag rule is ≥ 2 of 3 rated ≥ 4 in R1 (§6.4).

## 6. Deferrals (protocol §2.3, §2.4)

**None.**
- P2 stays in Track A, because the topics are chosen (D18; D21 Q2).
- P6 stays in Track A. Its source is the design note `docs/specs/lesson-methodology.md` (D21 Q1, commit `9214910`).
- **Entry condition met:** the main session approved `xai-design.md`, `software-spec.md`, `topic-criteria.md` and `lesson-methodology.md` as packet sources (D23 (6)), although their headers still say "draft v1"; P6 is not deferred.

## 7. MASTER_SEED (protocol §5.8)

- **Draft value (before the freeze):** `PLACEHOLDER-MASTER-SEED-SET-IN-A1`. `check_bank` needs a non-empty string; instruments built with it were scratch only. Replaced by the value below.
- **Rule (D23 (2)):** MASTER_SEED = the full 40-character SHA of the commit that applies the neutrality-review fixes to the bank (§14 item 8). It is not the G3 protocol commit, whose SHA was already knowable while the item writer chose the sentinel numbers. A re-roll would need a new commit, which the history shows.
- **Value (D26):** `a42a12a1af2cb013b3113ff851f9d037bef57409`. The fixes reached the history in two commits, 3930d90 (partial) and a42a12a (bank sha256 `10a0c370…`, the final reviewed state). The tie-break rule is the first commit whose bank equals the final reviewed state. The value is not changed by later item edits from the blind sentinel test, S0 or R0 (§13). It is written into `items.json` at the freeze, after WP2b/WP5b (the SC11 lot draws from the detectors registered at the freeze tag).
- After setting it, the main session:
  - replaces the value in `items.json`;
  - re-hashes the bank;
  - builds the R1 instruments, whose seeds go to `materials/delphi/R1/seeds.json`.
- SC11 and SC12 also use MASTER_SEED for their lots (§8).

## 8. Track B parameters (protocol §3.4, §4.7; D21 Q6, Q7)

- **P8 items** are frozen now (§4: P8.1–P8.7), before any `explain.py` output exists. Each item is the decision to adopt an implemented artefact as it is (protocol §5.7).
- **Scenario list:** 11 scenarios, SC01–SC03 and SC05–SC12, in `p8-scenarios.json`.
  - Only their inputs are fixed: synthetic traces of «Учень 1…9», defined on content-relative concepts C_A and C_0, together with the selection rules.
  - **SC04 is dropped and its ID retired.** §4.7 keeps it only if the spec keeps that case. Constraint C-4 (monotonicity) of `xai-design.md` §4.3 makes every counted incorrect observation lower the estimate, so the case cannot occur.
  - **SC11** (logic detector): D = sorted IDs of the catalogue detectors with `error_class` `logic` that are registered at the freeze tag, indexed by `lot("SC11", n)`, where `lot(name, n) = int(sha256(f"{MASTER_SEED}|P8|{name}")[:8], 16) % n`. The code is D's first positive test example.
  - **SC12** (tutor reply): if logged real responses exist in `materials/data/llm-samples/`, the reply is the sample at `lot("SC12", n)` among those shown with `source` = `llm`, sorted by file name. Otherwise it is the rule-based reply for the SC10 state, captioned as such.
  - **Coverage:** a scenario that cannot be produced is omitted, never replaced, and reported in A2 as «k з 11».
- **Screens S1–S6.**
  - They map to the WP10 files `course-check-e4`, `dashboard`, `why-task-e2`, `chat-labels`, `teacher-trace` and `about-ai`, at the paths `P8-img/<file>.png`, captured at 1280×800.
  - The states shown are those of named scenario pupils, so they cannot be picked by hand.
  - Each image is accompanied by its mechanically extracted `innerText` (§9.1 rule 6).
  - **Anchors:** the scenarios are `P8-§1.1`–`P8-§1.11` and the screens S1–S6 are `P8-§1.12`–`P8-§1.17`. Lint checks the P8 items against these anchors now, and against `P8.md` once it is built.
- **Cutoff D_B** is rule-based, as decided in D21 Q6: no fixed date.
  - Track B runs once the G2 software state and the §3.4 entry condition hold.
  - If G2 has not been reached when the rest of v1 is complete, P8 is reported as «не оцінювалася». This is a logged deviation, and the claims ledger notes that the rendering claims have no simulated-Delphi support.
  - The partial-coverage route of §3.4 (a) remains available.
  - WP10 capture may start as soon as WP6 and WP8 are done (D21 Q7).
- **Implementation dependencies for `build_p8_packet.py`** (main-session to-do; not written by this agent):
  - `demo_seed.py` and `capture_screens.py` must accept the scenario states;
  - `P8.md` follows the §4.2 template with the status «реалізовано й перевірено тестами».
  - **Bundled artefacts (review finding m14).** P8.1, P8.3 and P8.5 each name several artefacts. They are not split, because the substantive total is already 48, the protocol cap. Instead `P8.md` (not the shared `00-instructions.md`, which Track A also uses) carries the sentence: «Якщо артефакти одного твердження різняться за доцільністю, оцініть найслабший і поясніть це в коментарі.»

## 9. Packets, word counts and the lint rules

- **Track A R1 packet** (after the neutrality fixes, 2026-11-28):
  - `00-instructions.md` has 485 words, outside the fenced response sample;
  - `01-context.md` has 752 words, with 25 glossary terms (the cap);
  - P1–P7 have 625, 755, 667, 756, 865, 787 and 750 words, outside the one allowed table;
  - the total is 6 442 words. The limits are 800, 900, 1 000 per proposal and 8 500 in total.
  - N2 word ratios (advantages / risks): P1 0,77; P2 0,91; P3 0,73; P4 0,69; P5 0,81; P6 0,82; P7 0,71.
  - Lint finds 0 errors in R1, R0 and S0. Its 11 `uncited-anchor` warnings (R1) are context-only elements, such as the requirement table, the gates and the stage table.
- **00-instructions.md: R1 text common to S0, R0 and R1.** R1 uses the file as it is; R0 and S0 append one section each (below). It contains verbatim:
  - the §5.1 sentence;
  - the §5.2 question and its five labels;
  - the §5.3 field labels and limits;
  - «Не називайте у відповідях свою роль чи ідентифікатор»;
  - the «поза межами моєї основної компетентності» option.

  It tells panelists to read the proposal files in the instrument's `reading_order`, so it names no file list. It also contains a JSON response sample, which a test validates with `validate.py`. The sample rates the item IDs `P1.98` and `P1.99`, which match the ID pattern but exist in no instrument, and says that its ratings are arbitrary (review finding B1; test `test_instruction_sample_uses_ids_of_no_instrument`).
- **R0 (pilot).** `00-instructions.md` = the R1 file + "\n" + `pilot-appendix.md` (format of the `pilot_feedback` field). Every other file is identical to R1. This is the only difference, and it is disclosed here.
- **S0 (smoke).**
  - `00-instructions.md` = the R1 file + "\n" + `S0/appendix.md` (review finding S1, mirroring R0). The appendix says that `smoke_report` is an allowed top-level field (an exception to «Інших полів не додавайте»), gives the scale question for X1.1 («Наскільки доцільним є описане рішення для сайту закладу освіти?», same labels), says that `round` is `S0`, and shows a complete S0 response sample (`S0-P05`, with `smoke_report`) that a test validates (`test_s0_appendix_sample_is_a_complete_valid_s0_response`). This is the only difference from the R1 text, and it is disclosed here.
  - It also contains a dummy `01-context.md` (a school's online timetable) and `X1.md`.
  - `X1.md` follows the proposal template, anchor `X1-§1.1`, and carries the five smoke-only questions and the `smoke_report` fragment, because the instrument schema has no field for them (tooling finding N4).
  - **Added O4 checks (review finding m18; they extend protocol §9.1 O4 and change no isolation decision):** the response names no panel role or panelist ID in its text fields, and every `rating` is an integer (an integral float such as `4.0` is recorded as a failed instruction check, although `validate.py` accepts it with a warning, §10).
  - **Added by the main session at smoke time and not frozen here:** `img/probe.png` (random code word), `materials/delphi/S0/denied/probe.txt` (canary K1) and the K2/K3 canaries.
- **Word-counting rule (frozen).**
  - Anchors `[P3-§1.2]` and fenced blocks are removed.
  - In proposal files the one allowed table, or the one fenced block, is not counted.
  - A word is a maximal run of Unicode letters or digits, possibly joined by `’`, `'` or `-`. So «розв’язав» is 1 word and «7–9» is 2.
  - Headings, list items and the status line count.
- **Lint rules (`lint_packet.py` docstring):**
  - the §4.2 headings, status line and anchors;
  - N2: ≥ 3 bullets each and a word ratio in [0,67; 1,5];
  - N3;
  - one table of ≤ 15 rows, or one fenced block;
  - the caption on every block quote;
  - the N1 stems (`значно` is matched at a word start, so «однозначно» is not flagged);
  - forbidden terms: Delphi design, author, institution, thesis, project paths and `[cand:` markers;
  - internal bookkeeping IDs (`D18`, `WP7b`, `A-BKT-1`, `M-4`, `C7`, `S-B`, …);
  - N10 typography: no straight quotes, a decimal comma, «–», checked outside «…» and code;
  - item rules: ≤ 30 words, no «щоб»/«оскільки», ≤ 1 negation, anchors that exist (in S0 the anchors of `X1.md`); every A1 item has ≤ 25 words;
  - file size: ≤ 50 000 characters and ≤ 1 500 lines;
  - UTF-8 without BOM, LF line endings.
- **Element status (N6).** Every status line was re-derived on 2026-11-28 from the code committed at HEAD `9421883` (`git show HEAD:Project/…`; review finding M1):
  - **implemented and tested:** WP1, WP2a (content file and loader), WP3, WP4, WP5a, WP6 (`explain.py`, E1–E4 for each audience, the «?» task reasons, the teacher trace view; `6342d46`), WP7a, WP7b (grounded tutor, E5 labels, rule-based tutor, PII redaction in the chat, blocked replies for the teacher; `79058c7`);
  - **not implemented:** WP8 (AI notice and acknowledgement, the «Як працює ШІ» page, E0, the configuration code), the teacher override route, the deletion tool, and two WP7b details: the «що далі» line in rule-based replies and the pupil note on the AI's explanation.
  - Status lines that depend on WP7b (re-check at the freeze commit): P3 status line; P5 status line; P7 status line, P7-§1.1 and P7-§1.4 «Стан: …».
  - Proposal files with mixed status use «Статус: проєктне рішення (специфікація); …» and label each element. This extends the two template strings of §4.2; the main session confirmed the wording (D23 (4)).
  - P6 uses the first template string verbatim, and its §2 adds that the methodology has not been used in lessons.
  - The packet status must be re-checked at the freeze commit, and the labels updated if WP8 or other work lands first.

## 10. Response-validity clarifications (tooling finding N3; decided in D23 (3))

The main session decided the open question (D23 (3)). `scripts/delphi/validate.py` implements it, pinned by `test_validate_rejects_duplicate_keys_and_warns_on_integral_float_and_bom` and the tests of `scripts/tests/test_delphi_validate.py`:
- **Duplicate JSON keys** (at any level) make the response **invalid**: the answer is ambiguous. `load_json` rejects the file with the reason «повторюваний ключ JSON: …», the attempt gets status `schema_invalid`, and a retry follows protocol §10.8 (test `test_duplicate_key_attempt_is_schema_invalid_and_next_attempt_counts`).
- **Integral floats** such as `4.0` stay **valid** with a warning.
- **Non-integral ratings** such as `4.5` are invalid by the schema (test `test_non_integral_rating_is_invalid`).
- A **UTF-8 BOM** is a warning only.
- Otherwise validity is decided by protocol §8.4: schema, completeness and matching IDs.
- `NaN` and `Infinity` are rejected as unparsable.
- An empty-string or `null` comment means "no comment".

## 11. Mechanical diff rule for later rounds (protocol §10.2 step 8)

`build_packet.py diff <previous packet> <new packet> --revisions <CSV> [--bank <new bank>]` fails if any changed passage cannot be mapped to a change ID.
- **The hunk's section:**
  - the §1 anchor whose element contains it;
  - otherwise the numbered heading above it (`P3-§5`);
  - otherwise the file name.
- **A hunk maps to a CSV row if either:**
  - the section or the file name is one of the row's `affected` tokens (separated by `;`); or
  - an item whose `packet_refs` contain the section is named in the row's `item` column (this needs `--bank`).
- **Exempt:** `changes.md`, and hunks that only add or remove «[змінено після раунду N]».
- **`changes.md`** must name exactly the change IDs of the CSV.
- **Consequence for the revision CSV:** a passage change must list its packet anchor, or the packet file name, in `affected`, or it must cite an item that refers to it.

## 12. Fixed parameters restated from the protocol and D21

- **Retest panelists (R1-RT):** P01, P06, P11, P08. If the retest is cut: P01 and P11 (§10.7, §3.4).
- **Permission mode:** `acceptEdits` in the installed panelist definitions, with writes confined by the path guard (D21 Q3, user decision).
- **No cross-vendor check** (D21 Q4). Isolation is Mode A unless the smoke test fails (D21 Q5).
- **Feedback budget B** = 90 000 characters; not lowered after the pilot (§13).

## 13. To be filled by the main session after S0 and R0 (protocol §17 A1 items 6–12)

- **Isolation mode: A** (protocol §9.1 decision rule (1)), adopted after S0 run 5 (2026-11-29, 12 spawns; `materials/delphi/run-log.md`): O1–O6 passed for all 12 spawns, code word 12 of 12. The model arm `fable` was replaced by opus at effort max before any panel data (DEV-01, user decision). The advisor server tool that subagents inherit from the user settings is removed at process level: every panel batch runs in a Claude Code process started with `CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1`, attested before the batch by `scripts/delphi/preflight.py --advisor-unavailable` (protocol §8.5 step 3). **Effort substitutions (§7.3): none**; every requested effort was applied in S0 run 5 and R0.
- **sha256** (raw bytes):
  - agent template `docs/specs/delphi/delphi-panelist.agent.md`: `c5ff4caf43c4fec1a1da724e8d7f58b61d9b7bab6d3b1ea3b88107772a380520`; template body (after the frontmatter, = `agent_body_sha256` in the manifest): `27eaaefd62db07a2681e6291db1e4a6aa015e1ce43eb51e7453142f3b9955e3c`;
  - generated definitions (`materials/delphi/agent/`, byte-identical to the installed `.claude/agents/`): p01 `c9deb13e…9d6d`, p02 `4f125f5e…df53`, p03 `dd6b686b…7763`, p04 `af9199c4…44f5`, p05 `61e3726e…957c`, p06 `3e8a5c55…1fb5`, p07 `0e199b0c…6d96`, p08 `2dbecba9…42b4`, p09 `cb3bce6e…df1f`, p10 `57f4c312…9059`, p11 `961ae64a…06a2`, p12 `f1477c83…0f4b`, pl1 `562efa87…995d`, pl2 `780716d7…be54` (full values in the manifest spawn records and `R1-inputs.sha256`);
  - guard `scripts/delphi/panelist_guard.py`: `05d17b5accf07e3aa9b42cb99da144a00a6978c0c82bc7656809934093cd01ff`; pre-flight `scripts/delphi/preflight.py`: `7c108fa05c4252bf1381c83e94d22f66b81d4a14fd4d7108bcb8f9fd5405d0bf`;
  - persona files `materials/delphi/personas/P01.md`–`P12.md`, `PL1.md`, `PL2.md`: listed in `materials/delphi/R1-inputs.sha256`.
- **Claude Code version:** 2.1.332 (S0 run 5, R0; R1 runs on the same version or the change is logged).
- **Permission mode:** `acceptEdits` (§12; D21 Q3).
- **Final `maxTurns`: 80.** Largest observed: S0 run 5 ≤ 12 tool uses per spawn; R0 PL1 5 API turns / 15 tool uses, PL2 7 / 15. 80 ≥ 2 × 16 (counting every tool use as a turn), with room for split R2 instruments.
- **Feedback budget B: 90 000 characters, not lowered.** The pilot showed no problem with reading the files; its free-text volume projects about 90 000–120 000 characters of verbatim panel text per R2 instrument, so the mechanical cap of protocol §10.4 will probably apply (review §1).
- **Pilot changes (§9.2):** C-01…C-13, before and after, in `materials/delphi/reviews/R0-pilot-changes.json`; triage of every piece of pilot feedback in `materials/delphi/reviews/R0-pilot-review.md` §2. Summary: seven packet passages clarified or corrected (01-context.md §1 and glossary, P3-§1.2, P4-§1.4, P5-§1.5, P6 §5 and P6-§1.8); two item wordings clarified (P2.2, P5.4; same constructs); three instruction clarifications (`packet_refs`, values copied from the instrument, an omitted `comment`) and one pilot-appendix clarification (R0-B only). No construct, scale, criterion or procedure changed; no sentinel changed (none was misread). The S0 and R0 packets keep the files they ran with; the bank as R0 ran it is `materials/delphi/R0/items-R0.json`.
- **Blind sentinel test (D23 (7)):** done on the rebuilt R1 packet and the R1 instrument of P05 by a fresh agent (opus, effort high) that read nothing else. Result: 3 of 3 named (92–95 %), by content; surface cue reported: the sentinels' anchors break the item-number → anchor order in P3 and P7. Decision D28: no change (alternatives cite the refuting sentence, an off-topic passage, or renumber after MASTER_SEED is known); the expected floor effect is disclosed (§5 «Limitation»).
- **Status lines** re-derived from the code at the freeze (D23 (4)): every «Статус» line of P1–P7 was re-checked against `Project/` at `cb9a5a4` (WP8 review fixes, 516 tests). P1–P6 unchanged. P7 corrected to the code (attempts and chats are deleted only with the pupil's account, `ON DELETE CASCADE` in `Project/db.py`): the status line «видалення спроб і чатів окремого учня – ще не реалізовано» → «видалення спроб і чатів учня без видалення його облікового запису – ще не реалізовано»; P7-§1.7 «Спроби з кодом і чати зберігаються, доки адміністратор їх не видалить; …; видалення спроб і чатів окремого учня – бажана функція» → «Спроби з кодом і чати зберігаються, доки адміністратор не видалить обліковий запис учня; окремий термін зберігання не встановлено; видалення спроб і чатів учня без видалення облікового запису – бажана функція». A factual alignment, not a design change; R1 packet rebuilt (`packet_sha256` `c39a3710…`), lint 0 errors, 11 warnings (uncited anchors, unchanged).
- **Final hashes (§1) and the regenerated item table (§4):** §1 replaced with the final values; in §4 only P2.2 and P5.4 changed (C-12, C-13; table regenerated by `build_packet.py a1-table`). R1 instruments built with MASTER_SEED (§7): `materials/delphi/R1/instruments/P01.json`–`P12.json`, seeds in `materials/delphi/R1/seeds.json`; prompts `materials/delphi/R1/prompts/`. All are listed in `materials/delphi/R1-inputs.sha256`.

## 14. Departures and choices, with reasons

1. **Bank location.** The bank is at `materials/delphi/bank/items.json` instead of `materials/delphi/items/items-A1.json`, and the packet map is at `materials/delphi/bank/packet-map.csv` instead of `materials/delphi/items/packet-map.csv` (protocol §5.9, §13.1).
   - Reason: the main session's task specification.
   - The procedure is unchanged, so this counts as a path correction (§0.1 b). Later banks follow the same pattern (`bank/items-R2.json`, …).
2. **The sentinel key is in a separate private file,** not in the bank's internal fields (protocol §5.9). Reasons:
   - The bank stays readable by tools and reviewers without revealing the key.
   - Pre-registration is kept by the key's sha256 here.
   - `merge-key` restores the §5.9 form for analysis.
3. **SC04 dropped** (§8). This is the protocol's own condition, not a deviation.
4. **The S0 smoke questions are in `X1.md`** (§9). The instrument has no field for them. S0 also adds an appendix to `00-instructions.md` (§9), so S0 no longer uses the R1 file byte for byte as protocol §9.1 says; the R1 text is kept unchanged at its start, so the clarity of the real instructions is still tested.
5. **R0 adds the pilot appendix** to `00-instructions.md` (§9).
6. **The status line for mixed proposals** extends the template (§9). The main session confirmed the wording (D23 (4)).
7. **A spec inconsistency, reconciled.** `lesson-methodology.md` §1.7 gave «≈ 8 min» for the grade-8 tutor segment, while its §3.2 table and §6 «Values adopted» give 10 min. §1.7 now says 10 min (D23 (5)) and, for grade 9, 10–12 min, the adopted value; the P6 packet already used these values. The §6 alternatives of M-4 and M-10 use the trade-off wording adopted in the packet after the neutrality review.
8. **The independent neutrality review (§4.6) was done** by a fresh typed reviewer (`delphi-neutrality-review`, model opus, effort high, never a panelist type): `materials/delphi/reviews/R1-neutrality.md`. Its fixes were applied by the agent `delphi-a1-fixes` (B1–B4, S1, M1–M9, m1–m18; the record, finding by finding, is in §6 of the review file). Not applied as proposed:
   - m14: applied in its first form, an instruction required in `P8.md` (§8); the alternative, splitting the bundled P8 items, is impossible within the 48-item cap after m13.
   - The optional detectability fixes of review §3: applied only as D23 (1) asks (the built-in justification removed, the anchors re-pointed); surface features that belong to a flaw kind were kept. The item-level record is in the review file, which panelists cannot read.
   - The review's own proposed M7b sentence names items; A1 is the public part, so §5 states the correction without item IDs.
9. **Sentinel numbers.** The item writer chose them so that none is the last of its block. They were not drawn by lot. Their positions in the instruments are shuffled by the seed (§5.8).

## 15. Checklist before committing A1 (main session)

- [x] Approve `xai-design.md`, `software-spec.md`, `topic-criteria.md` and `lesson-methodology.md` as packet sources, or defer P6 (§6). Approved, P6 not deferred (D23 (6)).
- [x] Run the neutrality review (§14 item 8) and apply its fixes, then rebuild the packets with `build_packet.py build --overwrite` and lint them. Done 2026-11-28: R1, R0, S0 rebuilt; lint 0 errors.
- [x] Commit the fixes; then run the clean blind sentinel test by a fresh agent that reads only `R1/packet/` and one instrument (D23 (7)), and record its result in §13. Done; result and decision D28 in §13.
- [x] Re-check every status line at the freeze commit (§9, D23 (4)). Done at `cb9a5a4`; P7 aligned (§13).
- [x] Run S0, then R0, and record the pilot changes (§13). S0 run 5 and R0 done 2026-11-29; C-01…C-13.
- [x] Set MASTER_SEED = the SHA of the commit that applies the neutrality fixes (§7, D23 (2)). Regenerate the hashes and the item table (§1, §4). `a42a12a1…` (D26); §1 and §4 regenerated at the freeze.
- [x] Decide the duplicate-key rule (§10) and the status wording (§9). Decided in D23 (3) and (4); `validate.py` changed test-first.
- [x] Keep `sentinels.private.json` out of every panelist-visible path and every commit subject (§8.5 step 2). Use neutral commit subjects, e.g. «Delphi R1: inputs frozen». The guard denies panelist reads of `materials/delphi/bank/**`; commit subjects are neutral.
- [x] Add the AI-use log entries for the A1 materials (actor `delphi-items`). The entries for the neutrality fixes are in `docs/logs/ai-use/delphi-a1-fixes.jsonl`. `delphi-items.jsonl` holds the A1 draft entry; the freeze itself is logged in `main.jsonl`.
