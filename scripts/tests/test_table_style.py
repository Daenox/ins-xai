"""Tests for scripts/thesis/table_style.py (Task T7 of docs/plans/2026-12-02-author-revisions.md).

The tool rewrites the hand-written table and figure blocks of the thesis (author items 11, 13, 18, D56, D57):
a `table` float with a `tabular` becomes an in-text `longtable` (caption and label in the first head, head row
repeated after `\\tablecontinued{n}`), head cells become `\\thd{...}`, local `\\tabcolsep` settings go, figures get
`[htb]` and `\\centering`. Blocks it cannot convert safely are flagged and left byte-for-byte untouched.
"""
import re
import sys
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "thesis"))

import table_style as ts  # noqa: E402


def labels(text):
    return Counter(re.findall(r"\\label\{([^}]*)\}", text))


def conv(text):
    res = ts.convert(text, "x.tex")
    return res.text, res


SIMPLE = r"""Текст перед таблицею.

\begin{table}[!htb]
  \caption{Назва таблиці}\label{tab:a}
  \begin{tabular}{|>{\raggedright\arraybackslash}p{3.0cm}|>{\raggedright\arraybackslash}p{4.0cm}|}
  \hline
  Перша & Друга \\ \hline
  a & b \\ \hline % src: k#1
  c & d \\ \hline
  \end{tabular}
\end{table}

Текст після.
"""

SIMPLE_OUT = r"""Текст перед таблицею.

\begin{longtable}{|>{\raggedright\arraybackslash}p{3.0cm}|>{\raggedright\arraybackslash}p{4.0cm}|}
  \caption{Назва таблиці}\label{tab:a}\\
  \hline
  \thd{Перша} & \thd{Друга} \\ \hline
  \endfirsthead
  \tablecontinued{2}
  \hline
  \thd{Перша} & \thd{Друга} \\ \hline
  \endhead
  a & b \\ \hline % src: k#1
  c & d \\ \hline
\end{longtable}

Текст після.
"""


# ---------------------------------------------------------------- float -> longtable

def test_float_becomes_longtable_exactly():
    out, res = conv(SIMPLE)
    assert out == SIMPLE_OUT
    assert not res.flags


def test_caption_and_label_on_separate_lines_with_comment_keep_marker():
    src = SIMPLE.replace(r"  \caption{Назва таблиці}\label{tab:a}",
                         "  \\caption{Назва таблиці} % src: k#2; k#3\n  \\label{tab:a}")
    out, _ = conv(src)
    assert "  \\caption{Назва таблиці} % src: k#2; k#3\n  \\label{tab:a}\\\\\n  \\hline" in out


def test_label_with_trailing_comment_gets_row_end_before_comment():
    src = SIMPLE.replace(r"\label{tab:a}", r"\label{tab:a} % c")
    out, _ = conv(src)
    assert r"\label{tab:a}\\ % c" in out


def test_head_repeated_after_tablecontinued_with_column_count():
    out, _ = conv(SIMPLE)
    assert out.count(r"\tablecontinued{2}") == 1
    first, rest = out.split(r"\endfirsthead")
    assert r"\thd{Перша}" in first and r"\thd{Перша}" in rest.split(r"\endhead")[0]


def test_notes_after_table_stay_after_longtable():
    src = SIMPLE.replace("  \\end{tabular}\n",
                         "  \\end{tabular}\n  Примітка. Джерело~-- автор. % src: k#9\n")
    out, _ = conv(src)
    assert "\\end{longtable}\nПримітка. Джерело~-- автор. % src: k#9\n" in out.replace("\n\n", "\n")
    assert out.index(r"\end{longtable}") < out.index("Примітка")


def test_centering_and_known_preamble_lines_dropped_comments_kept():
    src = SIMPLE.replace("  \\caption", "  \\centering\n  \\setlength{\\tabcolsep}{3pt}\n"
                                         "  \\kdpuapptextfont   % скидання шрифту\n  % src: keep#1\n  \\caption")
    out, res = conv(src)
    assert "tabcolsep" not in out and "centering" not in out and "kdpuapptextfont" not in out
    assert "% src: keep#1" in out
    assert any("kdpuapptextfont" in n for n in res.notes)
    assert not res.flags


def test_multicolumn_head_cell_wraps_text_only():
    src = SIMPLE.replace(r"Перша & Друга \\", r"\multicolumn{1}{|c|}{Усе разом} & Друга \\")
    out, _ = conv(src)
    assert r"\multicolumn{1}{|c|}{\thd{Усе разом}} & \thd{Друга} \\ \hline" in out
    assert r"\tablecontinued{2}" in out


def test_nested_braces_and_math_in_head_cells():
    src = SIMPLE.replace(r"Перша & Друга \\", r"$S_{\mathrm{XAI}}$ & \texttt{a\_b}, ще \\")
    out, _ = conv(src)
    assert r"\thd{$S_{\mathrm{XAI}}$} & \thd{\texttt{a\_b}, ще} \\ \hline" in out


def test_empty_head_cell_stays_empty():
    src = SIMPLE.replace(r"Перша & Друга \\", r" & Друга \\")
    out, res = conv(src)
    assert r" & \thd{Друга} \\ \hline" in out and not res.flags


def test_column_spec_with_repeat_counts_columns():
    spec = r"|>{\raggedright\arraybackslash}p{7.0cm}|*{6}{c|}c|c|>{\centering\arraybackslash}p{2.6cm}|c|"
    assert ts.count_columns(spec) == 11
    assert ts.count_columns(r"|p{1cm}|l|@{}r@{}|") == 3
    assert ts.count_columns(r"|>{\raggedright\arraybackslash}p{4.6cm}|*{6}{c|}c|c|>{\raggedright\arraybackslash}p{2.2cm}|c|"
                            r">{\centering\arraybackslash}p{1.0cm}|>{\centering\arraybackslash}p{1.0cm}|") == 13


def test_body_rows_and_labels_preserved():
    out, _ = conv(SIMPLE)
    assert labels(out) == labels(SIMPLE)
    assert "  a & b \\\\ \\hline % src: k#1\n" in out


# ---------------------------------------------------------------- existing longtables

LT = r"""\begin{longtable}{|>{\raggedright\arraybackslash}p{3.0cm}|>{\raggedright\arraybackslash}p{4.0cm}|}
  \caption{Назва}\label{tab:lt}\\
  \hline
  Обмеження & Зміст і наслідок \\ \hline
  \endfirsthead
  \tablecontinued{2}
  \hline
  Обмеження & Зміст і наслідок \\ \hline
  \endhead
  % Загрози T1
  x & y \\ \hline
\end{longtable}
"""


def test_existing_longtable_heads_get_thd_in_both_heads():
    out, res = conv(LT)
    assert out.count(r"\thd{Обмеження} & \thd{Зміст і наслідок}") == 2
    assert "  % Загрози T1\n  x & y \\\\ \\hline\n" in out
    assert not res.flags


def test_brace_wrapper_with_tabcolsep_removed_from_longtable():
    src = "{\\setlength{\\tabcolsep}{3pt}\n" + LT.rstrip("\n") + "}\n\nДалі.\n"
    out, res = conv(src)
    assert "tabcolsep" not in out
    assert out.startswith("\\begin{longtable}") and out.rstrip().endswith("Далі.")
    assert "\\end{longtable}\n\nДалі." in out
    assert not res.flags


def test_begingroup_wrapper_with_tabcolsep_removed_from_longtable():
    src = "\\begingroup\\setlength{\\tabcolsep}{4pt}\n" + LT + "\\endgroup\n\nДалі.\n"
    out, res = conv(src)
    assert "tabcolsep" not in out and "endgroup" not in out and "begingroup" not in out
    assert not res.flags


def test_unrelated_begingroup_is_not_touched():
    src = "\\begingroup\n" + LT + "\\endgroup\n"
    out, _ = conv(src)
    assert out.startswith("\\begingroup\n") and out.endswith("\\endgroup\n")


def test_tabcolsep_in_dimexpr_is_not_an_assignment():
    src = LT.replace("x & y \\\\ \\hline",
                     r"\multicolumn{2}{|>{\raggedright\arraybackslash}p{\dimexpr 7cm+2\tabcolsep\relax}|}{Приклад} \\ \hline")
    out, res = conv(src)
    assert r"2\tabcolsep" in out and not res.flags


def test_longtable_with_wrong_tablecontinued_count_is_flagged_unchanged():
    src = LT.replace(r"\tablecontinued{2}", r"\tablecontinued{3}")
    out, res = conv(src)
    assert out == src
    assert [f.code for f in res.flags] == ["head-colcount"]


def test_longtable_without_endfirsthead_is_flagged():
    src = LT.replace("  \\endfirsthead\n", "").replace("  \\endhead\n", "")
    out, res = conv(src)
    assert out == src
    assert res.flags and res.flags[0].code in ("no-head", "two-row-head")


# ---------------------------------------------------------------- figures

FIG = r"""\begin{figure}[!htb]
  \centering
  \input{figures/tikz/x}
  \caption{Рис}
  \label{fig:x}
\end{figure}
"""


def test_figure_placement_normalised_centering_kept():
    out, res = conv(FIG)
    assert out == FIG.replace("[!htb]", "[htb]") and not res.flags


@pytest.mark.parametrize("opt", ["[H]", "[htbp]", "[h]", "[!htb]", ""])
def test_figure_any_placement_becomes_htb(opt):
    out, _ = conv(FIG.replace("[!htb]", opt))
    assert out.startswith("\\begin{figure}[htb]\n")


def test_figure_without_centering_gets_it():
    src = FIG.replace("  \\centering\n", "")
    out, _ = conv(src)
    assert out == FIG.replace("[!htb]", "[htb]")


def test_figure_centering_after_other_lines_is_accepted():
    src = FIG.replace("  \\centering\n", "  \\kdpuapptextfont\n  \\centering\n")
    out, _ = conv(src)
    assert out.count("\\centering") == 1 and out.startswith("\\begin{figure}[htb]\n")


# ---------------------------------------------------------------- flags

def flagged(src, code):
    out, res = conv(src)
    assert out == src, "a flagged block must stay untouched"
    assert [f.code for f in res.flags] == [code], res.flags
    assert res.flags[0].label in (None, "tab:a")
    return res


def test_flag_cline():
    src = SIMPLE.replace("c & d \\\\ \\hline", "c & d \\\\ \\cline{2-2}\n  e & f \\\\ \\hline")
    flagged(src, "cline")


def test_flag_two_row_head_grouped_multicolumn():
    # the head's first cell spans a part of the columns of a wider table: a grouped, two-row head
    src = (SIMPLE.replace(r"Перша & Друга \\ \hline", r"\multicolumn{2}{|c|}{Група} & Ще \\ \hline")
           .replace(r"}{|>{\raggedright\arraybackslash}p{3.0cm}|>{\raggedright\arraybackslash}p{4.0cm}|}",
                    r"}{|p{1cm}|p{1cm}|p{1cm}|}"))
    assert r"\multicolumn{2}{|c|}{Група}" in src and "p{1cm}|p{1cm}|p{1cm}" in src
    flagged(src, "two-row-head")


def test_flag_head_row_not_followed_by_hline():
    src = SIMPLE.replace("Перша & Друга \\\\ \\hline", "Перша & Друга \\\\\n  Підзаголовок & x \\\\ \\hline")
    flagged(src, "two-row-head")


def test_flag_first_row_spanning_all_columns_is_no_head_row():
    src = SIMPLE.replace("Перша & Друга \\\\ \\hline", "\\multicolumn{2}{|l|}{Заголовок-розділювач} \\\\ \\hline")
    flagged(src, "no-head-row")


def test_flag_all_empty_head_row():
    src = SIMPLE.replace("Перша & Друга \\\\ \\hline", " & \\\\ \\hline")
    flagged(src, "no-head-row")


def test_flag_multiple_tabulars_worksheet():
    src = SIMPLE.replace("\\end{tabular}\n", "\\end{tabular}\n\n  \\medskip\n  \\begin{tabular}{|p{2cm}|}\n  \\hline\n  Ще \\\\ \\hline\n  \\end{tabular}\n")
    flagged(src, "multiple-tabular")


def test_flag_worksheet_label_even_if_otherwise_convertible():
    src = SIMPLE.replace("tab:a", "tab:lessons-ai-sheet")
    out, res = conv(src)
    assert out == src and [f.code for f in res.flags] == ["worksheet"]


def test_flag_unknown_preamble_line():
    src = SIMPLE.replace("  \\caption", "  \\small\n  \\caption")
    flagged(src, "unknown-preamble")


def test_flag_missing_label():
    src = SIMPLE.replace("\\label{tab:a}", "")
    out, res = conv(src)
    assert out == src and [f.code for f in res.flags] == ["no-label"]


def test_flag_comment_inside_head_row():
    src = SIMPLE.replace("Перша & Друга \\\\ \\hline", "Перша & % c\n  Друга \\\\ \\hline")
    flagged(src, "comment-in-head")


def test_flag_head_column_count_mismatch():
    src = SIMPLE.replace("Перша & Друга \\\\", "Перша & Друга & Третя \\\\")
    flagged(src, "head-colcount")


def test_flag_bare_tabular():
    src = "\\begin{tabular}{|c|}\n\\hline\nA \\\\ \\hline\n\\end{tabular}\n"
    out, res = conv(src)
    assert out == src and [f.code for f in res.flags] == ["bare-tabular"]


def test_flag_carries_line_number_and_label():
    src = "a\nb\n" + SIMPLE.replace("[!htb]", "[!htb]").replace("c & d \\\\ \\hline", "c & d \\\\ \\cline{2-2}\n e & f \\\\ \\hline")
    _, res = conv(src)
    f = res.flags[0]
    assert f.label == "tab:a" and f.line == 2 + 3


def test_other_blocks_still_converted_when_one_is_flagged():
    flagged_block = SIMPLE.replace("tab:a", "tab:lessons-ai-sheet")
    src = flagged_block + "\n" + SIMPLE.replace("tab:a", "tab:b")
    out, res = conv(src)
    assert len(res.flags) == 1
    assert out.count("\\begin{longtable}") == 1 and out.count("\\begin{table}") == 1


# ---------------------------------------------------------------- idempotence, labels

MIXED = (SIMPLE + "\n" + LT.replace("tab:lt", "tab:lt1") + "\n"
         + "{\\setlength{\\tabcolsep}{3pt}\n" + LT.replace("tab:lt", "tab:lt2").rstrip("\n") + "}\n\n"
         + FIG + "\n"
         + SIMPLE.replace("tab:a", "tab:lessons-ai-sheet") + "\n"
         + SIMPLE.replace("tab:a", "tab:c").replace("c & d \\\\ \\hline", "c & d \\\\ \\cline{1-1}\n e & f \\\\ \\hline"))


def test_idempotent_and_labels_preserved():
    once, r1 = conv(MIXED)
    twice, r2 = conv(once)
    assert once != MIXED
    assert twice == once
    assert labels(once) == labels(MIXED)
    assert [f.code for f in r2.flags] == [f.code for f in r1.flags] == ["worksheet", "cline"]


def test_no_float_table_left_except_flagged():
    once, _ = conv(MIXED)
    assert once.count("\\begin{table}") == 2
    assert "tabcolsep" not in once


# ---------------------------------------------------------------- files and CLI

def make_tree(root):
    for d in ("chapters/ch1", "appendices", "generated", "figures"):
        (root / d).mkdir(parents=True)
    (root / "chapters/ch1/s.tex").write_text(SIMPLE, encoding="utf-8")
    (root / "appendices/app.tex").write_text(FIG + "\n" + SIMPLE.replace("tab:a", "tab:lessons-ai-sheet"), encoding="utf-8")
    (root / "generated/g.tex").write_text(SIMPLE.replace("tab:a", "tab:gen"), encoding="utf-8")
    (root / "main.tex").write_text(SIMPLE.replace("tab:a", "tab:main"), encoding="utf-8")


def test_process_tree_skips_generated_and_dry_run_writes_nothing(tmp_path):
    make_tree(tmp_path)
    results = ts.process_tree(tmp_path, write=False)
    assert sorted(p.name for p in results) == ["app.tex", "s.tex"]
    assert (tmp_path / "chapters/ch1/s.tex").read_text(encoding="utf-8") == SIMPLE


def test_process_tree_write_changes_only_chapters_and_appendices(tmp_path):
    make_tree(tmp_path)
    ts.process_tree(tmp_path, write=True)
    assert (tmp_path / "chapters/ch1/s.tex").read_text(encoding="utf-8") == SIMPLE_OUT
    assert (tmp_path / "generated/g.tex").read_text(encoding="utf-8") == SIMPLE.replace("tab:a", "tab:gen")
    assert (tmp_path / "main.tex").read_text(encoding="utf-8") == SIMPLE.replace("tab:a", "tab:main")
    assert "\\begin{figure}[htb]" in (tmp_path / "appendices/app.tex").read_text(encoding="utf-8")


def test_cli_diff_and_report(tmp_path, capsys):
    make_tree(tmp_path)
    diff = tmp_path / "out.diff"
    rc = ts.main(["--root", str(tmp_path), "--diff", str(diff)])
    assert rc == 0
    d = diff.read_text(encoding="utf-8")
    assert d.startswith("--- ") and "+\\begin{longtable}" in d and "-\\begin{table}[!htb]" in d
    out = capsys.readouterr().out
    assert "worksheet" in out and "tab:lessons-ai-sheet" in out
    assert (tmp_path / "chapters/ch1/s.tex").read_text(encoding="utf-8") == SIMPLE


def test_cli_write_with_no_flags_returns_zero_and_rerun_is_clean(tmp_path, capsys):
    make_tree(tmp_path)
    assert ts.main(["--root", str(tmp_path), "--write"]) == 0
    capsys.readouterr()
    assert ts.main(["--root", str(tmp_path), "--check"]) == 0, "second run must have nothing to change"


def test_longtable_caption_row_with_trailing_comment_marker():
    src = LT.replace(r"\label{tab:lt}\\", r"\label{tab:lt}\\ % TT: TT-6")
    out, res = conv(src)
    assert not res.flags and out.count(r"\thd{Обмеження}") == 2
    assert r"\label{tab:lt}\\ % TT: TT-6" in out
