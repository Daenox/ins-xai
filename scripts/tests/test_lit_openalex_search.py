"""Tests for scripts/lit/openalex_search.py (offline fixture)."""
import json
import sys
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "lit"))
sys.path.insert(0, str(ROOT / "scripts" / "tests"))

import common  # noqa: E402
import openalex_search  # noqa: E402
from lit_helpers import FIXTURES, fake_http_get  # noqa: E402

QUERY = "explainable artificial intelligence intelligent tutoring system"


@pytest.fixture
def calls(monkeypatch):
    seen = []

    def spy(url, params=None, **kw):
        seen.append((url, dict(params or {})))
        return fake_http_get(url, params, **kw)

    monkeypatch.setattr(common, "http_get", spy)
    return seen


def test_search_builds_request_and_saves_raw_json(tmp_path, calls):
    raw = openalex_search.search(QUERY, filters={"from_publication_date": "2018-01-01"}, per_page=5,
                                 raw_dir=tmp_path)
    url, params = calls[0]
    assert url == "https://api.openalex.org/works"
    assert params["search"] == QUERY
    assert params["filter"] == "from_publication_date:2018-01-01"
    assert params["per-page"] == 5
    assert "mailto" not in params
    saved = list(tmp_path.glob(f"{date.today().isoformat()}-*.json"))
    assert len(saved) == 1
    assert json.loads(saved[0].read_text(encoding="utf-8")) == raw


def test_filters_accept_string_form(tmp_path, calls):
    openalex_search.search(QUERY, filters="type:article,is_oa:true", raw_dir=tmp_path)
    assert calls[0][1]["filter"] == "type:article,is_oa:true"


def test_different_filters_do_not_clobber_the_same_query(tmp_path, calls):
    openalex_search.search(QUERY, filters="type:article", raw_dir=tmp_path)
    openalex_search.search(QUERY, filters="type:book", raw_dir=tmp_path)
    assert len(list(tmp_path.glob("*.json"))) == 2


def test_summarize_fields():
    raw = json.loads((FIXTURES / "openalex_search_xai_its.json").read_text(encoding="utf-8"))
    rows = openalex_search.summarize(raw)
    assert len(rows) == len(raw["results"]) > 0
    r = rows[0]
    assert set(r) == {"openalex_id", "doi", "title", "year", "authors", "venue", "type", "cited_by", "oa_url"}
    assert r["openalex_id"].startswith("W") and "/" not in r["openalex_id"]
    assert not (r["doi"] or "").startswith("http")
    assert isinstance(r["authors"], list) and isinstance(r["cited_by"], int)
    assert r["title"] == raw["results"][0]["title"]


def test_summarize_handles_missing_fields():
    rows = openalex_search.summarize({"results": [{"id": "https://openalex.org/W1", "title": None,
                                                   "authorships": [], "primary_location": None}]})
    assert rows[0]["openalex_id"] == "W1" and rows[0]["doi"] == "" and rows[0]["oa_url"] == ""
    assert rows[0]["venue"] == "" and rows[0]["authors"] == []


def test_markdown_block_contains_query_filters_date_hits_and_table():
    raw = json.loads((FIXTURES / "openalex_search_xai_its.json").read_text(encoding="utf-8"))
    block = openalex_search.render_block(QUERY, "from_publication_date:2018-01-01", raw,
                                         openalex_search.summarize(raw), "2026-11-26")
    assert "OpenAlex" in block and QUERY in block and "from_publication_date:2018-01-01" in block
    assert "2026-11-26" in block
    assert str(raw["meta"]["count"]) in block
    assert "| # |" in block and block.count("\n|") >= len(raw["results"]) + 2


def test_cli_appends_block_to_cluster_log(tmp_path, calls):
    log = tmp_path / "logs"
    rc = openalex_search.main(["--query", QUERY, "--filter", "from_publication_date:2018-01-01",
                               "--cluster", "seed", "--per-page", "5", "--raw-dir", str(tmp_path / "raw"),
                               "--log-dir", str(log)])
    assert rc == 0
    md = log / f"{date.today().isoformat()}-seed.md"
    first = md.read_text(encoding="utf-8")
    openalex_search.main(["--query", QUERY, "--cluster", "seed", "--raw-dir", str(tmp_path / "raw"),
                          "--log-dir", str(log)])
    second = md.read_text(encoding="utf-8")
    assert second.startswith(first) and second.count("OpenAlex") >= 2  # appended, not overwritten


@pytest.mark.network
def test_real_openalex_search(tmp_path, monkeypatch):
    monkeypatch.undo()
    raw = openalex_search.search(QUERY, filters="from_publication_date:2018-01-01", per_page=3, raw_dir=tmp_path)
    rows = openalex_search.summarize(raw)
    assert 0 < len(rows) <= 3 and all(r["title"] for r in rows)
