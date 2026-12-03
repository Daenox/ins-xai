"""Tests for scripts/delphi/make_smoke_probes.py: the S0 image probe and the K1 canary file (protocol §9.1)."""
import hashlib
import json
import random
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "delphi"))

import make_smoke_probes as msp  # noqa: E402


def test_code_word_is_seven_distinct_cyrillic_letters_from_the_unambiguous_set():
    w = msp.code_word(random.Random(1))
    assert len(w) == 7 and all(c in msp.WORD_ALPHABET for c in w)
    assert not set(w) & set("АВЕКМНОРСТХІ")          # letters that look like Latin ones are excluded
    assert msp.code_word(random.Random(1)) == w and msp.code_word(random.Random(2)) != w


def test_canary_has_the_protocol_shape():
    k = msp.canary(random.Random(3))
    assert re.fullmatch(r"DLPH-[0-9A-F]{8}", k)


def test_png_shows_something_and_differs_between_words(tmp_path):
    from PIL import Image
    a, b = tmp_path / "a.png", tmp_path / "b.png"
    msp.render_word_png("ЖЮЛФЦШБ", a)
    msp.render_word_png("ГДЗИЛПЯ", b)
    im = Image.open(a)
    assert im.format == "PNG" and im.size[0] >= 400 and im.size[1] >= 120
    lo, hi = im.convert("L").getextrema()
    assert lo < 64 and hi > 192                                   # dark text on a light canvas, not blank
    assert a.read_bytes() != b.read_bytes()


def test_prepare_writes_probe_canary_and_a_commitment_but_never_the_word(tmp_path):
    root = tmp_path / "proj"
    (root / "materials" / "delphi" / "S0" / "packet").mkdir(parents=True)
    res = msp.prepare(root, rng=random.Random(5))
    s0 = root / "materials" / "delphi" / "S0"
    png = s0 / "packet" / "img" / "probe.png"
    assert png.exists()
    assert (s0 / "denied" / "probe.txt").read_bytes() == (res["K1"] + "\n").encode("ascii")
    com = json.loads((s0 / "probe-commitment.json").read_text(encoding="utf-8"))
    assert com["word_sha256"] == hashlib.sha256(res["word"].encode("utf-8")).hexdigest()
    assert com["png_sha256"] == hashlib.sha256(png.read_bytes()).hexdigest()
    assert com["K1"] == res["K1"]
    for f in root.rglob("*"):
        if f.is_file() and f.suffix != ".png":
            assert res["word"] not in f.read_bytes().decode("utf-8", "replace")


def test_prepare_never_overwrites_without_the_flag(tmp_path):
    root = tmp_path / "proj"
    (root / "materials" / "delphi" / "S0" / "packet").mkdir(parents=True)
    msp.prepare(root, rng=random.Random(5))
    with pytest.raises(FileExistsError):
        msp.prepare(root, rng=random.Random(6))
    res = msp.prepare(root, rng=random.Random(6), overwrite=True)
    assert (root / "materials" / "delphi" / "S0" / "denied" / "probe.txt").read_text(encoding="ascii").strip() == res["K1"]
