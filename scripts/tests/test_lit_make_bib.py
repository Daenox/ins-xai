"""Tests for scripts/lit/make_bib.py — meta.json -> biblatex .bib for kpi-thesis-dstu."""
import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "lit"))

import make_bib  # noqa: E402

ARTICLE = {
    "key": "okoli2004", "type": "article",
    "title": "The Delphi method as a research tool: an example, design considerations and applications",
    "authors": [{"family": "Okoli", "given": "Chitu"}, {"family": "Pawlowski", "given": "Suzanne D."}],
    "year": 2004, "container": "Information & Management", "volume": "42", "issue": "1", "pages": "15-29",
    "publisher": "Elsevier", "doi": "10.1016/j.im.2003.11.002", "url": "https://doi.org/10.1016/j.im.2003.11.002",
    "arxiv": "", "language": "en", "cluster": "seed", "accessed": "2026-11-26", "how_obtained": "crossref-api",
    "files": [], "verified": True, "verification": {},
}
ARXIV = {
    "key": "doshi-velez2017", "type": "online", "title": "Towards A Rigorous Science of Interpretable Machine Learning",
    "authors": [{"family": "Doshi-Velez", "given": "Finale"}, {"family": "Kim", "given": "Been"}],
    "year": 2017, "container": "arXiv", "volume": "", "issue": "", "pages": "", "publisher": "arXiv", "doi": "",
    "url": "https://arxiv.org/abs/1702.08608", "arxiv": "1702.08608", "language": "en", "cluster": "seed",
    "accessed": "2026-11-26", "how_obtained": "arxiv-api", "files": [], "verified": True, "verification": {},
}


def meta(base, **kw):
    m = copy.deepcopy(base)
    m.update(kw)
    return m


def test_article_entry_fields():
    e = make_bib.entry(ARTICLE)
    assert e.startswith("@article{okoli2004,\n")
    assert "  author = {Okoli, Chitu and Pawlowski, Suzanne D.},\n" in e
    assert "  journaltitle = {Information \\& Management},\n" in e
    assert "  year = {2004},\n" in e
    assert "  volume = {42},\n" in e
    assert "  number = {1},\n" in e            # Crossref issue -> biblatex number (prints «№»/no.)
    assert "  pages = {15--29},\n" in e
    assert "  doi = {10.1016/j.im.2003.11.002},\n" in e
    assert "  langid = {english},\n" in e
    assert "url =" not in e                    # the style prints the DOI instead of the URL
    assert "issue =" not in e and "\\&" not in e.split("doi")[1]
    assert e.rstrip().endswith("}")


def test_ukrainian_language_and_russian():
    assert "langid = {ukrainian}" in make_bib.entry(meta(ARTICLE, language="uk"))
    assert "langid = {russian}" in make_bib.entry(meta(ARTICLE, language="ru"))


def test_article_number_becomes_note_when_no_pages():
    e = make_bib.entry(meta(ARTICLE, pages="", article_number="59", issue="1"))
    assert "pages =" not in e and "  note = {Art. 59},\n" in e


def test_online_entry_has_url_and_urldate_but_no_doi():
    e = make_bib.entry(meta(ARXIV, key="owasp2025", arxiv="", publisher="OWASP", url="https://genai.owasp.org/x/"))
    assert e.startswith("@online{owasp2025,\n")
    assert "  url = {https://genai.owasp.org/x/},\n" in e
    assert "  urldate = {2026-11-26},\n" in e
    assert "  publisher = {OWASP},\n" in e
    assert "journaltitle" not in e and "doi =" not in e


def test_tex_special_characters_escaped_but_not_in_urls_and_dois():
    m = meta(ARTICLE, title="A & B: 50% of #1 costs $5_x {y} ~z ^w", doi="10.1000/a_b&c%d#e",
             url="https://x.org/a_b?c=1&d=2%20e#f")
    e = make_bib.entry(m)
    assert r"title = {A \& B: 50\% of \#1 costs \$5\_x \{y\} \textasciitilde{}z \textasciicircum{}w}" in e
    assert "doi = {10.1000/a_b&c%d#e}" in e
    online = make_bib.entry(meta(ARXIV, url="https://x.org/a_b?c=1&d=2%20e#f"))
    assert "url = {https://x.org/a_b?c=1&d=2%20e#f}" in online


def test_corporate_author_is_braced():
    e = make_bib.entry(meta(ARXIV, authors=[{"family": "World Health Organization", "given": ""}]))
    assert "author = {{World Health Organization}}" in e


def test_other_types_map_to_supported_biblatex_types():
    book = make_bib.entry(meta(ARTICLE, type="book", container="", publisher="Springer", pages="", volume="",
                               issue="", doi=""))
    assert book.startswith("@book{") and "publisher = {Springer}" in book
    inproc = make_bib.entry(meta(ARTICLE, type="inproceedings", container="Proc. LAK"))
    assert inproc.startswith("@inproceedings{") and "booktitle = {Proc. LAK}" in inproc
    thesis = make_bib.entry(meta(ARTICLE, type="thesis", publisher="KDPU"))
    assert thesis.startswith("@thesis{") and "institution = {KDPU}" in thesis
    report = make_bib.entry(meta(ARTICLE, type="report", publisher="UNESCO"))
    assert report.startswith("@report{") and "institution = {UNESCO}" in report
    legal = make_bib.entry(meta(ARXIV, type="legal", legal_type="Act", date="2017-03-02"))
    assert legal.startswith("@legal{")
    with pytest.raises(ValueError):
        make_bib.entry(meta(ARTICLE, type="podcast"))


def write_sources(root, metas):
    for m in metas:
        d = root / m["key"]
        d.mkdir(parents=True)
        (d / "meta.json").write_text(json.dumps(m, ensure_ascii=False), encoding="utf-8")


def test_build_only_verified_sorted_and_deterministic(tmp_path):
    write_sources(tmp_path, [meta(ARXIV), meta(ARTICLE, key="zzz2020", verified=False), ARTICLE,
                             meta(ARTICLE, key="other2020", cluster="other")])
    a = make_bib.build("seed", sources_dir=tmp_path)
    b = make_bib.build("seed", sources_dir=tmp_path)
    assert a == b
    assert a.index("@misc{doshi-velez2017") < a.index("@article{okoli2004")
    assert "zzz2020" not in a and "other2020" not in a
    full = make_bib.build("seed", sources_dir=tmp_path, include_unverified=True)
    assert "@article{zzz2020" in full and "other2020" not in full


def test_cli_writes_bib_file_and_reports_skipped(tmp_path, capsys):
    src, out = tmp_path / "src", tmp_path / "bib"
    src.mkdir()
    write_sources(src, [ARTICLE, meta(ARTICLE, key="zzz2020", verified=False)])
    assert make_bib.main(["--cluster", "seed", "--sources-dir", str(src), "--out-dir", str(out)]) == 0
    text = (out / "seed.bib").read_text(encoding="utf-8")
    assert "@article{okoli2004" in text and "zzz2020" not in text
    assert "zzz2020" in capsys.readouterr().out  # skipped (unverified) keys are reported
    make_bib.main(["--cluster", "seed", "--include-unverified", "--sources-dir", str(src), "--out-dir", str(out)])
    assert "zzz2020" in (out / "seed.bib").read_text(encoding="utf-8")


CHAPTER = meta(ARTICLE, key="barria-pineda2021", type="incollection", container="Artificial Intelligence in Education",
               series="Lecture Notes in Computer Science", volume="", issue="", pages="64-76",
               publisher="Springer International Publishing")


def test_chapter_booktitle_is_the_book_not_the_series():
    e = make_bib.entry(CHAPTER)
    assert e.startswith("@incollection{barria-pineda2021,\n")
    assert "  booktitle = {Artificial Intelligence in Education},\n" in e
    assert "journaltitle" not in e
    assert "series" not in e   # kpi-thesis-dstu.bbx prints no series field; the series stays in meta.json only


def test_retired_sources_are_left_out_of_all(tmp_path):
    write_sources(tmp_path, [ARTICLE, meta(ARTICLE, key="old2020", cluster="retired")])
    assert [m["key"] for m in make_bib.load_sources("all", tmp_path)] == ["okoli2004"]
    assert [m["key"] for m in make_bib.load_sources("retired", tmp_path)] == ["old2020"]


# ---------------------------------------------------------------------------------------------
# @legal in ДСТУ 8302:2015 form «Назва : Закон України від 18.12.2025 № 4742-IX» (lit-norm issue G-3).
# kpi-thesis-dstu.bbx prints «title : type від <date> № <number>»; it prints «від <year>» whenever
# the entry has a year, so a bare year gave «… від 2025 № 4742-IX».
# ---------------------------------------------------------------------------------------------
LAW = {
    "key": "law4742", "type": "legal", "title": "Про академічну доброчесність", "authors": [], "year": 2025,
    "container": "", "volume": "", "issue": "4742-IX", "pages": "", "publisher": "", "doi": "",
    "url": "https://zakon.rada.gov.ua/laws/show/4742-20", "arxiv": "", "language": "uk", "cluster": "norm-ua",
    "accessed": "2026-11-29", "how_obtained": "zakon.rada.gov.ua", "files": [], "verified": True,
    "verification": {}, "legal_type": "Закон України", "date": "2025-12-18", "number": "4742-IX",
}


def test_legal_act_has_type_full_date_and_number_but_no_year():
    e = make_bib.entry(LAW)
    assert e.startswith("@legal{law4742,\n")
    assert "  type = {Закон України},\n" in e
    assert "  date = {2025-12-18},\n" in e          # biber splits it; the style prints «від 18.12.2025»
    assert "  number = {4742-IX},\n" in e
    assert "year =" not in e                        # a year alone would print «від 2025»
    assert e.count("number =") == 1
    assert "  url = {https://zakon.rada.gov.ua/laws/show/4742-20},\n" in e


def test_legal_number_falls_back_to_issue():
    e = make_bib.entry(meta(LAW, number=None, issue="1556-р"))
    assert "  number = {1556-р},\n" in e


def test_legal_without_number_has_date_only():
    e = make_bib.entry(meta(LAW, number=None, issue=""))
    assert "  date = {2025-12-18},\n" in e and "number =" not in e


def test_legal_type_that_states_the_date_is_printed_alone():
    """Approval/amendment phrases carry their own dates and numbers: no second «від … №»."""
    t = ("затв. наказом Міністерства освіти і науки України від 19.02.2021 № 235 "
         "(у ред. наказу МОН від 17.08.2026 № 1430)")
    e = make_bib.entry(meta(LAW, key="top1430-2026", title="Типова освітня програма", legal_type=t,
                            date="2026-08-17", number="1430", issue="", year=2026))
    assert "  type = {" + t + "},\n" in e
    assert "  date =" not in e and "year =" not in e and "number =" not in e


def test_legal_act_whose_title_names_its_number():
    """EU acts: «Regulation (EU) 2016/679 … of 27 April 2016 …» already identifies the act."""
    title = ("Regulation (EU) 2016/679 of the European Parliament and of the Council of 27 April 2016 on the "
             "protection of natural persons")
    e = make_bib.entry(meta(LAW, key="gdpr2016", title=title, legal_type="Regulation (EU)", date="2016-04-27",
                            number="2016/679", issue="", year=2016, language="en"))
    assert "  type =" not in e and "  date =" not in e and "year =" not in e and "number =" not in e
    assert "  url = {https://zakon.rada.gov.ua/laws/show/4742-20},\n" in e


@pytest.mark.parametrize("patch", [
    {"date": None},                     # no date at all
    {"date": "2025"},                   # year only
    {"date": "18.12.2025"},             # not ISO
    {"legal_type": None},               # nothing to print after the colon
])
def test_legal_without_full_date_or_type_is_an_error(patch):
    with pytest.raises(ValueError, match="law4742"):
        make_bib.entry(meta(LAW, **patch))


def test_real_legal_sources_render_with_full_dates():
    """Every verified @legal meta.json in the repository yields a dated entry (never «від <year>»)."""
    import re
    metas = [json.loads(p.read_text(encoding="utf-8")) for p in (ROOT / "materials" / "sources").glob("*/meta.json")]
    legal = [m for m in metas if m.get("type") == "legal" and m.get("verified") and m.get("cluster") != "retired"]
    assert legal
    for m in legal:
        e = make_bib.entry(m)
        assert "year =" not in e, m["key"]
        dated = (re.search(r"  date = \{\d{4}-\d{2}-\d{2}\},", e)
                 or re.search(r"  type = \{[^\n]*\d{2}\.\d{2}\.\d{4}", e)
                 or (m.get("number") and m["number"] in m["title"]))
        assert dated, m["key"]


# ---------------------------------------------------------------------------------------------
# Review R1 (bib-r1): R1-012 arXiv year, R1-035 digraph initials, R1-037 published proceedings with editors,
# R1-038 ДСТУ form (prefix names, sort titles, report number/place/extent, issue ranges).
# ---------------------------------------------------------------------------------------------
def test_arxiv_preprint_is_misc_with_arxiv_id_year_and_url():
    """kpi-thesis-dstu's @online driver drops the year when there is a URL and prints «, arXiv.»; @misc prints
    «Title. arXiv:1702.08608. 2017. URL: … (дата звернення: …)» (R1-012)."""
    e = make_bib.entry(ARXIV)
    assert e.startswith("@misc{doshi-velez2017,\n")
    assert "  howpublished = {arXiv:1702.08608},\n" in e
    assert "  year = {2017},\n" in e
    assert "  url = {https://arxiv.org/abs/1702.08608},\n" in e
    assert "  urldate = {2026-11-26},\n" in e
    assert "publisher" not in e and "journaltitle" not in e and "doi =" not in e


def test_web_page_without_arxiv_id_stays_online():
    e = make_bib.entry(meta(ARXIV, key="flask2026", arxiv="", container="", publisher="", url="https://flask.example/"))
    assert e.startswith("@online{flask2026,\n") and "howpublished" not in e


def test_digraph_initial_is_kept_whole():
    """«Oleksandr Ye.» must print «O. Ye.», not «O. Y.» (R1-035). Biber ignores the {\\relax Ye} trick (it still
    gives «Y.»), so the name is written in biber's extended name format with explicit initials (given-i)."""
    e = make_bib.entry(meta(ARTICLE, authors=[{"family": "Kharchenko", "given": "Oleksandr Ye."},
                                              {"family": "Semerikov", "given": "Serhiy O."}]))
    assert ("  author = {family=Kharchenko, given={Oleksandr Ye.}, given-i={O\\bibinitperiod\\bibinitdelim Ye}"
            " and Semerikov, Serhiy O.},\n") in e


def test_editors_are_written_for_proceedings_and_chapters():
    e = make_bib.entry(meta(CHAPTER, editors=[{"family": "Linstone", "given": "Harold A."},
                                              {"family": "Turoff", "given": "Murray"}]))
    assert "  editor = {Linstone, Harold A. and Turoff, Murray},\n" in e
    assert "editor =" not in make_bib.entry(CHAPTER)


def test_sortname_sorts_a_prefixed_name_under_its_family_name():
    """«Gracht H. A. von der» is printed with the prefix last but the style's sort key starts with the prefix
    (sorted under V); sortname = {Gracht, Heiko A.} sorts it under G (R1-038)."""
    e = make_bib.entry(meta(ARTICLE, authors=[{"family": "von der Gracht", "given": "Heiko A."}],
                            sortname=[{"family": "Gracht", "given": "Heiko A."}]))
    assert "  sortname = {Gracht, Heiko A.},\n" in e
    assert "sortname" not in make_bib.entry(ARTICLE)


def test_sorttitle_is_written():
    e = make_bib.entry(meta(ARTICLE, sorttitle="Пайтон як засіб"))
    assert "  sorttitle = {Пайтон як засіб},\n" in e


def test_report_has_number_place_and_extent():
    e = make_bib.entry(meta(ARTICLE, type="report", publisher="National Institute of Standards and Technology",
                            issue="NISTIR 8312", place="Gaithersburg, MD", pagetotal="43", container="",
                            volume="", pages=""))
    assert "  number = {NISTIR 8312},\n" in e
    assert "  location = {Gaithersburg, MD},\n" in e
    assert "  pagetotal = {43},\n" in e
    assert e.index("institution =") < e.index("location =")


def test_journal_issue_range_uses_en_dash():
    e = make_bib.entry(meta(ARTICLE, issue="3-5"))
    assert "  number = {3–5},\n" in e
    assert "  number = {1/17756-26},\n" in make_bib.entry(meta(ARTICLE, type="report", issue="1/17756-26"))
