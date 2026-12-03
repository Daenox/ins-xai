"""Verify materials/sources/*/meta.json against independent registries.

Usage:
  python scripts/lit/verify_bib.py [--key K ...] [--sources-dir D] [--report-dir D]

DOI entries   : Crossref AND OpenAlex (a meta.json built from Crossref would trivially pass a Crossref-only check).
arXiv entries : the arXiv API (OpenAlex may have merged a preprint into the published record).
Other entries : pass only with a stored file/snapshot and an accessed date.
Compared      : title (difflib ratio >= 0.9 after normalisation; Crossref title + subtitle), first-author family name,
                year (a difference of 1 between sources, e.g. online vs print, is a flag, not a failure), container,
                volume, issue, pages.
Registry quirks (flags, not failures): OpenAlex/arXiv give full names, split here at the last word, so a compound
family name ("Barredo Arrieta", "du Boulay") matches its whole-word tail; for inproceedings and incollection
OpenAlex gives the conference or book series (e.g. LNCS) instead of the proceedings or book title, so their container
is checked against Crossref only.
Documented registry errors: meta.json "verification_override" = [{field, source, reason}] turns that one mismatch
into a flag, but only if another source confirms the same field (e.g. Crossref lists an affiliation as an author).
Result stored in meta.json "verification" {checked_at, source, fields_ok, mismatches, flags}; "verified" becomes
true only with no mismatches. Report: docs/logs/verify_bib-<date>.json. Exit code 1 if any entry has a mismatch.
"""
import argparse
import difflib
import json
import re
import sys
import unicodedata
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import add_source  # noqa: E402
import common  # noqa: E402

REPORT_DIR = common.ROOT / "docs" / "logs"
TITLE_RATIO = 0.9


def _strip_accents(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))


def norm_text(s):
    s = _strip_accents(common.clean_text(s)).casefold()
    return re.sub(r"\s+", " ", re.sub(r"[\W_]+", " ", s)).strip()


def norm_pages(s):
    return re.sub(r"\s+", "", re.sub(r"[‐-―]", "-", str(s or "")))


def _pages(m):
    return norm_pages(m.get("pages") or m.get("article_number") or "")


def _first_family(m):
    authors = m.get("authors") or []
    return norm_text(authors[0]["family"]) if authors else ""


def _family_tail_match(a, b):
    """True if the shorter family name is the whole-word tail of the longer one ('barredo arrieta' / 'arrieta')."""
    short, long_ = sorted((a.split(), b.split()), key=len)
    return bool(short) and len(short) < len(long_) and long_[-len(short):] == short


def compare(meta, src, name, fields, res, split_names=False, soft=(), alt_title=""):
    """Compare meta with a normalised source record; fill res['fields_ok'/'mismatches'/'flags'].

    split_names: the source's family names come from splitting a full name, so a whole-word tail match is accepted
    (and flagged). soft: fields whose differences are recorded as flags instead of mismatches. alt_title: the
    source's title without its subtitle (Crossref), accepted with a flag (a subtitle may be a magazine standfirst).
    """
    def ok(f):
        if f not in res["fields_ok"]:
            res["fields_ok"].append(f)

    def bad(f, mine, found):
        res["mismatches"].append({"field": f, "source": name, "meta": mine, "found": found})

    if "title" in fields:
        a, b = norm_text(meta.get("title")), norm_text(src.get("title"))
        ratio = difflib.SequenceMatcher(None, a, b).ratio()
        alt = norm_text(alt_title) if alt_title else ""
        if ratio >= TITLE_RATIO:
            ok("title")
        elif alt and difflib.SequenceMatcher(None, a, alt).ratio() >= TITLE_RATIO:
            ok("title")
            res["flags"].append(f"title matches {name} without its subtitle; {name} full title: {src.get('title')!r}")
        else:
            bad("title", meta.get("title"), src.get("title"))
    if "first_author" in fields:
        a, b = _first_family(meta), _first_family(src)
        if a == b:
            ok("first_author")
        elif split_names and _family_tail_match(a, b):
            ok("first_author")
            res["flags"].append(f"first_author: compound family name {a!r} vs {name} {b!r} (name split)")
        else:
            bad("first_author", a, b)
    if "year" in fields:
        my, sy = meta.get("year"), src.get("year")
        if my is None or sy is None:
            bad("year", my, sy)
        elif int(my) == int(sy):
            ok("year")
        elif abs(int(my) - int(sy)) == 1:
            res["flags"].append(f"year differs by 1 ({name}: {sy}, meta: {my}); online vs print?")
            ok("year")
        else:
            bad("year", my, sy)
    if "container" in fields and meta.get("container") and src.get("container"):
        a, b = norm_text(meta["container"]), norm_text(src["container"])
        good = a == b or difflib.SequenceMatcher(None, a, b).ratio() >= TITLE_RATIO
        if good:
            ok("container")
        elif "container" in soft:
            res["flags"].append(f"container differs in {name}: {src['container']!r} (venue/series name, not checked)")
        else:
            bad("container", meta["container"], src["container"])
    for f in ("volume", "issue"):
        if f in fields:
            mine, theirs = str(meta.get(f) or ""), str(src.get(f) or "")
            if mine and theirs:
                ok(f) if mine == theirs else bad(f, mine, theirs)
            elif theirs:
                bad(f, mine, theirs)
            elif mine:
                res["flags"].append(f"{f} {mine!r} not confirmed by {name}")
    if "pages" in fields:
        mine, theirs = _pages(meta), _pages(src)
        if mine and theirs:
            ok("pages") if mine == theirs else bad("pages", mine, theirs)
        elif theirs:
            bad("pages", mine, theirs)
        elif mine:
            res["flags"].append(f"pages {mine!r} not confirmed by {name}")


def _get(url, params=None):
    resp = common.http_get(url, params=params)
    if resp is None or resp.status_code == 404:
        return None
    if resp.status_code >= 400:
        raise RuntimeError(f"HTTP {resp.status_code} from {url}")
    return resp


def _apply_overrides(meta, res):
    """meta["verification_override"] = [{field, source, reason}]: a documented registry error.

    A mismatch becomes a flag only if an override names its exact field and source, gives a reason, and another
    source confirmed the same field (the field is in fields_ok and no other source disagrees). Otherwise it stays.
    """
    overrides = [o for o in meta.get("verification_override") or [] if str(o.get("reason") or "").strip()]
    kept = []
    for mm in res["mismatches"]:
        o = next((o for o in overrides if o.get("field") == mm["field"] and o.get("source") == mm["source"]), None)
        others = [x for x in res["mismatches"] if x is not mm and x["field"] == mm["field"]]
        if o and mm["field"] in res["fields_ok"] and not others:
            res["flags"].append(f"override: {mm['field']} ({mm['source']}) found {mm['found']!r}; {o['reason']}")
        else:
            kept.append(mm)
    res["mismatches"] = kept


def verify(meta):
    """Return the verification dict for one meta record (no file changes)."""
    res = _verify(meta)
    _apply_overrides(meta, res)
    return res


def _verify(meta):
    res = {"checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "source": "",
           "fields_ok": [], "mismatches": [], "flags": []}
    doi, arxiv = meta.get("doi"), meta.get("arxiv")
    if doi:
        sources = []
        cr = _get(f"https://api.crossref.org/works/{quote(doi)}")
        if cr:
            msg = cr.json()["message"]
            src = add_source.from_crossref(msg, doi)
            compare(meta, src, "crossref", ("title", "first_author", "year", "container", "volume", "issue", "pages"), res,
                    alt_title=common.clean_text((msg.get("title") or [""])[0]))
            sources.append("crossref")
        else:
            res["flags"].append("DOI not found in Crossref")
        oa = _get(f"https://api.openalex.org/works/doi:{quote(doi)}")
        if oa:
            src = add_source.from_openalex(oa.json(), doi)
            soft = ("container",) if meta.get("type") in ("inproceedings", "incollection") else ()
            compare(meta, src, "openalex", ("title", "first_author", "year", "container"), res,
                    split_names=True, soft=soft)
            sources.append("openalex")
        else:
            res["flags"].append("DOI not found in OpenAlex")
        res["source"] = "+".join(sources)
        if not sources:
            res["mismatches"].append({"field": "doi", "source": "crossref+openalex", "meta": doi,
                                      "found": "not resolvable"})
    elif arxiv:
        resp = _get("https://export.arxiv.org/api/query", {"id_list": arxiv})
        res["source"] = "arxiv"
        try:
            src = add_source.from_arxiv(resp.text, arxiv) if resp else None
        except LookupError:
            src = None
        if src is None:
            res["mismatches"].append({"field": "arxiv", "source": "arxiv", "meta": arxiv, "found": "not found"})
        else:
            compare(meta, src, "arxiv", ("title", "first_author", "year"), res, split_names=True)
            if src.get("arxiv_comment"):
                res["flags"].append(f"arXiv comment: {src['arxiv_comment']}")
    else:
        res["source"] = "local-files"
        if not meta.get("files"):
            res["mismatches"].append({"field": "files", "source": "local-files", "meta": [],
                                      "found": "no stored file or snapshot"})
        else:
            res["fields_ok"].append("files")
        if not meta.get("accessed"):
            res["mismatches"].append({"field": "accessed", "source": "local-files", "meta": "",
                                      "found": "no access date"})
        else:
            res["fields_ok"].append("accessed")
    return res


def verify_all(sources_dir=common.SOURCES_DIR, keys=None, report_dir=REPORT_DIR):
    sources_dir = Path(sources_dir)
    report = {"date": date.today().isoformat(), "verified": [], "failed": [], "results": {}}
    for p in sorted(sources_dir.glob("*/meta.json")):
        meta = json.loads(p.read_text(encoding="utf-8"))
        if keys and meta["key"] not in keys:
            continue
        res = verify(meta)
        meta["verification"] = res
        meta["verified"] = not res["mismatches"]
        p.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (report["verified"] if meta["verified"] else report["failed"]).append(meta["key"])
        report["results"][meta["key"]] = res
    report_dir = Path(report_dir)
    report_dir.mkdir(parents=True, exist_ok=True)
    (report_dir / f"verify_bib-{report['date']}.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--key", action="append", help="verify only this key (repeatable)")
    ap.add_argument("--sources-dir", default=str(common.SOURCES_DIR))
    ap.add_argument("--report-dir", default=str(REPORT_DIR))
    a = ap.parse_args(argv)
    report = verify_all(a.sources_dir, keys=a.key, report_dir=a.report_dir)
    sys.stdout.reconfigure(encoding="utf-8")
    for key, res in report["results"].items():
        print(f"{'OK  ' if key in report['verified'] else 'FAIL'} {key} [{res['source']}]")
        for mm in res["mismatches"]:
            print(f"     mismatch {mm['field']} ({mm['source']}): meta={mm['meta']!r} found={mm['found']!r}")
        for fl in res["flags"]:
            print(f"     flag: {fl}")
    print(f"verified {len(report['verified'])}, failed {len(report['failed'])}")
    return 1 if report["failed"] else 0


if __name__ == "__main__":
    sys.exit(main())
