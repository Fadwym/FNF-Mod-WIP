#!/usr/bin/env python3
"""Build first-pass transparent Sparrow atlases from the approved character sheet.

This is deliberately a one-pose prototype. The generated animation prefixes let
V-Slice load the characters during chart playtesting, but all directions currently
reuse the supplied reference pose until proper frame art is authored.
"""
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, ElementTree
from PIL import Image, ImageDraw
import sys

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "5a820dd2-eb90-4996-b182-971aee1efe38.png"
OUT = ROOT / "mods" / "midnight-fuse" / "images" / "characters"

# The approved 1536x1024 reference has Nova on the left and Fizzgig on the right.
REGIONS = {
    "nova": (40, 0, 790, 1024),
    "fizzgig": (740, 0, 1496, 1024),
}
ANIMATIONS = ("idle", "singLEFT", "singDOWN", "singUP", "singRIGHT")


def remove_connected_white(image: Image.Image) -> Image.Image:
    """Remove only near-white background connected to the crop's outer edge."""
    rgba = image.convert("RGBA")
    draw = ImageDraw.Draw(rgba)
    # Four corners cover crops where a foreground detail touches one edge.
    for point in ((0, 0), (rgba.width - 1, 0), (0, rgba.height - 1),
                  (rgba.width - 1, rgba.height - 1)):
        px = rgba.getpixel(point)
        if px[3] and min(px[:3]) >= 238 and max(px[:3]) - min(px[:3]) <= 28:
            ImageDraw.floodfill(rgba, point, (255, 255, 255, 0), thresh=28)
    return rgba


def write_atlas(character: str, bounds: tuple[int, int, int, int]) -> None:
    sheet = Image.open(SOURCE).convert("RGB")
    if sheet.size != (1536, 1024):
        raise ValueError(f"Expected 1536x1024 reference, found {sheet.size}")
    cutout = remove_connected_white(sheet.crop(bounds))
    alpha = cutout.getchannel("A")
    bbox = alpha.getbbox()
    if bbox is None:
        raise ValueError(f"No character pixels remained for {character}")

    # Keep a small transparent safety margin so antialiased edges are not clipped.
    left, top, right, bottom = bbox
    pad = 12
    left, top = max(0, left - pad), max(0, top - pad)
    right, bottom = min(cutout.width, right + pad), min(cutout.height, bottom + pad)
    sprite = cutout.crop((left, top, right, bottom))
    if sprite.width < 100 or sprite.height < 100:
        raise ValueError(f"Unexpectedly small cutout for {character}: {sprite.size}")

    OUT.mkdir(parents=True, exist_ok=True)
    png_path = OUT / f"{character}.png"
    xml_path = OUT / f"{character}.xml"
    sprite.save(png_path, format="PNG", optimize=True)

    atlas = Element("TextureAtlas", {"imagePath": f"{character}.png"})
    for animation in ANIMATIONS:
        SubElement(atlas, "SubTexture", {
            "name": f"{animation}0000",
            "x": "0", "y": "0",
            "width": str(sprite.width), "height": str(sprite.height),
            "frameX": "0", "frameY": "0",
            "frameWidth": str(sprite.width), "frameHeight": str(sprite.height),
        })
    ElementTree(atlas).write(xml_path, encoding="utf-8", xml_declaration=True)
    print(f"Generated {character}: {sprite.width}x{sprite.height} PNG + Sparrow XML")


def main() -> int:
    if not SOURCE.is_file():
        print(f"Missing approved reference image: {SOURCE}", file=sys.stderr)
        return 1
    try:
        for name, bounds in REGIONS.items():
            write_atlas(name, bounds)
    except Exception as exc:
        print(f"Character atlas generation failed: {exc}", file=sys.stderr)
        return 1
    print("Character atlas prototypes generated. Singing directions are static placeholders.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
