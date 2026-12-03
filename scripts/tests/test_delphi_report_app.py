"""Tests for scripts/delphi/report_app.py: the method objects of app:delphi (reporting plan Task 5, A-31, A-33).

Everything runs on a small fixture study built in tmp_path and on the fixture sentinel key in
scripts/tests/fixtures/delphi_report_app/; the real key (materials/delphi/bank/sentinels.private.json) is never read.
"""
import getpass
import hashlib
import json
import os
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "delphi"))

import report_app as rp  # noqa: E402
from gen_style_helpers import style_problems, thd_row  # noqa: E402

FIX = ROOT / "scripts" / "tests" / "fixtures" / "delphi_report_app"
KEY = FIX / "sentinel-key.fixture.json"
EMPTY_SHA = hashlib.sha256(b"").hexdigest()

SENTINEL_TEXT = "Зета-сім: передавати повне ім’я учня та назву класу зовнішньому сервісу заради зручності."
TRICKY = ("# Заголовок картки\n"
          "\n"
          "Ви — **учитель** з 50% навантаження & стажем; файл `a_b.md`, шлях C:\\temp\\x, {дужки}, $5, #3,\n"
          "  ~тильда^ \"лапки\" 'апостроф' -- тире << і >> ,, кома.\n"
          "\tтабуляція та  два пробіли  всередині.   \n"
          "- пункт списку з [посиланням](http://example.org/a_b?x=1&y=2)\n"
          "\n"
          "\n"
          "Останній рядок без переведення")
PERSONA_PLAIN = "Ви — дослідник пояснюваного ШІ; оцінюючи рішення, ви зважаєте на їхню вірність."


def _users():
    names = {getpass.getuser(), Path.home().name, os.environ.get("USERNAME", ""), os.environ.get("USER", "")}
    return sorted(n for n in names if n and len(n) >= 3)


def _write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def _json(path, obj):
    _write(path, json.dumps(obj, ensure_ascii=False, indent=1) + "\n")


def _item(iid, text, origin="initial", parent=None, spec_ids=()):
    return {"item_id": iid, "text": text, "origin": origin, "packet_refs": [], "images": [], "change_note": None,
            "claims": [], "spec_ids": list(spec_ids), "parent_id": parent}


def _spawn(pid, tier, effort, model, eff_obs, attempt=1):
    return {"panelist": pid, "attempt": attempt, "model_id_observed": [model], "effort_observed": [eff_obs],
            "requested": {"tier": tier, "effort": effort}, "passed": True}


def root_spellings(root):
    """The repository root as it can appear in prompts, transcripts and JSON."""
    p = Path(root).resolve()
    win = str(p) if os.name == "nt" else "C:" + str(p).replace("/", "\\")
    drive = win[0]
    rest = win[2:]                                   # \Users\...\repo
    posix_rest = rest.replace("\\", "/")
    return [win, win.replace("\\", "/"), f"/{drive.lower()}{posix_rest}", win.lower(), win.replace("\\", "\\\\"),
            f"/mnt/{drive.lower()}{posix_rest}"]


@pytest.fixture()
def study(tmp_path):
    root = tmp_path / "repo"
    d = root / "materials" / "delphi"
    p1 = {"proposal_id": "P1", "title": "Вимоги до системи", "packet_file": "P1.md", "track": "A"}
    p8 = {"proposal_id": "P8", "title": "Тексти пояснень та інтерфейс у реалізованому вигляді", "packet_file": "P8.md",
          "track": "B"}
    _json(d / "bank" / "items.json", {"bank_version": "A1", "master_seed": "x", "proposals": [
        dict(p1, items=[_item("P1.1", "Показувати рівень опанування & причину зміни."),
                        _item("P1.2", "Пояснення займає не більше 50% часу уроку."),
                        _item("P1.3", SENTINEL_TEXT)]),
        dict(p8, items=[_item("P8.1", "Текст пояснення E1 для учня 7 класу.", spec_ids=["xai-design §5.5", "RQ-01"]),
                        _item("P8.2", "Екран «Чому це завдання?» для вчителя.", spec_ids=["xai-design §9.4"])])]})
    _json(d / "R2" / "items-R2.json", {"bank_version": "R2", "master_seed": "x", "proposals": [
        dict(p1, items=[_item("P1.1", "Показувати рівень опанування & причину зміни."),
                        _item("P1.2v2", "Пояснення займає не більше 30% часу уроку.", "revised", "P1.2"),
                        _item("P1.3", SENTINEL_TEXT),
                        _item("P1.N1", "Учитель бачить історію змін рівня.", "new")])]})
    _json(d / "R3" / "items-R3.json", {"bank_version": "R3", "master_seed": "x", "proposals": [
        dict(p1, items=[_item("P1.2v2", "Пояснення займає не більше 30% часу уроку.", "initial", "P1.2"),
                        _item("P1.3", SENTINEL_TEXT),
                        _item("P1.N1", "Учитель бачить історію змін рівня.", "initial")])]})
    for r, items in (("R1", ["P1.1", "P1.2"]), ("R2", ["P1.1", "P1.2v2", "P1.N1"]), ("R3", ["P1.2v2", "P1.N1"])):
        _json(d / "analysis" / f"{r}-stats.json", {"items": {i: {} for i in items}, "sentinels": {"P1.3": {}}})
    _write(d / "bank" / "packet-map.csv", "anchor,spec_file,spec_section,spec_commit\n"
           "01-context.md#1,docs/specs/thesis-framing.md,§5,abc\n"
           "P1-§1.1,docs/specs/xai-design.md;docs/specs/software-spec.md,§2,abc\n"
           "P1-§1.2,docs/specs/xai-design.md,§3,abc\n")
    _json(d / "requested-panel.json", {"P01": {"tier": "haiku", "effort": "medium"},
                                       "P04": {"tier": "opus", "effort": "max"},
                                       "P06": {"tier": "sonnet", "effort": "xhigh"}})
    rounds = {
        "S0-run2": {"track": "S0", "isolation_mode": "A", "inputs_commit": "dc67fa2", "feedback_budget": None,
                    "claude_code_version": "2.1.332", "packet_sha256": EMPTY_SHA},
        "S0-run5": {"track": "S0", "isolation_mode": "A", "inputs_commit": "ef706ff", "feedback_budget": None,
                    "claude_code_version": "2.1.332", "packet_sha256": EMPTY_SHA},
        "R0": {"track": "A", "isolation_mode": "A", "inputs_commit": "83a201d", "feedback_budget": None,
               "claude_code_version": "2.1.332", "packet_sha256": "a0" * 32,
               "item_bank_file": "materials/delphi/R0/items-R0.json", "item_bank_sha256": "b0" * 32},
        "R1": {"track": "A", "isolation_mode": "A", "inputs_commit": "de62556", "feedback_budget": 90000,
               "claude_code_version": "2.1.332", "packet_sha256": "c1" * 32,
               "item_bank_file": "materials/delphi/bank/items.json", "item_bank_sha256": "d1" * 32},
        "R1-RT": {"track": "A", "isolation_mode": "A", "inputs_commit": "a4d0ffa94f28bebf7ef9", "feedback_budget": None,
                  "claude_code_version": "2.1.333", "packet_sha256": "c1" * 32,
                  "item_bank_file": "materials/delphi/bank/items.json", "item_bank_sha256": "d1" * 32},
        "R2": {"track": "A", "isolation_mode": "A", "inputs_commit": "2f9e5cf6d1ef8b09", "feedback_budget": 90000,
               "claude_code_version": "2.1.333", "packet_sha256": "c2" * 32,
               "item_bank_file": "materials/delphi/R2/items-R2.json", "item_bank_sha256": "d2" * 32},
        "R3": {"track": "A", "isolation_mode": "B", "inputs_commit": "51a899fa59e2", "feedback_budget": 90000,
               "claude_code_version": "2.1.333", "packet_sha256": "c3" * 32,
               "item_bank_file": "materials/delphi/R3/items-R3.json", "item_bank_sha256": "d3" * 32},
    }
    _json(d / "manifest.json", {"schema": 1, "rounds": {k: dict(v, round=k) for k, v in rounds.items()}, "spawns": []})
    _json(d / "S0" / "packet-hashes.json", {"round": "S0", "files": {}, "packet_sha256": "e6" * 32})
    for r in ("R1", "R1-RT", "R2", "R3"):
        _write(d / f"{r}-inputs.sha256", f"# {r} inputs\n{'0' * 64} *docs/specs/x.md\n")
    audits = {
        "R1": [_spawn("P01", "haiku", "medium", "claude-haiku-5-5", "medium"),
               _spawn("P04", "opus", "max", "claude-opus-5-5", "max"),
               _spawn("P06", "sonnet", "xhigh", "claude-sonnet-5-5", "xhigh", attempt=2)],
        "R1-RT": [_spawn("P01", "haiku", "medium", "claude-haiku-5-5", "medium")],
        "R2": [_spawn("P01", "haiku", "medium", "claude-haiku-5-5", "medium"),
               _spawn("P04", "opus", "max", "claude-opus-5-5", "max"),
               _spawn("P06", "sonnet", "xhigh", "claude-sonnet-5-5", "high")],
        "R3": [_spawn("P01", "haiku", "medium", "claude-haiku-5-5", "medium"),
               _spawn("P06", "sonnet", "xhigh", "claude-sonnet-5-5", "xhigh")],
    }
    for r, spawns in audits.items():
        _json(d / r / "audit" / "audit.json", {"round": r, "spawns": {s["panelist"]: s for s in spawns},
                                               "ignored": [], "summary": {}})
    _write(d / "personas" / "P01.md", TRICKY)
    _write(d / "personas" / "P04.md", PERSONA_PLAIN + "\n")
    _write(d / "personas" / "P06.md", PERSONA_PLAIN.replace("дослідник", "інженер") + "\n")
    _write(d / "personas" / "PL1.md", "Пілотна картка, не входить до панелі.\n")
    spell = root_spellings(root)
    users = _users()
    home_line = f"Домашній каталог: C:\\Users\\{users[0]}\\.claude\\agents\\x.md" if users else "Домашній каталог: —"
    _write(root / "docs" / "specs" / "delphi" / "delphi-panelist.agent.md",
           "---\nname: delphi-panelist\nhooks:\n  PreToolUse:\n    - matcher: \"Read|Write\"\n"
           "      command: 'python \"${CLAUDE_PROJECT_DIR}/scripts/delphi/panelist_guard.py\"'\n---\n"
           "Ви берете участь у структурованій оцінці.\n\n1. Використовуйте **лише** файли з завдання.\n")
    _write(d / "R1" / "packet" / "00-instructions.md",
           "# Інструкція\n\n| Оцінка | Назва |\n|---|---|\n| 1 | Зовсім недоцільно |\n\n```json\n{\"rating\": 4}\n```\n")
    _write(d / "R1" / "prompts" / "P01.txt",
           "Ідентифікатор учасника: P01. Раунд: 1.\n\n"
           f"- інструкція: {spell[0]}\\materials\\delphi\\R1\\packet\\00-instructions.md\n"
           f"- пакет: {spell[1]}/materials/delphi/R1/packet/\n"
           f"- інструмент: {spell[2]}/materials/delphi/R1/instruments/P01.json\n"
           f"- відповідь: {spell[3]}\\materials\\delphi\\r1\\responses\\p01.json\n"
           f"- стан: {spell[4]}\\\\docs\\\\state\\\\delphi\\\\R1-P01.md\n"
           f"- корінь: {spell[5]}.\n"
           f"{home_line}\n"
           "Спочатку запишіть у файл стану рядок «started».")
    return root


# ------------------------------------------------------------------------------------------------- helpers

_UNESC = {"textbackslash": "\\", "textasciicircum": "^", "textasciitilde": "~", "textquotedbl": '"',
          "textquotesingle": "'", "textasciigrave": "`", "textless": "<", "textgreater": ">"}
_UNESC_RX = re.compile(r"\\(textbackslash|textasciicircum|textasciitilde|textquotedbl|textquotesingle|textasciigrave|"
                       r"textless|textgreater)\{\}|\\allowbreak\{\}|\\kern0pt\{\}|\\hspace\*\{0\.5em\}|\\([{}$&%#_ ])")


def unescape(s):
    def repl(m):
        if m.group(1):
            return _UNESC[m.group(1)]
        if m.group(0).startswith("\\hspace"):
            return " "
        if m.group(2):
            return m.group(2)
        return ""                                    # \allowbreak{}, \kern0pt{} (ligature break)
    return _UNESC_RX.sub(repl, s)


def block(tex, source):
    """The source lines of the verbatim block for `source`, unescaped."""
    lines = tex.split("\n")
    start = next(k for k, ln in enumerate(lines) if ln.startswith("% --- початок: " + source + " "))
    b = next(k for k in range(start, len(lines)) if lines[k].startswith("\\begingroup"))
    e = next(k for k in range(b, len(lines)) if lines[k] == "\\endgroup")
    out = []
    for ln in lines[b + 1:e]:
        if ln == "\\medskip":
            out.append("")
        else:
            assert ln.endswith("\\par"), ln
            out.append(unescape(ln[:-len("\\par")]))
    return out


def source_lines(text):
    return [ln.rstrip() for ln in text.replace("\r\n", "\n").expandtabs(4).rstrip("\n").split("\n")]


def plain(s):
    s = s.replace("\\allowbreak{}", "")
    return re.sub(r"\\texttt\{([^{}]*)\}", r"\1", s)


def row(tex, first):
    """Cells of the table row starting with `first` (exactly one such row)."""
    hits = [ln for ln in tex.split("\n") if ln.strip().startswith(first + " &")]
    assert len(hits) == 1, (first, hits)
    body = hits[0].strip()
    body = re.sub(r"\s*\\\\\s*(\\hline|\\cline\{[^}]*\})?\s*$", "", body)
    return [plain(c).strip() for c in body.split(" & ")]


def balanced(tex):
    depth = 0
    k = 0
    while k < len(tex):
        c = tex[k]
        if c == "\\":
            k += 2
            continue
        if c == "%":                                 # comment to end of line
            k = tex.find("\n", k)
            if k < 0:
                break
            continue
        depth += {"{": 1, "}": -1}.get(c, 0)
        if depth < 0:
            return False
        k += 1
    return depth == 0


# ------------------------------------------------------------------------------------------------- tests

def test_items_table_lists_every_version_once_with_rounds(study):
    tex = rp.render_app(study)["ta-items"]
    assert r"\label{tab:delphi-item-texts}" in tex and "симульованої (на основі LLM)" in tex
    assert row(tex, "P1.1")[1:4] == ["початковий", "–", "R1, R2"]
    assert row(tex, "P1.2")[1:4] == ["початковий", "–", "R1"]
    assert row(tex, "P1.2v2")[1:4] == ["переглянутий", "P1.2", "R2, R3"]
    assert row(tex, "P1.N1")[1:4] == ["новий", "–", "R2, R3"]
    assert unescape(row(tex, "P1.1")[4]) == "Показувати рівень опанування & причину зміни."
    # A-33 / D43: P8 was not fielded: listed, empty rounds column, «не оцінювалася»
    assert row(tex, "P8.1")[3] == "" and row(tex, "P8.2")[3] == ""
    assert "не оцінювалася" in tex and "DEV-11" in tex
    assert "~– не оцінювалася" in tex and "~— не оцінювалася" not in tex     # style guide §3: тире is «–», never «—»
    ids = re.findall(r"^\s*(P\d\.[0-9A-Za-z]+) &", tex, flags=re.M)
    assert ids == ["P1.1", "P1.2", "P1.2v2", "P1.N1", "P8.1", "P8.2"]


def _add_to_bank(study, proposal):
    f = study / "materials" / "delphi" / "bank" / "items.json"
    bank = json.loads(f.read_bytes().decode("utf-8"))
    bank["proposals"].append(proposal)
    _json(f, bank)


def test_unfielded_track_a_proposal_is_an_error(study):
    """Review m8: «не оцінювалася (DEV-11)» belongs only to a Track B proposal while the manifest has no Track B
    round; a Track A proposal without fielded items is an error, never labelled DEV-11."""
    # bank/items.json is the R1 bank, so a Track A proposal there is unfielded only if it has lost its items
    _add_to_bank(study, {"proposal_id": "P2", "title": "Критерії вибору змісту", "packet_file": "P2.md", "track": "A",
                         "items": []})
    with pytest.raises(ValueError, match="P2"):
        rp.render_app(study)


def test_unfielded_track_b_with_a_b_round_is_an_error(study):
    m = study / "materials" / "delphi" / "manifest.json"
    man = json.loads(m.read_bytes().decode("utf-8"))
    man["rounds"]["R1-B"] = {"round": "R1-B", "track": "B", "isolation_mode": "A", "inputs_commit": "abc1234",
                             "feedback_budget": None, "claude_code_version": "2.1.333", "packet_sha256": "f0" * 32}
    _json(m, man)
    with pytest.raises(ValueError, match="P8"):
        rp.render_app(study)


def test_without_key_no_sentinel_marker_or_flaw_kind(study, tmp_path):
    out = rp.render_app(study)
    assert "ta-sentinels" not in out
    assert set(out) == {"ta-panel-audit", "ta-proposals", "ta-items", "ta-personas", "ta-texts", "ta-hashes"}
    allt = "\n".join(out.values())
    for bad in ("Зета", "P1.3", "S-A", "S-B", "S-C", "sentinel", "Sentinel", "flaw", "мінімізац",
                "tab:delphi-sentinel-texts"):
        assert bad not in allt, bad
    assert "контрольн" not in allt.lower()
    # the proposal counts leave the sentinel out without naming it
    assert row(out["ta-proposals"], "P1")[4:8] == ["2", "3", "2", "4"]
    # CLI without --key writes no sentinel file
    od = tmp_path / "gen"
    assert rp.main(["--root", str(study), "--out-dir", str(od)]) == 0
    assert sorted(p.name for p in od.iterdir()) == sorted(f"{n}.tex" for n in out)
    # fail closed: without key and without the analysis files the sentinels cannot be excluded
    for f in (study / "materials" / "delphi" / "analysis").glob("R*-stats.json"):
        f.unlink()
    with pytest.raises(ValueError):
        rp.render_app(study)


def test_with_key_sentinel_table_from_fixture_key(study, tmp_path):
    with_key = rp.render_app(study, key=KEY)
    without = rp.render_app(study)
    tex = with_key["ta-sentinels"]
    assert tex.startswith("% ЗГЕНЕРОВАНО — НЕ РЕДАГУВАТИ ВРУЧНУ.\n")
    assert r"\label{tab:delphi-sentinel-texts}" in tex and "симульованої (на основі LLM)" in tex
    cells = row(tex, "P1.3")
    assert cells[1] == "P1" and cells[2].startswith("S-A") and "мінімізац" in cells[2]
    assert unescape(cells[3]) == SENTINEL_TEXT and cells[4] == "R1, R2, R3"
    for name in without:                                       # the other objects do not depend on the key
        assert with_key[name] == without[name], name
    # a key that disagrees with the analysis files is refused
    bad = tmp_path / "bad-key.json"
    bad.write_text(json.dumps({"sentinels": [{"item_id": "P1.1", "flaw_kind": "S-B"}]}), encoding="utf-8")
    with pytest.raises(ValueError):
        rp.render_app(study, key=bad)


def test_persona_cards_verbatim_after_unescape(study):
    tex = rp.render_app(study)["ta-personas"]
    d = study / "materials" / "delphi" / "personas"
    for pid in ("P01", "P04", "P06"):
        src = (d / f"{pid}.md").read_bytes().decode("utf-8")
        assert block(tex, f"materials/delphi/personas/{pid}.md") == source_lines(src), pid
    assert "PL1" not in tex                                   # only the panel's cards
    assert tex.index("personas/P01.md") < tex.index("personas/P04.md") < tex.index("personas/P06.md")
    # Markdown is not interpreted: the markers are printed literally
    assert r"\textbf{учитель}" not in tex and "**учитель**" in tex
    assert r"\# Заголовок картки\par" in tex


def test_verbatim_titles_are_ragged_right(study):
    """Main, Task 9 compile check: a justified title with a long \\texttt path was stretched across the line."""
    tex = rp.render_app(study)["ta-texts"]
    titles = [ln for ln in tex.splitlines() if r"\textbf{" in ln and "\\par\\medskip" in ln]
    assert titles and all(r"\raggedright" in ln for ln in titles)


def test_prompt_text_redacts_repository_root(study):
    out = rp.render_app(study)
    tex = out["ta-texts"]
    got = block(tex, "materials/delphi/R1/prompts/P01.txt")
    assert sum(ln.count("<корінь репозиторію>") for ln in got) == 6
    allt = "\n".join(out.values())
    flat = unescape(allt).lower()
    for s in root_spellings(study):
        assert s.lower() not in flat, s
    for u in _users():
        assert u.lower() not in flat, u
        assert u.lower() not in allt.lower(), u
    assert "c:/users" not in flat and "c:\\users" not in flat and "/c/users" not in flat
    # everything else of the prompt is verbatim
    src = (study / "materials" / "delphi" / "R1" / "prompts" / "P01.txt").read_bytes().decode("utf-8")
    assert got[0] == "Ідентифікатор учасника: P01. Раунд: 1."
    assert got[-1] == source_lines(src)[-1]
    assert got[2] == "- інструкція: <корінь репозиторію>\\materials\\delphi\\R1\\packet\\00-instructions.md"
    assert got[7] == "- корінь: <корінь репозиторію>."
    # the agent template and the R1 instructions are there too, also verbatim
    agent = (study / "docs" / "specs" / "delphi" / "delphi-panelist.agent.md").read_bytes().decode("utf-8")
    assert block(tex, "docs/specs/delphi/delphi-panelist.agent.md") == source_lines(agent)
    instr = (study / "materials" / "delphi" / "R1" / "packet" / "00-instructions.md").read_bytes().decode("utf-8")
    assert block(tex, "materials/delphi/R1/packet/00-instructions.md") == source_lines(instr)


def test_redact_unit():
    root = Path("C:/Users/Somebody/Desktop/Kharchenko_thesis") if os.name == "nt" else Path("/home/somebody/thesis")
    red = rp.Redactor(root, users=["Somebody"])
    if os.name == "nt":
        for s in ("C:\\Users\\Somebody\\Desktop\\Kharchenko_thesis\\a", "c:/users/somebody/desktop/kharchenko_thesis/a",
                  "/c/Users/Somebody/Desktop/Kharchenko_thesis/a", "C:\\\\Users\\\\Somebody\\\\Desktop\\\\Kharchenko_thesis\\\\a"):
            assert red(s).startswith("<корінь репозиторію>"), s
        assert red("C:\\Users\\Somebody\\Desktop\\Kharchenko_thesis2") == "<домашній каталог>\\Desktop\\Kharchenko_thesis2"
    assert red("user Somebody wrote") == "user <користувач> wrote"


def test_hashes_table_matches_manifest_fixture(study):
    tex = rp.render_app(study)["ta-hashes"]
    assert r"\label{tab:delphi-hashes}" in tex
    d = study / "materials" / "delphi"
    firsts = re.findall(r"^\s*(S0 \(прогін 5\)|R0|R1|R1-RT|R2|R3) &", tex, flags=re.M)
    assert firsts == ["S0 (прогін 5)", "R0", "R1", "R1-RT", "R2", "R3"]           # S0 runs 2-4 not listed
    s0 = row(tex, "S0 (прогін 5)")
    assert s0 == ["S0 (прогін 5)", "e6" * 8, "–", "–", "2.1.332", "A", "–"]
    assert row(tex, "R0") == ["R0", "a0" * 8, "b0" * 8, "–", "2.1.332", "A", "–"]
    for r, pk, bk, cc, iso, b in (("R1", "c1", "d1", "2.1.332", "A", "90\\,000"),
                                  ("R1-RT", "c1", "d1", "2.1.333", "A", "–"),
                                  ("R2", "c2", "d2", "2.1.333", "A", "90\\,000"),
                                  ("R3", "c3", "d3", "2.1.333", "B", "90\\,000")):
        inp = hashlib.sha256((d / f"{r}-inputs.sha256").read_bytes()).hexdigest()[:16]
        assert row(tex, r) == [r, pk * 8, bk * 8, inp, cc, iso, b], r


def test_hashes_table_names_no_private_commits(study):
    """D51 item 17: the thesis never refers to commits of the private repository (no commit column, no word)."""
    tex = rp.render_app(study)["ta-hashes"]
    assert "коміт" not in tex.lower()
    for commit in ("ef706ff", "83a201d", "de62556", "a4d0ffa", "2f9e5cf", "51a899f"):
        assert commit not in tex, commit


def test_hashes_header_explains_the_feedback_budget(study):
    """Main, Task 9 compile check: a bare «B» header told the reader nothing; B is the protocol §10.4 budget of
    verbatim panel text per personal instrument, in characters."""
    tex = rp.render_app(study)["ta-hashes"]
    head = next(line for line in tex.splitlines() if line.lstrip().startswith("\\thd{Раунд} &"))
    assert "& \\thd{Ліміт тексту панелі B, знаків}" in head
    assert not re.search(r"&\s*(\\thd\{)?B\}?\s*\\\\", head)


def test_panel_audit_from_fixture_audit(study):
    tex = rp.render_app(study)["ta-panel-audit"]
    assert r"\label{tab:delphi-panel-audit}" in tex and r"\begin{longtable}" in tex
    parts = re.split(r"\\textbf\{Раунд ([^}]*)\}", tex)
    rounds = parts[1::2]
    assert rounds == ["R1", "R1-RT", "R2", "R3"]
    sec = dict(zip(rounds, parts[2::2]))
    assert "Claude Code 2.1.332" in sec["R1"].split("\n")[0] and "Claude Code 2.1.333" in sec["R2"].split("\n")[0]
    assert row(sec["R1"], "P01") == ["P01", "практика", "Haiku", "Haiku, medium", "claude-haiku-5-5", "medium", "1"]
    assert row(sec["R1"], "P04") == ["P04", "практика", "Opus (max)", "Opus, max", "claude-opus-5-5", "max", "1"]
    assert row(sec["R1"], "P06") == ["P06", "дослідження", "Sonnet", "Sonnet, xhigh", "claude-sonnet-5-5", "xhigh",
                                     "2"]
    assert row(sec["R2"], "P06")[5] == "high"                  # observed, not requested
    assert re.findall(r"^\s*(P\d\d) &", sec["R1-RT"], flags=re.M) == ["P01"]          # retest: spawned only
    assert row(sec["R3"], "P04")[4:] == ["–", "–", "–"]        # requested panelist without a valid spawn


def test_groups_match_protocol_section_7_1():
    text = (ROOT / "docs" / "specs" / "delphi-protocol.md").read_text(encoding="utf-8")
    sec = text.split("### 7.1", 1)[1].split("###", 1)[0]
    found = {}
    for ln in sec.splitlines():
        m = re.match(r"\|\s*(Practice|Research|Governance)\s*\|", ln)
        if m:
            found[m.group(1).lower()] = tuple(re.findall(r"\*\*(P\d\d)\*\*", ln))
    assert {g: tuple(p) for g, p in rp.GROUP_MEMBERS.items()} == found


def test_check_mode(study, tmp_path, capsys):
    od = tmp_path / "gen"
    assert rp.main(["--root", str(study), "--out-dir", str(od), "--key", str(KEY)]) == 0
    names = sorted(p.name for p in od.iterdir())
    assert names == sorted(f"{n}.tex" for n in rp.OBJECTS)
    for p in od.iterdir():
        t = p.read_bytes().decode("utf-8")
        assert t.startswith("% ЗГЕНЕРОВАНО — НЕ РЕДАГУВАТИ ВРУЧНУ.\n% Команда: python scripts/delphi/report_app.py")
        assert "\r" not in t and balanced(t), p.name
    chk = ["--root", str(study), "--out-dir", str(od), "--check"]
    assert rp.main(chk + ["--key", str(KEY)]) == 0
    assert rp.main(chk) == 0                                   # without the key the sentinel file is not checked
    f = od / "ta-items.tex"
    orig = f.read_bytes()
    f.write_bytes(orig + b"% edit\n")
    assert rp.main(chk) == 1
    f.unlink()
    assert rp.main(chk) == 1                                   # missing
    f.write_bytes(orig)
    assert rp.main(chk) == 0
    (od / "td4-consensus.tex").write_text("% другий інструмент\n", encoding="utf-8")
    assert rp.main(chk) == 0                                   # files of other tools are not ours
    (od / "ta-old.tex").write_text("% застарілий\n", encoding="utf-8")
    assert rp.main(chk) == 1                                   # extra
    (od / "ta-old.tex").unlink()
    (od / "ta-sentinels.tex").write_bytes(b"% changed\n")
    assert rp.main(chk + ["--key", str(KEY)]) == 1
    capsys.readouterr()


def test_every_row_has_as_many_cells_as_columns(study):
    """Rows, headers and spans match the column specification (a width/cell mismatch breaks the layout)."""
    for name, tex in rp.render_app(study, key=KEY).items():
        m = re.search(r"\\begin\{(?:longtable|tabular)\}\{(.*)\}\s*$", tex, flags=re.M)
        if not m:
            continue
        ncols = m.group(1).count("p{")
        for ln in tex.split("\n"):
            s = ln.strip()
            if not s.endswith("\\hline") or s == "\\hline":
                continue
            span = re.match(r"\\multicolumn\{(\d+)\}", s)
            if span:
                assert int(span.group(1)) == ncols, (name, s)
                continue
            assert s.count(" & ") + 1 == ncols, (name, s)
    tex = rp.render_app(study)["ta-proposals"]
    head = next(ln for ln in tex.split("\n") if ln.strip().startswith("\\thd{Пропозиція} &"))
    assert head.strip().startswith(thd_row("Пропозиція", "Назва", "Трек", "Джерела пакета") + " & ")
    widths = [float(w) for w in re.findall(r"p\{([\d.]+)cm\}", tex)]
    assert widths[0] < widths[1]                               # the ID column is narrow, the title column wide


def test_objects_have_the_d51_form(study):
    """D51/D56/D57 (plan T6b): in-text longtables with \\thd heads repeated after «Продовж. табл.», no local
    \\tabcolsep; ta-proposals is a longtable too."""
    out = rp.render_app(study, key=KEY)
    for name, tex in out.items():
        assert style_problems(tex) == [], name
    assert "\\begin{longtable}" in out["ta-proposals"] and "\\begin{table}" not in out["ta-proposals"]
    assert "tabcolsep}{" not in "".join(out.values())


def test_escaping_of_markdown_specials(study):
    e = rp.tex_escape
    assert e("**жирний** _курсив_ `код`") == ("**жирний** \\_\\allowbreak{}курсив\\_\\allowbreak{} "
                                             "\\textasciigrave{}код\\textasciigrave{}")
    assert e("# Заголовок") == "\\# Заголовок"
    assert e("50% & $5 {x} ~ ^") == "50\\% \\& \\$5 \\{x\\} \\textasciitilde{} \\textasciicircum{}"
    assert e("a\\b") == "a\\textbackslash{}\\allowbreak{}b"
    # LuaTeX's tlig ignores {}: ligature pairs are separated by a zero kern
    k = "\\kern0pt{}"
    assert e("--- -- << >> ,,") == (f"-{k}-{k}- -{k}- \\textless{{}}{k}\\textless{{}} "
                                     f"\\textgreater{{}}{k}\\textgreater{{}} ,{k},")
    assert e("``x'' !` ?`") == (f"\\textasciigrave{{}}{k}\\textasciigrave{{}}x\\textquotesingle{{}}{k}"
                                f"\\textquotesingle{{}} !{k}\\textasciigrave{{}} ?{k}\\textasciigrave{{}}")
    assert e("\"x\" 'y'") == "\\textquotedbl{}x\\textquotedbl{} \\textquotesingle{}y\\textquotesingle{}"
    assert e("a/b") == "a/\\allowbreak{}b"
    nasty = "#$%&~_^\\{}<>\"'`|--,,/ «»’ — P(L) = 0,87"
    assert unescape(e(nasty)) == nasty
    for name, tex in rp.render_app(study, key=KEY).items():
        assert balanced(tex), name
