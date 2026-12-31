#!/usr/bin/env python3
"""Paint the original Midnight Fuse neon rooftop stage background with Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import random

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "mods/midnight-fuse/images/stages/neon-rooftop.png"
W, H = 1920, 1200
random.seed(21)


def main():
    img = Image.new("RGBA", (W, H))
    top, bottom = (12, 8, 25), (43, 18, 62)
    # Paste one solid scanline per row instead of assigning 2.3 million pixels in Python.
    for y in range(H):
        t = y / (H - 1)
        color = tuple(round(top[i] * (1-t) + bottom[i] * t) for i in range(3)) + (255,)
        img.paste(Image.new("RGBA", (W, 1), color), (0, y))

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((1180, 80, 1830, 730), fill=(150, 48, 225, 58))
    gd.ellipse((80, 300, 820, 900), fill=(255, 55, 155, 32))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(105)))
    d = ImageDraw.Draw(img, "RGBA")

    # Star field and tiny signal lights.
    for _ in range(150):
        x, y = random.randrange(W), random.randrange(30, 650)
        r = random.choice((1, 1, 2, 3))
        d.ellipse((x-r, y-r, x+r, y+r), fill=(225, 204, 255, random.randrange(65, 175)))
    for x, y, r in ((260, 180, 34), (1510, 250, 22), (1030, 95, 14), (780, 340, 9)):
        d.line((x-r*2, y, x+r*2, y), fill=(205, 143, 255, 90), width=2)
        d.line((x, y-r*2, x, y+r*2), fill=(205, 143, 255, 90), width=2)
        d.ellipse((x-r//3, y-r//3, x+r//3, y+r//3), fill=(255, 230, 255, 220))

    # Eclipsed violet moon and warm rim.
    d.ellipse((1320, 95, 1770, 545), fill=(44, 25, 72, 245), outline=(245, 184, 75, 190), width=5)
    d.arc((1340, 115, 1750, 525), 205, 330, fill=(255, 79, 163, 210), width=9)
    d.ellipse((1400, 170, 1690, 460), outline=(166, 77, 255, 95), width=3)

    # Layered city skyline with lit windows.
    skyline = [
        (-30, 650, 170, 340), (145, 610, 340, 380), (310, 690, 500, 300),
        (475, 565, 650, 425), (620, 640, 790, 350), (760, 585, 930, 405),
        (900, 655, 1080, 335), (1040, 560, 1235, 430), (1195, 635, 1380, 355),
        (1350, 600, 1530, 390), (1500, 660, 1690, 330), (1660, 585, 1870, 405),
        (1830, 650, 1970, 340)
    ]
    for i, (x1, y1, x2, height) in enumerate(skyline):
        roof = y1 - height
        fill = (20 + i % 3 * 3, 13 + i % 2 * 4, 37 + i % 4 * 5, 255)
        d.rectangle((x1, roof, x2, y1), fill=fill, outline=(100, 54, 145, 155), width=3)
        d.line((x1+8, roof+8, x2-8, roof+8), fill=(166, 77, 255, 180), width=4)
        for wx in range(int(x1+18), int(x2-12), 28):
            for wy in range(int(roof+28), int(y1-18), 34):
                if random.random() > 0.43:
                    col = random.choice(((255, 184, 75, 145), (255, 79, 163, 150), (166, 77, 255, 155)))
                    d.rectangle((wx, wy, wx+7, wy+12), fill=col)

    # Antennae, cables and the skyline horizon.
    d.line((280, 310, 280, 490), fill=(255, 79, 163, 200), width=5)
    d.ellipse((266, 292, 294, 320), fill=(255, 79, 163, 230))
    d.line((1110, 210, 1110, 500), fill=(166, 77, 255, 190), width=4)
    d.ellipse((1097, 195, 1123, 221), fill=(245, 184, 75, 230))
    d.line((0, 700, W, 700), fill=(245, 184, 75, 125), width=3)

    # Rooftop deck with glowing edge and perspective grid.
    d.polygon(((0, 770), (1920, 770), (1920, 1200), (0, 1200)), fill=(10, 8, 19, 255))
    d.line((0, 770, 1920, 770), fill=(166, 77, 255, 240), width=9)
    d.line((0, 786, 1920, 786), fill=(255, 79, 163, 105), width=2)
    for x in range(-1200, 3200, 180):
        d.line((960, 770, x, 1200), fill=(111, 58, 158, 95), width=2)
    for y in (850, 940, 1060, 1180):
        d.line((0, y, W, y), fill=(111, 58, 158, 75), width=2)
    for x in range(70, W, 180):
        d.rounded_rectangle((x, 792, x+42, 801), radius=4, fill=(245, 184, 75, 210))
    d.line((90, 1120, 520, 1120), fill=(255, 79, 163, 170), width=5)
    d.line((1400, 1120, 1830, 1120), fill=(166, 77, 255, 180), width=5)

    bloom = img.filter(ImageFilter.GaussianBlur(12))
    img = Image.blend(img, bloom, 0.18)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, optimize=True)
    print(f"Generated stage background: {OUT} ({W}x{H})")


if __name__ == "__main__":
    main()
