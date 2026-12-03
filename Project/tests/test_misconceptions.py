"""Тести misconceptions.py (WP5a): розбір коду без виконання, детектори E4, diagnose."""
import json
import re

import pytest

import misconceptions as mc
from misconceptions import Submission, TestResult

# Вбудований каталог: класи, пріоритети й джерела — як у content/curriculum.json (джерела перевірено, D-RS).
CATALOGUE = {
    "M-ASSIGN-01": {"error_class": "syntax", "priority": 10, "concepts": [],
                    "sources": ["radakovic2024", "altadmri2015", "qian2017"]},
    "M-IND-01": {"error_class": "syntax", "priority": 15, "concepts": [], "sources": ["kohn2019"]},
    "M-SYN-01": {"error_class": "syntax", "priority": 20, "concepts": [],
                 "sources": ["kohn2019", "altadmri2015", "radakovic2024", "denny2012"]},
    "M-NAME-01": {"error_class": "runtime", "priority": 30, "concepts": [], "sources": ["kohn2019", "denny2012"]},
    "M-IDXVAL-01": {"error_class": "logic", "priority": 85, "concepts": [], "sources": ["duboulay1986"]},
    "M-INDEX-01": {"error_class": "runtime", "priority": 34, "concepts": [], "sources": ["ettles2018"]},
    "M-ACC-01": {"error_class": "logic", "priority": 36, "concepts": [], "sources": [],
                 "design_assumption": "проєктне припущення"},
    "M-LOOPOUT-01": {"error_class": "logic", "priority": 38, "concepts": [], "sources": ["qian2017", "swidan2018"]},
    "M-RANGE-01": {"error_class": "logic", "priority": 40, "concepts": [],
                   "sources": ["ettles2018", "radakovic2024", "qian2017"]},
    "M-BOUND-01": {"error_class": "logic", "priority": 42, "concepts": [], "sources": ["qian2017", "radakovic2024"]},
    "M-ELIF-01": {"error_class": "logic", "priority": 44, "concepts": [], "sources": ["ettles2018"]},
    "M-RUN-01": {"error_class": "runtime", "priority": 80, "concepts": [],
                 "sources": ["keuning2018", "kohn2019", "ettles2018"]},
    "M-OUT-01": {"error_class": "logic", "priority": 90, "concepts": [], "sources": ["keuning2018", "ettles2018"]},
}
for _entry in CATALOGUE.values():
    _entry.update({"title": "т", "student_hint": "п", "teacher_note": "н"})

PREFIX = {"syntax": "Синтаксична помилка", "runtime": "Помилка під час виконання", "logic": "Логічна помилка"}
FORBIDDEN_STEMS = ("ймовірн", "параметр", "модел", "байєс", "баєс", "апріорн", "апостеріорн", "bkt")


def res(ok=True, output="", error="", timeout=False):
    return TestResult(ok=ok, output=output, error=error, timeout=timeout)


def sub(code, results=(), expected=None, visible=None, concept="c1", stdins=None):
    results = tuple(results)
    if expected is None:
        expected = tuple("" for _ in results)
    if visible is None:
        visible = tuple(True for _ in results)
    if stdins is None:
        stdins = tuple("" for _ in results)
    return Submission(task_id=1, concept_id=concept, code=code, results=results,
                      expected=tuple(expected), visible=tuple(visible), stdins=tuple(stdins))


def syntax_fail(code):
    """Невдалий запуск із синтаксичною помилкою (так його повідомляє браузер)."""
    return sub(code, [res(ok=False, error='  File "<exec>", line 1\nSyntaxError: invalid syntax')], ["x"])


def name_error(name, line=1):
    return (f'Traceback (most recent call last):\n  File "/lib/python312.zip/_pyodide/_base.py", line 573, '
            f'in eval_code_async\n  File "<exec>", line {line}, in <module>\n'
            f"NameError: name '{name}' is not defined")


def run(rule_id, s):
    return mc.DETECTORS[rule_id](s, mc.parse_code(s.code))


def ids(diags):
    return [d.rule_id for d in diags]


# ---------- parse_code ----------

def test_parse_code_valid():
    p = mc.parse_code("x = 1\nprint(x)\n")
    assert p.tree is not None and p.error_type is None
    assert p.lines == ("x = 1", "print(x)")
    p2 = mc.parse_code("if x = 5:\n    pass")
    assert p2.tree is None and p2.error_type == "SyntaxError" and p2.lineno == 1
    assert p2.msg and p2.lines[0] == "if x = 5:"
    assert mc.parse_code(None).tree is not None  # порожній код — коректний


def test_parse_code_never_executes(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    code = ('open("pwned.txt", "w").write("x")\n'
            '__import__("os").makedirs("pwned_dir")\n'
            'import pathlib; pathlib.Path("pwned2.txt").touch()\n')
    p = mc.parse_code(code)
    assert p.tree is not None
    s = sub(code, [res(ok=False, error="NameError: name 'x' is not defined"), res(output="а")], ["б", "в"])
    mc.diagnose(s, CATALOGUE)
    assert list(tmp_path.iterdir()) == []


def test_parse_code_too_long_not_parsed():
    p = mc.parse_code("x = 1\n" * 1000)  # 6000 символів > MAX_CODE
    assert p.tree is None and p.error_type == "too_long"
    assert len(p.lines) == 1000
    assert mc.parse_code("x = 1\n", max_len=3).error_type == "too_long"


@pytest.mark.parametrize("code", ["(" * 100000, "-" * 100000 + "1", "a" + ".b" * 100000])
def test_parse_code_deep_nesting_does_not_crash(code):
    assert mc.parse_code(code).error_type == "too_long"  # обмеження довжини спрацьовує першим
    p = mc.parse_code(code, max_len=10 ** 7)                # а без обмеження — широкий except
    assert p.tree is None
    assert p.error_type in ("SyntaxError", "RecursionError", "MemoryError")


def test_parse_code_null_byte_handled():
    p = mc.parse_code("x = 1\x00\nprint(x)")
    assert p.tree is None
    assert p.error_type in ("SyntaxError", "ValueError")


# ---------- M-ASSIGN-01 ----------

def test_m_assign_01_positive_if_single_equals():
    s = syntax_fail("x = 3\nif x = 5:\n    print(x)")
    ev = run("M-ASSIGN-01", s)
    assert ev["line"] == 2 and ev["source_line"] == "if x = 5:" and ev["message"]
    diags = mc.diagnose(syntax_fail("if x = 5:\n    print(x)"), CATALOGUE)
    assert diags[0].rule_id == "M-ASSIGN-01"
    assert diags[0].error_class == "syntax" and diags[0].evidence["line"] == 1
    assert "M-SYN-01" in ids(diags)
    assert ids(diags).index("M-SYN-01") > 0
    assert mc.student_text(diags[0]) == (
        "Синтаксична помилка в рядку 1: в умові стоїть «=», а для порівняння потрібно «==».")


def test_m_assign_01_positive_while():
    ev = run("M-ASSIGN-01", syntax_fail("n = 3\nwhile n = 0:\n    n -= 1"))
    assert ev["line"] == 2


def test_m_assign_01_negative_comparison():
    assert run("M-ASSIGN-01", syntax_fail("if x == 5:\n    print(x)")) is None
    # синтаксична помилка є, але не через «=» в умові
    assert run("M-ASSIGN-01", syntax_fail("if x == 5\n    print(x)")) is None


def test_m_assign_01_negative_assignment():
    assert run("M-ASSIGN-01", syntax_fail("x = 5\nprint(x)")) is None
    assert run("M-ASSIGN-01", syntax_fail("x = 5\nprint(x")) is None


def test_m_assign_01_negative_keyword_argument_in_broken_condition():
    # «=» тут — іменований аргумент, а помилка — бракує двокрапки: хибна конкретна підказка неприпустима
    for code in ['while i < 5 print(i, end=" ")', 'if x > 0 print(x, sep="")', "if f(a=1) print(1)"]:
        s = syntax_fail(code)
        assert run("M-ASSIGN-01", s) is None, code
        assert mc.diagnose(s, CATALOGUE)[0].rule_id == "M-SYN-01"
    # а справжнє «=» в умові без двокрапки ловиться, як і в elif
    assert run("M-ASSIGN-01", syntax_fail("if x = 5\n    pass"))["line"] == 1
    assert run("M-ASSIGN-01", syntax_fail("if x:\n    pass\nelif x = 2:\n    pass"))["line"] == 3


# ---------- M-IND-01 ----------

def test_m_ind_01_positive_expected_indent():
    s = syntax_fail("x = 1\nif x:\nprint(x)")
    ev = run("M-IND-01", s)
    assert ev["kind"] == "expected_indent" and ev["line"] == 3
    d = mc.diagnose(s, CATALOGUE)[0]
    assert d.rule_id == "M-IND-01"
    assert mc.student_text(d) == "Синтаксична помилка в рядку 3: після рядка з двокрапкою потрібен відступ."


def test_m_ind_01_positive_unexpected_indent():
    assert run("M-IND-01", syntax_fail(" x = 1"))["kind"] == "unexpected_indent"
    assert run("M-IND-01", syntax_fail("if x:\n    a = 1\n  b = 2"))["kind"] == "unindent_mismatch"
    ev = run("M-IND-01", syntax_fail("if x:\n\tprint(1)\n        print(2)"))
    assert ev["kind"] == "tab_mix" and ev["line"] == 3


def test_m_ind_01_negative():
    assert run("M-IND-01", syntax_fail("if x:\n    print(x)\nprint(1)")) is None
    assert run("M-IND-01", syntax_fail("print(1")) is None  # інша синтаксична помилка


# ---------- M-SYN-01 ----------

def test_m_syn_01_positive_missing_colon():
    ev = run("M-SYN-01", syntax_fail("for i in range(3)\n    print(i)"))
    assert ev["hint_key"] == "missing_colon" and ev["line"] == 1
    assert ev["source_line"] == "for i in range(3)" and ev["offset"]
    d = mc.diagnose(syntax_fail("for i in range(3)\n    print(i)"), CATALOGUE)[0]
    assert mc.student_text(d) == "Синтаксична помилка в рядку 1: бракує двокрапки «:» у кінці рядка."


def test_m_syn_01_positive_unclosed_bracket():
    assert run("M-SYN-01", syntax_fail('print("Привіт"'))["hint_key"] == "unclosed_bracket"
    assert run("M-SYN-01", syntax_fail('print("abc)'))["hint_key"] == "unclosed_quote"


def test_m_syn_01_unknown_message_generic_hint():
    s = syntax_fail("x === 5")
    ev = run("M-SYN-01", s)
    assert ev["hint_key"] == "generic"
    d = mc.diagnose(s, CATALOGUE)[0]
    assert mc.student_text(d) == "Синтаксична помилка в рядку 1: Python не може прочитати цей рядок."


def test_m_syn_01_negative():
    assert run("M-SYN-01", sub("x = 1\nprint(x)", [res(output="1")], ["2"])) is None
    assert run("M-SYN-01", syntax_fail("if x:\nprint(x)")) is None  # відступи — справа M-IND-01


# ---------- M-NAME-01 ----------

def test_m_name_01_positive_close_match():
    s = sub("pirnt(1)", [res(ok=False, error=name_error("pirnt"))], ["1"])
    ev = run("M-NAME-01", s)
    assert ev["name"] == "pirnt" and ev["close_match"] == "print" and ev["line"] == 1
    assert ev["looks_like_text"] is False and ev["test_index"] == 0
    d = mc.diagnose(s, CATALOGUE)[0]
    assert d.rule_id == "M-NAME-01"
    assert mc.student_text(d) == "Помилка під час виконання: ім’я «pirnt» не визначене. Можливо, мало бути «print»?"
    # близьке ім’я з власних змінних учня
    s2 = sub("total = 0\nprint(totl)", [res(ok=False, error=name_error("totl", 2))], ["0"])
    ev2 = run("M-NAME-01", s2)
    assert ev2["close_match"] == "total" and ev2["line"] == 2


def test_m_name_01_positive_text_without_quotes():
    s = sub("print(Привіт)", [res(ok=False, error=name_error("Привіт"))], ["Привіт"])
    ev = run("M-NAME-01", s)
    assert ev["looks_like_text"] is True and ev["close_match"] is None
    d = mc.diagnose(s, CATALOGUE)[0]
    assert mc.student_text(d) == ("Помилка під час виконання: Python не знає імені «Привіт». "
                                  "Якщо це текст, візьми його в лапки.")
    s3 = sub("print(zzz)", [res(ok=False, error=name_error("zzz"))], ["1"])
    d3 = mc.diagnose(s3, CATALOGUE)[0]
    assert mc.student_text(d3) == ("Помилка під час виконання: ім’я «zzz» не визначене — "
                                   "перевір написання або надай йому значення раніше.")


def test_m_name_01_negative_other_error():
    err = 'File "<exec>", line 1, in <module>\nTypeError: can only concatenate str (not "int") to str'
    assert run("M-NAME-01", sub('print("a" + 1)', [res(ok=False, error=err)], ["a1"])) is None
    assert run("M-NAME-01", sub("print(1)", [res(output="1")], ["1"])) is None


# ---------- M-RANGE-01 ----------

def test_m_range_01_positive_missing_last():
    code = "for i in range(1, 5):\n    print(i)"
    s = sub(code, [res(output="1\n2\n3\n4\n")], ["1\n2\n3\n4\n5"])
    ev = run("M-RANGE-01", s)
    assert ev["kind"] == "missing_last" and ev["line"] == 1 and ev["test_index"] == 0
    assert ev["range_calls"] == [{"line": 1, "segment": "range(1, 5)"}]
    diags = mc.diagnose(s, CATALOGUE)
    assert ids(diags) == ["M-RANGE-01", "M-OUT-01"]
    assert mc.student_text(diags[0]) == ("Логічна помилка: цикл виконався на один раз менше, ніж потрібно. "
                                         "Перевір межі range у рядку 1.")


def test_m_range_01_positive_extra_first():
    code = "n = 5\nfor i in range(0, 6):\n    print(i)"
    s = sub(code, [res(output="0\n1\n2\n3\n4\n5")], ["1\n2\n3\n4\n5"])
    ev = run("M-RANGE-01", s)
    assert ev["kind"] == "extra_first" and ev["line"] == 2
    assert "більше" in mc.student_text(mc.diagnose(s, CATALOGUE)[0])
    s2 = sub("for i in range(2, 6):\n    print(i)", [res(output="2\n3\n4\n5")], ["1\n2\n3\n4\n5"])
    assert run("M-RANGE-01", s2)["kind"] == "missing_first"
    s3 = sub("for i in range(1, 7):\n    print(i)", [res(output="1\n2\n3\n4\n5\n6")], ["1\n2\n3\n4\n5"])
    assert run("M-RANGE-01", s3)["kind"] == "extra_last"


def test_m_range_01_negative_middle_line():
    s = sub("for i in range(1, 6):\n    print(i)", [res(output="1\n2\n4\n5")], ["1\n2\n3\n4\n5"])
    assert run("M-RANGE-01", s) is None
    ok = sub("for i in range(1, 6):\n    print(i)", [res(output="1\n2\n3\n4\n5")], ["1\n2\n3\n4\n5"])
    assert run("M-RANGE-01", ok) is None


def test_m_range_01_negative_no_range():
    s = sub("print(1)\nprint(2)\nprint(3)\nprint(4)", [res(output="1\n2\n3\n4")], ["1\n2\n3\n4\n5"])
    assert run("M-RANGE-01", s) is None
    # range не в заголовку for
    s2 = sub("x = list(range(1, 5))\nprint(*x, sep='\\n')", [res(output="1\n2\n3\n4")], ["1\n2\n3\n4\n5"])
    assert run("M-RANGE-01", s2) is None


# ---------- Тематичні детектори (WP5b) ----------

def index_error(line=2):
    return (f'Traceback (most recent call last):\n  File "<exec>", line {line}, in <module>\n'
            "IndexError: list index out of range")


# M-ELIF-01: кілька окремих if замість if-elif-else (ettles2018#8)
ELIF_CODE = "t = int(input())\nif t > 25:\n    print('спека')\nif t > 15:\n    print('тепло')\nelse:\n    print('холодно')"


def test_m_elif_01_positive_if_if_else():
    s = sub(ELIF_CODE, [res(output="спека\nтепло")], ["спека"], stdins=["30"])
    ev = run("M-ELIF-01", s)
    assert ev == {"test_index": 0, "visible": True, "lines": [2, 4], "line": 4, "names": ["t"]}
    d = [x for x in mc.diagnose(s, CATALOGUE) if x.rule_id == "M-ELIF-01"][0]
    assert mc.student_text(d) == ("Логічна помилка: умови в рядках 2 і 4 перевіряються окремо, тому можуть "
                                  "спрацювати обидві. Якщо потрібна лише одна гілка, з’єднай їх через elif.")


def test_m_elif_01_positive_inside_loop():
    code = "for x in [5, -1]:\n    if x > 0:\n        print('+')\n    if x >= 0:\n        print('0+')"
    s = sub(code, [res(output="+\n0+\n")], ["+"])
    assert run("M-ELIF-01", s)["lines"] == [2, 4]


def test_m_elif_01_negative_elif_used():
    code = "t = int(input())\nif t > 25:\n    print('спека')\nelif t > 15:\n    print('тепло')"
    assert run("M-ELIF-01", sub(code, [res(output="тепло")], ["спека"], stdins=["30"])) is None


def test_m_elif_01_negative_not_extra_output():
    # окремі if про різні змінні, або вивід не довший за очікуваний — правило мовчить (kohn2019#14–15)
    other = "a = 1\nb = 2\nif a > 0:\n    print('a')\nif b > 0:\n    print('b')"
    assert run("M-ELIF-01", sub(other, [res(output="a\nb\nc")], ["a"])) is None
    assert run("M-ELIF-01", sub(ELIF_CODE, [res(output="тепло")], ["спека"], stdins=["30"])) is None


# M-BOUND-01: помилка на межовому значенні умови (qian2017#9, radakovic2024#7)
BOUND_CODE = "n = int(input())\nif n > 18:\n    print('дорослий')\nelse:\n    print('ще ні')"


def test_m_bound_01_positive_strict_instead_of_non_strict():
    s = sub(BOUND_CODE, [res(output="дорослий"), res(output="ще ні")], ["дорослий", "дорослий"],
            stdins=["20", "18"], visible=[True, False])
    ev = run("M-BOUND-01", s)
    assert ev == {"test_index": 1, "visible": False, "line": 2, "op": ">", "alt": ">=", "constant": "18"}
    d = [x for x in mc.diagnose(s, CATALOGUE) if x.rule_id == "M-BOUND-01"][0]
    assert mc.student_text(d) == ("Логічна помилка: на межовому значенні умова в рядку 2 спрацьовує не так, "
                                  "як потрібно. Перевір, що тут має бути: «>» чи «>=».")


def test_m_bound_01_positive_while_and_reversed_compare():
    code = "n = int(input())\ni = 1\nwhile 10 >= i:\n    i = i * 2\nprint(i)"
    s = sub(code, [res(output="16")], ["8"], stdins=["10"])
    ev = run("M-BOUND-01", s)
    assert (ev["op"], ev["alt"], ev["line"], ev["constant"]) == (">=", ">", 3, "10")


def test_m_bound_01_negative_input_not_on_boundary():
    s = sub(BOUND_CODE, [res(output="ще ні")], ["дорослий"], stdins=["30"])
    assert run("M-BOUND-01", s) is None


def test_m_bound_01_negative_equality_or_run_error():
    code = "n = int(input())\nif n == 18:\n    print('так')"
    assert run("M-BOUND-01", sub(code, [res(output="")], ["так"], stdins=["18"])) is None
    s = sub(BOUND_CODE, [res(ok=False, error="ValueError: x")], ["дорослий"], stdins=["18"])
    assert run("M-BOUND-01", s) is None


def test_m_bound_01_does_not_leak_hidden_input():
    s = sub("n = int(input())\nif n > 4242:\n    print('a')\nelse:\n    print('b')",
            [res(output="b")], ["a"], stdins=["4242"], visible=[False])
    diags = mc.diagnose(s, CATALOGUE)
    d = [x for x in diags if x.rule_id == "M-BOUND-01"][0]
    assert "4242" not in mc.student_text(d)
    assert "stdin" not in d.evidence and "input" not in d.evidence


# M-LOOPOUT-01: підсумок виводиться всередині циклу (qian2017#8; swidan2018#4)
LOOPOUT_CODE = "s = 0\nfor i in range(1, 4):\n    s += i\n    print(s)"


def test_m_loopout_01_positive_sum_printed_in_loop():
    s = sub(LOOPOUT_CODE, [res(output="1\n3\n6")], ["6"])
    ev = run("M-LOOPOUT-01", s)
    assert ev == {"test_index": 0, "visible": True, "line": 4, "name": "s"}
    diags = mc.diagnose(s, CATALOGUE)
    assert ids(diags)[0] == "M-LOOPOUT-01"
    assert mc.student_text(diags[0]) == ("Логічна помилка: виведення в рядку 4 стоїть усередині циклу, тому "
                                         "повторюється на кожному кроці. Якщо потрібен лише підсумок, виведи його "
                                         "після циклу.")


def test_m_loopout_01_positive_wins_over_range_for_two_iterations():
    # два проходи: зайвий перший рядок схожий і на M-RANGE-01, але конкретніше правило — першим
    code = "c = 0\nfor x in range(2):\n    c = c + 1\n    print(c)"
    s = sub(code, [res(output="1\n2")], ["2"])
    assert ids(mc.diagnose(s, CATALOGUE))[:2] == ["M-LOOPOUT-01", "M-RANGE-01"]


def test_m_loopout_01_negative_print_after_loop():
    code = "s = 0\nfor i in range(1, 4):\n    s += i\nprint(s)"
    assert run("M-LOOPOUT-01", sub(code, [res(output="7")], ["6"])) is None


def test_m_loopout_01_negative_loop_variable_printed():
    # друк лічильника в циклі — звичайна задача «виведи числа», не накопичення
    code = "for i in range(1, 5):\n    print(i)"
    assert run("M-LOOPOUT-01", sub(code, [res(output="1\n2\n3\n4")], ["4"])) is None


# M-ACC-01: накопичувач обнуляється всередині циклу (проєктне припущення)
def test_m_acc_01_positive_reset_inside_for():
    code = "n = int(input())\nfor i in range(1, n + 1):\n    s = 0\n    s += i\nprint(s)"
    s = sub(code, [res(output="3")], ["6"], stdins=["3"])
    ev = run("M-ACC-01", s)
    assert ev == {"test_index": 0, "line": 3, "name": "s", "loop_line": 2}
    d = [x for x in mc.diagnose(s, CATALOGUE) if x.rule_id == "M-ACC-01"][0]
    assert mc.student_text(d) == ("Логічна помилка: у рядку 3 змінна «s» щоразу отримує початкове значення "
                                  "всередині циклу, тож накопичення починається знову. Перенеси це присвоєння "
                                  "перед цикл.")


def test_m_acc_01_positive_while_counter():
    code = "a = [1, 2, 3]\ni = 0\nwhile i < len(a):\n    count = 0\n    count = count + 1\n    i += 1\nprint(count)"
    ev = run("M-ACC-01", sub(code, [res(output="1")], ["3"]))
    assert (ev["name"], ev["line"], ev["loop_line"]) == ("count", 4, 3)


def test_m_acc_01_negative_reset_before_loop():
    code = "s = 0\nfor i in range(4):\n    s += i\nprint(s)"
    assert run("M-ACC-01", sub(code, [res(output="5")], ["6"])) is None


def test_m_acc_01_negative_nested_loop_reset_is_correct():
    # обнулення в зовнішньому циклі для внутрішнього — правильний шаблон (сума кожного рядка)
    code = "for row in [[1, 2], [3]]:\n    s = 0\n    for x in row:\n        s += x\n    print(s)"
    assert run("M-ACC-01", sub(code, [res(output="3\n4")], ["3\n3"])) is None


# M-IDXVAL-01: значення елемента використано як номер (duboulay1986#7–8)
def test_m_idxval_01_positive_value_used_as_index():
    code = "a = [3, 8, 1]\ns = 0\nfor x in a:\n    s += a[x]\nprint(s)"
    s = sub(code, [res(ok=False, error=index_error(4))], ["12"])
    ev = run("M-IDXVAL-01", s)
    assert ev == {"test_index": 0, "line": 4, "var": "x", "seq": "a"}
    diags = mc.diagnose(s, CATALOGUE)
    # програма зупинилася з помилкою: учень бачить клас «Помилка під час виконання», а M-IDXVAL-01 лишається
    # другорядним діагнозом (його бачить учитель у списку всіх діагнозів; xai-design §6.1)
    assert ids(diags) == ["M-RUN-01", "M-IDXVAL-01"]
    assert diags[0].error_class == "runtime"
    assert mc.student_text(diags[1]) == ("Логічна помилка в рядку 4: «x» — це вже елемент списку «a», а не його "
                                         "номер. Використай «x» напряму або перебирай номери через range(len(a)).")


def test_m_idxval_01_positive_wrong_output():
    code = "nums = [0, 1, 2]\nfor v in nums:\n    print(nums[v] * 2)"
    s = sub(code, [res(output="0\n2\n4")], ["0\n2\n5"])
    assert run("M-IDXVAL-01", s)["line"] == 3
    # програма відпрацювала з неправильним виводом: M-IDXVAL-01 — головний діагноз, попереду загального M-OUT-01
    assert ids(mc.diagnose(s, CATALOGUE))[:2] == ["M-IDXVAL-01", "M-OUT-01"]


def test_m_idxval_01_crash_with_len_bound_shows_specific_runtime_first():
    code = "a = [1, 2]\nfor x in a:\n    print(a[x])\nprint(a[len(a)])"
    s = sub(code, [res(ok=False, error=index_error(3))], ["1\n2"])
    assert ids(mc.diagnose(s, CATALOGUE)) == ["M-INDEX-01", "M-RUN-01", "M-IDXVAL-01"]


@pytest.mark.parametrize("path", ["content/curriculum.json", "tests/fixtures/curriculum_test.json"])
def test_crashed_run_never_gets_logic_diagnosis_first(path):
    # Детектор-пріоритет: якщо програма зупинилася з помилкою на тесті, головний діагноз — клас «під час виконання».
    # Логічні правила, що можуть спрацювати на тесті з помилкою (M-IDXVAL-01), стоять після M-RUN-01 у каталозі.
    import os

    import content
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cat = content.catalogue(content.load_content(os.path.join(root, path)))
    assert cat["M-IDXVAL-01"]["priority"] > cat["M-RUN-01"]["priority"] > cat["M-INDEX-01"]["priority"]
    assert cat["M-IDXVAL-01"]["priority"] < cat["M-OUT-01"]["priority"]
    lists = next(iter(cat["M-IDXVAL-01"]["concepts"] or ["c1"]))
    code = "a = [3, 8, 1]\ns = 0\nfor x in a:\n    s += a[x]\nprint(s)"
    s = sub(code, [res(ok=False, error=index_error(4))], ["12"], concept=lists)
    top = mc.diagnose(s, cat)[0]
    assert top.error_class == "runtime" and top.rule_id == "M-RUN-01"


def test_m_idxval_01_negative_range_len():
    code = "a = [3, 8, 1]\nfor i in range(len(a)):\n    print(a[i])"
    assert run("M-IDXVAL-01", sub(code, [res(output="3")], ["3\n8\n1"])) is None


def test_m_idxval_01_negative_dict():
    code = "d = {'a': 1}\nfor k in d:\n    print(d[k] + 1)"
    assert run("M-IDXVAL-01", sub(code, [res(output="2")], ["1"])) is None


# M-INDEX-01: вихід за межі списку через межу len (ettles2018#7, #10)
def test_m_index_01_positive_range_len_plus_one():
    code = "a = [4, 5]\nfor i in range(len(a) + 1):\n    print(a[i])"
    s = sub(code, [res(ok=False, output="4\n5", error=index_error(3))], ["4\n5"])
    ev = run("M-INDEX-01", s)
    assert ev == {"test_index": 0, "line": 3, "shape": "range_len_plus_one", "shape_line": 2}
    d = [x for x in mc.diagnose(s, CATALOGUE) if x.rule_id == "M-INDEX-01"][0]
    assert mc.student_text(d) == ("Помилка під час виконання в рядку 3: номер елемента виходить за межі списку. "
                                  "Номери починаються з нуля, тож останній на одиницю менший за довжину.")


def test_m_index_01_positive_while_le_len_and_subscript_len():
    code = "a = [4, 5]\ni = 0\nwhile i <= len(a):\n    print(a[i])\n    i += 1"
    ev = run("M-INDEX-01", sub(code, [res(ok=False, error=index_error(4))], ["4\n5"]))
    assert (ev["shape"], ev["shape_line"]) == ("le_len", 3)
    code2 = "a = [4, 5]\nprint(a[len(a)])"
    ev2 = run("M-INDEX-01", sub(code2, [res(ok=False, error=index_error(2))], ["5"]))
    assert (ev2["shape"], ev2["shape_line"]) == ("subscript_len", 2)


def test_m_index_01_negative_other_index_error():
    # IndexError без шаблону межі len — лише загальний M-RUN-01
    code = "a = [4, 5]\nprint(a[7])"
    s = sub(code, [res(ok=False, error=index_error(2))], ["5"])
    assert run("M-INDEX-01", s) is None
    assert "M-RUN-01" in ids(mc.diagnose(s, CATALOGUE))


def test_m_index_01_negative_no_error():
    code = "a = [4, 5]\nfor i in range(len(a) + 1):\n    print(i)"
    assert run("M-INDEX-01", sub(code, [res(output="0\n1\n2")], ["0\n1"])) is None


# ---------- M-RUN-01 ----------

@pytest.mark.parametrize("exc, hint", [
    ("ZeroDivisionError: division by zero", "ділення на нуль"),
    ('TypeError: can only concatenate str (not "int") to str', "дія з даними несумісних типів"),
    ("ValueError: invalid literal for int() with base 10: 'a'", "некоректне значення"),
    ("IndexError: list index out of range", "звернення за межі списку"),
    ("EOFError: EOF when reading a line", "програма чекає на введення, якого немає"),
    ("KeyError: 'x'", "програма зупинилася з помилкою"),
])
def test_m_run_01_maps_exception_types(exc, hint):
    err = f'Traceback (most recent call last):\n  File "<exec>", line 2, in <module>\n{exc}'
    s = sub("a = [1]\nprint(a[5])", [res(output="1"), res(ok=False, error=err)], ["1", "2"])
    ev = run("M-RUN-01", s)
    assert ev["exception"] == exc.split(":")[0] and ev["line"] == 2
    assert ev["timeout"] is False and ev["test_index"] == 1
    d = [x for x in mc.diagnose(s, CATALOGUE) if x.rule_id == "M-RUN-01"][0]
    assert d.test_index == 1
    assert mc.student_text(d) == f"Помилка під час виконання в рядку 2: {hint}."
    # без помилки — немає діагнозу
    assert run("M-RUN-01", sub("print(1)", [res(output="2")], ["1"])) is None


def test_m_run_01_timeout():
    s = sub("while True:\n    pass", [res(ok=False, timeout=True)], ["1"])
    ev = run("M-RUN-01", s)
    assert ev["timeout"] is True and ev["exception"] is None and ev["line"] is None
    d = mc.diagnose(s, CATALOGUE)[0]
    assert d.rule_id == "M-RUN-01"
    assert mc.student_text(d) == ("Помилка під час виконання: програма працювала понад 5 секунд — "
                                  "можливо, цикл не зупиняється.")


def test_runtime_detectors_skip_syntax_errors():
    # браузер повідомляє синтаксичну помилку як невдалий запуск: це не помилка часу виконання
    s = syntax_fail("if x = 5:\n    print(x)")
    for rid in ("M-RUN-01", "M-NAME-01", "M-OUT-01", "M-RANGE-01"):
        assert run(rid, s) is None
    # навіть якщо сервер код розібрав, а браузер (інша версія Python) повідомив SyntaxError
    s2 = sub("print(1)", [res(ok=False, error="SyntaxError: invalid syntax")], ["1"])
    assert run("M-RUN-01", s2) is None


# ---------- M-OUT-01 і класи відмінностей ----------

@pytest.mark.parametrize("actual, expected, cls, line", [
    ("Привіт\nсвіт", "привіт\nсвіт", "case_only", 1),
    ("1 2  3\n4", "1 2 3\n4", "whitespace", 1),
    ("a\n5.0", "a\n5", "number_format", 2),
    ("1\n2", "1\n2\n3", "missing_lines", 3),
    ("1\n2\n3\n4", "1\n2", "extra_lines", 3),
    ("1\nX\n3", "1\n2\n3", "different", 2),
])
def test_m_out_01_diff_classes(actual, expected, cls, line):
    assert mc.classify_output_diff(actual, expected) == (cls, line)
    s = sub("print(1)", [res(output=actual)], [expected])
    ev = run("M-OUT-01", s)
    assert ev == {"test_index": 0, "visible": True, "diff_class": cls, "line": line}
    text = mc.student_text([d for d in mc.diagnose(s, CATALOGUE) if d.rule_id == "M-OUT-01"][0])
    assert text.startswith(f"Логічна помилка: вивід відрізняється від очікуваного з рядка {line} — ")


def test_m_out_01_negative():
    # вивід збігається
    assert run("M-OUT-01", sub("print(1)", [res(output="1  \n")], ["1"])) is None
    # запуск з помилкою або з перевищенням часу — це не логічна помилка виводу
    assert run("M-OUT-01", sub("print(1/0)", [res(ok=False, output="", error="ZeroDivisionError: x")], ["1"])) is None
    assert run("M-OUT-01", sub("while 1: pass", [res(ok=False, output="1\n1", timeout=True)], ["1"])) is None
    # порожній expected означає «без помилки», вивід не порівнюється
    assert run("M-OUT-01", sub("print(2)", [res(output="2")], [""])) is None


def test_classify_output_diff_precedence_and_equal():
    assert mc.classify_output_diff("a  \n", "a") == ("equal", 0)       # кінцеві пробіли не рахуються
    assert mc.classify_output_diff("A B", "a  b") == ("different", 1)  # і регістр, і пробіли
    assert mc.classify_output_diff("3,5", "3.5") == ("number_format", 1)
    assert mc.classify_output_diff("", "1") == ("missing_lines", 1)
    assert mc.classify_output_diff("2\n3", "1\n2\n3") == ("different", 1)


def test_m_out_01_hidden_test_does_not_leak_expected():
    secret = "СЕКРЕТ-4242"
    s = sub("print('секрет-4242')", [res(output="ok"), res(output="секрет-4242")], ["ok", secret],
            visible=[True, False])
    diags = mc.diagnose(s, CATALOGUE)
    d = [x for x in diags if x.rule_id == "M-OUT-01"][0]
    assert d.evidence["diff_class"] == "case_only" and d.evidence["line"] == 1
    assert d.evidence["visible"] is False and d.test_index == 1
    text = mc.student_text(d)
    assert text == ("Логічна помилка: на одному з прихованих тестів вивід відрізняється від очікуваного "
                    "з рядка 1 — відрізняються великі й малі літери.")
    dumped = json.dumps([x.to_dict() for x in diags], ensure_ascii=False)
    for part in ("СЕКРЕТ", "4242", "секрет"):
        assert part not in text
    assert secret not in dumped and "4242" not in dumped


# ---------- diagnose ----------

def test_diagnose_sorted_by_priority_then_id(monkeypatch):
    monkeypatch.setitem(mc.DETECTORS, "M-ZZZ-01", lambda s, p: {"x": 1})
    monkeypatch.setitem(mc.DETECTORS, "M-AAA-01", lambda s, p: {"x": 2})
    cat = dict(CATALOGUE)
    cat["M-ZZZ-01"] = {"error_class": "logic", "priority": 40, "concepts": [], "sources": ["cand:x"]}
    cat["M-AAA-01"] = {"error_class": "logic", "priority": 40, "concepts": [], "sources": ["cand:y"]}
    s = sub("for i in range(1, 5):\n    print(i)", [res(output="1\n2\n3\n4")], ["1\n2\n3\n4\n5"])
    diags = mc.diagnose(s, cat)
    assert ids(diags) == ["M-AAA-01", "M-RANGE-01", "M-ZZZ-01", "M-OUT-01"]
    assert [d.priority for d in diags] == sorted(d.priority for d in diags)
    d = diags[1]
    assert d.sources == ("ettles2018", "radakovic2024", "qian2017")
    assert set(d.to_dict()) == {"rule_id", "error_class", "priority", "evidence", "sources", "test_index"}
    assert d.to_dict()["sources"] == ["ettles2018", "radakovic2024", "qian2017"]


def test_diagnose_respects_catalogue_and_concepts():
    s = sub("for i in range(1, 5):\n    print(i)", [res(output="1\n2\n3\n4")], ["1\n2\n3\n4\n5"], concept="loops")
    cat = {k: dict(v) for k, v in CATALOGUE.items()}
    cat["M-RANGE-01"]["concepts"] = ["other-concept"]
    assert "M-RANGE-01" not in ids(mc.diagnose(s, cat))
    cat["M-RANGE-01"]["concepts"] = ["loops"]
    assert "M-RANGE-01" in ids(mc.diagnose(s, cat))
    # правила без запису в каталозі не запускаються
    only_out = {"M-OUT-01": CATALOGUE["M-OUT-01"]}
    assert ids(mc.diagnose(s, only_out)) == ["M-OUT-01"]


def test_diagnose_passed_check_returns_empty(monkeypatch):
    calls = []
    for rid in list(mc.DETECTORS):
        monkeypatch.setitem(mc.DETECTORS, rid, lambda s, p, rid=rid: calls.append(rid) or {"x": 1})
    s = sub("print('a')", [res(output="a  \n"), res(output="b")], ["a", "b"])
    assert mc.is_passed(s) is True
    assert mc.diagnose(s, CATALOGUE) == []
    assert calls == []  # пройдена перевірка не запускає жодного детектора
    assert mc.is_passed(sub("print(1)", [res(output="1")], [""])) is True       # порожній expected
    assert mc.is_passed(sub("x", [res(ok=False)], [""])) is False
    assert mc.is_passed(sub("print(1)", [], [])) is False                         # немає результатів


def test_diagnose_deterministic():
    s = sub("pirnt(1)\nfor i in range(3):\n    print(i)",
            [res(ok=False, error=name_error("pirnt")), res(output="0\n1")], ["0\n1\n2", "0\n1\n2"])
    first = [d.to_dict() for d in mc.diagnose(s, CATALOGUE)]
    for _ in range(5):
        assert [d.to_dict() for d in mc.diagnose(s, CATALOGUE)] == first
    assert [d["rule_id"] for d in first] == ["M-NAME-01", "M-RANGE-01", "M-RUN-01", "M-OUT-01"]


def test_detector_registry_has_generic_rules():
    assert set(CATALOGUE) <= set(mc.DETECTORS)
    assert mc.ERROR_CLASSES == ("syntax", "runtime", "logic")


# ---------- Учнівські тексти ----------

def _all_texts():
    cases = [
        syntax_fail("if x = 5:\n    pass"), syntax_fail("if x:\nprint(x)"), syntax_fail(" x = 1"),
        syntax_fail("if x:\n    a = 1\n  b = 2"), syntax_fail("if x:\n\tprint(1)\n        print(2)"),
        syntax_fail("for i in range(3)\n    print(i)"), syntax_fail('print("a"'), syntax_fail('print("a)'),
        syntax_fail("x === 5"),
        sub("pirnt(1)", [res(ok=False, error=name_error("pirnt"))], ["1"]),
        sub("print(Привіт)", [res(ok=False, error=name_error("Привіт"))], ["1"]),
        sub("print(zzz)", [res(ok=False, error=name_error("zzz"))], ["1"]),
        sub("for i in range(1, 5):\n    print(i)", [res(output="1\n2\n3\n4")], ["1\n2\n3\n4\n5"]),
        sub("for i in range(0, 6):\n    print(i)", [res(output="0\n1\n2\n3\n4\n5")], ["1\n2\n3\n4\n5"]),
        sub("x", [res(ok=False, timeout=True)], ["1"]),
        sub("x", [res(ok=False, error="ZeroDivisionError: division by zero")], ["1"]),
        sub("x", [res(ok=False, error="Boom: ???")], ["1"]),
        sub(ELIF_CODE, [res(output="спека\nтепло")], ["спека"], stdins=["30"]),
        sub(BOUND_CODE, [res(output="ще ні")], ["дорослий"], stdins=["18"], visible=[False]),
        sub(LOOPOUT_CODE, [res(output="1\n3\n6")], ["6"]),
        sub("for i in range(3):\n    s = 0\n    s += i\nprint(s)", [res(output="2")], ["3"]),
        sub("a = [3, 8, 1]\nfor x in a:\n    print(a[x])", [res(ok=False, error=index_error(3))], ["3"]),
        sub("a = [4]\nfor i in range(len(a) + 1):\n    print(a[i])", [res(ok=False, error=index_error(3))], ["4"]),
    ] + [sub("x", [res(output=a)], [e], visible=[v]) for a, e in [
        ("A", "a"), ("1  2", "1 2"), ("5.0", "5"), ("1", "1\n2"), ("1\n2", "1"), ("x", "y")] for v in (True, False)]
    texts = []
    for s in cases:
        for d in mc.diagnose(s, CATALOGUE):
            texts.append((d, mc.student_text(d)))
    return texts


def test_student_texts_short_and_class_prefixed():
    texts = _all_texts()
    assert {d.rule_id for d, _ in texts} == set(CATALOGUE)
    for d, text in texts:
        assert text.startswith(PREFIX[d.error_class]), text
        assert len(text.split()) <= 25, text
        assert len(re.findall(r"[.!?](?=\s|$)", text)) <= 2, text
        assert not any(stem in text.lower() for stem in FORBIDDEN_STEMS), text
        assert "%" not in text and not re.search(r"\d[.,]\d", text), text
    # запис у вигляді dict дає той самий текст (F1: текст — функція запису)
    d, text = texts[0]
    assert mc.student_text(d.to_dict()) == text


def test_normalize_output_matches_previous_app_normalize():
    def previous(text):  # копія app.normalize до WP5a (app.py:54-56)
        return "\n".join(line.rstrip() for line in (text or "").strip().splitlines())

    for text in [None, "", "a", "a  \nb\t\n\n", "\n\n x \n y  ", "1\r\n2\r\n", "  lead\ntrail  "]:
        assert mc.normalize_output(text) == previous(text)
