"""Metadata spot-check of candidate sources (planning aid; NOT verification).

Reproduces the checks logged in materials/searches/2026-11-27-spec-literature-metadata.md: for each candidate it
prints the best-matching record from OpenAlex, Crossref or arXiv, so a planner can see whether a candidate exists
and which identifier it probably has. Real verification is scripts/lit/verify_bib.py on a stored meta.json.

Usage:
  python scripts/lit/spotcheck_metadata.py candidates.txt > result.tsv

Input lines (``#`` starts a comment):  key|mode|value|expected-year
  mode t  = OpenAlex title search      mode d  = OpenAlex DOI record
  mode ct = Crossref bibliographic     mode cd = Crossref DOI record
  mode a  = arXiv id
Output (TSV): key, expected year, score (difflib ratio of normalised titles; 1.00 for id lookups), found year,
first author, type, venue, DOI/id, title. A low score or a mismatching year/author means the hit is NOT the
candidate. Generic User-Agent; no e-mail or API key is sent. OpenAlex may answer HTTP 429 under shared use.
"""
import difflib
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

UA = {"User-Agent": "Mozilla/5.0 (literature-planning script)"}
MODES = {"t", "d", "ct", "cd", "a"}


def norm(s):
    """Lower-case, drop tags and punctuation, collapse spaces (Latin and Ukrainian letters kept)."""
    s = (s or "").lower()
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"[^a-z0-9а-яіїєґ ]+", " ", s)
    return " ".join(s.split())


def score(query, title):
    return difflib.SequenceMatcher(None, norm(query), norm(title)).ratio()


def parse_line(line):
    """Return (key, mode, value, year) or None for blank/comment lines; raise ValueError on a bad mode."""
    line = line.strip()
    if not line or line.startswith("#"):
        return None
    key, mode, value, year = (line.split("|") + ["", "", ""])[:4]
    if mode not in MODES:
        raise ValueError(f"unknown mode {mode!r} in line: {line}")
    return key, mode, value, year


def _get(url, as_json=True):
    for attempt in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                body = r.read().decode("utf-8")
                return json.loads(body) if as_json else body
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and attempt < 4:
                time.sleep(3 * (attempt + 1))
                continue
            raise


def _openalex_row(w, sc):
    au = w.get("authorships") or []
    fa = au[0]["author"]["display_name"] if au else ""
    src = ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or ""
    doi = (w.get("doi") or "").replace("https://doi.org/", "")
    return [f"{sc:.2f}", str(w.get("publication_year")), fa, str(w.get("type")), src, doi, w.get("title") or ""]


def _crossref_row(w, sc):
    au = w.get("author") or []
    fa = (au[0].get("family", "") + " " + au[0].get("given", "")).strip() if au else ""
    yr = ((w.get("issued") or {}).get("date-parts") or [[None]])[0][0]
    ct = (w.get("container-title") or [""])
    title = (w.get("title") or [""])[0]
    return [f"{sc:.2f}", str(yr), fa, str(w.get("type")), ct[0] if ct else "", w.get("DOI") or "", title]


def lookup(mode, value):
    sel = "&select=id,doi,title,publication_year,authorships,primary_location,type"
    if mode == "t":
        res = _get("https://api.openalex.org/works?search=" + urllib.parse.quote(value) + "&per-page=5" + sel)
        hits = res.get("results", [])
        if not hits:
            return None
        best = max(hits, key=lambda w: score(value, w.get("title")))
        return _openalex_row(best, score(value, best.get("title")))
    if mode == "d":
        return _openalex_row(_get("https://api.openalex.org/works/doi:" + value + "?" + sel[1:]), 1.0)
    if mode == "ct":
        hits = _get("https://api.crossref.org/works?query.bibliographic=" + urllib.parse.quote(value) + "&rows=5")
        items = hits["message"]["items"]
        if not items:
            return None
        best = max(items, key=lambda w: score(value, (w.get("title") or [""])[0]))
        return _crossref_row(best, score(value, (best.get("title") or [""])[0]))
    if mode == "cd":
        return _crossref_row(_get("https://api.crossref.org/works/" + value)["message"], 1.0)
    xml = _get("http://export.arxiv.org/api/query?id_list=" + value, as_json=False)

    def grab(pattern):
        m = re.search(pattern, xml, re.S)
        return " ".join(m.group(1).split()) if m else ""

    return [f"arXiv:{value}", grab(r"<entry>.*?<published>(\d{4})"), grab(r"<entry>.*?<name>(.*?)</name>"),
            "preprint", grab(r"<arxiv:journal_ref[^>]*>(.*?)</arxiv:journal_ref>"),
            grab(r"<arxiv:doi[^>]*>(.*?)</arxiv:doi>"), grab(r"<entry>.*?<title>(.*?)</title>")]


def main(path):
    sys.stdout.reconfigure(encoding="utf-8")
    for line in open(path, encoding="utf-8"):
        parsed = parse_line(line)
        if parsed is None:
            continue
        key, mode, value, year = parsed
        try:
            row = lookup(mode, value)
            print("\t".join([key, year] + (row if row else ["NOHIT"])), flush=True)
        except Exception as e:  # noqa: BLE001 - report and continue with the next candidate
            print(f"{key}\t{year}\tERROR {type(e).__name__}: {e}", flush=True)
        time.sleep(1.0)


if __name__ == "__main__":
    main(sys.argv[1])
