"""Search OpenAlex, keep the raw JSON, and log a Markdown block per search.

Usage:
  python scripts/lit/openalex_search.py --query "explainable AI tutoring" \
      --filter from_publication_date:2018-01-01 --filter type:article --cluster xai-edu --per-page 25

Raw responses: materials/searches/raw/<date>-<slug>.json
Log (appended): materials/searches/<YYYY-MM-DD>-<cluster>.md  (tool, query, filters, date, hit count, top table)
No API key and no e-mail are sent (generic User-Agent only).
"""
import argparse
import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

API = "https://api.openalex.org/works"
SEARCH_DIR = common.ROOT / "materials" / "searches"
RAW_DIR = SEARCH_DIR / "raw"


def _filter_string(filters):
    if not filters:
        return ""
    if isinstance(filters, str):
        return filters
    if isinstance(filters, (list, tuple)):
        return ",".join(filters)
    return ",".join(f"{k}:{v}" for k, v in filters.items())


def _slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60] or "search"


def search(query, filters=None, per_page=25, raw_dir=RAW_DIR, save=True):
    """Run one OpenAlex works search; returns the raw JSON (and saves it under raw_dir)."""
    flt = _filter_string(filters)
    params = {"search": query, "per-page": per_page}
    if flt:
        params["filter"] = flt
    resp = common.http_get(API, params=params)
    if resp is None or resp.status_code >= 400:
        raise RuntimeError(f"OpenAlex search failed: HTTP {getattr(resp, 'status_code', None)}")
    raw = resp.json()
    if save:
        raw_dir = Path(raw_dir)
        raw_dir.mkdir(parents=True, exist_ok=True)
        name = _slug(query) + (("-" + hashlib.md5(flt.encode("utf-8")).hexdigest()[:6]) if flt else "")
        (raw_dir / f"{date.today().isoformat()}-{name}.json").write_text(
            json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8")
    return raw


def summarize(raw):
    rows = []
    for w in raw.get("results", []):
        loc = w.get("primary_location") or {}
        best = w.get("best_oa_location") or {}
        oa = best.get("pdf_url") or best.get("landing_page_url") or (w.get("open_access") or {}).get("oa_url") or ""
        rows.append({
            "openalex_id": (w.get("id") or "").rsplit("/", 1)[-1],
            "doi": re.sub(r"^https?://doi.org/", "", w.get("doi") or ""),
            "title": common.clean_text(w.get("title") or w.get("display_name")),
            "year": w.get("publication_year"),
            "authors": [a["author"]["display_name"] for a in w.get("authorships", []) if a.get("author")],
            "venue": common.clean_text((loc.get("source") or {}).get("display_name", "")),
            "type": w.get("type") or "",
            "cited_by": int(w.get("cited_by_count") or 0),
            "oa_url": oa,
        })
    return rows


def _cell(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def render_block(query, filters, raw, rows, day):
    total = (raw.get("meta") or {}).get("count", len(rows))
    lines = [f"## {day}: {query}", "",
             "- Інструмент: OpenAlex API (`/works`)",
             f"- Запит: `{query}`",
             f"- Фільтри: `{_filter_string(filters) or '—'}`",
             f"- Дата: {day}",
             f"- Кількість знайдених: {total} (показано {len(rows)})", "",
             "| # | Автори | Рік | Назва | Видання | Цит. | DOI / OpenAlex |",
             "|---|---|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        au = ", ".join(r["authors"][:3]) + (" та ін." if len(r["authors"]) > 3 else "")
        lines.append(f"| {i} | {_cell(au)} | {r['year'] or ''} | {_cell(r['title'])} | {_cell(r['venue'])} | "
                     f"{r['cited_by']} | {_cell(r['doi'] or r['openalex_id'])} |")
    return "\n".join(lines) + "\n\n"


def append_log(cluster, block, log_dir=SEARCH_DIR, day=None):
    log_dir = Path(log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)
    path = log_dir / f"{day or date.today().isoformat()}-{cluster}.md"
    with open(path, "a", encoding="utf-8") as f:
        f.write(block)
    return path


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--query", required=True)
    ap.add_argument("--filter", action="append", default=[], help="OpenAlex filter k:v (repeatable)")
    ap.add_argument("--cluster", required=True)
    ap.add_argument("--per-page", type=int, default=25)
    ap.add_argument("--raw-dir", default=str(RAW_DIR))
    ap.add_argument("--log-dir", default=str(SEARCH_DIR))
    a = ap.parse_args(argv)
    raw = search(a.query, filters=a.filter, per_page=a.per_page, raw_dir=a.raw_dir)
    rows = summarize(raw)
    day = date.today().isoformat()
    path = append_log(a.cluster, render_block(a.query, _filter_string(a.filter), raw, rows, day),
                      log_dir=a.log_dir, day=day)
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"{len(rows)} results shown ({raw['meta']['count']} total) -> {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
