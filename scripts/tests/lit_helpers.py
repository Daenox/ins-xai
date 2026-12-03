"""Shared helpers for the offline literature tests: map an HTTP request to a recorded fixture."""
import json
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "lit"))

import record_fixtures  # noqa: E402

FIXTURES = ROOT / "scripts" / "tests" / "fixtures" / "lit"


class FakeResponse:
    def __init__(self, text="", status_code=200, headers=None, content=None):
        self.text = text
        self.status_code = status_code
        self.headers = headers or {"content-type": "application/json"}
        self.content = content if content is not None else text.encode("utf-8")
        self.ok = status_code < 400

    def json(self):
        return json.loads(self.text)

    def iter_content(self, chunk_size=1 << 16):
        yield self.content

    def close(self):
        pass


def fixture_for(url, params=None):
    """Return the recorded fixture text for a request, or None (-> 404)."""
    params = params or {}
    if "api.crossref.org/works/" in url:
        name = record_fixtures.fixture_name("crossref", unquote(url.split("/works/", 1)[1]))
    elif "api.openalex.org/works/doi:" in url:
        name = record_fixtures.fixture_name("openalex", unquote(url.split("works/doi:", 1)[1]))
    elif "api.openalex.org/works" in url and "search" in params:
        name = record_fixtures.fixture_name("openalex_search", "xai-its")
    elif "arxiv.org/api/query" in url:
        name = record_fixtures.fixture_name("arxiv", params["id_list"])
    else:
        raise AssertionError(f"unexpected request in offline test: {url} {params}")
    path = FIXTURES / name
    return path.read_text(encoding="utf-8") if path.exists() else None


def fake_http_get(url, params=None, **kwargs):
    text = fixture_for(url, params)
    if text is None:
        return FakeResponse("{}", 404)
    ctype = "application/atom+xml" if "arxiv" in url else "application/json"
    return FakeResponse(text, 200, {"content-type": ctype})
