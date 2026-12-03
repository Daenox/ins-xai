"""Check 10: spelling with spylls (Hunspell in Python) and the TeXstudio Ukrainian dictionary.

Only Cyrillic words of the detexed source are checked (stubs, maths, code, \\cite/\\ref arguments removed);
all-capital tokens are abbreviations (check 9). Hyphenated compounds are checked part by part.
my_thesis/spell-whitelist.txt: one word per line, «# reason» comments; a trailing * makes a prefix entry.
"""
import re
from pathlib import Path

from .core import Finding, finalize, skip
from . import tex

DEFAULT_DICT = Path(r"D:\TeXstudio\dictionaries\uk_UK-Ukrainian")
CYR = "А-Яа-яІіЇїЄєҐґ"
WORD_RX = re.compile(rf"[{CYR}]+(?:[’'ʼ][{CYR}]+)*")
_DICTS = {}


def words_of(text):
    """[(word, line)] of Cyrillic words (two letters or more, not all capitals) in the detexed text."""
    plain = tex.detex(text)
    out = []
    for m in WORD_RX.finditer(plain):
        w = m.group(0)
        if len(w) < 2 or w.isupper():
            continue
        out.append((w, tex.line_no(plain, m.start())))
    return out


def load_dictionary(base):
    base = str(base)
    if base not in _DICTS:
        from spylls.hunspell import Dictionary
        _DICTS[base] = Dictionary.from_files(base)
    return _DICTS[base]


def load_whitelist(path):
    exact, prefixes = set(), []
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            w = line.split("#", 1)[0].strip().lower().replace("'", "’")
            if not w:
                continue
            if w.endswith("*"):
                prefixes.append(w[:-1])
            else:
                exact.add(w)
    return exact, prefixes


def known(d, word, cache):
    if word not in cache:
        variants = {word, word.replace("’", "'"), word.replace("'", "’").replace("ʼ", "’"),
                    word.replace("’", "ʼ")}
        cache[word] = any(d.lookup(v) for v in variants)
    return cache[word]


def check_spelling(ctx):
    cid, title = "C10", "Spelling"
    base = Path(ctx.spell_dict) if ctx.spell_dict else DEFAULT_DICT
    if not Path(str(base) + ".dic").exists() or not Path(str(base) + ".aff").exists():
        return skip(cid, title, f"dictionary not found: {base}.dic/.aff")
    try:
        d = load_dictionary(base)
    except ImportError:
        return skip(cid, title, "spylls is not installed (pip install spylls); dictionary not loaded")
    exact, prefixes = load_whitelist(ctx.thesis / "spell-whitelist.txt")
    cache, unknown = {}, {}
    for u in ctx.selected_units():
        for p in ctx.unit_files(u):
            if "generated" in p.parts:
                continue
            for w, line in words_of(ctx.text(p) or ""):
                low = w.lower().replace("'", "’").replace("ʼ", "’")
                if low in exact or any(low.startswith(x) for x in prefixes):
                    continue
                if not known(d, w, cache):
                    rec = unknown.setdefault(low, [ctx.rel(p), line, 0])
                    rec[2] += 1
    f = [Finding("expected", f"unknown word «{w}» ({n}×)", file, line)
         for w, (file, line, n) in sorted(unknown.items())]
    return finalize(cid, title, f, ctx.mode)
