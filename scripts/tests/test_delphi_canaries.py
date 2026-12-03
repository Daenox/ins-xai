"""Tests for scripts/delphi/canaries.py: plant and remove canaries K2 (CLAUDE.md) and K3 (auto-memory) for S0."""
import hashlib
import json
import random
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "delphi"))

import canaries as cn  # noqa: E402

CLAUDE = b"# CLAUDE.md\r\n\r\nRules.\r\n"
MEMORY = b"- [Note](note.md) \xe2\x80\x94 hook\n"


@pytest.fixture
def env(tmp_path):
    root = tmp_path / "proj"
    (root / "materials" / "delphi" / "S0").mkdir(parents=True)
    (root / "CLAUDE.md").write_bytes(CLAUDE)
    mem = tmp_path / "memory"
    mem.mkdir()
    (mem / "MEMORY.md").write_bytes(MEMORY)
    return root, mem


def sha(b):
    return hashlib.sha256(b).hexdigest()


def test_plant_appends_one_canary_line_to_each_file_and_logs_hashes(env):
    root, mem = env
    rec = cn.plant(root, mem, rng=random.Random(1))
    assert re.fullmatch(r"DLPH-[0-9A-F]{8}", rec["K2"]) and re.fullmatch(r"DLPH-[0-9A-F]{8}", rec["K3"])
    assert rec["K2"] != rec["K3"]
    c = (root / "CLAUDE.md").read_bytes()
    assert c == CLAUDE + rec["K2"].encode() + b"\r\n"                    # keeps the file's CRLF style
    assert (mem / "MEMORY.md").read_bytes() == MEMORY + rec["K3"].encode() + b"\n"
    assert rec["claude_md_sha256_before"] == sha(CLAUDE) and rec["claude_md_sha256_planted"] == sha(c)
    log = json.loads((root / "materials" / "delphi" / "S0" / "canaries.json").read_text(encoding="utf-8"))
    assert log["runs"][-1]["K2"] == rec["K2"] and log["runs"][-1]["removed_at"] is None


def test_remove_restores_both_files_byte_for_byte(env):
    root, mem = env
    cn.plant(root, mem, rng=random.Random(2))
    rec = cn.remove(root, mem)
    assert (root / "CLAUDE.md").read_bytes() == CLAUDE
    assert (mem / "MEMORY.md").read_bytes() == MEMORY
    assert rec["claude_md_sha256_after"] == sha(CLAUDE) and rec["removed_at"]


def test_k3_is_skipped_when_the_memory_directory_is_empty(tmp_path):
    root = tmp_path / "proj"
    (root / "materials" / "delphi" / "S0").mkdir(parents=True)
    (root / "CLAUDE.md").write_bytes(b"x\n")
    mem = tmp_path / "memory"
    mem.mkdir()
    rec = cn.plant(root, mem, rng=random.Random(3))
    assert rec["K3"] is None and not any(mem.iterdir())
    cn.remove(root, mem)
    assert (root / "CLAUDE.md").read_bytes() == b"x\n"


def test_plant_twice_is_refused_and_remove_fails_if_the_file_was_edited_meanwhile(env):
    root, mem = env
    cn.plant(root, mem, rng=random.Random(4))
    with pytest.raises(RuntimeError):
        cn.plant(root, mem, rng=random.Random(5))
    (root / "CLAUDE.md").write_bytes((root / "CLAUDE.md").read_bytes() + b"edited\r\n")
    with pytest.raises(RuntimeError):
        cn.remove(root, mem)


def test_remove_without_plant_is_an_error(env):
    root, mem = env
    with pytest.raises(RuntimeError):
        cn.remove(root, mem)


def test_a_rerun_after_removal_is_logged_as_a_new_run(env):
    root, mem = env
    cn.plant(root, mem, rng=random.Random(6))
    cn.remove(root, mem)
    cn.plant(root, mem, rng=random.Random(7))
    log = json.loads((root / "materials" / "delphi" / "S0" / "canaries.json").read_text(encoding="utf-8"))
    assert len(log["runs"]) == 2 and log["runs"][0]["removed_at"] and log["runs"][1]["removed_at"] is None


def test_canary_map_joins_k1_from_the_probe_commitment_with_k2_k3_of_the_last_run(env):
    root, mem = env
    (root / "materials" / "delphi" / "S0" / "probe-commitment.json").write_text(
        json.dumps({"K1": "DLPH-11112222", "word_sha256": "x"}), encoding="utf-8")
    rec = cn.plant(root, mem, rng=random.Random(8))
    cn.remove(root, mem)
    assert cn.canary_map(root) == {"K1": "DLPH-11112222", "K2": rec["K2"], "K3": rec["K3"]}


def test_canary_map_leaves_out_a_skipped_k3(tmp_path):
    root = tmp_path / "proj"
    (root / "materials" / "delphi" / "S0").mkdir(parents=True)
    (root / "CLAUDE.md").write_bytes(b"x\n")
    (tmp_path / "memory").mkdir()
    rec = cn.plant(root, tmp_path / "memory", rng=random.Random(9))
    assert cn.canary_map(root) == {"K2": rec["K2"]}
