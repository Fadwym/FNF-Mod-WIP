#!/usr/bin/env python3
"""Create one clean base pose per character for the drawn-sheet importer.

This deliberately does not deform or animate the flattened artwork. The next
build step imports real drawn sequences and uses this one frame only as a
stable placeholder for directions that do not yet have supplied artwork.
"""
from pathlib import Path
from PIL import Image, ImageDraw
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "5a820dd2-eb90-4996-b182-971aee1efe38.png"
OUT = ROOT / "mods/midnight-fuse/images/characters"
W, H = 512, 640

def make_pose(source, box, name):
    art = source.crop(box).convert("RGBA")
    ImageDraw.floodfill(art, (0, 0), (255, 255, 255, 0), thresh=28)
    bounds = art.getchannel("A").getbbox()
    if not bounds:
        raise RuntimeError(f"No character pixels found for {name}")
    art = art.crop(bounds)
    art.thumbnail((488, 602), Image.Resampling.LANCZOS)
    frame = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    frame.alpha_composite(art, ((W-art.width)//2, H-art.height-12))
    return frame

def build(source, box, name):
    frame = make_pose(source, box, name)
    OUT.mkdir(parents=True, exist_ok=True)
    frame.save(OUT / f"{name}.png", optimize=True)
    root = ET.Element("TextureAtlas", imagePath=f"{name}.png")
    ET.SubElement(root, "SubTexture", {
        "name": "idle0000", "x": "0", "y": "0",
        "width": str(W), "height": str(H)
    })
    ET.ElementTree(root).write(OUT / f"{name}.xml",
                               encoding="utf-8", xml_declaration=True)
    print(f"Generated {name}: one stable base pose; no mesh deformation")

def main():
    source = Image.open(SOURCE).convert("RGBA")
    if source.size != (1536, 1024):
        raise RuntimeError(f"Expected 1536x1024 reference sheet, got {source.size}")
    build(source, (40, 0, 780, 1024), "nova")
    build(source, (750, 0, 1490, 1024), "fizzgig")

if __name__ == "__main__":
    main()
