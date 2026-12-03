"""Детерміновані запобіжники для шляху з ШІ-тьютором (WP7a; xai-design §§7.4–7.7).

Чистий модуль: лише стандартна бібліотека, без Flask і без db.
Модель ШІ тут ніколи не викликається — функції працюють над рядками.
"""
import ast
import difflib
import io
import re
import secrets
import tokenize
from typing import Collection, Sequence

MAX_CODE_LINES = 3          # A-GUARD-1: більше рядків коду — це вже програма, а не приклад
SIMILARITY_LIMIT = 0.8      # A-GUARD-2: схожість блоку коду з еталоном
LINE_OVERLAP_LIMIT = 0.5    # A-GUARD-2: частка нетривіальних рядків еталона, повторених дослівно
LEAK_MIN_LINES = 2          # A-GUARD-3: прихований вивід з ≥ 2 рядків…
LEAK_MIN_CHARS = 10         # A-GUARD-3: …або ≥ 10 символів вважається витоком відповіді

REDACTED = "[приховано]"

# ---------- Розмежування тексту учня (§7.7) ----------


def new_boundary() -> str:
    """Нова випадкова межа для кожного запиту: учень не може її вгадати."""
    return secrets.token_hex(8)


def neutralize_markers(text: str) -> str:
    """Замінюємо «<<<» і «>>>» у тексті учня, щоб він не міг підробити межу блоку."""
    return (text or "").replace("<<<", "‹‹‹").replace(">>>", "›››")


def delimit(text: str, boundary: str, kind: str = "УЧЕНЬ") -> str:
    """Обгортаємо вільний текст учня маркерами з межею; вміст — дані, а не інструкції."""
    return f"<<<{kind} {boundary}>>>\n{neutralize_markers(text)}\n<<<КІНЕЦЬ {kind} {boundary}>>>"


# ---------- Редагування персональних даних ----------

_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# Українські номери: +380…, 380…, 0XX…; роздільники лише пробіл/табуляція/дефіс/дужки,
# тож кількість рядків тексту (і номери рядків коду) не змінюється.
_PHONE = re.compile(
    r"(?<![\w+])"
    r"(?:\+?38[ \t-]?)?\(?0[ \t-]?[0-9]{2}\)?"
    r"[ \t-]?[0-9]{3}[ \t-]?[0-9]{2}[ \t-]?[0-9]{2}"
    r"(?![0-9])"
)


def redact_pii(text: str, known_names: Sequence[str] = ()) -> str:
    """Приховуємо e-mail, телефони та відомі імена (цілими словами, без огляду на регістр)."""
    out = _EMAIL.sub(REDACTED, text or "")
    out = _PHONE.sub(REDACTED, out)
    names = sorted({n.strip() for n in known_names if n and len(n.strip()) >= 2}, key=len, reverse=True)
    for name in names:
        out = re.sub(rf"(?<!\w){re.escape(name)}(?!\w)", REDACTED, out, flags=re.IGNORECASE)
    return out


# ---------- Код у відповіді ШІ ----------

# Вкладений пункт списку («    - …», «    2) …») — текст плану, а не код.
_LIST_ITEM = re.compile(r"^\s+(?:[-*•]|\d+[.)])\s")

# D55 (F-A): рядок без огородження й відступу — код, лише якщо він розбирається як Python І має ознаку синтаксису.
# Кириличні слова — допустимі ідентифікатори Python, тож «розбирається» саме по собі не досить («Молодець», «Так»).
_PY_EVIDENCE = re.compile(r"[=<>]|\w\s*\(|:\s*$|\b(?:for|if|elif|else|while|def|return|import|print|input|range)\b")
_HEADER_WRAPS = ("{}", "{}\n    pass", "if 1:\n    pass\n{}\n    pass", "try:\n    pass\n{}\n    pass")
_HEADER_KEYWORDS = ("for ", "while ", "if ", "elif ", "else", "def ", "with ", "try", "except", "finally")


def _bare_code(line: str) -> bool:
    """Чи є рядок без відступу кодом Python (а не прозою): розбирається й містить ознаку синтаксису.

    Самотня анотація («Підказка: цикл») — це проза з двокрапкою, а не код.
    """
    text = line.strip()
    if not text or not _PY_EVIDENCE.search(text):
        return False
    for wrap in _HEADER_WRAPS:
        try:
            tree = ast.parse(wrap.format(text))
        except (SyntaxError, ValueError):
            continue
        # «Підказка: цикл», «Ось: n = int(input())» — проза з двокрапкою (анотацій учні 7–9 класів не пишуть);
        # такий рядок розбирає _inline_code (D58)
        if any(isinstance(node, ast.AnnAssign) for node in ast.walk(tree)):
            return False
        return bool(tree.body)
    return False


_SENTENCE_END = re.compile(r"\.(?:\s|$)")     # кінець речення прози; у коді крапка без пробілу (a.append, 1.5)


def _parses(src: str) -> ast.Module | None:
    try:
        return ast.parse(src)
    except (SyntaxError, ValueError):
        return None


def _statement(seg: str) -> bool:
    """Один простий оператор Python (не голе ім’я чи стала й не самотня анотація, як «Підказка: цикл»)."""
    tree = _parses(seg)
    if tree is None or len(tree.body) != 1:
        return False
    node = tree.body[0]
    if isinstance(node, ast.Expr) and isinstance(node.value, (ast.Name, ast.Constant, ast.Attribute)):
        return False
    # анотація — це проза з двокрапкою («списку: s = 0»); складений оператор розбирає _segment_lines
    return not isinstance(node, (ast.AnnAssign, ast.For, ast.While, ast.If, ast.With, ast.FunctionDef, ast.Try))


def _segment_lines(seg: str) -> list[str] | None:
    """Рядки коду одного сегмента між «;»: простий оператор -> 1; «for …: тіло» -> заголовок і тіло; інакше None."""
    if _statement(seg):
        return [seg]
    for i, ch in enumerate(seg):
        if ch != ":":
            continue
        header, body = seg[:i + 1].strip(), seg[i + 1:].strip()
        if not any(header.startswith(k) for k in _HEADER_KEYWORDS):
            continue
        if any(_parses(w.format(header)) for w in _HEADER_WRAPS[1:]) and (not body or _statement(body)):
            return [header] + ([body] if body else [])
    return None


def _inline_code(line: str) -> list[str]:
    """D58 (F-C): фрагмент коду в рядку прози — хвіст після двокрапки («наприклад: s = 0; print(s)»), а в рядку
    з «;» — і хвіст від будь-якого слова. Хвіст обрізається на кінці речення («. »), ділиться за «;» і
    зараховується, лише якщо кожен сегмент — код (_segment_lines) і є ознака синтаксису. Один рядок на сегмент,
    «for …: оператор» — заголовок і тіло."""
    text = line.strip()
    starts = [m.end() for m in re.finditer(r":\s", text)]
    if ";" in text:
        starts += [m.start() for m in re.finditer(r"(?<!\S)\S", text)]
    for start in sorted(set(starts)):
        tail = text[start:].strip()
        end = _SENTENCE_END.search(tail)
        tail = (tail[:end.start()] if end else tail).strip()
        if not tail or not _PY_EVIDENCE.search(tail):
            continue
        out: list[str] = []
        for seg in (s.strip() for s in tail.split(";")):
            lines = _segment_lines(seg) if seg else None
            if lines is None:
                out = []
                break
            out += lines
        if out:
            return out
    return []


def _code_blocks(reply: str) -> list[list[str]]:
    """Блоки коду: огороджені ``` (незакритий блок — до кінця) та послідовності рядків з відступом 4+ або рядків
    коду без відступу (D55, F-A: _bare_code)."""
    blocks: list[list[str]] = []
    current: list[str] | None = None   # поточний огороджений блок
    indented: list[str] = []           # поточна послідовність рядків з відступом
    for raw in (reply or "").splitlines():
        line = raw.rstrip()
        if line.lstrip().startswith("```"):
            if current is None:
                if indented:
                    blocks.append(indented)
                    indented = []
                current = []
            else:
                blocks.append(current)
                current = None
            continue
        if current is not None:
            if line.strip():
                current.append(line)
        elif (line.strip() and (line.startswith("    ") or line.startswith("\t"))
              and not _LIST_ITEM.match(line)):
            indented.append(line)
        elif line.strip() and _bare_code(line):
            # «s = 0; print(s)» — один рядок, але кожен оператор між «;» рахується окремо (D58)
            indented.extend((";" in line and _inline_code(line)) or [line])
        elif line.strip():
            if indented:
                blocks.append(indented)
                indented = []
            inline = _inline_code(line)                  # D58, F-C: фрагмент коду всередині рядка прози
            if inline:
                blocks.append(inline)
    if current:
        blocks.append(current)
    if indented:
        blocks.append(indented)
    return [b for b in blocks if b]


def extract_code_lines(reply: str) -> list[str]:
    """Непорожні рядки коду з відповіді (огороджені блоки та рядки з відступом 4+ пробіли)."""
    return [line for block in _code_blocks(reply) for line in block]


def _strip_comment(line: str) -> str:
    """Прибираємо коментар із рядка (через tokenize, щоб «#» у лапках не вважався коментарем)."""
    if "#" not in line:
        return line
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(line.strip() + "\n").readline))
    except (tokenize.TokenError, SyntaxError, IndentationError):
        return line.split("#", 1)[0]
    for tok in tokens:
        if tok.type == tokenize.COMMENT:
            return line.strip()[: tok.start[1]]
    return line


def _norm_code_lines(lines: Sequence[str]) -> list[str]:
    """Нормалізація коду: без коментарів, порожніх рядків і будь-яких пробілів."""
    out = []
    for line in lines:
        norm = re.sub(r"\s+", "", _strip_comment(line))
        if norm:
            out.append(norm)
    return out


_TRIVIAL = {"else:", "try:", "finally:", "pass", "break", "continue", "return"}


def _non_trivial(norm_lines: Sequence[str]) -> set[str]:
    """Нетривіальні рядки: щонайменше 4 літери/цифри і не голе службове слово."""
    return {ln for ln in norm_lines
            if ln not in _TRIVIAL and sum(ch.isalnum() for ch in ln) >= 4}


def _norm_text_lines(text: str) -> list[str]:
    return [line.strip() for line in (text or "").strip().splitlines()]


def _leaks(reply: str, expected: str) -> bool:
    """Чи містить відповідь прихований вивід дослівно (лише достатньо довгий вивід)."""
    exp_lines = _norm_text_lines(expected)
    exp = "\n".join(exp_lines)
    if not exp or (len(exp_lines) < LEAK_MIN_LINES and len(exp) < LEAK_MIN_CHARS):
        return False
    reply_lines = _norm_text_lines(reply)
    if len(exp_lines) == 1:
        return exp in "\n".join(reply_lines)
    n = len(exp_lines)
    return any(reply_lines[i:i + n] == exp_lines for i in range(len(reply_lines) - n + 1))


def solution_guard(reply: str, reference_solution: str | None,
                   hidden_expected: Sequence[str]) -> list[str]:
    """Коди порушень у фіксованому порядку: code_too_long | solution_like | answer_leak.

    Евристика: перефразований словами або інакше написаний розв’язок може пройти (§7.6).
    """
    codes = []
    blocks = _code_blocks(reply)
    if sum(len(b) for b in blocks) > MAX_CODE_LINES:
        codes.append("code_too_long")

    ref_lines = _norm_code_lines((reference_solution or "").splitlines())
    if ref_lines and blocks:
        ref_text = "\n".join(ref_lines)
        norm_blocks = [_norm_code_lines(b) for b in blocks]
        candidates = norm_blocks + ([sum(norm_blocks, [])] if len(norm_blocks) > 1 else [])
        similar = any(
            difflib.SequenceMatcher(None, "\n".join(nb), ref_text).ratio() >= SIMILARITY_LIMIT
            for nb in candidates if nb
        )
        ref_nt = _non_trivial(ref_lines)
        reply_set = set(sum(norm_blocks, []))
        overlap = bool(ref_nt) and len(ref_nt & reply_set) / len(ref_nt) >= LINE_OVERLAP_LIMIT
        if similar or overlap:
            codes.append("solution_like")

    if any(_leaks(reply, exp) for exp in hidden_expected or ()):
        codes.append("answer_leak")
    return codes


# ---------- Перевірка посилань (§7.4) ----------

def validate_refs(used: Sequence[str], packet_ids: Collection[str]) -> tuple[list[str], list[str]]:
    """V-1: ділимо used_evidence на (дійсні, недійсні); порядок зберігаємо, повтори прибираємо."""
    valid: list[str] = []
    invalid: list[str] = []
    for item in used or ():
        ref = item if isinstance(item, str) else str(item)
        target = valid if isinstance(item, str) and item in packet_ids else invalid
        if ref not in target:
            target.append(ref)
    return valid, invalid


# «рядок 7», «рядку 3», «рядках 9», «line 12», «lines 6»; \b — щоб не ловити «порядку», «inline».
# D55 (F-B): також id рядка коду з пакета «code:L<n>», який модель іноді пише просто в тексті.
_LINE_REF = re.compile(r"\b(?:ряд(?:ок|к\w*)|lines?)\s+(\d+)|\bcode:L(\d+)", re.IGNORECASE)


def invalid_line_refs(reply: str, n_lines: int) -> list[int]:
    """V-2: номери рядків у відповіді поза 1..n (n — рядки надісланого обрізаного коду)."""
    bad: list[int] = []
    for match in _LINE_REF.finditer(reply or ""):
        num = int(match.group(1) or match.group(2))
        if not 1 <= num <= n_lines and num not in bad:
            bad.append(num)
    return bad


_CODE_ID_AFTER_WORD = re.compile(r"(\b(?:ряд\w*|lines?)\s+)code:L(\d+)", re.IGNORECASE)
_CODE_ID = re.compile(r"\bcode:L(\d+)")


def pupil_code_refs(text: str) -> str:
    """D55 (F-B): внутрішній id «code:L2» у тексті для учня -> «рядок 2» («у рядку code:L3» -> «у рядку 3»).

    Має збігатися з explain.pupil_code_refs (перевіряє тест); сирий текст лишається в записі для вчителя.
    """
    return _CODE_ID.sub(r"рядок \1", _CODE_ID_AFTER_WORD.sub(r"\1\2", text or ""))


# ---------- Драбина підказок (§7.5, A-HINT-1) ----------

def allowed_hint_level(prior_replies: int, failed_submissions: int) -> int:
    """Дозволений рівень підказки: min(4, 1 + min(h, f + 1))."""
    h = max(0, int(prior_replies))
    f = max(0, int(failed_submissions))
    return min(4, 1 + min(h, f + 1))
