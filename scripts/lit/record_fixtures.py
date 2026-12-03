"""Record real API responses once as offline test fixtures (scripts/tests/fixtures/lit/).

Usage: python scripts/lit/record_fixtures.py
Fixture names are produced by fixture_name() — tests use the same function to map a request to a file.
"""
import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

FIXTURES = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "lit"
DOIS = ["10.31812/ed.1061", "10.1007/s44217-025-01079-0", "10.1016/j.caeai.2022.100074",
        "10.1016/j.artint.2018.07.007", "10.1038/s42256-019-0048-x", "10.1007/BF01099821",
        "10.1016/j.im.2003.11.002"]
ARXIV = ["1807.00154", "2212.08955", "1702.08608"]


def slug(text):
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def fixture_name(kind, ident):
    ext = "xml" if kind == "arxiv" else "json"
    return f"{kind}_{slug(ident)}.{ext}"


def save(kind, ident, text):
    FIXTURES.mkdir(parents=True, exist_ok=True)
    (FIXTURES / fixture_name(kind, ident)).write_text(text, encoding="utf-8")
    print("saved", fixture_name(kind, ident))
    time.sleep(0.5)


def main():
    for doi in DOIS:
        save("crossref", doi, common.http_get(f"https://api.crossref.org/works/{quote(doi)}").text)
        save("openalex", doi, common.http_get(f"https://api.openalex.org/works/doi:{quote(doi)}").text)
    for aid in ARXIV:
        save("arxiv", aid, common.http_get("https://export.arxiv.org/api/query", params={"id_list": aid}).text)
        save("openalex", "10.48550/arxiv." + aid,
             common.http_get(f"https://api.openalex.org/works/doi:10.48550/arxiv.{aid}").text)
    res = common.http_get("https://api.openalex.org/works", params={
        "search": "explainable artificial intelligence intelligent tutoring system",
        "filter": "from_publication_date:2018-01-01", "per-page": 5}).text
    save("openalex_search", "xai-its", res)
    return 0


if __name__ == "__main__":
    sys.exit(main())
