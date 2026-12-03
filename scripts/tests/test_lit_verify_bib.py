"""Tests for scripts/lit/verify_bib.py — metadata verification against Crossref / OpenAlex / arXiv (offline fixtures)."""
import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "lit"))
sys.path.insert(0, str(ROOT / "scripts" / "tests"))

import add_source  # noqa: E402
import common  # noqa: E402
import verify_bib  # noqa: E402
from lit_helpers import FakeResponse, fake_http_get  # noqa: E402

DOIS = {"ed": "10.31812/ed.1061", "de": "10.1007/s44217-025-01079-0", "caeai": "10.1016/j.caeai.2022.100074",
        "miller": "10.1016/j.artint.2018.07.007", "rudin": "10.1038/s42256-019-0048-x",
        "corbett": "10.1007/BF01099821", "okoli": "10.1016/j.im.2003.11.002"}
ARXIV = ["1807.00154", "2212.08955", "1702.08608"]


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    monkeypatch.setattr(common, "http_get", fake_http_get)


def make(tmp_path, key, **kw):
    return add_source.add_source(key, sources_dir=tmp_path, **kw)


@pytest.mark.parametrize("name", sorted(DOIS))
def test_every_seed_doi_verifies_offline(tmp_path, name):
    m = make(tmp_path, "x2000", doi=DOIS[name])
    r = verify_bib.verify(m)
    assert r["mismatches"] == [], r
    assert {"title", "first_author", "year"} <= set(r["fields_ok"])
    assert r["source"] == "crossref+openalex"
    assert r["checked_at"]


@pytest.mark.parametrize("aid", ARXIV)
def test_every_seed_arxiv_verifies_against_the_arxiv_api(tmp_path, aid):
    m = make(tmp_path, "x2000", arxiv=aid)
    r = verify_bib.verify(m)
    assert r["mismatches"] == [], r
    assert r["source"] == "arxiv"


def test_year_off_by_one_between_sources_is_flagged_not_failed(tmp_path):
    m = make(tmp_path, "miller2019", doi=DOIS["miller"])  # Crossref 2019, OpenAlex 2018
    r = verify_bib.verify(m)
    assert r["mismatches"] == []
    assert any("year" in f for f in r["flags"])


def corrupted(tmp_path, **kw):
    m = make(tmp_path, "rudin2019", doi=DOIS["rudin"])
    m = copy.deepcopy(m)
    m.update(kw)
    return verify_bib.verify(m)


def fields(result):
    return {x["field"] for x in result["mismatches"]}


def test_wrong_title_fails(tmp_path):
    assert "title" in fields(corrupted(tmp_path, title="Completely different paper about tutoring"))


def test_small_title_difference_passes(tmp_path):
    m = make(tmp_path, "rudin2019", doi=DOIS["rudin"])
    m["title"] = m["title"].replace("Stop explaining", "Stop Explaining")
    assert verify_bib.verify(m)["mismatches"] == []


def test_year_plus_one_flagged_but_passes(tmp_path):
    r = corrupted(tmp_path, year=2020)
    assert r["mismatches"] == [] and any("year" in f for f in r["flags"])


def test_year_plus_two_fails(tmp_path):
    assert "year" in fields(corrupted(tmp_path, year=2021))


def test_wrong_first_author_fails(tmp_path):
    assert "first_author" in fields(corrupted(tmp_path, authors=[{"family": "Smith", "given": "J."}]))


def test_wrong_volume_pages_container_fail(tmp_path):
    r = corrupted(tmp_path, volume="9", pages="1-2", container="Nature Communications")
    assert {"volume", "pages", "container"} <= fields(r)


def test_missing_volume_in_meta_is_a_mismatch(tmp_path):
    assert "volume" in fields(corrupted(tmp_path, volume=""))


def test_unresolvable_doi_fails(tmp_path):
    m = make(tmp_path, "rudin2019", doi=DOIS["rudin"])
    m = dict(m, doi="10.9999/nope")
    r = verify_bib.verify(m)
    assert r["mismatches"] and r["mismatches"][0]["field"] == "doi"


def test_openalex_missing_is_only_a_flag(tmp_path, monkeypatch):
    m = make(tmp_path, "rudin2019", doi=DOIS["rudin"])

    def no_openalex(url, params=None, **kw):
        return FakeResponse("{}", 404) if "openalex" in url else fake_http_get(url, params, **kw)

    monkeypatch.setattr(common, "http_get", no_openalex)
    r = verify_bib.verify(m)
    assert r["mismatches"] == [] and any("openalex" in f.lower() for f in r["flags"])


def test_non_doi_source_needs_file_and_accessed_date(tmp_path):
    base = {"key": "anon2024", "type": "online", "title": "Page", "authors": [], "year": 2024, "doi": "",
            "arxiv": "", "url": "https://example.org", "accessed": "2026-11-26", "files": [], "container": "",
            "volume": "", "issue": "", "pages": "", "language": "en"}
    assert "files" in fields(verify_bib.verify(base))
    ok = dict(base, files=[{"name": "page.html", "sha256": "0" * 64, "size": 10}])
    r = verify_bib.verify(ok)
    assert r["mismatches"] == [] and r["source"] == "local-files"
    assert "accessed" in fields(verify_bib.verify(dict(ok, accessed="")))


def test_verify_source_updates_meta_and_report(tmp_path):
    make(tmp_path, "rudin2019", doi=DOIS["rudin"])
    make(tmp_path, "bad2019", doi=DOIS["rudin"])
    p = tmp_path / "bad2019" / "meta.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    d["verified"] = True            # stale flag must be reset on a failed check
    d["title"] = "Totally unrelated title here"
    p.write_text(json.dumps(d), encoding="utf-8")
    report = verify_bib.verify_all(tmp_path, report_dir=tmp_path / "logs")
    good = json.loads((tmp_path / "rudin2019" / "meta.json").read_text(encoding="utf-8"))
    bad = json.loads(p.read_text(encoding="utf-8"))
    assert good["verified"] is True and good["verification"]["mismatches"] == []
    assert bad["verified"] is False and bad["verification"]["mismatches"]
    assert report["failed"] == ["bad2019"] and report["verified"] == ["rudin2019"]
    files = list((tmp_path / "logs").glob("verify_bib-*.json"))
    assert len(files) == 1 and json.loads(files[0].read_text(encoding="utf-8")) == report


def test_cli_exit_code(tmp_path):
    make(tmp_path, "rudin2019", doi=DOIS["rudin"])
    assert verify_bib.main(["--sources-dir", str(tmp_path), "--report-dir", str(tmp_path / "l")]) == 0
    p = tmp_path / "rudin2019" / "meta.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    d["year"] = 1999
    p.write_text(json.dumps(d), encoding="utf-8")
    assert verify_bib.main(["--sources-dir", str(tmp_path), "--report-dir", str(tmp_path / "l")]) == 1


def test_keys_filter(tmp_path):
    make(tmp_path, "rudin2019", doi=DOIS["rudin"])
    make(tmp_path, "miller2019", doi=DOIS["miller"])
    report = verify_bib.verify_all(tmp_path, keys=["miller2019"], report_dir=tmp_path / "l")
    assert report["verified"] == ["miller2019"]
    assert json.loads((tmp_path / "rudin2019" / "meta.json").read_text(encoding="utf-8"))["verified"] is False


@pytest.mark.network
def test_real_apis_verify_seed_sources(tmp_path, monkeypatch):
    monkeypatch.undo()  # drop the offline fixture patch: talk to the real Crossref / OpenAlex / arXiv
    add_source.add_source("rudin2019", doi=DOIS["rudin"], sources_dir=tmp_path)
    add_source.add_source("doshi-velez2017", arxiv="1702.08608", sources_dir=tmp_path)
    report = verify_bib.verify_all(tmp_path, report_dir=tmp_path / "l")
    assert report["failed"] == [] and sorted(report["verified"]) == ["doshi-velez2017", "rudin2019"]


# --- Registry quirks seen in batch 1 (2026-11-28): Crossref subtitles, OpenAlex name splits and venue names ---
PROC_DOI = "10.1145/0000000.0000001"


def cr_msg(**kw):
    msg = {"type": "proceedings-article", "title": ["Intelligent tutoring systems for programming education"],
           "subtitle": ["a systematic review"], "author": [{"family": "Barredo Arrieta", "given": "Alejandro"}],
           "issued": {"date-parts": [[2018]]},
           "container-title": ["Proceedings of the 20th Australasian Computing Education Conference"],
           "page": "53-62", "publisher": "ACM"}
    msg.update(kw)
    return msg


def oa_work(**kw):
    work = {"id": "https://openalex.org/W1", "type": "article",
            "title": "Intelligent tutoring systems for programming education: a systematic review",
            "authorships": [{"author": {"display_name": "Alejandro Barredo Arrieta"}}], "publication_year": 2018,
            "primary_location": {"source": {"display_name": "Australasian Computing Education Conference"}},
            "biblio": {"first_page": "53", "last_page": "62"}}
    work.update(kw)
    return work


def serve(monkeypatch, crossref, openalex):
    def get(url, params=None, **kw):
        if "api.crossref.org" in url:
            return FakeResponse(json.dumps({"message": crossref}))
        if "api.openalex.org" in url:
            return FakeResponse(json.dumps(openalex))
        raise AssertionError(url)
    monkeypatch.setattr(common, "http_get", get)


def meta_from(msg, **kw):
    m = add_source.from_crossref(msg, PROC_DOI)
    m.update(key="crow2018", **kw)
    return m


def test_crossref_subtitle_is_part_of_the_title():
    assert add_source.from_crossref(cr_msg(), PROC_DOI)["title"] == (
        "Intelligent tutoring systems for programming education: a systematic review")


def test_crossref_subtitle_already_in_the_title_is_not_repeated():
    msg = cr_msg(title=["Intelligent tutoring systems for programming education: a systematic review"])
    assert add_source.from_crossref(msg, PROC_DOI)["title"].count("systematic review") == 1


def test_full_title_with_subtitle_verifies(monkeypatch):
    serve(monkeypatch, cr_msg(), oa_work())
    assert verify_bib.verify(meta_from(cr_msg()))["mismatches"] == []


def test_title_missing_its_subtitle_fails(monkeypatch):
    serve(monkeypatch, cr_msg(), oa_work())
    r = verify_bib.verify(meta_from(cr_msg(), title="Intelligent tutoring systems for programming education"))
    assert "title" in fields(r)


def test_compound_family_name_split_by_openalex_is_flagged_not_failed(monkeypatch):
    serve(monkeypatch, cr_msg(), oa_work())                 # OpenAlex splits off "Arrieta" as the family name
    r = verify_bib.verify(meta_from(cr_msg()))
    assert r["mismatches"] == [] and "first_author" in r["fields_ok"]
    assert any("first_author" in f for f in r["flags"])


def test_family_name_ending_inside_a_word_still_fails(monkeypatch):
    msg = cr_msg(author=[{"family": "Goldsmith", "given": "John"}])
    serve(monkeypatch, msg, oa_work(authorships=[{"author": {"display_name": "John Smith"}}]))
    r = verify_bib.verify(meta_from(msg))
    assert any(m["field"] == "first_author" and m["source"] == "openalex" for m in r["mismatches"])


def test_compound_family_name_is_not_relaxed_for_crossref(monkeypatch):
    serve(monkeypatch, cr_msg(author=[{"family": "Arrieta", "given": "Alejandro"}]), oa_work())
    r = verify_bib.verify(meta_from(cr_msg()))
    assert any(m["field"] == "first_author" and m["source"] == "crossref" for m in r["mismatches"])


def test_proceedings_venue_name_from_openalex_is_a_flag_not_a_mismatch(monkeypatch):
    serve(monkeypatch, cr_msg(), oa_work())
    r = verify_bib.verify(meta_from(cr_msg()))
    assert "container" not in fields(r)
    assert any("container" in f and "openalex" in f for f in r["flags"])


def test_proceedings_container_is_still_checked_against_crossref(monkeypatch):
    serve(monkeypatch, cr_msg(), oa_work())
    r = verify_bib.verify(meta_from(cr_msg(), container="Proceedings of Something Else Entirely 2019"))
    assert any(m["field"] == "container" and m["source"] == "crossref" for m in r["mismatches"])


def test_article_container_differing_in_openalex_still_fails(monkeypatch):
    msg = cr_msg(type="journal-article", **{"container-title": ["Information Fusion"]})
    serve(monkeypatch, msg, oa_work(primary_location={"source": {"display_name": "Knowledge-Based Systems"}}))
    r = verify_bib.verify(meta_from(msg))
    assert any(m["field"] == "container" and m["source"] == "openalex" for m in r["mismatches"])


def test_crossref_standfirst_subtitle_is_flagged_when_openalex_agrees_with_the_main_title(monkeypatch):
    msg = cr_msg(type="journal-article", title=["The Mythos of Model Interpretability"],
                 subtitle=["In machine learning, the concept of interpretability is both important and slippery."],
                 **{"container-title": ["Queue"]})
    serve(monkeypatch, msg, oa_work(title="The Mythos of Model Interpretability",
                                     primary_location={"source": {"display_name": "Queue"}}))
    r = verify_bib.verify(meta_from(msg, title="The Mythos of Model Interpretability"))
    assert r["mismatches"] == [] and "title" in r["fields_ok"]
    assert any("subtitle" in f for f in r["flags"])


def test_main_title_alone_still_fails_when_openalex_has_the_subtitle(monkeypatch):
    serve(monkeypatch, cr_msg(), oa_work())
    r = verify_bib.verify(meta_from(cr_msg(), title="Intelligent tutoring systems for programming education"))
    assert [m["source"] for m in r["mismatches"] if m["field"] == "title"] == ["openalex"]


def chapter_msg(**kw):
    return cr_msg(type="book-chapter", subtitle=[],
                  **{"container-title": ["Lecture Notes in Computer Science", "Artificial Intelligence in Education"],
                     **kw})


def test_book_chapter_series_name_from_openalex_is_a_flag(monkeypatch):
    msg = chapter_msg()
    serve(monkeypatch, msg, oa_work(type="book-chapter", title=msg["title"][0],
                                     primary_location={"source": {"display_name": "Lecture Notes in Computer Science"}}))
    r = verify_bib.verify(meta_from(msg))
    assert r["mismatches"] == []
    assert any("container" in f and "openalex" in f for f in r["flags"])


def test_book_chapter_with_the_series_as_its_book_title_fails_against_crossref(monkeypatch):
    msg = chapter_msg()
    serve(monkeypatch, msg, oa_work(type="book-chapter", title=msg["title"][0]))
    r = verify_bib.verify(meta_from(msg, container="Lecture Notes in Computer Science"))
    assert any(m["field"] == "container" and m["source"] == "crossref" for m in r["mismatches"])


ORG_FIRST = cr_msg(type="journal-article", subtitle=[], **{"container-title": ["IPSI Transactions on Internet Research"]},
                   author=[{"name": "University of Novi Sad (Serbia), Faculty of Sciences", "sequence": "first"},
                           {"family": "Radaković", "given": "Davorka", "sequence": "first"}])
PERSONS = [{"family": "Radaković", "given": "Davorka"}]
OVERRIDE = [{"field": "first_author", "source": "crossref",
             "reason": "Crossref registers the affiliation as an author; the paper (p. 47) and OpenAlex list Radaković"}]


def org_first_oa(first="Davorka Radaković"):
    return oa_work(title=ORG_FIRST["title"][0], authorships=[{"author": {"display_name": first}}],
                   primary_location={"source": {"display_name": "IPSI Transactions on Internet Research"}})


def test_registry_error_without_override_fails(monkeypatch):
    serve(monkeypatch, ORG_FIRST, org_first_oa())
    r = verify_bib.verify(meta_from(ORG_FIRST, authors=PERSONS))
    assert [(m["field"], m["source"]) for m in r["mismatches"]] == [("first_author", "crossref")]


def test_documented_override_confirmed_by_the_other_registry_is_a_flag(monkeypatch):
    serve(monkeypatch, ORG_FIRST, org_first_oa())
    r = verify_bib.verify(meta_from(ORG_FIRST, authors=PERSONS, verification_override=OVERRIDE))
    assert r["mismatches"] == []
    assert any(f.startswith("override: first_author (crossref)") and "affiliation" in f for f in r["flags"])


def test_override_needs_confirmation_by_the_other_registry(monkeypatch):
    serve(monkeypatch, ORG_FIRST, org_first_oa(first="Somebody Else"))
    r = verify_bib.verify(meta_from(ORG_FIRST, authors=PERSONS, verification_override=OVERRIDE))
    assert ("first_author", "crossref") in [(m["field"], m["source"]) for m in r["mismatches"]]


def test_override_for_another_field_or_without_reason_does_not_apply(monkeypatch):
    serve(monkeypatch, ORG_FIRST, org_first_oa())
    for bad in ([{**OVERRIDE[0], "field": "title"}], [{**OVERRIDE[0], "reason": ""}],
                [{**OVERRIDE[0], "source": "openalex"}]):
        r = verify_bib.verify(meta_from(ORG_FIRST, authors=PERSONS, verification_override=bad))
        assert [(m["field"], m["source"]) for m in r["mismatches"]] == [("first_author", "crossref")], bad
