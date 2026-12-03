"""Tests for scripts/git/check_thesis_paths.py — every repository path the thesis prints must be public (D45 (2))."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "git"))

import check_thesis_paths as ctp  # noqa: E402


# --- extraction ---------------------------------------------------------------------------------

def paths(tex):
    return [p for _, p in ctp.extract_paths(tex)]


def test_texttt_path_and_url_arguments_with_escaped_underscores():
    tex = (r"Скрипт \texttt{scripts/thesis/gen\_macros.py} і \path{materials/data/sim/}" "\n"
           r"див. \url{https://github.com/Daenox/ins-xai/blob/main/docs/specs/xai-design.md}." "\n")
    assert paths(tex) == ["scripts/thesis/gen_macros.py", "materials/data/sim/", "docs/specs/xai-design.md"]


def test_line_numbers_are_reported():
    tex = "перший рядок\n\n" + r"файл \texttt{Project/app.py}" + "\n"
    assert ctp.extract_paths(tex) == [(3, "Project/app.py")]


def test_comments_are_ignored_but_escaped_percent_is_text():
    tex = ("% коментар: \\texttt{Project/secret.py}\n"
           "текст \\texttt{Project/app.py} % і \\texttt{Project/hidden.py}\n"
           "50\\% учнів, \\texttt{docs/a.md}\n")
    assert paths(tex) == ["Project/app.py", "docs/a.md"]


def test_verbatim_blocks_are_scanned_token_by_token():
    tex = ("\\begin{verbatim}\n"
           "cd Project\n"
           "python scripts/sim/simulate_learners.py --seed 42 \\\n"
           "    --learners 200 --out materials/data/sim/\n"
           "pip install -r requirements.txt  % not a comment here\n"
           "\\end{verbatim}\n"
           "% \\texttt{after/verbatim.py}\n")
    assert paths(tex) == ["scripts/sim/simulate_learners.py", "materials/data/sim/", "requirements.txt"]


def test_bare_file_names_and_dotfiles_count():
    tex = r"модуль \texttt{student\_model.py}, файл \texttt{.env} і \texttt{.env.example}" + "\n"
    assert paths(tex) == ["student_model.py", ".env", ".env.example"]


@pytest.mark.parametrize("text", [
    r"\texttt{127.0.0.1:5000}",
    r"\url{https://doi.org/10.1007/s44217-025-01079-0}",
    r"\url{https://github.com/Daenox/ins-xai}",
    r"\texttt{flask -{}-app app init-db}",
    r"\texttt{python scripts/screens/demo\_seed.py --db <шлях>}",
    r"\texttt{SECRET\_KEY}",
    r"\texttt{и/або}",
])
def test_non_paths_are_skipped(text):
    found = paths(text + "\n")
    assert all(p.startswith("scripts/") for p in found)  # only the real path in the demo_seed example


def test_routes_and_schema_ids_are_not_paths():
    tex = r"маршрути \texttt{/api/check}, \texttt{/api/chat}; схема \texttt{decision/1} і \texttt{tutor/2}" + "\n"
    assert paths(tex) == []


def test_verb_and_nested_braces():
    tex = r"\verb|docs/logs/decisions.md| і \texttt{\textbf{Project/db.py}}" + "\n"
    assert paths(tex) == ["docs/logs/decisions.md", "Project/db.py"]


# --- resolution against HEAD and the policy ------------------------------------------------------

POLICY = {
    "version": 1,
    "rules": [
        {"action": "exclude", "patterns": ["**/*.db"], "reason": "local database"},
        {"action": "exclude", "patterns": ["my_thesis/**"], "reason": "the thesis is not published"},
        {"action": "include", "patterns": ["Project/**", "scripts/**", "docs/**", "materials/**"], "reason": "own"},
    ],
    "scan_rules": [],
}


def git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True)


@pytest.fixture
def repo(tmp_path):
    r = tmp_path / "repo"
    r.mkdir()
    git(r, "init", "-q")
    git(r, "config", "user.email", "t@example.invalid")
    git(r, "config", "user.name", "t")
    files = {
        "Project/app.py": "x", "Project/student_model.py": "x", "Project/requirements.txt": "x",
        "Project/content/curriculum.json": "{}", "scripts/thesis/gen_macros.py": "x",
        "materials/data/sim/results.json": "{}", "my_thesis/specs/sections.yaml": "x",
        "my_thesis/main.tex": "x", "requirements-dev.txt": "x", "Project/requirements-dev.txt": "x",
    }
    for rel, content in files.items():
        p = r / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
    git(r, "add", "-A")
    git(r, "commit", "-q", "-m", "c")
    (r / "policy.json").write_text(json.dumps(POLICY), encoding="utf-8")
    return r


def write_thesis(repo, text, name="chapters/ch.tex"):
    p = repo / "my_thesis" / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def run_check(repo):
    from make_public_copy import load_policy
    return ctp.check(repo, repo / "my_thesis", load_policy(repo / "policy.json"))


def by_path(results):
    return {r["path"]: r for r in results}


def test_existing_included_paths_are_ok(repo):
    write_thesis(repo, "\\texttt{Project/app.py}, \\texttt{materials/data/sim/}, "
                       "\\texttt{student\\_model.py}, \\texttt{content/curriculum.json}\n")
    results = run_check(repo)
    assert all(r["ok"] for r in results), results
    assert by_path(results)["student_model.py"]["resolved"] == ["Project/student_model.py"]


def test_excluded_and_missing_paths_are_problems(repo):
    write_thesis(repo, "\\texttt{my\\_thesis/specs/sections.yaml}\n"
                       "\\texttt{Project/ins.db}\n"
                       "\\texttt{docs/specs/missing.md}\n")
    r = by_path(run_check(repo))
    assert not r["my_thesis/specs/sections.yaml"]["ok"]
    assert "the thesis is not published" in r["my_thesis/specs/sections.yaml"]["reason"]
    assert not r["Project/ins.db"]["ok"] and "not in the repository at HEAD" in r["Project/ins.db"]["reason"]
    assert not r["docs/specs/missing.md"]["ok"]


def test_ambiguous_bare_name_is_ok_if_one_match_is_public(repo):
    write_thesis(repo, "\\texttt{requirements-dev.txt}\n")
    r = by_path(run_check(repo))["requirements-dev.txt"]
    assert r["ok"] and len(r["resolved"]) == 2


def test_bare_name_only_inside_the_thesis_is_a_problem(repo):
    write_thesis(repo, "\\texttt{main.tex}\n")
    r = by_path(run_check(repo))["main.tex"]
    assert not r["ok"] and "not published" in r["reason"]


def test_generated_tex_files_are_checked_and_build_dir_is_not(repo):
    write_thesis(repo, "\\texttt{docs/specs/gone.md}\n", name="generated/macros.tex")
    write_thesis(repo, "\\texttt{docs/specs/also-gone.md}\n", name="build/main.tex")
    found = {r["path"] for r in run_check(repo)}
    assert found == {"docs/specs/gone.md"}


def test_expected_absent_paths_from_the_policy_are_not_problems(repo):
    policy = json.loads(json.dumps(POLICY))
    policy["expected_absent"] = [{"patterns": ["**/*.db", ".env", "**/.env"],
                                  "reason": "created locally when the app is set up or run"}]
    (repo / "policy.json").write_text(json.dumps(policy), encoding="utf-8")
    write_thesis(repo, "\\texttt{Project/ins.db}, \\texttt{.env}, \\texttt{docs/specs/missing.md}\n")
    r = by_path(run_check(repo))
    assert r["Project/ins.db"]["ok"] and r["Project/ins.db"]["expected_absent"]
    assert "created locally" in r[".env"]["reason"]
    assert not r["docs/specs/missing.md"]["ok"]


def test_cli_lists_problems_and_exits_1(repo, capsys):
    write_thesis(repo, "\n\\texttt{Project/ins.db}\n")
    rc = ctp.main(["--repo", str(repo), "--policy", str(repo / "policy.json")])
    out = capsys.readouterr().out
    assert rc == 1
    assert "my_thesis/chapters/ch.tex:2" in out and "Project/ins.db" in out


def test_cli_exits_0_when_all_paths_are_public(repo, capsys):
    write_thesis(repo, "\\texttt{Project/app.py}\n")
    assert ctp.main(["--repo", str(repo), "--policy", str(repo / "policy.json")]) == 0
