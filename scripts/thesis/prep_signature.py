"""Prepare the author's scanned handwritten signature for the thesis (decision D32).

Crops the scan to the ink, drops faint scanner noise and keeps the background transparent
(a white, opaque scan is made transparent), so that the class macro \\kdpusignature can lay
the signature over the «(підпис)» line on p. 2 and in the AI-use declaration.

    python scripts/thesis/prep_signature.py            # signature.png -> my_thesis/figures/signature/signature.png
    python scripts/thesis/prep_signature.py --check    # exit 1 if the output is missing or out of date
"""
import argparse
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "signature.png"
OUT = ROOT / "my_thesis" / "figures" / "signature" / "signature.png"


def _with_alpha(im):
    """RGBA image whose alpha marks the ink: kept from a transparent scan, else taken from darkness."""
    rgba = im.convert("RGBA")
    if rgba.getchannel("A").getextrema()[0] < 255:
        return rgba
    alpha = rgba.convert("L").point(lambda v: 255 - v)
    rgba.putalpha(alpha)
    return rgba


def prepare(im, pad=8, threshold=16):
    """Crop to the ink (alpha >= threshold) plus `pad` transparent pixels; fainter pixels become transparent."""
    rgba = _with_alpha(im)
    alpha = rgba.getchannel("A").point(lambda v: v if v >= threshold else 0)
    rgba.putalpha(alpha)
    box = alpha.getbbox()
    if box is None:
        raise ValueError("no ink found in the signature image")
    ink = rgba.crop(box)
    out = Image.new("RGBA", (ink.width + 2 * pad, ink.height + 2 * pad), (0, 0, 0, 0))
    out.paste(ink, (pad, pad))
    return out


def _same(a, b):
    return a.size == b.size and a.convert("RGBA").tobytes() == b.convert("RGBA").tobytes()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--src", type=Path, default=SRC)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--check", action="store_true", help="only compare with the existing output")
    args = ap.parse_args(argv)
    with Image.open(args.src) as src:
        img = prepare(src)
    if args.check:
        if not args.out.exists():
            print(f"missing: {args.out}")
            return 1
        with Image.open(args.out) as cur:
            ok = _same(img, cur)
        print("up to date" if ok else f"out of date: {args.out}")
        return 0 if ok else 1
    args.out.parent.mkdir(parents=True, exist_ok=True)
    img.save(args.out, optimize=True)
    print(f"{args.out} {img.width}x{img.height}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
