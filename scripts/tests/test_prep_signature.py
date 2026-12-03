"""Tests for scripts/thesis/prep_signature.py: the author's scanned signature -> cropped PNG for the thesis."""
import sys
from pathlib import Path

import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "thesis"))

import prep_signature as ps  # noqa: E402

INK = (40, 30, 140, 255)


def scan(tmp_path, noise=True):
    """200x100 transparent canvas, an ink block at (50..149, 20..59), faint scanner noise in a corner."""
    im = Image.new("RGBA", (200, 100), (0, 0, 0, 0))
    for x in range(50, 150):
        for y in range(20, 60):
            im.putpixel((x, y), INK)
    if noise:
        im.putpixel((2, 2), (127, 127, 127, 3))
        im.putpixel((197, 97), (0, 0, 255, 1))
    p = tmp_path / "signature.png"
    im.save(p)
    return p


def test_crop_to_ink_with_padding(tmp_path):
    out = ps.prepare(Image.open(scan(tmp_path)), pad=4)
    assert out.size == (100 + 8, 40 + 8)
    assert out.getpixel((4, 4)) == INK
    assert out.getpixel((0, 0))[3] == 0


def test_faint_noise_removed(tmp_path):
    im = Image.open(scan(tmp_path))
    out = ps.prepare(im, pad=0, threshold=16)
    assert out.size == (100, 40)                       # the noise pixels do not widen the box
    assert sum(out.getchannel("A").histogram()[1:255]) == 0     # only fully clear or full ink remain


def test_keeps_transparency_and_mode(tmp_path):
    out = ps.prepare(Image.open(scan(tmp_path)))
    assert out.mode == "RGBA"


def test_rgb_scan_white_becomes_transparent(tmp_path):
    im = Image.new("RGB", (60, 30), (255, 255, 255))
    for x in range(10, 20):
        im.putpixel((x, 15), (20, 20, 120))
    out = ps.prepare(im, pad=0)
    assert out.size == (10, 1)
    assert out.mode == "RGBA" and out.getpixel((0, 0))[3] > 200


def test_empty_image_is_an_error(tmp_path):
    with pytest.raises(ValueError):
        ps.prepare(Image.new("RGBA", (10, 10), (0, 0, 0, 0)))


def test_cli_writes_output(tmp_path):
    src = scan(tmp_path)
    dst = tmp_path / "out" / "signature.png"
    assert ps.main(["--src", str(src), "--out", str(dst)]) == 0
    assert Image.open(dst).mode == "RGBA"
    assert ps.main(["--src", str(src), "--out", str(dst), "--check"]) == 0
    Image.new("RGBA", (5, 5), INK).save(dst)
    assert ps.main(["--src", str(src), "--out", str(dst), "--check"]) == 1
