"""Shared helpers for the literature tooling: HTTP with a generic User-Agent, hashing, transliteration, citekeys."""
import hashlib
import html
import unicodedata
import re
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[2]
USER_AGENT = "kharchenko-thesis-tools/0.1"
SOURCES_DIR = ROOT / "materials" / "sources"


def http_get(url, params=None, retries=3, timeout=60, stream=False):
    """GET with a generic User-Agent (no e-mail, no mailto) and simple retry on 429/5xx."""
    last = None
    for attempt in range(retries):
        resp = requests.get(url, params=params, timeout=timeout, stream=stream,
                            headers={"User-Agent": USER_AGENT}, allow_redirects=True)
        if resp.status_code in (429, 500, 502, 503, 504):
            last = resp
            time.sleep(2 * (attempt + 1))
            continue
        return resp
    return last


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# --- text cleaning ---------------------------------------------------------------------------
def clean_text(text):
    """Crossref/OpenAlex strings: unescape HTML entities, drop tags, collapse whitespace."""
    if not text:
        return ""
    text = re.sub(r"<[^>]+>", "", html.unescape(str(text)))
    return re.sub(r"\s+", " ", text).strip()


# --- transliteration (Постанова КМУ № 55 від 27.01.2010) ------------------------------------
_UK_PLAIN = {
    "а": "a", "б": "b", "в": "v", "г": "h", "ґ": "g", "д": "d", "е": "e", "ж": "zh", "з": "z",
    "и": "y", "і": "i", "к": "k", "л": "l", "м": "m", "н": "n", "о": "o", "п": "p", "р": "r",
    "с": "s", "т": "t", "у": "u", "ф": "f", "х": "kh", "ц": "ts", "ч": "ch", "ш": "sh",
    "щ": "shch", "ь": "", "'": "", "’": "", "ʼ": "", "`": "",
}
# letter: (word-initial, elsewhere)
_UK_POSITIONAL = {"є": ("ye", "ie"), "ї": ("yi", "i"), "й": ("y", "i"), "ю": ("yu", "iu"), "я": ("ya", "ia")}


def translit_uk(text):
    """Ukrainian -> Latin by the official 2010 table (lowercase result)."""
    text = text.lower()
    out = []
    initial = True
    i = 0
    while i < len(text):
        ch = text[i]
        if ch == "з" and text[i + 1:i + 2] == "г":  # зг -> zgh
            out.append("zgh")
            i += 2
            initial = False
            continue
        if ch in _UK_POSITIONAL:
            out.append(_UK_POSITIONAL[ch][0 if initial else 1])
        elif ch in _UK_PLAIN:
            out.append(_UK_PLAIN[ch])
        else:
            out.append(ch)
        initial = not ch.isalpha() and ch not in "'’ʼ`"
        i += 1
    return "".join(out)


def ascii_family(family):
    """Lowercase ASCII form of a family name for citekeys (Ukrainian transliterated, diacritics stripped)."""
    s = translit_uk(clean_text(family))
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9-]", "", s.lower().replace("ø", "o").replace("ß", "ss").replace("ł", "l"))


KEY_RE = re.compile(r"^[a-z][a-z0-9-]*\d{4}[a-z]?$")


def validate_key(key):
    if not isinstance(key, str) or not KEY_RE.match(key):
        raise ValueError(f"invalid citekey {key!r}: must match {KEY_RE.pattern}")
    return key


def make_key(family, year, suffix=""):
    return validate_key(f"{ascii_family(family)}{int(year):04d}{suffix}")


def suggest_key(family, year, sources_dir=SOURCES_DIR):
    """First free key: family+year, then family+yeara, b, ..."""
    sources_dir = Path(sources_dir)
    for suffix in [""] + list("abcdefghijklmnopqrstuvwxyz"):
        key = make_key(family, year, suffix)
        if not (sources_dir / key).exists():
            return key
    raise RuntimeError("no free citekey suffix")
