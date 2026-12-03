"""Tests for scripts/lit/add_source.py — meta.json + notes.md from Crossref / arXiv / OpenAlex (offline fixtures)."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "lit"))
sys.path.insert(0, str(ROOT / "scripts" / "tests"))

import add_source  # noqa: E402
import common  # noqa: E402
from lit_helpers import fake_http_get  # noqa: E402

REQUIRED = {"key", "type", "title", "authors", "year", "container", "volume", "issue", "pages", "publisher",
            "doi", "url", "arxiv", "language", "cluster", "accessed", "how_obtained", "files", "verified",
            "verification"}


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    monkeypatch.setattr(common, "http_get", fake_http_get)


def load(tmp_path, key):
    return json.loads((tmp_path / key / "meta.json").read_text(encoding="utf-8"))


def test_doi_article_from_crossref(tmp_path):
    meta = add_source.add_source("rudin2019", doi="10.1038/s42256-019-0048-x", cluster="seed", sources_dir=tmp_path)
    saved = load(tmp_path, "rudin2019")
    assert saved == meta
    assert REQUIRED <= set(saved)
    assert saved["type"] == "article"
    assert saved["title"].startswith("Stop explaining black box machine learning models")
    assert saved["authors"] == [{"family": "Rudin", "given": "Cynthia"}]
    assert saved["year"] == 2019
    assert saved["container"] == "Nature Machine Intelligence"
    assert (saved["volume"], saved["issue"], saved["pages"]) == ("1", "5", "206-215")
    assert saved["doi"] == "10.1038/s42256-019-0048-x"
    assert saved["language"] == "en"
    assert saved["cluster"] == "seed"
    assert len(saved["accessed"]) == 10
    assert saved["how_obtained"] == "crossref-api"
    assert saved["files"] == [] and saved["verified"] is False and saved["verification"] == {}


def test_html_entities_in_container_are_cleaned(tmp_path):
    add_source.add_source("okoli2004", doi="10.1016/j.im.2003.11.002", sources_dir=tmp_path)
    assert load(tmp_path, "okoli2004")["container"] == "Information & Management"


def test_article_number_when_no_page_range(tmp_path):
    add_source.add_source("kharchenko2025", doi="10.1007/s44217-025-01079-0", sources_dir=tmp_path)
    saved = load(tmp_path, "kharchenko2025")
    assert saved["pages"] in ("", None)
    assert saved["article_number"] == "59"
    assert saved["year"] == 2025


def test_doi_case_is_kept_as_given(tmp_path):
    add_source.add_source("corbett1995", doi="10.1007/BF01099821", sources_dir=tmp_path)
    assert load(tmp_path, "corbett1995")["doi"] == "10.1007/BF01099821"


def test_language_detected_from_title_script():
    assert add_source.detect_language("Навчання інформатики") == "uk"
    assert add_source.detect_language("Teaching web design") == "en"


def test_arxiv_record(tmp_path):
    add_source.add_source("doshi-velez2017", arxiv="1702.08608", sources_dir=tmp_path)
    saved = load(tmp_path, "doshi-velez2017")
    assert saved["type"] == "online"
    assert saved["title"] == "Towards A Rigorous Science of Interpretable Machine Learning"
    assert saved["authors"][0] == {"family": "Doshi-Velez", "given": "Finale"}
    assert saved["authors"][1] == {"family": "Kim", "given": "Been"}
    assert saved["year"] == 2017
    assert saved["arxiv"] == "1702.08608"
    assert saved["url"] == "https://arxiv.org/abs/1702.08608"
    assert saved["publisher"] == "arXiv" and saved["doi"] in ("", None)
    assert saved["how_obtained"] == "arxiv-api"


def test_arxiv_comment_about_published_version_is_kept(tmp_path):
    add_source.add_source("swamy2022", arxiv="2212.08955", sources_dir=tmp_path)
    saved = load(tmp_path, "swamy2022")
    assert "LAK 2023" in saved.get("arxiv_comment", "")


def test_notes_template_created_and_never_overwritten(tmp_path):
    add_source.add_source("miller2019", doi="10.1016/j.artint.2018.07.007", sources_dir=tmp_path)
    notes = tmp_path / "miller2019" / "notes.md"
    text = notes.read_text(encoding="utf-8")
    assert "| Твердження" in text and "Сторінка" in text and "Цитата" in text
    notes.write_text("MY NOTES", encoding="utf-8")
    add_source.add_source("miller2019", doi="10.1016/j.artint.2018.07.007", sources_dir=tmp_path, force=True)
    assert notes.read_text(encoding="utf-8") == "MY NOTES"


def test_existing_meta_is_not_overwritten_without_force(tmp_path):
    add_source.add_source("miller2019", doi="10.1016/j.artint.2018.07.007", sources_dir=tmp_path)
    with pytest.raises(FileExistsError):
        add_source.add_source("miller2019", doi="10.1016/j.artint.2018.07.007", sources_dir=tmp_path)


def test_invalid_key_rejected(tmp_path):
    with pytest.raises(ValueError):
        add_source.add_source("Miller-2019", doi="10.1016/j.artint.2018.07.007", sources_dir=tmp_path)
    assert not any(tmp_path.iterdir())


def test_unknown_doi_is_an_error_and_writes_nothing(tmp_path):
    with pytest.raises(LookupError):
        add_source.add_source("nobody2000", doi="10.9999/does-not-exist", sources_dir=tmp_path)
    assert not (tmp_path / "nobody2000").exists()


def test_needs_an_identifier(tmp_path):
    with pytest.raises(ValueError):
        add_source.add_source("nobody2000", sources_dir=tmp_path)


def test_url_only_requires_manual_fields(tmp_path):
    with pytest.raises(ValueError):
        add_source.add_source("anon2024", url="https://example.org/page", sources_dir=tmp_path)
    meta = add_source.add_source("anon2024", url="https://example.org/page", sources_dir=tmp_path,
                                 overrides={"title": "Page", "year": 2024, "type": "online",
                                            "authors": [{"family": "Anon", "given": "A."}]})
    assert meta["url"] == "https://example.org/page" and meta["how_obtained"] == "manual"


def make_pdf(path, text):
    fitz = pytest.importorskip("fitz")
    doc = fitz.open()
    doc.new_page().insert_text((72, 72), text)
    doc.save(path)


def test_local_file_is_copied_hashed_and_title_checked(tmp_path):
    pdf = tmp_path / "paper.pdf"
    make_pdf(pdf, "Explanation in artificial intelligence: Insights from the social sciences")
    out = tmp_path / "src"
    meta = add_source.add_source("miller2019", doi="10.1016/j.artint.2018.07.007", file=pdf, sources_dir=out)
    f = meta["files"][0]
    assert f["name"] == "file.pdf" and f["size"] == pdf.stat().st_size
    assert f["sha256"] == common.sha256_file(pdf)
    assert (out / "miller2019" / "file.pdf").read_bytes() == pdf.read_bytes()
    assert pdf.exists()  # copied, not moved
    assert meta["how_obtained"].startswith("crossref-api; local file")


def test_local_file_with_wrong_title_is_refused(tmp_path):
    pdf = tmp_path / "other.pdf"
    make_pdf(pdf, "Something else entirely")
    with pytest.raises(ValueError):
        add_source.add_source("miller2019", doi="10.1016/j.artint.2018.07.007", file=pdf, sources_dir=tmp_path / "s")
    assert not (tmp_path / "s" / "miller2019").exists()


def test_title_check_normalization_tolerates_ligatures():
    # PDF text layers often contain U+FB01 for "fi" (found with Miller 2019: "Artiﬁcial")
    assert add_source._norm_alnum("Artiﬁcial Intelligence") == add_source._norm_alnum("Artificial intelligence")


def test_notes_template_has_plan_header_and_id_column(tmp_path):
    # literature-plan.md § 3.1: header lines Прочитано/Обмеження/Кластер and an ID column
    add_source.add_source("miller2019", doi="10.1016/j.artint.2018.07.007", cluster="xai-core",
                          sources_dir=tmp_path)
    text = (tmp_path / "miller2019" / "notes.md").read_text(encoding="utf-8")
    assert "Прочитано:" in text and "Обмеження:" in text
    assert "Кластер: xai-core." in text
    assert "| ID | Твердження (як у роботі, українською) | Сторінка | Цитата (дослівно, мовою джерела, ≤ 30 слів) |" in text


CHAPTER = {"type": "book-chapter", "title": ["Explainable recommendations in a personalized programming practice system"],
           "author": [{"family": "Barria-Pineda", "given": "Jordan"}], "issued": {"date-parts": [[2021]]},
           "container-title": ["Lecture Notes in Computer Science", "Artificial Intelligence in Education"],
           "page": "64-76", "publisher": "Springer International Publishing"}


def test_book_chapter_book_title_is_not_the_series():
    m = add_source.from_crossref(CHAPTER, "10.1007/978-3-030-78292-4_6")
    assert m["type"] == "incollection"
    assert m["container"] == "Artificial Intelligence in Education"
    assert m["series"] == "Lecture Notes in Computer Science"


def test_book_part_is_a_chapter_too():
    m = add_source.from_crossref({**CHAPTER, "type": "book-part"}, "10.1/x")
    assert (m["type"], m["container"], m["series"]) == (
        "incollection", "Artificial Intelligence in Education", "Lecture Notes in Computer Science")


def test_single_container_title_has_no_series():
    m = add_source.from_crossref({**CHAPTER, "container-title": ["Artificial Intelligence in Education"]}, "10.1/x")
    assert m["container"] == "Artificial Intelligence in Education"
    assert "series" not in m


def test_journal_article_with_two_container_titles_keeps_the_first():
    msg = {**CHAPTER, "type": "journal-article", "container-title": ["Computers and Education: Artificial Intelligence",
                                                                      "Comput. Educ.: Artif. Intell."]}
    m = add_source.from_crossref(msg, "10.1/x")
    assert m["container"] == "Computers and Education: Artificial Intelligence"
    assert "series" not in m
