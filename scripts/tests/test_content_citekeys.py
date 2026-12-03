"""WP2b/WP5b: кожен ключ джерела в змісті курсу веде до перевіреного джерела бібліотеки й бібліографії роботи.

Ключі збираються з усіх полів `sources` файлу Project/content/curriculum.json (каталог хибних уявлень і поняття).
Правило без прямого джерела має порожній `sources` лише разом із позначкою `design_assumption`.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONTENT = ROOT / "Project" / "content" / "curriculum.json"
SOURCES = ROOT / "materials" / "sources"
BIB_DIR = ROOT / "my_thesis" / "bib"
DS898 = ROOT / "materials" / "curriculum" / "ds898" / "informatics_app13-14.md"


def load():
    return json.loads(CONTENT.read_text(encoding="utf-8"))


def citekeys(data):
    """{ключ: [де використано]} з усіх полів sources (поняття й каталог)."""
    found = {}
    for kind in ("concepts", "misconceptions"):
        for item in data[kind]:
            for key in item.get("sources") or ():
                found.setdefault(key, []).append(f"{kind}:{item['id']}")
    return found


def bib_keys():
    keys = set()
    for bib in BIB_DIR.glob("*.bib"):
        keys |= set(re.findall(r"^@\w+\{([^,\s]+),", bib.read_text(encoding="utf-8"), flags=re.M))
    return keys


def test_citekeys_resolve_to_verified_sources():
    data = load()
    keys = citekeys(data)
    assert keys, "у змісті немає жодного ключа джерела"
    in_bib = bib_keys()
    problems = []
    for key, where in sorted(keys.items()):
        if key.startswith("cand:") or ":" in key:
            problems.append((key, where, "заповнювач cand:* замість перевіреного ключа"))
            continue
        meta = SOURCES / key / "meta.json"
        if not meta.is_file():
            problems.append((key, where, "немає materials/sources/<key>/meta.json"))
        elif json.loads(meta.read_text(encoding="utf-8")).get("verified") is not True:
            problems.append((key, where, "meta.json без verified: true"))
        notes = SOURCES / key / "notes.md"
        if not notes.is_file() or not notes.read_text(encoding="utf-8").strip():
            problems.append((key, where, "немає notes.md"))
        if key not in in_bib:
            problems.append((key, where, "ключа немає в my_thesis/bib/*.bib"))
    assert problems == []


def test_rules_without_sources_are_labelled_design_assumptions():
    for m in load()["misconceptions"]:
        if not m.get("sources"):
            assert isinstance(m.get("design_assumption"), str) and m["design_assumption"].strip(), m["id"]


def test_curriculum_refs_exist_in_ds898():
    # Коди «9 ІФО …» беруться лише з тексту Додатка 14 Державного стандарту (ніколи не вигадуються)
    known = set(re.findall(r"\[(9 ІФО [0-9.\-]+)\]", DS898.read_text(encoding="utf-8")))
    assert known
    data = load()
    used = {(kind, item["id"], ref) for kind in ("concepts", "tasks") for item in data[kind]
            for ref in item.get("curriculum_refs") or ()}
    assert sorted((kind, i, ref) for kind, i, ref in used if ref not in known) == []
