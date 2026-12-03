# Style guide for section writers

**Status:** draft v1 for main-session review. Planning agent `spec-literature` (claude-opus-5-5, effort max), 2026-11-27. State file: `docs/state/spec-literature.md`.

**Precedence.** When rules conflict, the higher source wins:
1. the regulation (`docs/specs/regulation-requirements.md`, REG-xx);
2. the decisions D1–D20 (`docs/logs/decisions.md`);
3. `my_thesis/specs/sections.yaml` and `docs/specs/claims-ledger.md` (allowed and forbidden wordings);
4. this guide;
5. habit.

The department's методичні рекомендації are unavailable (D12). Where the regulation is silent, this guide follows the KDPU LaTeX example `Приклади робіт/Мінтій`, the project's thesis checks (master plan, checks 1–17) and the class file `my_thesis/kdpu-master.sty`.

**Companions:**
- `docs/specs/glossary.md`: terms and abbreviations;
- `docs/specs/literature-plan.md`: sources, keys, `notes.md` format.

Examples in Ukrainian are marked **(ілюстративно)** when their content is invented for the guide. They are never thesis content.

---

## 0. Before you write a section (checklist)
1. **Read the section's entry in `sections.yaml`:**
   - title, budget, `content`;
   - `required_keys`, `min_unique_cites`;
   - `claims`, `forbidden_phrases`;
   - `refs_appendices`, `reuse_flag`, `labels`.
2. **Read the claims ledger entries** for the section's claims. Copy, never strengthen, their «Strongest allowed wording». Avoid their «Forbidden wordings».
3. **Read the glossary** (preferred terms, abbreviations) and this guide.
4. **List the citable sources** (literature plan § 2.1: verified, with notes that passed G-2) and read their `notes.md`.
   - Cite only rows that exist.
   - If a statement needs a source that is not citable, leave the statement out and report the missing source to the main session (state file). Never write `\stub{…}`: since D51 it stops every build, draft included.
5. **Check feature status.** For software statements, check each feature's status in the claims ledger and `traceability.csv` (tense rule, § 8.3).
6. **Write only your own files** (`sections.yaml` `file`). Do not edit `notes.md`, bib files, specs or other sections.

---

## 1. Register and voice
- **Language.** Academic Ukrainian (науковий стиль) following the current orthography (Український правопис 2019), e.g.:
  - «проєкт», «проєктування»;
  - «вебсторінка», «вебсайт», «вебресурс» written as one word.
- **Voice.**
  - Prefer impersonal and «-но/-то» forms: «розроблено», «обґрунтовано», «встановлено», «у роботі запропоновано».
  - Never use the first person singular.
  - Use the authorial «ми» sparingly, only for interpretation in the discussion (3.3), e.g. «на нашу думку».
  - Avoid «-ся» passives with an agent: write «автор розглядає», not «розглядається автором».
- **Sentences and paragraphs.**
  - One idea per sentence; aim for at most about 30 words.
  - A paragraph of 3–7 sentences develops one point.
  - No rhetorical questions, exclamations or colloquialisms.
  - No promotional adjectives (FP-20).
- **Modality follows the evidence.**
  - «Встановлено», «показано» are for verified own evidence (tests, simulation, simulated Delphi, always labelled) or for a cited finding.
  - «Може», «імовірно» are for assumptions.
  - «За даними [N]» is for others' findings, stated with their population and setting (literature plan § 2.7).
  - Avoid «очевидно», «безумовно», «дуже», and «значно» unless a statistic is reported.
- **Terms.** Use one term per concept (glossary). The calques to avoid are listed in glossary § 11. Two are critical in this thesis:
  - «вірний» never means «правильний»;
  - a pupil's program is a «розв’язок», never a «рішення», because «рішення» are the system's decisions.
- **Non-claims are stated, not implied.** Use the framing's sentence pattern: «Вплив системи на навчальні результати, мотивацію чи довіру учнів у роботі не досліджувався.»

---

## 2. Evidence discipline (what may support a sentence)

Every sentence that states a fact rests on exactly one of these supports:

| Support | How it appears in the text | Example (ілюстративно) |
|---|---|---|
| (a) literature | `~\cite[…]{key}` plus a `% src:` comment (§ 9) | «… можуть не відображати фактичного обчислення~\cite[с.~N]{turpin2023}.» |
| (b) normative document | `~\cite[…]{key}` with a locator (code, article, page) | «… (9 ІФО 2.2.2-2)~\cite{kmu898-2020}» |
| (c) own design artefact | `\ref` to a table, figure, section or appendix | «… (табл.~\ref{tab:explanation-model})» |
| (d) own data (tests, simulation, simulated Delphi) | a generated macro (`\n…`, `\Sim…`, `\Delphi…`) or a generated table | «… збіг відтворення становить \SimReplayEq …» |
| (e) assumption | the word «припущення» or «апріорне значення (припущення)» (REG-05) | «Апріорні значення параметрів є припущеннями (табл.~\ref{tab:bkt-params}).» |
| (f) the author's reasoning | explicit markers: «з цього випливає», «на думку автора» | — |

- **No support → no sentence.** Leave it out and report the missing source to the main session. `\stub{…}` is no longer a placeholder: since D51 it stops every build (`kdpu-master.sty`) and fails check C03 in draft mode too.
- **Never** invent data, numbers, sources, quotations, UI texts or LLM outputs.
  - System outputs come only from real runs of `explain.py` and the app.
  - LLM samples come only from logged real responses (WP11). Otherwise state «детермінований режим».
- **Numbers from data are never typed.**
  - In the Вступ, the анотації and the ВИСНОВКИ, every key number is a macro (check 5; the `sections.yaml` regexes fail on digits with «%»).
  - In the chapters, every number derived from data comes from a macro or a generated table.
  - Macros also provide the agreeing noun form (framing § 0): write the macro, not «тестів» after it.

---

## 3. Typography

| Element | Rule | In the `.tex` source |
|---|---|---|
| Quotation marks | outer «…», inner „…“ (e.g. «… систему „ІНС з XAI“ …») | type the Unicode characters; never `"`, `''`, `<<…>>` or `\enquote` |
| Apostrophe | ’ (U+2019): «об’єкт», «зв’язок», «розв’язок», «пам’ять» | never `'` (U+0027) or ʼ (U+02BC); check 6 flags mixed apostrophes |
| Dash (тире) | spaced en dash «–», with a non-breaking space before it | `Мета дослідження~– теоретично…` (the Мінтій practice). Never `---` or «—» (U+2014). Do not type `--` between plain spaces in prose. |
| Dash between named or multi-word items (a chain or relation of concepts) | en dash with thin spaces | `твердження\,–\,вимога\,–\,функція\,–\,тест`, `пояснення\,–\,обчислення`. The Мінтій practice is `TPACK\,--\,CoI\,--\,ICAP`; `\,--\,` and `\,–\,` render the same, and the Unicode form is preferred here. |
| Ranges of numbers | en dash without spaces: «7–9 класи», «2021–2026 рр.», «с. 23–37» | Unicode «–» (already used in the section titles). Contrast with the thin-spaced dash between named items, above. |
| Hyphen | compounds: «LLM-тьютор», «ШІ-грамотність», «тест-ретест», «7-й клас» | `-` |
| Ellipsis | «…» (U+2026). Omission inside a quotation: «<…>» (REG-54 b). | Unicode; never `[…]` or `(…)` for omissions |
| Brackets | round brackets for asides; **square brackets only for citations** (REG-51) | square brackets in maths are fine inside `$…$` |
| English terms | at first use: «вірність (англ. faithfulness)», in roman type | `(англ. faithfulness)` |
| Code, identifiers, file names | monospace | `\texttt{select\_next}`; `\piton{range(1, 5)}` for code with special characters |
| UI strings | in quotation marks, exactly as rendered | «Чому це завдання?» |
| Lists | an introductory sentence ending with a colon; items in lower case ending with «;»; the last item ends with «.» | `itemize` / `enumerate`. Bullet and label style: open item § 14. |

---

## 4. Numbers, units, dates, formulas
- **Decimal comma** everywhere, in text, tables and maths: «0,95», `$0,95$`. `icomma` handles the comma in maths. Never «0.95» (check 6).
- **Thousands.** Numbers of five or more digits are grouped with a thin space: `12\,295`. Four-digit numbers are not grouped: «1000».
- **Words or digits.** Write numbers from one to nine in words when they stand without a unit in running text («три розділи», «чотири параметри»). Use digits with units, in tables, in enumerations of values, and always through macros.
- **Units.** A non-breaking space: «30~мм», «14~пт», «5~с». «С.» (page) and «с» (second) are different.
- **Per cent.** No space, following the KDPU example: «95\%». Percentages from data come from macros that include the sign. This is open item § 14: one rule for check 6.
- **Ordinals:** «7-й клас», «у 9-му класі», «2-й раунд». Centuries: «XXI ст.».
- **Dates:** «27.11.2026» or «27 листопада 2026 р.»; years «у 2026 р.», «2021–2026 рр.».
- **Formulas** (REG-49, REG-50):
  - set them as `equation` with `\label{eq:…}` only if the text refers to them;
  - refer with `формула~\eqref{eq:…}`, which renders «(2.1)». The number has no dot inside the brackets: this departs from the REG-49 example «(3.1.)» at the author's instruction (D51, item 15; `kdpu-master.sty`, `\tagform@`);
  - maths is set in the text font: Latin letters and digits in Times New Roman, other symbols from TeX Gyre Termes Math (`unicode-math`, D51 item 16). Do not load `amssymb`: `unicode-math` has its symbols;
  - after a display, symbols are explained from a new line starting «де» **without a colon**, one symbol per line;
  - break a long formula after «=», «+», «–» or «×»;
  - punctuate formulas as parts of the sentence;
  - variables in italics, multi-letter names in `\mathrm{}`, probabilities as `$P(L_0)$`, multiplication `\cdot`.
- **Lists, figures and tables (D51, D56, D57; set in `kdpu-master.sty`, checked by C07).** These rules override § 10 where they differ.
  - Lists have no extra space around or between items (`\setlist{nosep}`). Do not load `enumitem`: under `\DocumentMetadata` the kernel emulates it, so `[label=…]` works.
  - Numbered lists: fragments of one sentence use `\begin{enumerate}[label=\arabic*)]`, lower case, items end with «;», the last with «.»; lists of full sentences use `[label=\arabic*.]`, each item a sentence (D56).
  - Figures: `\begin{figure}[htb]` (or no option, which defaults to `htb`) and `\centering` as the first line. No `[H]`, `[!htb]` or `p`. A figure must not end up alone on a page: if it does, move its source after the next paragraph (never reword).
  - Tables are in-text `longtable`s, never `table` floats: `\caption{…}\label{tab:…}\\` and the head row in the first head, the head row again after `\tablecontinued{<columns>}` in `\endhead`.
  - Every head cell is `\thd{…}` (bold, centred, may wrap); inside `\multicolumn` write `\multicolumn{n}{|c|}{\thd{…}}`.
  - Cell padding is 2 pt for all tables (`\tabcolsep`, D57); do not set it locally.
  - Before each longtable the class reserves six lines (`\kdpultneed`), so the caption never stays alone at the bottom of a page and «Продовж. табл.» never precedes «Таблиця X.». Do not add `\needspace` by hand.

---

## 5. Abbreviations and terms
- Follow glossary § 1: expansion at first use, the перелік, no abbreviations in chapter titles, grammar of abbreviations, «LLM» (not «ВММ»).
- Expand again in the анотація and the abstract.
- The section titles in `sections.yaml` are final wording (they echo the tasks, framing § 3.3). Do not rephrase them.

---

## 6. Citations

### 6.1 Form (REG-51; checked against the built PDF on 2026-11-27)

| Purpose | Write | Renders |
|---|---|---|
| one source | `~\cite{key}` | «[12]» |
| with a page | `~\cite[с.~387]{key}` | «[12, с. 387]» |
| a page range | `~\cite[с.~23–37]{key}` | «[12, с. 23–37]» |
| unpaginated source or AAM (literature plan § 2.2) | `~\cite[розд.~3.2]{key}`, `~\cite[табл.~2]{key}` | «[12, розд. 3.2]» |
| an article of a law | `~\cite[ст.~8]{law4742}` | «[N, ст. 8]» |
| several sources, no pages | `~\cite{a,b,c}` | «[3, 7, 12]» or compressed «[3–5]» |
| several sources with pages | separate commands: `~\cite[с.~5]{a}; \cite[с.~7]{b}` | «[3, с. 5]; [7, с. 7]». Open item § 14 (Q-12). |

- **Always write «с.~» explicitly.** The bibliography style switches language per entry (`autolang=other`), so a bare `\cite[387]{key}` could print an English page prefix. A non-numeric postnote is printed as written.
- **Placement.** Put the citation directly after the statement it supports, before the closing punctuation: «… помилки~\cite[с.~N]{qian2017}.» If it supports only part of a sentence, put it after that part.
- **Where not to cite:**
  - the анотація and the abstract carry no citations;
  - the chapter conclusions and the ВИСНОВКИ add no new citations (`min_unique_cites: 0`);
  - headings carry no citations;
  - captions of borrowed figures and tables do cite (§ 10).
- **Numbers, definitions and quotations** always carry a page or section locator.

### 6.2 Quotations and paraphrase (REG-53, REG-54)
- **Prefer paraphrase.** It must be exact and referenced (REG-54 d). Patchwriting is plagiarism (zero tolerance, REG-70).
- **A verbatim quotation:**
  - goes in «…», keeping the source's form;
  - is followed immediately by `~\cite[с.~N]{key}`;
  - marks omissions as «<…>»;
  - marks the author's own emphasis as «(курсив наш – О. Х.)» (REG-54 f).
- **An English source quoted in translation:** «…» followed by «(переклад наш – О. Х.)» and the citation with page. The original wording stays in `notes.md`.
- **Terms coined by others** are not put in quotation marks unless they are disputed (REG-54 a). Exceptions are quoted labels such as «кремнієві вибірки» (glossary § 7).

### 6.3 Naming authors in the text
- Name authors only when the author matters («як зазначає …»). Otherwise the bracket number suffices.
- **Foreign authors:** original Latin spelling, initials before the surname, ties between them, «та» before the last of two. For three or more authors: «… та ін.». This is the Мінтій practice.
  - «T.~Miller~\cite{miller2019}»
  - «J.~Hattie та H.~Timperley~\cite{hattie2007}»
  - «H.~Khosravi та ін.~\cite{khosravi2022}»

  Never write «et al.» in the Ukrainian text.
- **Ukrainian authors:** «Н.~В.~Морзе~\cite{morze2004}».
- **Normative documents:** name the act at first mention: «Закон України «Про захист персональних даних»~\cite{zakon2297}». Quote codes of the Standard verbatim: «9 ІФО 2.2.2-2».
- **Secondary citation** (avoid; literature plan § 2.4): «за даними~\cite[с.~N]{secondary}». The primary source is not added to the bibliography.

---

## 7. The author's publications A and B (self-reuse)
- **Keys:** `kharchenko2026` (A, *Educational Dimension*) and `kharchenko2026b` (B, *Discover Education*).
- **Reuse points** are the sections with `reuse_flag`: the Вступ, 1.1, 2.1 and 3.1.
  - Every reused finding is cited at the point of use.
  - The self-reuse statement in the Вступ (framing § 3.12, law Art. 8 ч. 6) names exactly the sections where A or B is cited (check 13).
  - If you cite A or B in another section, report it so the statement can be updated.
- **Wording patterns (ілюстративно):**
  - «За результатами попереднього систематичного огляду автора~\cite[с.~N]{kharchenko2026}, …»
  - «Попередні дослідження автора~\cite{kharchenko2026,kharchenko2026b} засвідчили …»
  - **Transfer from HTML/CSS to programming:** A and B review the teaching of HTML/CSS, so any transfer of their findings to programming lessons is marked as the author's inference: «Ці висновки стосуються навчання HTML і CSS; їх перенесення на навчання програмування є припущенням автора» (`lesson-methodology.md` conventions).
- **Forbidden:**
  - «основні положення роботи відображено / опубліковано в …» (`sections.yaml` intro);
  - any indexing claim: Scopus, quartile, фахове видання (FP-22, D11), until the main session verifies it;
  - presenting A or B as containing the thesis's XAI results.
- **No copying.** Never copy text from A or B: self-plagiarism is forbidden (REG-69). Paraphrase.
- **Tables and figures:**
  - from B (CC BY-NC-ND 4.0) they need the co-author's (supervisor's) consent before an adapted version is used;
  - from A (CC BY 4.0) they may be adapted with attribution: «(адаптовано з~\cite{kharchenko2026})».
- **Personal contribution** and the supervisor's role: use the fixed wordings of framing § 3.11 and § 3.13, which the user confirms.

---

## 8. Labelling simulated, synthetic, illustrative and AI-generated material

### 8.1 Mandatory labels (claims ledger rule 4; FP-09, FP-11)

| Material | First mention in a section | Later in the same section | Never |
|---|---|---|---|
| simulated Delphi | «симульована (на основі LLM) дельфійська експертиза»; «учасники симульованої панелі»; «моделі Claude трьох рівнів (tiers) одного постачальника» | «симульована панель», «оцінки симульованої панелі» | «експерти», «думка експертів», «незалежні експерти», «моделі різних родин», «консенсус експертів» |
| synthetic learners | «синтетичні учні (згенеровані дані, а не дані реальних учнів)» | «синтетичні учні», «синтетичні дані» | «учні» without «синтетичні»; «реальні учні» for simulated data |
| mock-up texts | «(ілюстративно)» | — | presenting them as system output (AIP-09) |
| system output | the caption names the source: «згенеровано `explain.py` для синтетичного учня» | — | edited or invented output |
| LLM output | only logged real responses, with the model id and date in the caption, or «детермінований режим (без LLM)» | — | invented replies |
| screenshots | the caption says «демонстраційні синтетичні дані» | — | real pupil data |
| assumptions | «припущення», «апріорні значення (припущення)» | — | «параметри визначено емпірично» |

### 8.2 Results of the simulated Delphi
- Use the allowed sentences of `delphi-protocol.md` § 14.2 and claims ledger C11, with macros for every number.
- Report items without consensus as such.
- State once in 3.3, and again in the ВИСНОВКИ, that the results are «попередня перевірка правдоподібності проєктних рішень, а не думка людей-експертів і не доказ навчального ефекту».

### 8.3 Tense follows feature status (claims ledger rule 5)

| Status | Allowed wording |
|---|---|
| `planned` | «спроєктовано», «передбачено» |
| `implemented` | features whose tests are green (gate G2) may be described in the present tense: «система формує…» |
| `verified` | may appear in the Вступ, the анотації and the ВИСНОВКИ |

Never describe a planned feature as implemented.

---

## 9. Linking every cited claim to `notes.md`
1. **The `% src:` comment.** After every sentence that carries a `\cite`, add a LaTeX comment `% src: <key>#<ID>` (several: `% src: a#3; b#1`). Put it on the same line, after the sentence. Each ID is a row in `materials/sources/<key>/notes.md` (literature plan § 3.1).

   ```latex
   Пояснення може бути правдоподібним для людини й водночас не відтворювати
   фактичного обчислення моделі~\cite[с.~N]{jacovi2020}.% src: jacovi2020#1
   ```

   (ілюстративно: N is the «Сторінка» of row 1)
2. **The page postnote equals the row's «Сторінка».** The sentence says no more than the row's «Твердження». If a sentence needs more, the cluster owner adds a row first; writers never edit `notes.md`.
3. **Normative documents** use the same mechanism: their notes hold rows for the quoted codes and articles.
4. **Own evidence** (support c–d in § 2) gets no `% src:`. It gets a `\ref` or a macro instead.
5. **Synthesis paragraphs** cite and comment sentence by sentence. Do not group several sources at the end of a paragraph if they support different sentences.
6. **Checks that use the comments:** the citation audit (master plan Phase 5) and a future check in `check_thesis.py` (proposal for Task 2.2) verify that:
   - every `\cite` has a `% src:`;
   - every ID exists;
   - page postnotes match;
   - no row is cited for a claim it does not contain.

   The author-verification checklists (D1) list each section's `% src:` rows for the author's fact check.

---

## 10. Figures, tables, listings, formulas, appendices, cross-references
- **Refer by label only (D14).** Never type a number or an appendix letter.

| Object | Reference in the text | Renders |
|---|---|---|
| figure | `рис.~\ref{fig:…}`, «(рис.~\ref{fig:…})» | «рис. 2.3» |
| table | `табл.~\ref{tab:…}` | «табл. 2.1» |
| formula | `формула~\eqref{eq:…}` | «формула (2.1)» (no dot, D51 item 15) |
| listing | `лістинг~\ref{lst:…}` | «лістинг 2.1» |
| section | `підрозділ~\ref{sec:2-3}`, `розділ~\ref{sec:ch2}` | «підрозділ 2.3» |
| appendix | `додаток~\ref{app:…}`, «(див. додаток~\ref{app:…})» | «додаток Б» |

- **Placement (REG-44, REG-46).**
  - The first reference comes **before** the figure or table, which follows on the same or the next page. Place the environment right after the paragraph that first refers to it: figures with `[htb]` (or no option), tables as in-text `longtable`s, never `table` floats (D51, D56; § 4 «Lists, figures and tables»).
  - Every figure and table is referred to.
  - Appendices are referenced in the order planned in `sections.yaml` (REG-59). If you need to refer to an appendix earlier than planned, report it.
- **Figure captions** (REG-45; the class prints «Рис. 1.2.» below the figure): `\caption{Назва в реченнєвому регістрі}` without a final period.
  - A borrowed or adapted figure cites its source in the caption: «(за~\cite{nwana1990})» or «(адаптовано з~\cite{key})».
  - Generated figures state their data's provenance (§ 8.1).
- **Table captions** (REG-46, REG-47; the class prints «Таблиця 1.2.» on the right and the title centred in bold above):
  - Every table is a `longtable` (D51): `\caption{…}\label{tab:…}\\` and the head row (cells `\thd{…}`) in the first head, `\endfirsthead`, then `\tablecontinued{<number of columns>}` and the head row again in `\endhead`; notes («Примітка. …») after `\end{longtable}`.
  - The class sets table text in 12 pt and the cell padding at 2 pt (D57); do not change either locally.
  - Empty cells hold «–» (REG-48).
  - Ruling: full grid (`|` between all columns, `\hline` after the head and every row), as in the generated tables.
- **Listings:** `\begin{pythoncode}{Назва лістингу}{lst:мітка} … \end{pythoncode}` (piton; the caption «Лістинг 2.1.» is printed above). Comments in the code are in Ukrainian. Long code goes to `app:code`.
- **Formulas:** see § 4.
- **Appendix files** start with `\appendixsection{Назва}\label{app:…}`. Sections inside an appendix are numbered «А.2» by the class (REG-62).
- **Files:** figures go to `my_thesis/figures/{tikz,screens,plots}/`, with Latin-only file names. Screenshots come from `capture_screens.py` (WP10).

---

## 11. TeX conventions (`kdpu-master.sty`, LuaLaTeX)
- **Input.** Type Ukrainian and «» ’ – … as Unicode. Escape `\%`, `\_`, `\&`, `\#` in text.
- **Headings.**
  - `\section{<title from sections.yaml>}\label{sec:…}`, then `\subsection{…}` for a titled пункт (run-in, letter-spaced, REG-40).
  - Never number headings by hand. Never use `\section*`, except through the class macros (`\chapterconclusions` prints «Висновки до розділу N»; `\structchapter{}` is used only in the skeleton files).
  - No chapter preface beyond 2–3 sentences (framing § 2).
- **Вступ components** are run-in bold leads in the order of `sections.yaml`, e.g. `\textbf{Актуальність теми.}`, as the skeleton already does for «Структура та обсяг роботи».
- **Ties `~`:**
  - before `\cite`, `\ref`, `\eqref`;
  - after «рис.», «табл.», «с.», «ст.», «ч.», «№», «розд.», «додаток», «підрозділ», «розділ», «формула», «лістинг»;
  - between initials and the surname: «С.~О.~Семеріков», «T.~Miller»;
  - between a number and its unit or a following abbreviation: «30~мм», «2026~р.», «№~1556-р»;
  - before a dash: `~–`.

  Never `(~` (check 6). Never a plain space before `\cite`.
- **Placeholders:** none. Never `\stub{…}` (a build error since D51), «TODO», «FIXME», «??», «[N]» or lorem ipsum (check 3).
- **Do not use:**
  - `\\` inside paragraphs, `\newpage`, `\vspace`;
  - font-size or colour commands, underline;
  - bold in running text (except the Вступ leads);
  - URLs in the text (they belong in bib entries; if unavoidable, `\url{}`).
- **Emphasis:** `\emph{}`, sparingly.
- **Comments:** `% src:` lines (§ 9) and short Ukrainian notes. No commented-out drafts in the final version.
- **Macros:** generated numbers come from `generated/macros.tex` (loaded by `main.tex`). Their names are fixed by `gen_macros.py`, `report_tex.py` and WP9. Never redefine them in a section file.
- **Build** with `python scripts/thesis/build_thesis.py`. Check with `python scripts/thesis/check_thesis.py --mode draft --section <id>` once Task 2.2 delivers it.

---

## 12. Forbidden phrases and allowed alternatives

The patterns, levels and scopes are in `sections.yaml` (`forbidden_phrases`); check 17 runs them. They are not repeated here. Per-claim forbidden wordings are in the claims ledger and apply in the claim's sections and in the summary sections (ledger rule 7). A sentence that reports others' cited findings is downgraded to a warning where `exempt_if_cited` applies.

| ID | Meaning | Allowed alternative (ілюстративно) |
|---|---|---|
| FP-01 | «уперше / вперше» | «обґрунтовано…», «запропоновано…», «дістала подальшого розвитку модель…» (novelty verbs, framing § 3.8) |
| FP-02 | «доведено / підтверджено ефективність / доцільність» | «за попередньо зареєстрованими критеріями симульована (на основі LLM) панель досягла консенсусу доцільності щодо …»; «перевірено автоматизованими тестами» |
| FP-03 | «ефективність системи / ІНС / методики / прототипу / тьютора» | name the property: «пояснення відтворює обчислення», «методика передбачає…» |
| FP-04 | «підвищення / покращення успішності, досягнень, мотивації, якості навчання» | «спроєктовано для підтримки…». Add the non-claim sentence (§ 1). Others' meta-analytic findings only with a citation. |
| FP-05 | «експериментально доведено / підтверджено / встановлено» | «перевірено автоматизованими тестами (\nTests)»; «у симуляції із синтетичними учнями встановлено …» |
| FP-06 | «педагогічний експеримент» (warn) | only as future work: «Подальшим кроком має стати педагогічний експеримент …» |
| FP-07 | «впроваджено», «акт / довідка про впровадження» | «розроблено прототип…; упровадження результатів у закладах освіти не здійснювалося» |
| FP-08 | «апробовано в школі», «апробацію проведено» | «попередню перевірку здійснено засобами технічної валідації та симульованої експертизи» |
| FP-09 | «експерт…» without the simulated context | «учасники симульованої панелі», «симульована (на основі LLM) експертна панель»; «люди-експерти» only for classical Delphi theory or future work |
| FP-10 | «незалежні експерти / оцінювачі» | «учасники симульованої панелі (моделі одного постачальника; їхні оцінки не є незалежними)» |
| FP-11 | «моделі різних родин / сімейств / виробників» | «моделі Claude трьох рівнів одного постачальника» |
| FP-12 | «репрезентативн…» (warn) | «симульована панель не є вибіркою жодної сукупності» |
| FP-13 | «впевненість моделі / ШІ / тьютора», «калібрована впевненість» (warn) | «самооцінка ШІ (некалібрована)», teacher view only |
| FP-14 | «вірні пояснення тьютора / LLM», «тьютор пояснює власні рішення» | «відповіді тьютора заземлені й марковані»; «самопояснення LLM можуть не відображати фактичних причин відповіді~\cite{turpin2023}» |
| FP-15 | «учні / учителі використовували, зазначили, оцінили …» | No people took part. Future work only (3.3, ВИСНОВКИ): «у подальшому дослідженні доцільно залучити учнів …» |
| FP-16 | «опитування / анкетування учнів, учителів» | future work only |
| FP-17 | «за відгуками учнів / учителів» | none: no feedback from people was collected |
| FP-18 | «статистично значущ…» (warn) | only for W with χ², framed as «узгодженість оцінок симульованої панелі» |
| FP-19 | «доведено» (warn) | «показано», «обґрунтовано», «перевірено тестами». A mathematical proof given in the text, e.g. the telescoping identity (B5), may say «доведено». |
| FP-20 | «унікальний, революційний, неперевершений, найкращий» (warn) | a neutral description |
| FP-21 | «апробація результатів» | none (D11) |
| FP-22 | «Scopus», «Web of Science», «квартиль», «Q1–Q4», «фахове видання» (in the Вступ, the анотації, `app:publications`, the ВИСНОВКИ) | none until the D11 check is done |
| FP-23 | «ШІ розуміє / знає / думає» (warn) | «модель генерує», «система обчислює» |
| FP-24 | «робоче припущення» (warn; inverted by D51 item 7, the author's renaming) | «гіпотеза дослідження» |
| FP-25 | «повністю безпечна / протестована / захищена», «без помилок» (warn) | «пройшла \nTests автоматизованих тестів»; «заходи зменшують ризик» |
| FP-26 | «ефективне навчання» (warn) | only when reporting others' studies, with a citation |
| FP-27 | «коміт», «коміти» (expected: warn in draft, fail in final; D51: no reference to the private repository, such as commit hashes) | the public repository `\thesisrepo`; input hashes (SHA-256) where needed |

**Section-specific entries in `sections.yaml`:**
- **Вступ, анотація, ВИСНОВКИ:** no literal digits with «%» or «відс»; use macros.
- **Abstract (EN):** no «first time», «proved effective», «improves learning».
- **Вступ:** no «основні положення роботи відображено / опубліковано …». Write «результати попередніх досліджень автора, використані в роботі, опубліковано у статтях [A; B]».
- **1.4:**
  - the AI Act is never described as binding in Ukraine; write «орієнтир у контексті європейської інтеграції»;
  - never «досліджень немає / не існує»; write «у проаналізованих \nGapSources джерелах … не виявлено».
- **2.2:** no «гарантовано вірне» for E5 or the tutor. Write «вірність за побудовою гарантовано для E0–E4; E5 є заземленим і маркованим».
- **2.6:** «реальні учні» and literal percentages are warnings; use synthetic labels and macros.
- **3.1:** never «методика ефективна» or «доведено доцільність». Write «методику розроблено; її доцільність оцінено симульованою панеллю».
- **3.2:** «консенсус фахівців / експертів» is a warning, allowed only for classical theory.
- **3.3:**
  - «консенсус фахівців / експертів» is an error, and so is «думка експертів» without the simulated context; write «консенсус симульованої панелі», «оцінки симульованої панелі»;
  - «підтверджено / доведено» is a warning.

---

## 13. After writing (hand-over)
1. **Build** the thesis and run the draft checks for your section. Fix every undefined reference, every missing `% src:`, every forbidden phrase.
2. **List the statements you left out** and the missing sources in your state file `docs/state/<writer>.md`.
3. **Draft the author-verification items** for your section (claims with their `% src:` rows) for `docs/reviews/author-verification-<section>.md` (D1; master plan Phase 5).
4. **Append the AI-use log line** (CLAUDE.md): `python scripts/logs/ai_log.py --actor <writer> --model <id> --effort <e> --kind draft --inputs "<specs, notes>" --outputs "<section file>"`.
5. **Do not commit.** Report to the main session.

---

## 14. Open style questions for the main session
1. **Q-12, citations of several sources with pages.** The proposal is separate brackets «[3, с. 5]; [7, с. 7]». The style itself prints «[3, 7, 12]» or «[3–5]» for several sources without pages. Confirm, or ask the supervisor.
2. **List labels.** Bullets as «–» and enumerations as «1)» or «а)» are common Ukrainian practice. The regulation is silent (REG-35). Setting them needs a class change (`\labelitemi`, enumerate labels) by the main session.
3. **Table ruling.** Full grid or `booktabs`. Decide once for the whole thesis; `booktabs` is already loaded.
4. **Per cent.** No space («95\%», KDPU example) or a non-breaking space. Pick one for check 6.
5. **Quotations from English sources.** Translation with «(переклад наш – О. Х.)» (proposed), or the original in the source language. Confirm with the supervisor.
