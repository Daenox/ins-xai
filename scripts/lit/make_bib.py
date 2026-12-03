"""Turn materials/sources/*/meta.json into my_thesis/bib/<cluster>.bib (biblatex, style kpi-thesis-dstu).

Usage:
  python scripts/lit/make_bib.py --cluster seed [--include-unverified] [--sources-dir D] [--out-dir D]

Only entry types and fields supported by kpi-thesis-dstu.bbx are written (article, book, inproceedings,
incollection, report, thesis, online, legal, and misc for arXiv preprints; author, title, sorttitle,
journaltitle/booktitle, editor, publisher/institution, location, year, volume, number, pages, note, pagetotal,
howpublished, sortname, doi, url, urldate, langid; for legal also type and date, never year: see _legal).
meta.json → biblatex: editors → editor, place → location (not for articles or legal acts), pagetotal → pagetotal,
sorttitle → sorttitle, sortname (a name list like authors) → sortname (e.g. «Gracht H. A. von der» sorted under G:
the style's sort key starts with the name prefix); an @online meta with an `arxiv` id becomes @misc with
howpublished = {arXiv:<id>}, because the style's @online driver drops the year when there is a URL (R1-012).
Abbreviated digraph initials («Ye.») are kept whole through biber's extended name format with given-i (R1-035);
a journal issue range «3-5» is written «3–5». Crossref's journal `issue` is biblatex `number`
(printed as «№»/no.); biblatex `issue` («Вип.») is not used. The style prints the DOI instead of the URL, so
url/urldate are written only for sources without a DOI. Output is deterministic (sorted by key); Cyrillic-first
ordering is done in LaTeX by the style's sourcemap. Only verified sources are written unless --include-unverified.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

BIB_DIR = common.ROOT / "my_thesis" / "bib"
BIBTYPES = {"article": "article", "inproceedings": "inproceedings", "book": "book", "incollection": "incollection",
            "report": "report", "thesis": "thesis", "online": "online", "legal": "legal"}
LANGID = {"uk": "ukrainian", "en": "english", "ru": "russian"}
_TEX = {"&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
        "~": r"\textasciitilde{}", "^": r"\textasciicircum{}", "\\": r"\textbackslash{}"}


def tex_escape(text):
    return "".join(_TEX.get(c, c) for c in str(text))


_DIGRAPH = re.compile(r"[A-ZА-ЯІЇЄҐ][a-zа-яіїєґ]+\.")


def _name(a):
    """One name. An abbreviated digraph initial («Ye.», «Yu.», «Zh.») would print as «Y.»: biber takes the first
    letter and ignores the classic {\\relax Ye} trick, so such a name uses biber's extended name format with
    explicit initials, «family=…, given={…}, given-i={O\\bibinitperiod\\bibinitdelim Ye}» (R1-035)."""
    family, given = tex_escape(a["family"]), tex_escape(a.get("given", ""))
    if not given:
        return "{" + family + "}"
    tokens = given.split()
    if not any(_DIGRAPH.fullmatch(t) for t in tokens):
        return f"{family}, {given}"
    inits = r"\bibinitperiod\bibinitdelim ".join(t[:-1] if _DIGRAPH.fullmatch(t) else t[0] for t in tokens)
    return f"family={family}, given={{{given}}}, given-i={{{inits}}}"


def _authors(authors):
    return " and ".join(_name(a) for a in authors)


def _pages(pages):
    return re.sub(r"\s*[-‐-―]+\s*", "--", str(pages))


ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
DMY_DATE = re.compile(r"\b\d{2}\.\d{2}\.\d{4}\b")


def _legal(m):
    """[(field, value)] after the title of a @legal entry, in ДСТУ 8302:2015 form (issue G-3).

    kpi-thesis-dstu.bbx prints «title : type від <date> № <number>» and prints «від <year>» whenever the
    entry has any year, so a legal entry never gets `year`. meta.json supplies the verified `legal_type`
    («Закон України»), `date` (YYYY-MM-DD) and `number` (falls back to `issue`). Three cases:
      * the type states the act's own date («затв. наказом МОН від 19.02.2021 № 235 …»): type only;
      * the title already names the act's number and date (EU regulations): nothing after the title;
      * otherwise: type, date, number.
    A legal entry without a type or a full ISO date is an error: it would print a bare year."""
    lt, date = m.get("legal_type"), m.get("date")
    number = m.get("number") or m.get("issue")
    if not lt:
        raise ValueError(f"{m['key']}: @legal needs a verified legal_type in meta.json (e.g. «Закон України»)")
    if not (isinstance(date, str) and ISO_DATE.fullmatch(date)):
        raise ValueError(f"{m['key']}: @legal needs the act's full date in meta.json as YYYY-MM-DD, got {date!r}")
    if DMY_DATE.search(lt):
        return [("type", lt)]
    if number and str(number) in m["title"]:
        return []
    out = [("type", lt), ("date", date)]
    if number:
        out.append(("number", str(number)))
    return out


def entry(m):
    """One biblatex entry for a meta dict."""
    if m["type"] not in BIBTYPES:
        raise ValueError(f"{m['key']}: entry type {m['type']!r} is not supported by kpi-thesis-dstu")
    t = m["type"]
    fields = []

    def add(name, value, escape=True):
        if value not in ("", None):
            fields.append((name, tex_escape(value) if escape else str(value)))

    def finish(bibtype):
        body = ",\n".join(f"  {k} = {{{v}}}" for k, v in fields)
        return f"@{bibtype}{{{m['key']},\n{body},\n}}\n"

    if m.get("authors"):
        fields.append(("author", _authors(m["authors"])))
    add("title", m["title"])
    add("sorttitle", m.get("sorttitle"))
    if m.get("sortname"):
        fields.append(("sortname", _authors(m["sortname"])))
    if t == "online" and m.get("arxiv"):
        # An arXiv preprint: @misc prints «Title. arXiv:<id>. <year>. URL: …»; the style's @online driver would
        # drop the year whenever there is a URL (R1-012).
        add("howpublished", f"arXiv:{m['arxiv']}", escape=False)
        add("year", m.get("year"))
        add("url", m.get("url"), escape=False)
        add("urldate", m.get("accessed"), escape=False)
        add("langid", LANGID.get(m.get("language"), "english"), escape=False)
        return finish("misc")
    if t == "legal":
        for name, value in _legal(m):
            add(name, value, escape=(name != "date"))
        if m.get("doi"):
            add("doi", m["doi"], escape=False)
        elif m.get("url"):
            add("url", m["url"], escape=False)
            add("urldate", m.get("accessed"), escape=False)
        add("langid", LANGID.get(m.get("language"), "english"), escape=False)
        body = ",\n".join(f"  {k} = {{{v}}}" for k, v in fields)
        return f"@{BIBTYPES[t]}{{{m['key']},\n{body},\n}}\n"
    if t == "article":
        add("journaltitle", m.get("container"))
    elif t in ("inproceedings", "incollection"):
        add("booktitle", m.get("container"))
    if m.get("editors"):
        fields.append(("editor", _authors(m["editors"])))
    if t in ("report", "thesis"):
        add("institution", m.get("publisher"))
    elif t != "article":
        add("publisher", m.get("publisher"))
    if t != "article":
        add("location", m.get("place"))
    add("year", m.get("year"))
    add("volume", m.get("volume"))
    number = m.get("issue")
    if t == "article" and number:
        number = re.sub(r"^(\d+)\s*[-‐-―]\s*(\d+)$", r"\1–\2", str(number))  # «3–5», ДСТУ range
    add("number", number)
    if m.get("pages"):
        add("pages", _pages(m["pages"]))
    elif m.get("article_number"):
        add("note", f"Art. {m['article_number']}")
    add("pagetotal", m.get("pagetotal"))
    if m.get("doi"):
        add("doi", m["doi"], escape=False)
    elif m.get("url"):
        add("url", m["url"], escape=False)
        add("urldate", m.get("accessed"), escape=False)
    add("langid", LANGID.get(m.get("language"), "english"), escape=False)
    return finish(BIBTYPES[t])


def load_sources(cluster, sources_dir=common.SOURCES_DIR):
    metas = []
    for p in sorted(Path(sources_dir).glob("*/meta.json")):
        m = json.loads(p.read_text(encoding="utf-8"))
        if m.get("cluster") == cluster or (cluster in (None, "all") and m.get("cluster") != "retired"):
            metas.append(m)
    return sorted(metas, key=lambda m: m["key"])


def build(cluster, sources_dir=common.SOURCES_DIR, include_unverified=False):
    metas = load_sources(cluster, sources_dir)
    chosen = [m for m in metas if m.get("verified") or include_unverified]
    header = (f"% Generated by scripts/lit/make_bib.py from materials/sources/*/meta.json (cluster: {cluster}).\n"
              "% Do not edit by hand: change meta.json and regenerate.\n\n")
    return header + "\n".join(entry(m) for m in chosen)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cluster", required=True, help="cluster name, or 'all'")
    ap.add_argument("--include-unverified", action="store_true")
    ap.add_argument("--sources-dir", default=str(common.SOURCES_DIR))
    ap.add_argument("--out-dir", default=str(BIB_DIR))
    a = ap.parse_args(argv)
    metas = load_sources(a.cluster, a.sources_dir)
    skipped = [m["key"] for m in metas if not m.get("verified")]
    text = build(a.cluster, a.sources_dir, a.include_unverified)
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{a.cluster}.bib"
    path.write_text(text, encoding="utf-8", newline="\n")
    sys.stdout.reconfigure(encoding="utf-8")
    written = len(metas) - (0 if a.include_unverified else len(skipped))
    print(f"{written} entries -> {path}")
    if skipped and not a.include_unverified:
        print("skipped (unverified): " + ", ".join(skipped))
    return 0


if __name__ == "__main__":
    sys.exit(main())
