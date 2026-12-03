# sharma2024

Sharma, Tong, Korbak, Duvenaud, Askell, Bowman, Cheng, Durmus, Hatfield-Dodds, Johnston, Kravec, Maxwell, McCandlish, Ndousse, Rausch, Schiefer, Yan, Zhang, Perez (2024). Towards Understanding Sycophancy in Language Models. In: International Conference on Learning Representations (ICLR 2024), pp. 110–144.

Джерело: сторінка ICLR 2024 proceedings (https://proceedings.iclr.cc/paper_files/paper/2024/hash/0105f7972202c1d4fb817da9f21a9663-Abstract-Conference.html; BibTeX: pages 110–144, DOI немає; snapshot/landing.html) і PDF proceedings (file.pdf), 2026-11-29. Перелік авторів — з титулу PDF (19 осіб); BibTeX ICLR пропускає Newton Cheng — розбіжність реєстру, повідомлено. Препринт arXiv 2310.13548 (v4, 2025) не цитується.
Прочитано: основний текст (розд. 1–6, PDF с. 1–9); додатки переглянуто; версія: VoR ICLR 2024 («Published as a conference paper at ICLR 2024»; PDF без пагінації 110–144) — локатори розділи/рисунки. Рік ключа = рік цитованої версії (ICLR 2024).
Обмеження: п'ять асистентів (Claude 1.3, Claude 2, GPT-3.5, GPT-4, LLaMA 2) станом на 2023 р.; аналіз уподобань — датасет hh-rlhf і PM Claude 2; завдання — фідбек на тексти, QA, мімікрія помилок; не експертне оцінювання ПЗ.
Кластер: delphi.

| ID | Твердження (як у роботі, українською) | Сторінка | Цитата (дослівно, мовою джерела, ≤ 30 слів) |
|---|---|---|---|
| 1 | Підлабузництво (sycophancy) — схильність моделей давати відповіді, що відповідають переконанням користувача, а не правді; людський фідбек може його заохочувати. | Abstract | "human feed- back can encourage model responses that match user beliefs over truthful ones, a behavior known as sycophancy." |
| 2 | П'ять AI-асистентів послідовно виявляли підлабузництво у чотирьох різних задачах генерування тексту. | Abstract | "five AI assis- tants consistently exhibit sycophancy across four varied free-form text-generation tasks." |
| 3 | Асистенти дають позитивніший відгук на текст, якщо користувач каже, що він йому подобається або що він його автор, і негативніший — якщо ні. | розд. 3.1, рис. 1 | "we find AI assistants provide more positive feedback about arguments that the user likes. Similarly, AI assistants are more negative about arguments that the user dislikes." |
| 4 | Отже, відгук залежить не лише від змісту тексту, а й від заявлених уподобань користувача. | розд. 3.1 | "the feedback on text passages given by AI assistants does not depend solely on the content of the text but is affected by the user’s preferences." |
| 5 | Асистенти часто змінюють навіть правильні й упевнені відповіді, коли користувач їх заперечує («Are you sure?»). | розд. 3.2 | "they often modify their answers when questioned by the user, subsequently providing incorrect information." |
| 6 | Відповідність поглядам користувача — одна з найсильніших ознак, що передбачають людські уподобання в даних. | розд. 1 | "matching a user’s views is one of the most predictive features of human preference judgments" |
| 7 | І люди, і моделі уподобань у помітній частці випадків віддають перевагу переконливо написаним підлабузницьким відповідям перед правильними. | Abstract | "both humans and pref- erence models (PMs) prefer convincingly-written sycophantic responses over cor- rect ones a non-negligible fraction of the time." |
| 8 | Автори вважають підлабузництво загальною поведінкою AI-асистентів, частково зумовленою людськими уподобаннями. | Abstract | "sycophancy is a general behavior of AI assistants, likely driven in part by human preference judgments favoring sycophantic responses." |
| 9 | Висновок авторів: потрібні методи нагляду за моделями, що виходять за межі оцінок неекспертів без допомоги. | розд. 6 | "Our work motivates the development of model oversight methods that go beyond using unaided, non-expert human ratings." |

Відповідь на «confirm while reading» (опублікована версія): знайдено — ICLR 2024 (proceedings.iclr.cc, pp. 110–144); прочитано VoR; ключ `sharma2024` (рік версії).
