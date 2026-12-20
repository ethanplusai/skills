#!/usr/bin/env -S uv run --quiet
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow>=10.1,<13"]
# ///
"""Compare storyboard frames with matching Blender renders on a PNG review sheet."""

import argparse
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

WIDTH, HEIGHT, PAD, HEADER = 640, 360, 16, 42


def region(value):
    try:
        x, y, w, h = map(float, value.split(","))
    except ValueError:
        raise argparse.ArgumentTypeError("expected four numbers x,y,w,h") from None
    if not (0 <= x < 1 and 0 <= y < 1 and w > 0 and h > 0 and x + w <= 1 and y + h <= 1):
        raise argparse.ArgumentTypeError("crop must have positive area within the unit square")
    return x, y, x + w, y + h


def panel(sheet, image, col, top):
    left = PAD + col * (WIDTH + PAD)
    sheet.paste("#090a0b", (left, top, left + WIDTH, top + HEIGHT))
    scale = min(WIDTH / image.width, HEIGHT / image.height)
    size = tuple(max(1, round(n * scale)) for n in image.size)
    fitted = image.resize(size, Image.Resampling.LANCZOS)
    origin = left + (WIDTH - fitted.width) // 2, top + (HEIGHT - fitted.height) // 2
    sheet.paste(fitted, origin, fitted.getchannel("A"))


def proof_sheet(pairs, crop):
    titles = ["Storyboard", "Blender render"]
    if crop:
        titles += ["Storyboard detail", "Render detail"]
    pitch = HEADER + HEIGHT + PAD
    size = PAD + len(titles) * (WIDTH + PAD), HEADER + len(pairs) * pitch
    sheet = Image.new("RGB", size, "#16181b")
    draw = ImageDraw.Draw(sheet)
    for i, title in enumerate(titles):
        draw.text((PAD + i * (WIDTH + PAD), PAD), title, "#afbbc5", font_size=17)
    for row, (label, target, actual) in enumerate(pairs):
        top = 2 * HEADER + row * pitch
        draw.text((PAD, top - 32), label, "#f6f6f6", font_size=20)
        for col, path in enumerate([target, actual]):
            with Image.open(path) as source:
                image = ImageOps.exif_transpose(source).convert("RGBA")
            panel(sheet, image, col, top)
            if crop:
                x, y, right, bottom = crop
                box = (math.floor(x * image.width), math.floor(y * image.height),
                       math.ceil(right * image.width), math.ceil(bottom * image.height))
                panel(sheet, image.crop(box), col + 2, top)
    return sheet


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pair", action="append", nargs=3, required=True,
                        metavar=("LABEL", "TARGET", "ACTUAL"), help="repeat for each row")
    parser.add_argument("--crop", type=region, metavar="X,Y,W,H",
                        help="add matching detail views, measured from top left in fractions of each image")
    parser.add_argument("--out", type=Path, required=True, help="new PNG file")
    args = parser.parse_args()
    if args.out.suffix.lower() != ".png":
        parser.error("--out must end in .png")
    if args.out.exists():
        parser.error(f"refusing to overwrite {args.out}")
    if any(not label.strip() or len(label.splitlines()) != 1 for label, _, _ in args.pair):
        parser.error("each pair needs a nonempty, single-line label")
    try:
        sheet = proof_sheet(args.pair, args.crop)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("xb") as out:
            sheet.save(out, format="PNG")
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        parser.error(str(exc))
    print(args.out)


if __name__ == "__main__":
    main()
