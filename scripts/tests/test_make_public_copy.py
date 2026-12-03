"""Tests for scripts/git/make_public_copy.py — cleaned public copy of the private repo (D42 Q3.1).

Every test builds its own temporary git repository; nothing touches the real repo.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "git"))

import make_public_copy as mpc  # noqa: E402

FAKE_KEY = "AIza" + "B" * 35  # matches git_guard's Google-key pattern; assembled so this file never holds one
# Assembled at run time, so that this file itself holds no e-mail address or phone number for the scan to find.
REAL_MAIL = "someone.real" + "@" + "gmail.com"
EXAMPLE_MAIL = "pupil" + "@" + "example.com"
FAKE_PHONE = "+380 67 " + "123 45 67"
# The old draft's file name (D47 (3): redacted in the public copy), escaped so that this file never spells it out.
OLD_DRAFT = ("\u041c\u0430\u0433\u0456\u0441\u0442\u0435\u0440\u0441\u044c\u043a\u0430. "
             "\u0425\u0430\u0440\u0447\u0435\u043d\u043a\u043e \u041e. \u0406\u043c-25.docx")


def git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True)


def write(base, rel, content):
    p = Path(base) / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(content, bytes):
        p.write_bytes(content)
    else:
        p.write_text(content, encoding="utf-8", newline="\n")
    return p


BASE_POLICY = {
    "version": 1,
    "rules": [
        {"action": "exclude", "patterns": ["**/*.private.*"], "reason": "private key file"},
        {"action": "exclude", "patterns": ["sources/*/*.pdf"], "reason": "third-party full text"},
        {"action": "include", "patterns": ["sources/*/meta.json", "sources/*/notes.md"], "reason": "own metadata"},
        {"action": "exclude", "patterns": ["sources/**"], "reason": "other source files"},
        {"action": "include", "patterns": ["code/**", "README.txt", "data/**", "bin/**"], "reason": "own work"},
    ],
    "scan_rules": [
        {"id": "email", "regex": r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "action": "redact",
         "replacement": "<email>", "allow_regex": r"@(example\.(com|org|net)|[A-Za-z0-9.-]+\.(test|invalid|example))$",
         "mask": "<email>"},
        {"id": "phone", "regex": r"\+380[\s-]?\(?\d{2}\)?[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}", "action": "report",
         "mask": "<phone>"},
        {"id": "user_path", "regex": r"(?i)\b[A-Z]:(?:\\\\|\\|/)+Users(?:\\\\|\\|/)+([^\\/\s\"'<>]+)",
         "action": "report", "mask": "<user-path>"},
        {"id": "api_key", "builtin": "git_guard", "action": "block", "mask": "<secret>"},
        {"id": "name", "regex": "«Поясни»", "action": "report", "mask": "«Поясни»"},
    ],
    "large_file_mb": 50,
}


@pytest.fixture
def repo(tmp_path):
    r = tmp_path / "repo"
    r.mkdir()
    git(r, "init", "-q")
    git(r, "config", "user.email", "t@example.invalid")
    git(r, "config", "user.name", "t")
    git(r, "config", "core.autocrlf", "false")
    return r


def commit(repo, files):
    for rel, content in files.items():
        write(repo, rel, content)
        git(repo, "add", "-f", rel)
    git(repo, "commit", "-q", "-m", "c")


def policy_file(tmp_path, policy=None):
    p = tmp_path / "policy.json"
    p.write_text(json.dumps(policy or BASE_POLICY, ensure_ascii=False), encoding="utf-8")
    return p


def run(repo, tmp_path, policy=None, overlay=None, **kw):
    target = tmp_path / "out" / "copy"
    pol = mpc.load_policy(policy_file(tmp_path, policy))
    summary = mpc.make_copy(repo, pol, target, overlay_dir=overlay, **kw)
    return target, summary


def manifest(summary):
    return {row["path"]: row for row in json.loads(Path(summary["manifest"]).read_text(encoding="utf-8"))["files"]}


# --- glob matching and classification ---------------------------------------------------------

@pytest.mark.parametrize("pattern,path,expected", [
    ("**/*.private.*", "a/b/sentinels.private.json", True),
    ("**/*.private.*", "sentinels.private.json", True),
    ("sources/*/meta.json", "sources/k1/meta.json", True),
    ("sources/*/meta.json", "sources/k1/snap/meta.json", False),
    ("sources/**", "sources/k1/snap/page.html", True),
    ("code/*.py", "code/sub/x.py", False),
    ("README.txt", "README.txt", True),
    ("README.txt", "sub/README.txt", False),
    ("Приклади робіт/**", "Приклади робіт/Мінтій/a.tex", True),
])
def test_glob_matching(pattern, path, expected):
    assert mpc.glob_match(pattern, path) is expected


def test_first_matching_rule_wins_and_unmatched_is_excluded():
    rules = mpc.load_policy_dict(BASE_POLICY)["rules"]
    assert mpc.classify("sources/k1/meta.json", rules)[0] == "include"
    assert mpc.classify("sources/k1/file.pdf", rules)[0] == "exclude"
    assert mpc.classify("sources/k1/snapshot/meta.json", rules)[0] == "exclude"
    assert mpc.classify("code/x.private.json", rules) == ("exclude", "private key file")
    action, reason = mpc.classify("unknown/file.txt", rules)
    assert action == "exclude" and "no include rule" in reason


def test_policy_requires_a_reason_for_every_rule():
    bad = json.loads(json.dumps(BASE_POLICY))
    bad["rules"][0]["reason"] = ""
    with pytest.raises(ValueError):
        mpc.load_policy_dict(bad)


def test_policy_rejects_unknown_actions():
    bad = json.loads(json.dumps(BASE_POLICY))
    bad["rules"][0]["action"] = "maybe"
    with pytest.raises(ValueError):
        mpc.load_policy_dict(bad)


# --- target safety ----------------------------------------------------------------------------

def test_refuses_target_inside_repo(repo, tmp_path):
    commit(repo, {"code/a.py": "print(1)\n"})
    pol = mpc.load_policy(policy_file(tmp_path))
    for inside in (repo, repo / "public", repo / "code" / "deep"):
        with pytest.raises(ValueError, match="inside the repository"):
            mpc.make_copy(repo, pol, inside)


def test_refuses_non_empty_foreign_target(repo, tmp_path):
    commit(repo, {"code/a.py": "print(1)\n"})
    target = tmp_path / "foreign"
    write(target, "keep.txt", "not ours")
    pol = mpc.load_policy(policy_file(tmp_path))
    with pytest.raises(ValueError, match="not empty"):
        mpc.make_copy(repo, pol, target)
    assert (target / "keep.txt").exists()


def test_rerun_replaces_previous_copy(repo, tmp_path):
    commit(repo, {"code/a.py": "print(1)\n"})
    target, _ = run(repo, tmp_path)
    write(target, "stale.txt", "old")
    target2, _ = run(repo, tmp_path)
    assert target2 == target and not (target / "stale.txt").exists()
    assert (target / "code" / "a.py").exists()


# --- what gets copied ---------------------------------------------------------------------------

def test_copies_only_committed_tracked_files(repo, tmp_path):
    commit(repo, {".gitignore": "*.db\n", "code/a.py": "print(1)\n"})
    write(repo, "code/untracked.py", "x = 1\n")
    write(repo, "code/local.db", b"SQLite")
    write(repo, "code/a.py", "print('uncommitted edit')\n")
    target, _ = run(repo, tmp_path)
    assert not (target / "code" / "untracked.py").exists()
    assert not (target / "code" / "local.db").exists()
    assert (target / "code" / "a.py").read_text(encoding="utf-8") == "print(1)\n"
    assert not (target / ".gitignore").exists()  # not matched by any include rule


def test_policy_exclusions_and_kept_metadata(repo, tmp_path):
    commit(repo, {
        "sources/k1/meta.json": '{"key": "k1"}\n',
        "sources/k1/notes.md": "# k1\n",
        "sources/k1/file.pdf": b"%PDF-1.4 fake",
        "sources/k1/snapshot/page.html": "<html></html>",
        "data/bank/sentinels.private.json": "{}\n",
    })
    target, summary = run(repo, tmp_path)
    assert (target / "sources/k1/meta.json").exists()
    assert (target / "sources/k1/notes.md").exists()
    assert not (target / "sources/k1/file.pdf").exists()
    assert not (target / "sources/k1/snapshot/page.html").exists()
    assert not (target / "data/bank/sentinels.private.json").exists()
    rows = manifest(summary)
    assert rows["sources/k1/file.pdf"]["status"] == "excluded"
    assert rows["sources/k1/file.pdf"]["reason"] == "third-party full text"
    assert rows["data/bank/sentinels.private.json"]["reason"] == "private key file"


def test_manifest_has_size_and_sha256_for_every_file(repo, tmp_path):
    content = "print('привіт')\n"
    commit(repo, {"code/a.py": content, "sources/k1/file.pdf": b"%PDF"})
    _, summary = run(repo, tmp_path)
    rows = manifest(summary)
    data = content.encode("utf-8")
    assert rows["code/a.py"]["size"] == len(data)
    assert rows["code/a.py"]["sha256"] == hashlib.sha256(data).hexdigest()
    assert rows["code/a.py"]["status"] == "included" and rows["code/a.py"]["reason"] == "own work"
    assert rows["sources/k1/file.pdf"]["sha256"] == hashlib.sha256(b"%PDF").hexdigest()


def test_copy_holds_exactly_the_included_files(repo, tmp_path):
    commit(repo, {"code/a.py": "x = 1\n", "sources/k1/file.pdf": b"%PDF"})
    target, summary = run(repo, tmp_path)
    on_disk = sorted(p.relative_to(target).as_posix() for p in target.rglob("*") if p.is_file())
    included = sorted(p for p, r in manifest(summary).items() if r["status"] == "included")
    assert on_disk == included == ["code/a.py"]


def test_reports_live_outside_the_copy(repo, tmp_path):
    commit(repo, {"code/a.py": "print(1)\n"})
    target, summary = run(repo, tmp_path)
    for key in ("manifest", "scan_report"):
        p = Path(summary[key])
        assert p.exists()
        assert target.resolve() not in p.resolve().parents


def test_binary_file_is_copied_byte_exact(repo, tmp_path):
    blob = bytes(range(256)) * 4
    commit(repo, {"bin/x.bin": blob})
    target, _ = run(repo, tmp_path)
    assert (target / "bin" / "x.bin").read_bytes() == blob


# --- scanning -----------------------------------------------------------------------------------

def test_email_is_redacted_and_never_reported_in_clear(repo, tmp_path):
    commit(repo, {"code/a.py": f"# автор: {REAL_MAIL}\n# приклад: {EXAMPLE_MAIL}\n"})
    target, summary = run(repo, tmp_path)
    text = (target / "code" / "a.py").read_text(encoding="utf-8")
    assert REAL_MAIL not in text and "<email>" in text
    assert EXAMPLE_MAIL in text  # reserved example domain kept
    report = Path(summary["scan_report"]).read_text(encoding="utf-8")
    assert "someone.real" not in report and "gmail.com" not in report
    rows = manifest(summary)
    assert rows["code/a.py"]["redactions"] == {"email": 1}
    assert rows["code/a.py"]["sha256_original"] != rows["code/a.py"]["sha256"]
    assert summary["findings"]["email"]["count"] == 1
    assert summary["remaining_emails"] == 0


def test_api_key_blocks_the_file_and_fails_the_run(repo, tmp_path):
    commit(repo, {"code/cfg.py": f"KEY = '{FAKE_KEY}'\n", "code/ok.py": "x = 1\n"})
    target, summary = run(repo, tmp_path)
    assert not (target / "code" / "cfg.py").exists()
    assert (target / "code" / "ok.py").exists()
    assert summary["ok"] is False
    rows = manifest(summary)
    assert rows["code/cfg.py"]["status"] == "excluded" and "api_key" in rows["code/cfg.py"]["reason"]
    assert FAKE_KEY not in Path(summary["scan_report"]).read_text(encoding="utf-8")


def test_user_paths_and_phones_are_reported_with_files_and_lines(repo, tmp_path):
    commit(repo, {
        "data/log.jsonl": '{"cwd": "C:\\\\Users\\\\someone\\\\Desktop"}\n{"p": "C:/Users/someone/x"}\n',
        "code/a.py": f"# тел. {FAKE_PHONE}\n",
    })
    target, summary = run(repo, tmp_path)
    up = summary["findings"]["user_path"]
    assert up["count"] == 2 and up["files"] == {"data/log.jsonl": 2}
    assert "someone" in (target / "data" / "log.jsonl").read_text(encoding="utf-8")  # report-only rule
    report = json.loads(Path(summary["scan_report"]).read_text(encoding="utf-8"))
    hits = [h for h in report["hits"] if h["rule"] == "user_path"]
    assert sorted(h["line"] for h in hits) == [1, 2]
    assert all("someone" not in h["match"] for h in hits)
    assert summary["findings"]["phone"]["files"] == {"code/a.py": 1}
    assert "123 45 67" not in json.dumps(report, ensure_ascii=False)


def test_name_occurrences_are_listed(repo, tmp_path):
    commit(repo, {"code/t.html": "<h1>«Поясни»</h1>\n<p>Поясни, чому так.</p>\n"})
    _, summary = run(repo, tmp_path)
    assert summary["findings"]["name"]["files"] == {"code/t.html": 1}


def test_hash_references_to_changed_or_excluded_files_are_reported(repo, tmp_path):
    pdf = b"%PDF fake"
    raw = f"contact: {REAL_MAIL}\n"
    commit(repo, {
        "sources/k1/file.pdf": pdf,
        "data/raw.txt": raw,
        "sources/k1/empty.pdf": b"",
        "data/hashes.txt": (hashlib.sha256(b"").hexdigest() + "  data/empty.txt\n"
                            + hashlib.sha256(pdf).hexdigest() + "  sources/k1/file.pdf\n"
                            + hashlib.sha256(raw.encode()).hexdigest() + "  data/raw.txt\n"),
    })
    _, summary = run(repo, tmp_path)
    refs = {r["path"]: r for r in summary["hash_refs"]}
    assert refs["sources/k1/file.pdf"]["state"] == "excluded"
    assert refs["data/raw.txt"]["state"] == "modified"
    assert refs["data/raw.txt"]["referenced_in"] == ["data/hashes.txt"]
    assert "sources/k1/empty.pdf" not in refs  # the empty-file hash says nothing about which file


def test_large_files_are_flagged(repo, tmp_path):
    policy = json.loads(json.dumps(BASE_POLICY))
    policy["large_file_mb"] = 0.001  # ~1 KB
    commit(repo, {"bin/big.bin": b"\0" * 4096, "bin/small.bin": b"\0" * 10})
    _, summary = run(repo, tmp_path, policy=policy)
    assert [f["path"] for f in summary["large_files"]] == ["bin/big.bin"]


# --- overlay (licences, README) ---------------------------------------------------------------

def test_overlay_files_are_added_and_scanned(repo, tmp_path):
    commit(repo, {"code/a.py": "x = 1\n"})
    overlay = tmp_path / "overlay"
    write(overlay, "LICENSE", "MIT License\n")
    write(overlay, "README.md", f"# Репозиторій\nПитання: {REAL_MAIL}\n")
    target, summary = run(repo, tmp_path, overlay=overlay)
    assert (target / "LICENSE").read_text(encoding="utf-8") == "MIT License\n"
    assert "<email>" in (target / "README.md").read_text(encoding="utf-8")
    rows = manifest(summary)
    assert rows["LICENSE"]["status"] == "included" and rows["LICENSE"]["reason"].startswith("overlay")


def test_overlay_must_not_shadow_a_tracked_file(repo, tmp_path):
    commit(repo, {"README.txt": "tracked\n"})
    overlay = tmp_path / "overlay"
    write(overlay, "README.txt", "overlay\n")
    with pytest.raises(ValueError, match="overlay"):
        run(repo, tmp_path, overlay=overlay)


# --- transforms (D45 (7): abstracts stripped from raw search responses) -------------------------

STRIP = {"id": "strip_abstracts", "kind": "json_drop_keys", "patterns": ["data/raw/**/*.json"],
         "keys": ["abstract", "abstract_inverted_index"], "reason": "abstracts belong to the papers' rights holders"}


def with_strip(policy=None):
    pol = json.loads(json.dumps(policy or BASE_POLICY))
    pol["transforms"] = [STRIP]
    return pol


def drop(obj, keys):
    if isinstance(obj, dict):
        return {k: drop(v, keys) for k, v in obj.items() if k not in keys}
    if isinstance(obj, list):
        return [drop(v, keys) for v in obj]
    return obj


RAW = {
    "query": "explainable tutoring",
    "results": [
        {"id": "W1", "title": "Пояснення в ІНС", "abstract_inverted_index": {"We": [0], "study": [1]},
         "authorships": [{"raw_affiliation_string": "Uni"}]},
        {"DOI": "10.1/x", "abstract": "<jats:p>Text</jats:p>", "title": ["T"], "nested": {"abstract": "deep"}},
    ],
    "abstract_count_note": "kept: only exact key names are dropped",
}


@pytest.mark.parametrize("indent,ensure_ascii", [(2, False), (None, False), (2, True)])
def test_abstract_keys_are_dropped_and_format_is_kept(repo, tmp_path, indent, ensure_ascii):
    raw = json.dumps(RAW, indent=indent, ensure_ascii=ensure_ascii)
    commit(repo, {"data/raw/2026-11-28-q.json": raw})
    target, summary = run(repo, tmp_path, policy=with_strip())
    out = (target / "data/raw/2026-11-28-q.json").read_text(encoding="utf-8")
    expected = drop(RAW, {"abstract", "abstract_inverted_index"})
    assert json.loads(out) == expected
    assert out == json.dumps(expected, indent=indent, ensure_ascii=ensure_ascii)  # same layout as the source
    assert "abstract_count_note" in out
    row = manifest(summary)["data/raw/2026-11-28-q.json"]
    assert row["transforms"] == {"strip_abstracts": 3}
    assert row["sha256_original"] == hashlib.sha256(raw.encode()).hexdigest()
    assert row["sha256"] == hashlib.sha256(out.encode()).hexdigest()
    assert summary["transformed"] == {"strip_abstracts": {"files": 1, "keys_removed": 3}}


def test_transform_skips_files_outside_its_patterns_and_files_without_the_keys(repo, tmp_path):
    raw = json.dumps(RAW, indent=2, ensure_ascii=False)
    commit(repo, {"data/other.json": raw, "data/raw/clean.json": '{"title": "T"}'})
    target, summary = run(repo, tmp_path, policy=with_strip())
    assert (target / "data/other.json").read_text(encoding="utf-8") == raw
    rows = manifest(summary)
    assert "transforms" not in rows["data/other.json"]
    assert "transforms" not in rows["data/raw/clean.json"]
    assert (target / "data/raw/clean.json").read_text(encoding="utf-8") == '{"title": "T"}'


def test_transform_marks_a_layout_it_cannot_reproduce(repo, tmp_path):
    raw = '{\n    "title": "T",   "abstract": "A"\n}\n'  # hand-formatted JSON
    commit(repo, {"data/raw/odd.json": raw})
    target, summary = run(repo, tmp_path, policy=with_strip())
    out = (target / "data/raw/odd.json").read_text(encoding="utf-8")
    assert json.loads(out) == {"title": "T"}
    assert manifest(summary)["data/raw/odd.json"]["reformatted"] is True


def test_unparsable_json_under_a_transform_is_excluded(repo, tmp_path):
    commit(repo, {"data/raw/broken.json": '{"abstract": '})
    target, summary = run(repo, tmp_path, policy=with_strip())
    assert not (target / "data/raw/broken.json").exists()
    row = manifest(summary)["data/raw/broken.json"]
    assert row["status"] == "excluded" and "strip_abstracts" in row["reason"]


def test_transform_runs_before_the_scan(repo, tmp_path):
    raw = json.dumps({"title": "T", "abstract": f"contact {REAL_MAIL}"}, indent=2)
    commit(repo, {"data/raw/q.json": raw})
    _, summary = run(repo, tmp_path, policy=with_strip())
    assert "email" not in summary["findings"]  # the address went away with the abstract


# --- CLI ----------------------------------------------------------------------------------------

def test_cli_returns_nonzero_when_blocked(repo, tmp_path):
    commit(repo, {"code/cfg.py": f"KEY = '{FAKE_KEY}'\n"})
    rc = mpc.main(["--repo", str(repo), "--policy", str(policy_file(tmp_path)),
                   "--target", str(tmp_path / "cli-out"), "--no-overlay"])
    assert rc == 1


def test_cli_ok(repo, tmp_path, capsys):
    commit(repo, {"code/a.py": "x = 1\n"})
    rc = mpc.main(["--repo", str(repo), "--policy", str(policy_file(tmp_path)),
                   "--target", str(tmp_path / "cli-out"), "--no-overlay"])
    assert rc == 0
    assert "included" in capsys.readouterr().out


@pytest.mark.parametrize("text", [
    '"file_path":"C:/Users/xyz/Desktop/K"',
    r'"cwd": "C:\\Users\\xyz\\Desktop"',
    r"C:\Users\xyz\a",
    '"cwd":"/c/Users/xyz/Desktop"',
    "projects/C--Users-xyz-Desktop-Kharchenko-thesis/",
])
def test_real_policy_user_path_rule_covers_all_path_forms(text):
    pol = mpc.load_policy(ROOT / "scripts" / "git" / "public_copy_policy.json")
    rule = next(s for s in pol["scan_rules"] if s["id"] == "user_path")
    hits = [m.group(0) for m in rule["_rx"].finditer(text)]
    assert len(hits) == 1 and "xyz" in hits[0] and "Desktop" not in hits[0]


def test_real_policy_email_rule_keeps_reserved_domains_only():
    pol = mpc.load_policy(ROOT / "scripts" / "git" / "public_copy_policy.json")
    rule = next(s for s in pol["scan_rules"] if s["id"] == "email")
    _, hits, red = mpc.scan_text(f"{EXAMPLE_MAIL} {REAL_MAIL} a" + "@" + "school.test", [rule])
    assert red == {"email": 1}


def test_real_policy_file_is_valid():
    pol = mpc.load_policy(ROOT / "scripts" / "git" / "public_copy_policy.json")
    rules = pol["rules"]
    assert mpc.classify("materials/delphi/bank/sentinels.private.json", rules)[0] == "include"  # D45 (4)
    assert mpc.classify("materials/delphi/bank/other.private.json", rules)[0] == "exclude"
    assert mpc.classify("my_thesis/figures/signature/signature.png", rules)[0] == "exclude"
    assert mpc.classify("signature.png", rules)[0] == "exclude"
    assert mpc.classify("my_thesis/build/main.pdf", rules)[0] == "exclude"
    assert mpc.classify("my_thesis/Харченко_Ім-25_КР_2026.pdf", rules)[0] == "exclude"
    assert mpc.classify("materials/sources/miller2019/file.pdf", rules)[0] == "exclude"
    assert mpc.classify("materials/sources/miller2019/meta.json", rules)[0] == "include"
    assert mpc.classify("materials/sources/miller2019/notes.md", rules)[0] == "include"
    assert mpc.classify("publications/ED_KharchenkoSemerikov.pdf", rules)[0] == "exclude"
    assert mpc.classify("Project/app.py", rules)[0] == "include"
    assert mpc.classify("Project/ins.db", rules)[0] == "exclude"
    assert mpc.classify("Project/.env", rules)[0] == "exclude"
    assert mpc.classify("Project/.env.example", rules)[0] == "include"
    for p in ("my_thesis/main.tex", "my_thesis/generated/macros.tex", "my_thesis/figures/screens/dashboard.png",
              "my_thesis/bib/self.bib", "my_thesis/kdpu-master.sty"):
        assert mpc.classify(p, rules)[0] == "exclude", p  # D45 (2): the thesis is not published
    for p in ("CLAUDE.md", ".claude/agents/delphi-panelist-p01.md", "docs/state/main.md",
              "docs/logs/ai-use-approvals.jsonl", "docs/reviews/public-copy-review.md"):
        assert mpc.classify(p, rules)[0] == "include", p  # D45 (6)
    assert any(tr["id"] == "strip_abstracts" for tr in pol["transforms"])
    tr = next(tr for tr in pol["transforms"] if tr["id"] == "strip_abstracts")
    assert any(rx.match("materials/searches/raw/2026-11-28-x.json") for rx in tr["_rx"])
    assert set(tr["keys"]) >= {"abstract", "abstract_inverted_index"}
    user_path = next(s for s in pol["scan_rules"] if s["id"] == "user_path")
    assert user_path["action"] == "report"  # D45 (3)
    assert mpc.classify(".claude/scheduled_tasks.lock", rules)[0] == "exclude"
    assert mpc.classify(OLD_DRAFT, rules)[0] == "exclude"
    assert mpc.classify("materials/legacy/draft-accepted.txt", rules)[0] == "exclude"


def test_real_policy_redacts_the_old_draft_name():
    """D47 (3): the old draft's file name is redacted in every published text, the policy file itself included
    (its exclusion rule names the file; the redaction rule must not spell the name out)."""
    pol = mpc.load_policy(ROOT / "scripts" / "git" / "public_copy_policy.json")
    rule = next(s for s in pol["scan_rules"] if s["id"] == "old_draft_name")
    assert rule["action"] == "redact"
    out, _, red = mpc.scan_text(f"- `{OLD_DRAFT}` — the old draft.\n  {OLD_DRAFT}   (legacy raw material)", [rule])
    assert red == {"old_draft_name": 2} and OLD_DRAFT not in out
    policy_text = (ROOT / "scripts" / "git" / "public_copy_policy.json").read_text(encoding="utf-8")
    out, _, _ = mpc.scan_text(policy_text, [rule])
    assert OLD_DRAFT[:12] not in out
