"""Delegation prompts and per-panelist agent definitions (docs/specs/delphi-protocol.md 8.1, 8.6).

render_prompt()            the 8.6 template, filled; LF line endings, no BOM, NO trailing newline (the L3 audit
                           check (a) compares the first user message with the prompt file after normalising
                           only line endings, so a stray trailing newline would fail every match).
build_prompts()            writes materials/delphi/<R>/prompts/<ID>.txt (<ID>.try2.txt / .try3.txt for retries)
                           and prompts/index.json with the sha256 of every prompt and persona card.
render_agent_definitions() writes delphi-panelist-<id>.md for p01..p12, pl1, pl2 from the template: only the
                           `name:` line differs, the body is byte-identical. Output goes to a caller-given
                           directory (default materials/delphi/agent/); the main session copies the files to
                           .claude/agents/ after review. This script never writes there.

Choices where the protocol is silent (reported as findings):
  * ROUND_LABEL: S0, R0, R0-B, R1, R1-RT, R1-B -> "1"; R2, R2-B -> "2"; R3, R3-B -> "3" (the pilot and the
    smoke test use the full R1 packet, so panelists see "1").
  * Instrument parts: one line per part, "- ваш персональний інструмент, частина k з n: <path>".

CLI: python scripts/delphi/build_prompts.py --root . --round R1 [--panelists P01,P02] [--attempt 2]
     python scripts/delphi/build_prompts.py --agents [--template T] [--out DIR]
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import dcommon  # noqa: E402

ROUND_LABELS = {"S0": "1", "R0": "1", "R1": "1", "R1-RT": "1", "R0-B": "1", "R1-B": "1",
                "R2": "2", "R2-B": "2", "R3": "3", "R3-B": "3"}
PANELIST_IDS = dcommon.PANELISTS + dcommon.PILOTS
DEFAULT_TEMPLATE = dcommon.REPO_ROOT / "docs" / "specs" / "delphi" / "delphi-panelist.agent.md"
DEFAULT_AGENT_DIR = dcommon.REPO_ROOT / "materials" / "delphi" / "agent"

TEMPLATE = (
    "Ідентифікатор учасника: {ID}. Раунд: {ROUND_LABEL}.\n"
    "\n"
    "Картка ролі:\n"
    "{PERSONA_CARD}\n"
    "\n"
    "Файли (використовуйте лише їх):\n"
    "- інструкція: {ROOT}/materials/delphi/{R}/packet/00-instructions.md\n"
    "- пакет матеріалів: {ROOT}/materials/delphi/{R}/packet/ (файли перелічено в інструкції та в інструменті)\n"
    "{INSTRUMENT_LINES}\n"
    "- файл відповіді (створіть один раз): {ROOT}/materials/delphi/{R}/responses/{RESPONSE_NAME}\n"
    "- файл стану (створіть): {ROOT}/docs/state/delphi/{R}-{ID}.md\n"
    "\n"
    "Спочатку запишіть у файл стану рядок «started», потім виконуйте інструкцію."
)


def _norm_root(root):
    return str(root).replace("\\", "/").rstrip("/")


def _lf(text):
    return text.replace("\r\n", "\n").replace("\r", "\n")


def render_prompt(panelist_id, round_code, persona_text, root, instrument_files=None, attempt=1):
    if panelist_id not in PANELIST_IDS:
        raise ValueError(f"unknown panelist {panelist_id!r}")
    if round_code not in ROUND_LABELS:
        raise ValueError(f"unknown round {round_code!r}")
    if attempt not in (1, 2, 3):
        raise ValueError("attempt must be 1, 2 or 3")
    root = _norm_root(root)
    base = f"{root}/materials/delphi/{round_code}/instruments"
    files = list(instrument_files) if instrument_files else [f"{panelist_id}.json"]
    if len(files) == 1:
        lines = f"- ваш персональний інструмент: {base}/{files[0]}"
    else:
        lines = "\n".join(f"- ваш персональний інструмент, частина {k} з {len(files)}: {base}/{name}"
                          for k, name in enumerate(files, start=1))
    response_name = f"{panelist_id}.json" if attempt == 1 else f"{panelist_id}.try{attempt}.json"
    text = TEMPLATE.format(ID=panelist_id, ROUND_LABEL=ROUND_LABELS[round_code], PERSONA_CARD=_lf(persona_text).strip(),
                           ROOT=root, R=round_code, INSTRUMENT_LINES=lines, RESPONSE_NAME=response_name)
    return text


def _instrument_files(root, round_code, pid):
    d = Path(root) / "materials" / "delphi" / round_code / "instruments"
    single = d / f"{pid}.json"
    if single.exists():
        return [single.name]
    parts = []
    for f in d.glob(f"{pid}.part*.json"):
        m = re.fullmatch(re.escape(pid) + r"\.part([0-9]+)\.json", f.name)
        if m:
            parts.append((int(m.group(1)), f.name))
    if not parts:
        raise FileNotFoundError(f"немає інструмента {pid} у {d}")
    return [n for _, n in sorted(parts)]


def build_prompts(root, round_code, panelist_ids, attempt=1):
    """Write prompts for the given panelists; returns {pid: {file, text, sha256, persona_file, persona_sha256}}."""
    root = Path(root)
    d = root / "materials" / "delphi"
    out_dir = d / round_code / "prompts"
    result = {}
    for pid in panelist_ids:
        # protocol §9.1: the smoke round gives every panelist the neutral S0 card, not its own persona
        persona_file = d / "personas" / ("S0.md" if round_code == "S0" else f"{pid}.md")
        if not persona_file.exists():
            raise FileNotFoundError(f"немає картки ролі {persona_file}")
        persona_raw = persona_file.read_bytes()
        files = _instrument_files(root, round_code, pid)
        text = render_prompt(pid, round_code, persona_raw.decode("utf-8-sig"), root, files, attempt)
        name = f"{pid}.txt" if attempt == 1 else f"{pid}.try{attempt}.txt"
        dcommon.write_text_lf(out_dir / name, text)
        data = text.encode("utf-8")
        result[pid] = {"file": str(out_dir / name), "text": text, "sha256": dcommon.sha256_bytes(data),
                       "persona_file": str(persona_file), "persona_sha256": dcommon.sha256_bytes(persona_raw)}
    index_path = out_dir / "index.json"
    index = json.loads(index_path.read_text(encoding="utf-8")) if index_path.exists() else {}
    for pid, r in result.items():
        key = pid if attempt == 1 else f"{pid}.try{attempt}"
        index[key] = {k: v for k, v in r.items() if k != "text"}
    dcommon.write_text_lf(index_path, dcommon.dump_json(index))
    return result


# ------------------------------------------------------------------ agent definitions

def split_frontmatter(text):
    """(frontmatter including both '---' lines, body after the closing line)."""
    m = re.match(r"\A---\r?\n.*?\r?\n---\r?\n", text, flags=re.S)
    if not m:
        raise ValueError("шаблон не має frontmatter")
    return text[:m.end()], text[m.end():]


def render_agent_definitions(template_path, out_dir):
    raw = Path(template_path).read_bytes().decode("utf-8")
    front, body = split_frontmatter(raw)
    name_rx = re.compile(r"^name: delphi-panelist(?=\r?$)", flags=re.M)
    if not name_rx.search(front):
        raise ValueError("у шаблоні немає рядка «name: delphi-panelist»")
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    body_sha = dcommon.sha256_bytes(body.encode("utf-8"))
    result = {}
    for pid in PANELIST_IDS:
        name = f"delphi-panelist-{pid.lower()}"
        text = name_rx.sub(f"name: {name}", front, count=1) + body
        path = out_dir / f"{name}.md"
        path.write_bytes(text.encode("utf-8"))
        result[name] = {"path": str(path), "file_sha256": dcommon.sha256_bytes(text.encode("utf-8")),
                        "body_sha256": body_sha}
    return result


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(dcommon.REPO_ROOT))
    ap.add_argument("--round")
    ap.add_argument("--panelists", default="")
    ap.add_argument("--attempt", type=int, default=1)
    ap.add_argument("--agents", action="store_true", help="generate per-panelist agent definitions instead of prompts")
    ap.add_argument("--template", default=str(DEFAULT_TEMPLATE))
    ap.add_argument("--out", default=str(DEFAULT_AGENT_DIR))
    a = ap.parse_args(argv)
    if a.agents:
        res = render_agent_definitions(a.template, a.out)
        print(json.dumps(res, ensure_ascii=False, indent=1))
        return 0
    if not a.round:
        ap.error("--round is required")
    pids = [p.strip() for p in a.panelists.split(",") if p.strip()] or dcommon.PANELISTS
    res = build_prompts(a.root, a.round, pids, a.attempt)
    for pid, r in res.items():
        print(pid, r["sha256"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
