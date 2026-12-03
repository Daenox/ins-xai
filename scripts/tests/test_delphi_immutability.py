"""Protocol 13.4: re-hash every file referenced in materials/delphi/manifest.json; fail on mismatch or missing file.

Passes while no manifest exists yet (before the smoke test). Once rounds are recorded this test guards the raw data.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "delphi"))

import record_round as rr  # noqa: E402


def test_recorded_raw_files_are_unchanged():
    problems = rr.verify_manifest(ROOT)
    assert problems == [], "\n".join(problems)
