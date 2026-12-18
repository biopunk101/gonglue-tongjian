#!/usr/bin/env python3
"""Draw numbered, color-coded circles on a base map.

Usage: mark_map.py <base.jpg> <markers.csv> <out.jpg> [--cover x,y;x,y]
markers.csv columns: no,x,y,type   (type: item|event|facility|npc|later)
--cover: centers of original markers to hide under a dark patch.
"""
import csv
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

COLORS = {
    "item": (232, 180, 40),      # gold
    "event": (214, 48, 49),      # red
    "facility": (41, 128, 230),  # blue
    "npc": (46, 170, 90),        # green
    "later": (150, 150, 150),    # grey (dashed ring)
}
R = 17
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def hide_marker(im, x, y, h=14, ring=6):
    """Fill an original square marker with the average color of a ring around it, then soften."""
    px = im.load()
    W, H = im.size
    acc, n = [0, 0, 0], 0
    for yy in range(y - h - ring, y + h + ring + 1):
        for xx in range(x - h - ring, x + h + ring + 1):
            if 0 <= xx < W and 0 <= yy < H and (abs(xx - x) > h or abs(yy - y) > h):
                c = px[xx, yy]
                acc = [a + b for a, b in zip(acc, c)]
                n += 1
    avg = tuple(a // n for a in acc)
    ImageDraw.Draw(im).rectangle([x - h, y - h, x + h, y + h], fill=avg)
    box = (x - h - ring, y - h - ring, x + h + ring, y + h + ring)
    im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(4)), box[:2])


def main():
    base, markers, out = sys.argv[1:4]
    covers = []
    hs = None
    if "--hide" in sys.argv:
        hs = int(sys.argv[sys.argv.index("--hide") + 1])
    if len(sys.argv) > 5 and sys.argv[4] == "--cover":
        covers = [tuple(map(int, p.split(","))) for p in sys.argv[5].split(";") if p]
    im = Image.open(base).convert("RGB")
    d = ImageDraw.Draw(im)
    k = max(1.0, im.size[0] / 1100)
    r = int(R * k)
    font = ImageFont.truetype(FONT, int(18 * k))
    for x, y in covers:
        hide_marker(im, x, y, h=hs or int(14 * max(1.0, im.size[0] / 1100)))
    d = ImageDraw.Draw(im)
    with open(markers, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            x, y = int(row["x"]), int(row["y"])
            col = COLORS[row["type"]]
            box = [x - r, y - r, x + r, y + r]
            d.ellipse([b + (2 if i < 2 else 2) for i, b in enumerate(box)], fill=(0, 0, 0))  # shadow
            if row["type"] == "later":
                d.ellipse(box, fill=(60, 60, 60), outline=col, width=3)
            else:
                d.ellipse(box, fill=col, outline=(255, 255, 255), width=3)
            txt = row["no"]
            w = d.textlength(txt, font=font)
            d.text((x - w / 2, y - 11 * k), txt, font=font, fill=(255, 255, 255),
                   stroke_width=2, stroke_fill=(0, 0, 0))
    im.save(out, quality=80)


if __name__ == "__main__":
    main()
