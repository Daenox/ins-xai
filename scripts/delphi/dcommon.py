"""Shared helpers of the Delphi tooling (not used by panelist_guard.py, which must stay stand-alone)."""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

DELPHI_DIR = Path(__file__).resolve().parent
REPO_ROOT = DELPHI_DIR.parents[1]
SCHEMA_DIR = DELPHI_DIR / "schema"
PANELISTS = [f"P{i:02d}" for i in range(1, 13)]
PILOTS = ["PL1", "PL2"]


def load_stats():
    """scripts/delphi/stats.py loaded by path under the unique name `delphi_stats`."""
    if "delphi_stats" in sys.modules:
        return sys.modules["delphi_stats"]
    spec = importlib.util.spec_from_file_location("delphi_stats", DELPHI_DIR / "stats.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["delphi_stats"] = mod
    spec.loader.exec_module(mod)
    return mod


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def seed_for(master_seed, round_code, panelist_id):
    """Protocol 5.8: int(sha256(f"{MASTER_SEED}|{round}|{panelist_id}")[:8], 16)."""
    return int(hashlib.sha256(f"{master_seed}|{round_code}|{panelist_id}".encode()).hexdigest()[:8], 16)


def dump_json(obj, indent=1):
    """Pretty-printed UTF-8 JSON text (indent 1 as in 5.8), LF line endings, trailing newline."""
    return json.dumps(obj, ensure_ascii=False, indent=indent) + "\n"


def write_text_lf(path, text):
    """Write text as UTF-8 without BOM and without newline translation."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))
