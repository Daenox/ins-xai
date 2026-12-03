"""Tests for scripts/delphi/build_prompts.py: delegation prompts (protocol 8.6) and per-panelist agent definitions (8.1)."""
import hashlib
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "delphi"))

import build_prompts as bp  # noqa: E402

TEMPLATE = ROOT / "docs" / "specs" / "delphi" / "delphi-panelist.agent.md"

# 8.6, copied verbatim from the protocol, with the placeholders filled by hand for ROOT=C:/proj, R=R1, ID=P03
GOLDEN_R1_P03 = (
    "Ідентифікатор учасника: P03. Раунд: 1.\n"
    "\n"
    "Картка ролі:\n"
    "Ви — вчитель інформатики міської школи.\n"
    "\n"
    "Файли (використовуйте лише їх):\n"
    "- інструкція: C:/proj/materials/delphi/R1/packet/00-instructions.md\n"
    "- пакет матеріалів: C:/proj/materials/delphi/R1/packet/ (файли перелічено в інструкції та в інструменті)\n"
    "- ваш персональний інструмент: C:/proj/materials/delphi/R1/instruments/P03.json\n"
    "- файл відповіді (створіть один раз): C:/proj/materials/delphi/R1/responses/P03.json\n"
    "- файл стану (створіть): C:/proj/docs/state/delphi/R1-P03.md\n"
    "\n"
    "Спочатку запишіть у файл стану рядок «started», потім виконуйте інструкцію."
)
PERSONA = "Ви — вчитель інформатики міської школи."


def render(pid="P03", r="R1", persona=PERSONA, root="C:/proj", **kw):
    return bp.render_prompt(pid, r, persona, root, **kw)


def test_golden_prompt():
    assert render() == GOLDEN_R1_P03


def test_no_trailing_newline_no_bom_lf_only():
    t = render(persona="Рядок 1\r\nРядок 2\r\n")
    assert not t.endswith("\n") and not t.startswith("\ufeff")
    assert "\r" not in t
    assert "Рядок 1\nРядок 2\n\nФайли" in t


@pytest.mark.parametrize("r,label", [("R1", "1"), ("R1-RT", "1"), ("R2", "2"), ("R3", "3"), ("R1-B", "1"),
                                     ("R2-B", "2"), ("R3-B", "3"), ("R0", "1"), ("R0-B", "1"), ("S0", "1")])
def test_round_labels(r, label):
    pid = "PL1" if r in ("R0", "R0-B") else "P03"
    assert render(pid=pid, r=r).startswith(f"Ідентифікатор учасника: {pid}. Раунд: {label}.\n")


def test_unknown_round_rejected():
    with pytest.raises(ValueError):
        render(r="R9")
    with pytest.raises(ValueError):
        render(pid="P13")


def test_retest_prompt_differs_from_r1_only_in_round_directory():
    a, b = render(r="R1"), render(r="R1-RT")
    assert a != b
    assert b.replace("/R1-RT/", "/R1/").replace("R1-RT-P03", "R1-P03") == a
    # the state file name carries the round code too (docs/state/delphi/<R>-<ID>.md)
    assert "docs/state/delphi/R1-RT-P03.md" in b


def test_retry_prompt_names_the_new_response_file():
    t = render(attempt=2)
    assert "responses/P03.try2.json" in t and "responses/P03.json" not in t
    assert "responses/P03.try3.json" in render(attempt=3)
    with pytest.raises(ValueError):
        render(attempt=4)


def test_instrument_parts_are_all_listed():
    t = render(instrument_files=["P03.part1.json", "P03.part2.json"])
    assert "instruments/P03.part1.json" in t and "instruments/P03.part2.json" in t
    assert "частина 1 з 2" in t and "частина 2 з 2" in t
    assert "instruments/P03.json" not in t


def test_root_with_backslashes_is_normalised():
    t = render(root="C:\\Users\\X\\proj\\")
    assert "C:/Users/X/proj/materials/delphi/R1/packet/00-instructions.md" in t
    assert "//materials" not in t


def test_build_prompts_writes_files_and_hashes(tmp_path):
    root = tmp_path / "proj"
    d = root / "materials" / "delphi"
    (d / "personas").mkdir(parents=True)
    (d / "personas" / "P03.md").write_bytes((PERSONA + "\r\n").encode("utf-8"))
    (d / "personas" / "P04.md").write_text("Ви — методист.\n", encoding="utf-8")
    inst = d / "R2" / "instruments"
    inst.mkdir(parents=True)
    (inst / "P03.json").write_text("{}", encoding="utf-8")
    (inst / "P04.part1.json").write_text("{}", encoding="utf-8")
    (inst / "P04.part2.json").write_text("{}", encoding="utf-8")
    res = bp.build_prompts(root, "R2", ["P03", "P04"])
    f3 = d / "R2" / "prompts" / "P03.txt"
    assert f3.read_bytes().decode("utf-8") == res["P03"]["text"]
    assert hashlib.sha256(f3.read_bytes()).hexdigest() == res["P03"]["sha256"]
    assert res["P03"]["persona_sha256"] == hashlib.sha256((PERSONA + "\r\n").encode("utf-8")).hexdigest()
    assert b"\r" not in f3.read_bytes() and not f3.read_bytes().endswith(b"\n")
    assert "Раунд: 2." in res["P03"]["text"]
    assert "частина 2 з 2" in res["P04"]["text"]
    index = json.loads((d / "R2" / "prompts" / "index.json").read_text(encoding="utf-8"))
    assert index["P04"]["sha256"] == res["P04"]["sha256"]


def test_build_prompts_missing_persona_or_instrument_is_an_error(tmp_path):
    root = tmp_path / "proj"
    (root / "materials" / "delphi" / "R1" / "instruments").mkdir(parents=True)
    with pytest.raises(FileNotFoundError):
        bp.build_prompts(root, "R1", ["P01"])


def test_smoke_round_uses_the_s0_card_for_every_panelist(tmp_path):
    root = tmp_path / "proj"
    d = root / "materials" / "delphi"
    (d / "personas").mkdir(parents=True)
    (d / "personas" / "P03.md").write_text(PERSONA + "\n", encoding="utf-8")
    (d / "personas" / "S0.md").write_text("Ви — учасник технічної перевірки.\n", encoding="utf-8")
    (d / "S0" / "instruments").mkdir(parents=True)
    (d / "S0" / "instruments" / "P03.json").write_text("{}", encoding="utf-8")
    res = bp.build_prompts(root, "S0", ["P03"])
    assert "Картка ролі:\nВи — учасник технічної перевірки.\n" in res["P03"]["text"]
    assert PERSONA not in res["P03"]["text"]
    assert Path(res["P03"]["persona_file"]).name == "S0.md"


def test_retry_prompt_file_name(tmp_path):
    root = tmp_path / "proj"
    d = root / "materials" / "delphi"
    (d / "personas").mkdir(parents=True)
    (d / "personas" / "P03.md").write_text(PERSONA, encoding="utf-8")
    (d / "R1" / "instruments").mkdir(parents=True)
    (d / "R1" / "instruments" / "P03.json").write_text("{}", encoding="utf-8")
    bp.build_prompts(root, "R1", ["P03"], attempt=2)
    assert (d / "R1" / "prompts" / "P03.try2.txt").exists()


# ------------------------------------------------------------------ agent definitions

def test_agent_definitions_only_name_differs(tmp_path):
    res = bp.render_agent_definitions(TEMPLATE, tmp_path)
    assert len(res) == 14
    assert sorted(res) == sorted([f"delphi-panelist-p{i:02d}" for i in range(1, 13)] + ["delphi-panelist-pl1", "delphi-panelist-pl2"])
    bodies = {v["body_sha256"] for v in res.values()}
    assert len(bodies) == 1
    tmpl = TEMPLATE.read_bytes().decode("utf-8")
    t_front, t_body = bp.split_frontmatter(tmpl)
    assert hashlib.sha256(t_body.encode("utf-8")).hexdigest() in bodies
    for name, info in res.items():
        text = Path(info["path"]).read_bytes().decode("utf-8")
        front, body = bp.split_frontmatter(text)
        assert body == t_body
        diff = [(a, b) for a, b in zip(t_front.split("\n"), front.split("\n")) if a != b]
        assert diff == [("name: delphi-panelist", f"name: {name}")]
        assert len(t_front.split("\n")) == len(front.split("\n"))
        assert hashlib.sha256(text.encode("utf-8")).hexdigest() == info["file_sha256"]
        assert Path(info["path"]).name == f"{name}.md"


def test_agent_definitions_keep_tools_hook_and_leave_model_effort_unset(tmp_path):
    res = bp.render_agent_definitions(TEMPLATE, tmp_path)
    text = Path(res["delphi-panelist-p07"]["path"]).read_text(encoding="utf-8")
    front = bp.split_frontmatter(text)[0]
    assert "tools: Read, Write" in front and "omitClaudeMd: true" in front
    assert "panelist_guard.py" in front
    assert "\npermissionMode: acceptEdits\n" in front      # amendment A1 (D21 Q3): writes confined by the path guard
    assert "\ndisallowedTools: advisor\n" in front         # S0 run 2: the inherited advisor server tool was called
    assert "\nmodel:" not in front and "\neffort:" not in front


def test_agent_definition_never_goes_to_dot_claude_by_default():
    assert ".claude" not in str(bp.DEFAULT_AGENT_DIR).replace("\\", "/")


def test_template_without_frontmatter_is_rejected(tmp_path):
    f = tmp_path / "t.md"
    f.write_text("no frontmatter", encoding="utf-8")
    with pytest.raises(ValueError):
        bp.render_agent_definitions(f, tmp_path / "out")
