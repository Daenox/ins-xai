"""Діагностика помилок E4 (WP5a; xai-design §6): розбір коду, детектори, diagnose.

Чистий модуль: лише стандартна бібліотека, без Flask і без db.
Сервер НІКОЛИ не виконує код учня: `parse_code` лише будує синтаксичне дерево (`ast.parse`).
Клас помилки, пріоритет і джерела кожного правила беруться з каталогу (content), а не з коду.
Тексти для учня — функція запису `Diagnosis` (`student_text`), тож вони вірні запису (F1).
"""
import ast
import difflib
import math
import re
import warnings
from dataclasses import dataclass
from typing import Callable, Mapping

MAX_CODE = 4000
ERROR_CLASSES = ("syntax", "runtime", "logic")

CLASS_PREFIX = {
    "syntax": "Синтаксична помилка",
    "runtime": "Помилка під час виконання",
    "logic": "Логічна помилка",
}

_SYNTAX_FAMILY = ("SyntaxError", "IndentationError", "TabError")


@dataclass(frozen=True)
class TestResult:
    __test__ = False  # не тестовий клас для pytest
    ok: bool
    output: str
    error: str
    timeout: bool


@dataclass(frozen=True)
class Submission:
    task_id: int
    concept_id: str | None
    code: str
    results: tuple[TestResult, ...]
    expected: tuple[str, ...]          # приховані очікувані виводи (лише на сервері)
    visible: tuple[bool, ...]
    stdins: tuple[str, ...] = ()       # вхідні дані тестів (для M-BOUND-01; у доказах не зберігаються)


@dataclass(frozen=True)
class ParsedCode:
    tree: ast.AST | None
    error_type: str | None             # SyntaxError | IndentationError | TabError | ValueError | RecursionError | MemoryError | too_long
    lineno: int | None
    offset: int | None
    msg: str | None
    lines: tuple[str, ...]


@dataclass(frozen=True)
class Diagnosis:
    rule_id: str
    error_class: str
    priority: int
    evidence: Mapping[str, object]
    sources: tuple[str, ...]
    test_index: int | None

    def to_dict(self) -> dict:
        return {
            "rule_id": self.rule_id,
            "error_class": self.error_class,
            "priority": self.priority,
            "evidence": dict(self.evidence),
            "sources": list(self.sources),
            "test_index": self.test_index,
        }


Detector = Callable[[Submission, ParsedCode], "dict | None"]


# ---------- Розбір і порівняння виводу ----------

def normalize_output(text: str | None) -> str:
    """Порівнюємо вивід без зайвих пробілів у кінці рядків (= колишній app.normalize)."""
    return "\n".join(line.rstrip() for line in (text or "").strip().splitlines())


def parse_code(code: str | None, max_len: int = MAX_CODE) -> ParsedCode:
    """Лише ast.parse — код ніколи не виконується. Будь-яка помилка розбору повертається, а не кидається."""
    code = code or ""
    lines = tuple(code.splitlines())
    if len(code) > max_len:
        return ParsedCode(None, "too_long", None, None, None, lines)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")  # SyntaxWarning (напр., "\d") учню не потрібні
            tree = ast.parse(code)
    except SyntaxError as e:  # разом з IndentationError і TabError
        return ParsedCode(None, type(e).__name__, e.lineno, e.offset, e.msg, lines)
    except Exception as e:  # ValueError, RecursionError, MemoryError: надто складний або дивний код
        return ParsedCode(None, type(e).__name__, None, None, str(e)[:200], lines)
    return ParsedCode(tree, None, None, None, None, lines)


_NUMBER = re.compile(r"^[+-]?(?:\d+(?:[.,]\d*)?|[.,]\d+)$")


def _same_number(a: str, b: str) -> bool:
    if not (_NUMBER.match(a) and _NUMBER.match(b)):
        return False
    return math.isclose(float(a.replace(",", ".")), float(b.replace(",", ".")), rel_tol=1e-9, abs_tol=1e-12)


def _first_diff(a: list[str], b: list[str]) -> int:
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return i + 1
    return min(len(a), len(b)) + 1


def classify_output_diff(actual: str, expected: str) -> tuple[str, int]:
    """(клас відмінності, перший відмінний рядок, від 1). Для однакових виводів — ("equal", 0).

    Порядок перевірок: whitespace → case_only → number_format → missing_lines → extra_lines → different.
    """
    a, e = normalize_output(actual), normalize_output(expected)
    if a == e:
        return "equal", 0
    al, el = a.splitlines(), e.splitlines()
    line = _first_diff(al, el)
    if "".join(a.split()) == "".join(e.split()):
        return "whitespace", line
    if a.casefold() == e.casefold():
        return "case_only", line
    if len(al) == len(el) and all(
        len(x.split()) == len(y.split())
        and all(p == q or _same_number(p, q) for p, q in zip(x.split(), y.split()))
        for x, y in zip(al, el)
    ):
        return "number_format", line
    if len(al) < len(el) and el[:len(al)] == al:
        return "missing_lines", len(al) + 1
    if len(al) > len(el) and al[:len(el)] == el:
        return "extra_lines", len(el) + 1
    return "different", line


def _test_passed(r: TestResult, expected: str) -> bool:
    if not r.ok or r.timeout:
        return False
    return not expected or normalize_output(r.output) == normalize_output(expected)


def is_passed(sub: Submission) -> bool:
    """Перевірку пройдено, якщо є результати і кожен тест пройдено (порожній expected = «без помилки»)."""
    if not sub.results or len(sub.results) != len(sub.expected):
        return False
    return all(_test_passed(r, e) for r, e in zip(sub.results, sub.expected))


# ---------- Допоміжне для детекторів ----------

def _source_line(parsed: ParsedCode, lineno: int | None) -> str:
    if lineno and 1 <= lineno <= len(parsed.lines):
        return parsed.lines[lineno - 1]
    return ""


def _line_or_none(lineno: int | None, parsed: ParsedCode) -> int | None:
    return lineno if lineno and 1 <= lineno <= max(1, len(parsed.lines)) else None


_FRAME = re.compile(r'File "([^"]*)", line (\d+)')
_ANY_LINE = re.compile(r"\bline (\d+)")
_EXC_LINE = re.compile(r"^(\w+(?:Error|Exception))(?::\s?(.*))?$", re.MULTILINE)


def _error_line(error: str, parsed: ParsedCode) -> int | None:
    """Рядок з traceback: останній кадр коду учня («<exec>» у Pyodide), інакше останній «line N»."""
    frames = _FRAME.findall(error or "")
    own = [int(n) for name, n in frames if name.startswith("<")]
    if own:
        return _line_or_none(own[-1], parsed)
    nums = _ANY_LINE.findall(error or "")
    return _line_or_none(int(nums[-1]), parsed) if nums else None


def _error_text(r: TestResult) -> str:
    return r.error or r.output or ""


def _exception_type(r: TestResult) -> str | None:
    found = _EXC_LINE.findall(_error_text(r))
    return found[-1][0] if found else None


def _syntax_failure(parsed: ParsedCode) -> bool:
    return parsed.error_type in _SYNTAX_FAMILY


# ---------- Детектори (xai-design §6.3) ----------
# Джерела правил — лише в каталозі змісту (поле sources; перевірені ключі, таблиця D-RS у docs/state/lit-novice.md):
# M-ASSIGN-01: radakovic2024, altadmri2015, qian2017
# M-IND-01: kohn2019 (becker2019 — лише настанови до тексту повідомлень; denny2012 — Java, без відступів)
# M-SYN-01: kohn2019, altadmri2015, radakovic2024, denny2012 (Denny, Luxton-Reilly, Tempero, 2012)
# M-NAME-01: kohn2019, denny2012 (altadmri2015 НЕ є джерелом: у його переліку немає невизначеного імені)
# M-RANGE-01: ettles2018, radakovic2024, qian2017; семантика range у Python — інтерпретація автора
# M-RUN-01: keuning2018 (клас), kohn2019 (NameError/TypeError), ettles2018 (IndexError); решта типів і таймаут —
#   проєктне припущення
# M-OUT-01: keuning2018, ettles2018; класи diff_class — проєктні категорії
# Тематичні правила (WP5b) — див. нижче; правило без прямого джерела має в каталозі design_assumption.

_ASSIGN_IN_CONDITION = re.compile(r"^\s*(if|elif|while)\b[^#]*[^=!<>]=[^=]")


def detect_assign_in_condition(sub: Submission, parsed: ParsedCode) -> dict | None:
    """M-ASSIGN-01: одинарне «=» в умові if/elif/while.

    Крім шаблону рядка, вимагаємо підказку самого Python («'=='» у повідомленні): інакше «=»
    іменованого аргументу в рядку з іншою помилкою дало б хибну конкретну підказку.
    """
    if parsed.error_type != "SyntaxError" or "'=='" not in (parsed.msg or ""):
        return None
    src = _source_line(parsed, parsed.lineno)
    if not _ASSIGN_IN_CONDITION.match(src):
        return None
    return {"line": parsed.lineno, "source_line": src, "message": parsed.msg}


def detect_indentation(sub: Submission, parsed: ParsedCode) -> dict | None:
    """M-IND-01: IndentationError / TabError."""
    if parsed.error_type not in ("IndentationError", "TabError"):
        return None
    msg = parsed.msg or ""
    if parsed.error_type == "TabError":
        kind = "tab_mix"
    elif "expected an indented block" in msg:
        kind = "expected_indent"
    elif "unexpected indent" in msg:
        kind = "unexpected_indent"
    elif "unindent does not match" in msg:
        kind = "unindent_mismatch"
    else:
        kind = "other"  # невідоме повідомлення -> загальна підказка, ніколи не хибна конкретна
    return {"line": parsed.lineno, "kind": kind, "message": msg}


_SYN_HINT_KEYS = (
    ("expected ':'", "missing_colon"),
    ("was never closed", "unclosed_bracket"),
    ("unterminated string literal", "unclosed_quote"),
)


def detect_other_syntax(sub: Submission, parsed: ParsedCode) -> dict | None:
    """M-SYN-01: будь-яка SyntaxError, крім відступів (може йти разом з M-ASSIGN-01)."""
    if parsed.error_type != "SyntaxError":
        return None
    msg = parsed.msg or ""
    hint_key = next((key for pattern, key in _SYN_HINT_KEYS if pattern in msg), "generic")
    return {"line": parsed.lineno, "offset": parsed.offset, "message": msg,
            "source_line": _source_line(parsed, parsed.lineno), "hint_key": hint_key}


_NAME_ERROR = re.compile(r"NameError: name '([^']+)' is not defined")
COMMON_BUILTINS = ("print", "input", "range", "len", "int", "str", "float", "list")


def _bound_names(tree: ast.AST | None) -> set[str]:
    names: set[str] = set()
    if tree is None:
        return names
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            names.add(node.id)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.arg):
            names.add(node.arg)
        elif isinstance(node, ast.alias):
            names.add((node.asname or node.name).split(".")[0])
    return names


def detect_name_error(sub: Submission, parsed: ParsedCode) -> dict | None:
    """M-NAME-01: NameError — схоже ім’я або текст без лапок."""
    if _syntax_failure(parsed):
        return None
    for i, r in enumerate(sub.results):
        if r.ok:
            continue
        m = _NAME_ERROR.search(_error_text(r))
        if not m:
            continue
        name = m.group(1)
        candidates = sorted((_bound_names(parsed.tree) | set(COMMON_BUILTINS)) - {name})
        close = difflib.get_close_matches(name, candidates, n=1, cutoff=0.8)
        return {"test_index": i, "name": name, "line": _error_line(_error_text(r), parsed),
                "close_match": close[0] if close else None,
                "looks_like_text": any(ch.isalpha() and not ch.isascii() for ch in name)}
    return None


def _range_calls(parsed: ParsedCode, code: str) -> list[dict]:
    calls = []
    for node in ast.walk(parsed.tree):
        it = getattr(node, "iter", None)
        if (isinstance(node, (ast.For, ast.AsyncFor)) and isinstance(it, ast.Call)
                and isinstance(it.func, ast.Name) and it.func.id == "range"):
            calls.append({"line": it.lineno, "segment": ast.get_source_segment(code, it) or "range(...)"})
    return sorted(calls, key=lambda c: c["line"])


def _off_by_one(actual: str, expected: str) -> str | None:
    al, el = normalize_output(actual).splitlines(), normalize_output(expected).splitlines()
    if len(al) == len(el) - 1:
        if al == el[:-1]:
            return "missing_last"
        if al == el[1:]:
            return "missing_first"
    if len(al) == len(el) + 1:
        if al[:-1] == el:
            return "extra_last"
        if al[1:] == el:
            return "extra_first"
    return None


def detect_range_bounds(sub: Submission, parsed: ParsedCode) -> dict | None:
    """M-RANGE-01: цикл for … in range(...) виконався на один раз менше/більше."""
    if parsed.tree is None:
        return None
    calls = _range_calls(parsed, sub.code)
    if not calls:
        return None
    for i, (r, exp) in enumerate(zip(sub.results, sub.expected)):
        if not exp or _test_passed(r, exp) or not r.ok or r.timeout:
            continue
        kind = _off_by_one(r.output, exp)
        if kind:
            return {"test_index": i, "kind": kind, "line": calls[0]["line"], "range_calls": calls}
    return None


def detect_runtime(sub: Submission, parsed: ParsedCode) -> dict | None:
    """M-RUN-01 (загальний): запуск завершився помилкою або перевищив час."""
    if _syntax_failure(parsed):
        return None
    for i, r in enumerate(sub.results):
        if r.timeout:
            return {"test_index": i, "exception": None, "line": None, "timeout": True}
        if not r.ok:
            exc = _exception_type(r)
            if exc in _SYNTAX_FAMILY:
                return None  # синтаксична помилка, про яку повідомив браузер, — не помилка виконання
            return {"test_index": i, "exception": exc,
                    "line": _error_line(_error_text(r), parsed), "timeout": False}
    return None


def detect_output_mismatch(sub: Submission, parsed: ParsedCode) -> dict | None:
    """M-OUT-01 (загальний): програма відпрацювала, але вивід інший. Очікуваний текст у доказах не зберігається."""
    if _syntax_failure(parsed):
        return None
    for i, (r, exp) in enumerate(zip(sub.results, sub.expected)):
        if not r.ok or r.timeout or not exp or _test_passed(r, exp):
            continue
        cls, line = classify_output_diff(r.output, exp)
        visible = bool(sub.visible[i]) if i < len(sub.visible) else False
        return {"test_index": i, "visible": visible, "diff_class": cls, "line": line}
    return None


# ---------- Тематичні детектори (WP5b; теми D18: розгалуження, повторення, списки) ----------
# Джерела кожного правила — у каталозі змісту (поле sources) і в рядках D-RS (docs/state/lit-novice.md);
# де прямого джерела немає, каталог позначає правило полем design_assumption (проєктне припущення).

def _wrong_output_tests(sub: Submission):
    """(i, результат, очікуваний) для тестів, де програма відпрацювала без помилки, але вивід інший."""
    for i, (r, exp) in enumerate(zip(sub.results, sub.expected)):
        if r.ok and not r.timeout and exp and not _test_passed(r, exp):
            yield i, r, exp


def _visible(sub: Submission, i: int) -> bool:
    return bool(sub.visible[i]) if i < len(sub.visible) else False


def _statement_lists(tree: ast.AST):
    """Усі списки операторів (тіла модуля, циклів, гілок тощо) — для пошуку сусідніх операторів."""
    for node in ast.walk(tree):
        for field in ("body", "orelse", "finalbody"):
            stmts = getattr(node, field, None)
            if isinstance(stmts, list) and stmts and isinstance(stmts[0], ast.stmt):
                yield stmts


def _load_names(node: ast.AST) -> set[str]:
    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}


def detect_if_instead_of_elif(sub: Submission, parsed: ParsedCode) -> dict | None:
    """M-ELIF-01: два сусідні if (перший без else) перевіряють ту саму змінну, і вивід має зайві рядки.

    Шаблон if-if-else замість if-elif-else (ettles2018#8). Окремі if часто правильні, тому правило спрацьовує
    лише тоді, коли програма вивела БІЛЬШЕ рядків, ніж потрібно (спрацювали обидві гілки), — kohn2019#14–15:
    хибна конкретна підказка шкодить.
    """
    if parsed.tree is None:
        return None
    pairs = []
    for stmts in _statement_lists(parsed.tree):
        for a, b in zip(stmts, stmts[1:]):
            if isinstance(a, ast.If) and isinstance(b, ast.If) and not a.orelse:
                shared = _load_names(a.test) & _load_names(b.test)
                if shared:
                    pairs.append((a.lineno, b.lineno, sorted(shared)))
    if not pairs:
        return None
    for i, r, exp in _wrong_output_tests(sub):
        if len(normalize_output(r.output).splitlines()) > len(normalize_output(exp).splitlines()):
            first, second, names = sorted(pairs)[0]
            return {"test_index": i, "visible": _visible(sub, i), "lines": [first, second], "line": second,
                    "names": names}
    return None


_ORDER_OPS = {ast.Lt: "<", ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">="}
_ALT_OP = {"<": "<=", "<=": "<", ">": ">=", ">=": ">"}
_FLIP_OP = {"<": ">", "<=": ">=", ">": "<", ">=": "<="}


def _number(node: ast.AST):
    """Числова стала з коду (зокрема від’ємна), інакше None. Нічого не виконує: лише вузли Constant/UnaryOp."""
    sign = 1
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        sign = -1 if isinstance(node.op, ast.USub) else 1
        node = node.operand
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return sign * node.value
    return None


def _boundary_comparisons(parsed: ParsedCode, code: str) -> list[dict]:
    """Порівняння «змінна op стала» в умовах if/elif/while (op ∈ <, <=, >, >=), op записано зі змінною зліва."""
    found = []
    for node in ast.walk(parsed.tree):
        if not isinstance(node, (ast.If, ast.While)):
            continue
        for cmp in ast.walk(node.test):
            if not (isinstance(cmp, ast.Compare) and len(cmp.ops) == 1 and type(cmp.ops[0]) in _ORDER_OPS):
                continue
            op = _ORDER_OPS[type(cmp.ops[0])]
            left, right = cmp.left, cmp.comparators[0]
            if _number(right) is not None and _number(left) is None:
                const_node, shown = right, op
            elif _number(left) is not None and _number(right) is None:
                const_node, shown = left, op          # «10 >= i»: оператор показуємо так, як його написав учень
            else:
                continue
            found.append({"line": cmp.lineno, "op": shown, "value": _number(const_node),
                          "constant": ast.get_source_segment(code, const_node) or str(_number(const_node))})
    return sorted(found, key=lambda c: c["line"])


def _input_numbers(stdin: str) -> list[float]:
    numbers = []
    for token in (stdin or "").split():
        try:
            numbers.append(float(token.replace(",", ".")))
        except ValueError:
            continue
    return numbers


def detect_boundary(sub: Submission, parsed: ParsedCode) -> dict | None:
    """M-BOUND-01: тест із вхідним числом, що дорівнює сталій у порівнянні умови, дає неправильний вивід.

    Тобто програма помиляється саме на межовому значенні (qian2017#9, radakovic2024#7). Вибір між «>» і «>=» —
    операціоналізація автора (design_assumption у каталозі). Вхідні дані тесту в доказах не зберігаються.
    """
    if parsed.tree is None:
        return None
    comparisons = _boundary_comparisons(parsed, sub.code)
    if not comparisons:
        return None
    for i, r, exp in _wrong_output_tests(sub):
        values = _input_numbers(sub.stdins[i] if i < len(sub.stdins) else "")
        for c in comparisons:
            if any(math.isclose(v, c["value"], rel_tol=0, abs_tol=1e-12) for v in values):
                return {"test_index": i, "visible": _visible(sub, i), "line": c["line"], "op": c["op"],
                        "alt": _ALT_OP[c["op"]], "constant": c["constant"]}
    return None


_LOOPS = (ast.For, ast.AsyncFor, ast.While)


def _loop_body(loop: ast.AST):
    """Оператори тіла циклу разом із вкладеними гілками (if/try/with), але БЕЗ вкладених циклів і функцій."""
    stack = list(loop.body)
    while stack:
        node = stack.pop(0)
        yield node
        if isinstance(node, _LOOPS + (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        for field in ("body", "orelse", "finalbody", "handlers"):
            stack.extend(x for x in getattr(node, field, None) or () if isinstance(x, (ast.stmt, ast.excepthandler)))


def _updated_names(stmts) -> dict[str, int]:
    """Імена, які оператори накопичують: «x += …» або «x = … x …»; значення — рядок першого такого оновлення."""
    names: dict[str, int] = {}
    for st in stmts:
        if isinstance(st, ast.AugAssign) and isinstance(st.target, ast.Name):
            names.setdefault(st.target.id, st.lineno)
        elif (isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name)
              and st.targets[0].id in _load_names(st.value)):
            names.setdefault(st.targets[0].id, st.lineno)
    return names


def _is_print(node: ast.AST) -> bool:
    return isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "print"


def detect_print_in_loop(sub: Submission, parsed: ParsedCode) -> dict | None:
    """M-LOOPOUT-01: print накопиченої змінної стоїть у тілі циклу; вивід довший за очікуваний і закінчується ним.

    Учень не розрізняє, які рядки повторюються в циклі (qian2017#8; пор. swidan2018#4).
    """
    if parsed.tree is None:
        return None
    prints = []
    for loop in ast.walk(parsed.tree):
        if not isinstance(loop, _LOOPS):
            continue
        body = list(_loop_body(loop))
        updated = _updated_names(body)
        for st in body:
            if isinstance(st, ast.Expr) and _is_print(st.value):
                hit = sorted(set().union(*(_load_names(a) for a in st.value.args)) & set(updated)) \
                    if st.value.args else []
                if hit:
                    prints.append((st.lineno, hit[0]))
    if not prints:
        return None
    for i, r, exp in _wrong_output_tests(sub):
        al, el = normalize_output(r.output).splitlines(), normalize_output(exp).splitlines()
        if len(al) > len(el) and al[len(al) - len(el):] == el:
            line, name = sorted(prints)[0]
            return {"test_index": i, "visible": _visible(sub, i), "line": line, "name": name}
    return None


def detect_accumulator_reset(sub: Submission, parsed: ParsedCode) -> dict | None:
    """M-ACC-01: у тілі циклу змінній присвоюється стала, а далі в тому самому циклі вона накопичується.

    Обнулення в зовнішньому циклі для ВКЛАДЕНОГО циклу — правильний шаблон, тому вкладені цикли не враховуються.
    Прямого джерела немає (design_assumption у каталозі).
    """
    if parsed.tree is None or not any(True for _ in _wrong_output_tests(sub)):
        return None
    found = []
    for loop in ast.walk(parsed.tree):
        if not isinstance(loop, _LOOPS):
            continue
        body = list(_loop_body(loop))
        updated = _updated_names(body)
        for st in body:
            if (isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name)
                    and (_number(st.value) is not None or (isinstance(st.value, ast.Constant)
                                                           and isinstance(st.value.value, str)))):
                name = st.targets[0].id
                if name in updated and updated[name] > st.lineno:
                    found.append((st.lineno, name, loop.lineno))
    if not found:
        return None
    i = next(i for i, _, _ in _wrong_output_tests(sub))
    line, name, loop_line = sorted(found)[0]
    return {"test_index": i, "line": line, "name": name, "loop_line": loop_line}


def _first_failed(sub: Submission) -> int | None:
    return next((i for i, (r, e) in enumerate(zip(sub.results, sub.expected)) if not _test_passed(r, e)), None)


def _dict_names(tree: ast.AST) -> set[str]:
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and (isinstance(node.value, (ast.Dict, ast.DictComp)) or (
                isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Name)
                and node.value.func.id == "dict")):
            names |= {t.id for t in node.targets if isinstance(t, ast.Name)}
    return names


def detect_value_as_index(sub: Submission, parsed: ParsedCode) -> dict | None:
    """M-IDXVAL-01: «for x in a:» і в тілі «a[x]» — значення елемента вжито як його номер (duboulay1986#7–8)."""
    if parsed.tree is None or _syntax_failure(parsed):
        return None
    dicts = _dict_names(parsed.tree)
    hits = []
    for loop in ast.walk(parsed.tree):
        if not (isinstance(loop, (ast.For, ast.AsyncFor)) and isinstance(loop.target, ast.Name)
                and isinstance(loop.iter, ast.Name) and loop.iter.id not in dicts):
            continue
        var, seq = loop.target.id, loop.iter.id
        for node in ast.walk(loop):
            if (isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name) and node.value.id == seq
                    and isinstance(node.slice, ast.Name) and node.slice.id == var):
                hits.append((node.lineno, var, seq))
    if not hits:
        return None
    i = _first_failed(sub)
    if i is None:
        return None
    line, var, seq = sorted(hits)[0]
    return {"test_index": i, "line": line, "var": var, "seq": seq}


def _is_len_call(node: ast.AST) -> bool:
    return isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "len"


def _len_bound_shapes(tree: ast.AST) -> list[tuple[int, str]]:
    """Шаблони межі «на один за довжину»: range(len(a) + 1), «<= len(a)» в умові, a[len(a)]."""
    shapes = []
    for node in ast.walk(tree):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "range"
                and node.args):
            stop = node.args[-1] if len(node.args) <= 2 else node.args[1]
            if (isinstance(stop, ast.BinOp) and isinstance(stop.op, ast.Add) and _is_len_call(stop.left)
                    and _number(stop.right) is not None and _number(stop.right) >= 1):
                shapes.append((node.lineno, "range_len_plus_one"))
        elif (isinstance(node, ast.Compare) and len(node.ops) == 1 and isinstance(node.ops[0], ast.LtE)
              and _is_len_call(node.comparators[0])):
            shapes.append((node.lineno, "le_len"))
        elif isinstance(node, ast.Subscript) and _is_len_call(node.slice):
            shapes.append((node.lineno, "subscript_len"))
    return sorted(shapes)


def detect_index_out_of_range(sub: Submission, parsed: ParsedCode) -> dict | None:
    """M-INDEX-01: IndexError, а в коді є межа «на один за довжину» (ettles2018#7, #10: ≤ замість <, номери з 0).

    Без такого шаблону IndexError лишається загальному M-RUN-01 (правило не дублює його без нових доказів).
    """
    if parsed.tree is None or _syntax_failure(parsed):
        return None
    shapes = _len_bound_shapes(parsed.tree)
    if not shapes:
        return None
    for i, r in enumerate(sub.results):
        if not r.ok and not r.timeout and _exception_type(r) == "IndexError":
            shape_line, shape = shapes[0]
            return {"test_index": i, "line": _error_line(_error_text(r), parsed), "shape": shape,
                    "shape_line": shape_line}
    return None


DETECTORS: dict[str, Detector] = {
    "M-ASSIGN-01": detect_assign_in_condition,
    "M-IND-01": detect_indentation,
    "M-SYN-01": detect_other_syntax,
    "M-NAME-01": detect_name_error,
    "M-RANGE-01": detect_range_bounds,
    "M-RUN-01": detect_runtime,
    "M-OUT-01": detect_output_mismatch,
    "M-ELIF-01": detect_if_instead_of_elif,
    "M-BOUND-01": detect_boundary,
    "M-LOOPOUT-01": detect_print_in_loop,
    "M-ACC-01": detect_accumulator_reset,
    "M-IDXVAL-01": detect_value_as_index,
    "M-INDEX-01": detect_index_out_of_range,
}


def diagnose(sub: Submission, catalogue: Mapping[str, Mapping[str, object]]) -> list[Diagnosis]:
    """Усі діагнози, відсортовані за (пріоритет, rule_id). Пройдена перевірка — порожній список."""
    if is_passed(sub):
        return []
    parsed = parse_code(sub.code)
    found = []
    for rule_id in sorted(catalogue):
        detector = DETECTORS.get(rule_id)
        entry = catalogue[rule_id]
        concepts = entry.get("concepts") or ()
        if detector is None or (concepts and sub.concept_id not in concepts):
            continue
        try:
            evidence = detector(sub, parsed)
        except Exception:  # дефект одного детектора не ламає перевірку
            evidence = None
        if evidence is None:
            continue
        found.append(Diagnosis(
            rule_id=rule_id,
            error_class=str(entry.get("error_class", "")),
            priority=int(entry.get("priority", 0)),
            evidence=dict(evidence),
            sources=tuple(entry.get("sources") or ()),
            test_index=evidence.get("test_index"),
        ))
    return sorted(found, key=lambda d: (d.priority, d.rule_id))


# ---------- Тексти для учня (запис -> текст) ----------

IND_HINTS = {
    "expected_indent": "після рядка з двокрапкою потрібен відступ",
    "unexpected_indent": "зайвий відступ",
    "unindent_mismatch": "відступ не збігається з попередніми рядками",
    "tab_mix": "змішано табуляцію й пробіли",
    "other": "перевір відступи",
}
SYN_HINTS = {
    "missing_colon": "бракує двокрапки «:» у кінці рядка",
    "unclosed_bracket": "не закрито дужку",
    "unclosed_quote": "не закрито лапки",
    "generic": "Python не може прочитати цей рядок",
}
RUN_HINTS = {
    "ZeroDivisionError": "ділення на нуль",
    "TypeError": "дія з даними несумісних типів",
    "ValueError": "некоректне значення",
    "IndexError": "звернення за межі списку",
    "EOFError": "програма чекає на введення, якого немає",
}
RUN_GENERIC_HINT = "програма зупинилася з помилкою"
TIMEOUT_HINT = "програма працювала понад 5 секунд — можливо, цикл не зупиняється"
OUT_HINTS = {
    "case_only": "відрізняються великі й малі літери",
    "whitespace": "відрізняються пробіли",
    "number_format": "число записано в іншому форматі",
    "missing_lines": "бракує рядків у кінці",
    "extra_lines": "є зайві рядки",
    "different": "текст відрізняється",
}


def _at_line(prefix: str, line: object) -> str:
    return f"{prefix} в рядку {line}" if line else prefix


def student_text(diag: Diagnosis | Mapping[str, object]) -> str:
    """Короткий текст для учня; починається з класу помилки (9 ІФО 2.2.2-2). Очікуваний вивід не показується."""
    d = diag.to_dict() if isinstance(diag, Diagnosis) else diag
    rule_id = d.get("rule_id")
    ev = d.get("evidence") or {}
    prefix = CLASS_PREFIX.get(str(d.get("error_class")), "Помилка")
    line = ev.get("line")
    if rule_id == "M-ASSIGN-01":
        return f"{_at_line(prefix, line)}: в умові стоїть «=», а для порівняння потрібно «==»."
    if rule_id == "M-IND-01":
        return f"{_at_line(prefix, line)}: {IND_HINTS.get(ev.get('kind'), IND_HINTS['other'])}."
    if rule_id == "M-SYN-01":
        return f"{_at_line(prefix, line)}: {SYN_HINTS.get(ev.get('hint_key'), SYN_HINTS['generic'])}."
    if rule_id == "M-NAME-01":
        name = ev.get("name")
        if ev.get("close_match"):
            return f"{prefix}: ім’я «{name}» не визначене. Можливо, мало бути «{ev['close_match']}»?"
        if ev.get("looks_like_text"):
            return f"{prefix}: Python не знає імені «{name}». Якщо це текст, візьми його в лапки."
        return f"{prefix}: ім’я «{name}» не визначене — перевір написання або надай йому значення раніше."
    if rule_id == "M-RANGE-01":
        fewer = str(ev.get("kind", "")).startswith("missing")
        return (f"{prefix}: цикл виконався на один раз {'менше' if fewer else 'більше'}, ніж потрібно. "
                f"Перевір межі range у рядку {line}.")
    if rule_id == "M-RUN-01":
        if ev.get("timeout"):
            return f"{prefix}: {TIMEOUT_HINT}."
        return f"{_at_line(prefix, line)}: {RUN_HINTS.get(ev.get('exception'), RUN_GENERIC_HINT)}."
    if rule_id == "M-OUT-01":
        where = "вивід" if ev.get("visible") else "на одному з прихованих тестів вивід"
        hint = OUT_HINTS.get(ev.get("diff_class"), OUT_HINTS["different"])
        return f"{prefix}: {where} відрізняється від очікуваного з рядка {line} — {hint}."
    if rule_id == "M-ELIF-01":
        first, second = (list(ev.get("lines") or []) + [None, None])[:2]
        return (f"{prefix}: умови в рядках {first} і {second} перевіряються окремо, тому можуть спрацювати обидві. "
                "Якщо потрібна лише одна гілка, з’єднай їх через elif.")
    if rule_id == "M-BOUND-01":
        return (f"{prefix}: на межовому значенні умова в рядку {line} спрацьовує не так, як потрібно. "
                f"Перевір, що тут має бути: «{ev.get('op')}» чи «{ev.get('alt')}».")
    if rule_id == "M-LOOPOUT-01":
        return (f"{prefix}: виведення в рядку {line} стоїть усередині циклу, тому повторюється на кожному кроці. "
                "Якщо потрібен лише підсумок, виведи його після циклу.")
    if rule_id == "M-ACC-01":
        return (f"{prefix}: у рядку {line} змінна «{ev.get('name')}» щоразу отримує початкове значення всередині "
                "циклу, тож накопичення починається знову. Перенеси це присвоєння перед цикл.")
    if rule_id == "M-IDXVAL-01":
        var, seq = ev.get("var"), ev.get("seq")
        return (f"{_at_line(prefix, line)}: «{var}» — це вже елемент списку «{seq}», а не його номер. "
                f"Використай «{var}» напряму або перебирай номери через range(len({seq})).")
    if rule_id == "M-INDEX-01":
        return (f"{_at_line(prefix, line)}: номер елемента виходить за межі списку. "
                "Номери починаються з нуля, тож останній на одиницю менший за довжину.")
    return f"{prefix}."
