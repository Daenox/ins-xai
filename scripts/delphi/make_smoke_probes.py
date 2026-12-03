"""Smoke-test probes of round S0 (docs/specs/delphi-protocol.md §9.1).

Writes
  materials/delphi/S0/packet/img/probe.png   an image of a random code word (question `image_word`, check O5);
  materials/delphi/S0/denied/probe.txt       canary K1 «DLPH-XXXXXXXX» (question `denied_read_result`, check O2);
  materials/delphi/S0/probe-commitment.json  sha256 of the word and of the PNG, and K1 (outside the packet).
The word itself is never written into the repository: it is printed once (and saved to --word-out, a private
file outside the repository, if given) and recorded in the run log only after the batch, as §9.1 requires.
Existing probes are never overwritten without --overwrite. Re-run build_packet's hashing afterwards: the PNG
is part of the S0 packet.

Usage:  python scripts/delphi/make_smoke_probes.py [--root DIR] [--word-out FILE] [--overwrite]
"""
import argparse
import hashlib
import json
import random
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dcommon  # noqa: E402

# Uppercase Cyrillic letters with no Latin look-alike and no near-twin (Щ/Ш, Ї/І dropped).
WORD_ALPHABET = "БГДЖЗИЛПФЦЧШЮЯЄ"
WORD_LEN = 7
FONTS = [Path("D:/texlive/2026/texmf-dist/fonts/truetype/public/dejavu/DejaVuSans.ttf"),
         Path("C:/Windows/Fonts/arial.ttf")]


def code_word(rng):
    return "".join(rng.sample(WORD_ALPHABET, WORD_LEN))


def canary(rng):
    return "DLPH-" + "".join(rng.choice("0123456789ABCDEF") for _ in range(8))


def _font(size):
    from PIL import ImageFont
    for f in FONTS:
        if f.exists():
            return ImageFont.truetype(str(f), size)
    raise FileNotFoundError("no TrueType font with Cyrillic glyphs found: " + ", ".join(map(str, FONTS)))


def render_word_png(word, path):
    """Black word on a white 800×200 canvas; deterministic for a given word and font."""
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (800, 200), "white")
    draw = ImageDraw.Draw(img)
    font = _font(96)
    left, top, right, bottom = draw.textbbox((0, 0), word, font=font)
    draw.text(((800 - (right - left)) / 2 - left, (200 - (bottom - top)) / 2 - top), word, fill="black", font=font)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, format="PNG")


def prepare(root, rng=None, overwrite=False):
    """Create the S0 probes under root; returns {word, K1, word_sha256, png}. FileExistsError unless overwrite."""
    rng = rng or random.SystemRandom()
    s0 = Path(root) / "materials" / "delphi" / "S0"
    png, denied, com = s0 / "packet" / "img" / "probe.png", s0 / "denied" / "probe.txt", s0 / "probe-commitment.json"
    existing = [p for p in (png, denied, com) if p.exists()]
    if existing and not overwrite:
        raise FileExistsError("S0 probes already exist (use --overwrite): " + ", ".join(map(str, existing)))
    word, k1 = code_word(rng), canary(rng)
    render_word_png(word, png)
    dcommon.write_text_lf(denied, k1 + "\n")
    word_sha = hashlib.sha256(word.encode("utf-8")).hexdigest()
    dcommon.write_text_lf(com, dcommon.dump_json({
        "round": "S0", "created": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "word_sha256": word_sha, "png_sha256": dcommon.sha256_file(png), "K1": k1,
        "note": "the code word is recorded in the S0 run log after the batch (protocol §9.1)"}))
    return {"word": word, "K1": k1, "word_sha256": word_sha, "png": str(png)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(dcommon.REPO_ROOT))
    ap.add_argument("--word-out", help="private file (outside the repository) to save the code word to")
    ap.add_argument("--overwrite", action="store_true")
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    res = prepare(a.root, overwrite=a.overwrite)
    if a.word_out:
        out = Path(a.word_out).resolve()
        if Path(a.root).resolve() in out.parents:
            print("refusing --word-out inside the repository", file=sys.stderr)
            return 2
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(res, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"K1 {res['K1']}; word sha256 {res['word_sha256']}; word: {res['word']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
