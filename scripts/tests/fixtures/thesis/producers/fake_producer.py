"""Stand-in for a Delphi producer (report_tex.py, report_tables.py, report_app.py) in test_checkers.py.

Copied by the tests into a fake repository under scripts/delphi/<name>.py. It appends [its file name, *argv]
as a JSON line to the file named by the environment variable FAKE_PRODUCER_LOG, writes the text of the
sibling file <name>.out to the path after --out (if given), and exits with the integer in <name>.exit
(0 if that file is absent).
"""
import json
import os
import sys
from pathlib import Path

me = Path(sys.argv[0])
with open(os.environ["FAKE_PRODUCER_LOG"], "a", encoding="utf-8") as fh:
    fh.write(json.dumps([me.name] + sys.argv[1:], ensure_ascii=False) + "\n")
if "--out" in sys.argv:
    out = Path(sys.argv[sys.argv.index("--out") + 1])
    src = me.with_suffix(".out")
    out.write_text(src.read_text(encoding="utf-8") if src.exists() else "", encoding="utf-8")
code = me.with_suffix(".exit")
sys.exit(int(code.read_text(encoding="utf-8").strip()) if code.exists() else 0)
