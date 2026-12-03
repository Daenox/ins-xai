"""Create materials/sources/<key>/meta.json (+ notes.md template) from Crossref / arXiv / OpenAlex.

Usage:
  python scripts/lit/add_source.py --key rudin2019 --doi 10.1038/s42256-019-0048-x --cluster seed
  python scripts/lit/add_source.py --key doshi-velez2017 --arxiv 1702.08608 --cluster seed
  python scripts/lit/add_source.py --key kharchenko2026 --doi 10.31812/ed.1061 --file publications/X.pdf
  python scripts/lit/add_source.py --key anon2024 --url https://example.org --title T --year 2024 --type online --author "Anon, A."

meta.json fields: key, type, title, authors[{family, given}], year, container, volume, issue, pages, publisher,
doi, url, arxiv, language, cluster, accessed, how_obtained, files[{name, sha256, size}], verified (false until
verify_bib.py), verification{}; optional: article_number, arxiv_comment, openalex_id.
Citekey: lowercase ASCII family name of the first author + year + optional a/b (see common.suggest_key).
An existing notes.md is never overwritten; an existing meta.json needs --force.
"""
import argparse
import json
import re
import shutil
import sys
import unicodedata
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

TYPES = ("article", "inproceedings", "book", "incollection", "report", "thesis", "online", "legal")
CROSSREF_TYPES = {
    "journal-article": "article", "proceedings-article": "inproceedings", "book": "book",
    "monograph": "book", "edited-book": "book", "reference-book": "book", "book-chapter": "incollection",
    "book-section": "incollection", "book-part": "incollection", "report": "report", "dissertation": "thesis", "posted-content": "online",
}
OPENALEX_TYPES = {"article": "article", "review": "article", "preprint": "online", "book": "book",
                  "book-chapter": "incollection", "dissertation": "thesis", "report": "report",
                  "conference-paper": "inproceedings"}
ATOM = {"a": "http://www.w3.org/2005/Atom", "ax": "http://arxiv.org/schemas/atom"}

NOTES_TEMPLATE = """# {key}

{citation}

Джерело: {how}. Перевірено: {verified}.
Прочитано: повний текст | лише анотація | розділи …; версія: VoR | AAM (URL) | препринт arXiv vN | офіційний текст (ред. від ДД.ММ.РРРР).
Обмеження: (вибірка, вік, країна, мова, умови, дизайн — чого висновки НЕ охоплюють).
Кластер: {cluster}.

| ID | Твердження (як у роботі, українською) | Сторінка | Цитата (дослівно, мовою джерела, ≤ 30 слів) |
|---|---|---|---|
"""


def detect_language(text):
    """'uk' for Cyrillic titles with Ukrainian letters, 'ru' for other Cyrillic, otherwise 'en'."""
    if re.search(r"[іїєґІЇЄҐ]", text):
        return "uk"
    if re.search(r"[а-яА-Я]", text):
        return "ru"
    return "en"


def _empty_meta(key, cluster):
    return {"key": key, "type": "article", "title": "", "authors": [], "year": None, "container": "",
            "volume": "", "issue": "", "pages": "", "publisher": "", "doi": "", "url": "", "arxiv": "",
            "language": "", "cluster": cluster, "accessed": date.today().isoformat(), "how_obtained": "",
            "files": [], "verified": False, "verification": {}}


def _norm_pages(pages):
    return re.sub(r"\s*[-‐-―]+\s*", "-", common.clean_text(pages))


def _split_name(full):
    """'Kaska Porayska-Pomsta' -> family 'Porayska-Pomsta', given 'Kaska' (last token is the family name)."""
    full = common.clean_text(full)
    if "," in full:
        family, given = [p.strip() for p in full.split(",", 1)]
        return {"family": family, "given": given}
    parts = full.split()
    if len(parts) == 1:
        return {"family": parts[0], "given": ""}
    return {"family": parts[-1], "given": " ".join(parts[:-1])}


def from_crossref(msg, doi):
    m = _empty_meta("", "")
    m["type"] = CROSSREF_TYPES.get(msg.get("type"), "online")
    m["title"] = common.clean_text((msg.get("title") or [""])[0])
    subtitle = common.clean_text((msg.get("subtitle") or [""])[0])
    if subtitle and subtitle.casefold() not in m["title"].casefold():
        m["title"] = f"{m['title']}: {subtitle}"  # Crossref stores the subtitle separately
    for a in msg.get("author", []):
        if a.get("family"):
            m["authors"].append({"family": common.clean_text(a["family"]), "given": common.clean_text(a.get("given", ""))})
        elif a.get("name"):
            m["authors"].append({"family": common.clean_text(a["name"]), "given": ""})
    for field in ("issued", "published", "published-online", "published-print"):
        parts = ((msg.get(field) or {}).get("date-parts") or [[None]])[0]
        if parts and parts[0]:
            m["year"] = int(parts[0])
            break
    containers = [common.clean_text(c) for c in msg.get("container-title") or [] if c]
    if m["type"] in ("incollection", "inproceedings") and len(containers) >= 2:
        # Crossref lists a chapter's containers as [series, book title] (e.g. LNCS, AIED proceedings)
        m["container"], m["series"] = containers[-1], "; ".join(containers[:-1])
    else:
        m["container"] = containers[0] if containers else ""  # a journal's second title is its abbreviation
    m["volume"] = common.clean_text(msg.get("volume", ""))
    m["issue"] = common.clean_text(msg.get("issue", ""))
    m["pages"] = _norm_pages(msg.get("page", ""))
    if msg.get("article-number"):
        m["article_number"] = common.clean_text(msg["article-number"])
        if m["pages"] == m["article_number"]:
            m["pages"] = ""  # a single number is an article number, not a page range
    m["publisher"] = common.clean_text(msg.get("publisher", ""))
    m["doi"] = doi
    m["url"] = f"https://doi.org/{doi}"
    lang = (msg.get("language") or "").lower()[:2]
    m["language"] = lang if lang in ("uk", "en", "ru") else detect_language(m["title"])
    m["how_obtained"] = "crossref-api"
    return m


def from_openalex(work, doi=""):
    m = _empty_meta("", "")
    m["type"] = OPENALEX_TYPES.get(work.get("type"), "online")
    m["title"] = common.clean_text(work.get("title") or work.get("display_name"))
    for au in work.get("authorships", []):
        m["authors"].append(_split_name(au["author"]["display_name"]))
    m["year"] = work.get("publication_year")
    src = ((work.get("primary_location") or {}).get("source") or {})
    m["container"] = common.clean_text(src.get("display_name", ""))
    m["publisher"] = common.clean_text(src.get("host_organization_name", ""))
    bib = work.get("biblio") or {}
    m["volume"] = bib.get("volume") or ""
    m["issue"] = bib.get("issue") or ""
    if bib.get("first_page") and bib.get("last_page"):
        m["pages"] = f"{bib['first_page']}-{bib['last_page']}"
    elif bib.get("first_page"):
        m["article_number"] = bib["first_page"]
    m["doi"] = doi or re.sub(r"^https?://doi.org/", "", work.get("doi") or "")
    m["url"] = f"https://doi.org/{m['doi']}" if m["doi"] else (work.get("id") or "")
    lang = (work.get("language") or "")[:2]
    m["language"] = lang if lang in ("uk", "en", "ru") else detect_language(m["title"])
    m["openalex_id"] = work.get("id", "")
    m["how_obtained"] = "openalex-api"
    return m


def from_arxiv(xml_text, arxiv_id):
    root = ET.fromstring(xml_text)
    entry = root.find("a:entry", ATOM)
    if entry is None or entry.find("a:title", ATOM) is None or "Error" in (entry.findtext("a:title", "", ATOM) or ""):
        raise LookupError(f"arXiv {arxiv_id} not found")
    m = _empty_meta("", "")
    m["type"] = "online"
    m["title"] = common.clean_text(entry.findtext("a:title", "", ATOM))
    m["authors"] = [_split_name(a.findtext("a:name", "", ATOM)) for a in entry.findall("a:author", ATOM)]
    m["year"] = int(entry.findtext("a:published", "", ATOM)[:4])
    m["container"] = "arXiv"
    m["publisher"] = "arXiv"
    m["arxiv"] = arxiv_id
    m["url"] = f"https://arxiv.org/abs/{arxiv_id}"
    m["language"] = detect_language(m["title"])
    comment = entry.findtext("ax:comment", "", ATOM)
    if comment:
        m["arxiv_comment"] = common.clean_text(comment)
    for tag, field in (("ax:doi", "arxiv_published_doi"), ("ax:journal_ref", "arxiv_journal_ref")):
        val = entry.findtext(tag, "", ATOM)
        if val:
            m[field] = common.clean_text(val)
    m["how_obtained"] = "arxiv-api"
    return m


def _fetch_json(url, params=None):
    resp = common.http_get(url, params=params)
    if resp is None or resp.status_code == 404:
        return None
    if resp.status_code >= 400:
        raise RuntimeError(f"HTTP {resp.status_code} from {url}")
    return resp.json()


def _norm_alnum(s):
    return re.sub(r"[^a-z0-9а-яіїєґ]", "", unicodedata.normalize("NFKC", s).lower())


def check_pdf_title(pdf_path, title, pages=2):
    """True when the (start of the) title occurs in the text of the first pages of the PDF."""
    try:
        import pymupdf as fitz
    except ImportError:  # older PyMuPDF
        import fitz
    with fitz.open(str(pdf_path)) as doc:
        text = " ".join(doc[i].get_text() for i in range(min(pages, len(doc))))
    return _norm_alnum(title)[:60] in _norm_alnum(text)


def citation_line(m):
    names = ", ".join(a["family"] for a in m["authors"][:3]) + (" та ін." if len(m["authors"]) > 3 else "")
    return f"{names} ({m['year']}). {m['title']}. {m['container']}".strip()


def add_source(key, doi=None, arxiv=None, url=None, cluster="seed", file=None, sources_dir=common.SOURCES_DIR,
               force=False, overrides=None, openalex=None):
    common.validate_key(key)
    sources_dir = Path(sources_dir)
    out_dir = sources_dir / key
    if (out_dir / "meta.json").exists() and not force:
        raise FileExistsError(f"{out_dir / 'meta.json'} exists (use force=True / --force)")
    if doi:
        doi = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:)", "", doi.strip(), flags=re.I)
        data = _fetch_json(f"https://api.crossref.org/works/{quote(doi)}")
        if data:
            meta = from_crossref(data["message"], doi)
        else:  # not registered at Crossref (DataCite, etc.): OpenAlex knows most DOIs
            work = _fetch_json(f"https://api.openalex.org/works/doi:{quote(doi)}")
            if not work:
                raise LookupError(f"DOI {doi} not found in Crossref or OpenAlex")
            meta = from_openalex(work, doi)
    elif arxiv:
        resp = common.http_get("https://export.arxiv.org/api/query", params={"id_list": arxiv})
        if resp is None or resp.status_code >= 400:
            raise LookupError(f"arXiv {arxiv} not found")
        meta = from_arxiv(resp.text, arxiv)
    elif openalex:
        work = _fetch_json(f"https://api.openalex.org/works/{openalex}")
        if not work:
            raise LookupError(f"OpenAlex {openalex} not found")
        meta = from_openalex(work)
    elif url:
        if not overrides or not overrides.get("title"):
            raise ValueError("url-only source: give title (and ideally authors, year, type) manually")
        meta = _empty_meta(key, cluster)
        meta["url"] = url
        meta["how_obtained"] = "manual"
    else:
        raise ValueError("give one of doi, arxiv, openalex or url")
    if url and not meta["url"]:
        meta["url"] = url
    for k, v in (overrides or {}).items():
        meta[k] = v
    if not meta["language"]:
        meta["language"] = detect_language(meta["title"])
    if meta["type"] not in TYPES:
        raise ValueError(f"unknown type {meta['type']!r}")
    meta["key"], meta["cluster"] = key, cluster
    if file:
        file = Path(file)
        if file.suffix.lower() == ".pdf" and not check_pdf_title(file, meta["title"]):
            raise ValueError(f"title {meta['title']!r} not found on the first pages of {file}")
        out_dir.mkdir(parents=True, exist_ok=True)
        dest = out_dir / ("file" + file.suffix.lower())
        shutil.copyfile(file, dest)
        meta["files"].append({"name": dest.name, "sha256": common.sha256_file(dest), "size": dest.stat().st_size})
        meta["how_obtained"] += f"; local file {file.name} (title confirmed on first pages)"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    notes = out_dir / "notes.md"
    if not notes.exists():
        notes.write_text(NOTES_TEMPLATE.format(key=key, citation=citation_line(meta), how=meta["how_obtained"], cluster=meta.get("cluster") or "—",
                                               verified="ні"), encoding="utf-8")
    return meta


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--key", required=True, help="citekey, e.g. rudin2019 (see common.suggest_key)")
    ap.add_argument("--doi")
    ap.add_argument("--arxiv")
    ap.add_argument("--openalex", help="OpenAlex work id (W...)")
    ap.add_argument("--url")
    ap.add_argument("--cluster", default="seed")
    ap.add_argument("--file", help="local PDF to copy into the source folder (title is checked)")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--title")
    ap.add_argument("--year", type=int)
    ap.add_argument("--type", choices=TYPES)
    ap.add_argument("--author", action="append", help='"Family, Given" (repeatable)')
    a = ap.parse_args(argv)
    overrides = {}
    if a.title:
        overrides["title"] = a.title
    if a.year:
        overrides["year"] = a.year
    if a.type:
        overrides["type"] = a.type
    if a.author:
        overrides["authors"] = [_split_name(x) for x in a.author]
    key = a.key
    meta = add_source(key, doi=a.doi, arxiv=a.arxiv, url=a.url, cluster=a.cluster, file=a.file, force=a.force,
                      overrides=overrides or None, openalex=a.openalex)
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"{key}: {meta['title']} ({meta['year']}) -> {common.SOURCES_DIR / key}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
