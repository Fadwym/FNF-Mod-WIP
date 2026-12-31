#!/usr/bin/env python3
"""Build first-pass Midnight Fuse character atlases from the approved original reference."""
from pathlib import Path
from PIL import Image, ImageDraw
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "assets/characters/character-reference.png"
OUT = ROOT / "mods/midnight-fuse/images/characters"

def extract_character(source, box, name):
    # Remove only the connected near-white canvas, preserving white details inside the art.
    art = source.copy().convert("RGBA")
    ImageDraw.floodfill(art, (0, 0), (255, 255, 255, 0), thresh=28)
    art = art.crop(box)
    alpha = art.getchannel("A")
    bounds = alpha.getbbox()
    if not bounds:
        raise RuntimeError(f"No character pixels found for {name}")
    art = art.crop(bounds)

    frame_w, frame_h = 512, 640
    art.thumbnail((488, 602), Image.Resampling.LANCZOS)
    frame = Image.new("RGBA", (frame_w, frame_h), (0, 0, 0, 0))
    frame.alpha_composite(art, ((frame_w-art.width)//2, frame_h-art.height-12))

    # Two subtle idle positions plus four directional placeholders using the same approved pose.
    # These are intentionally placeholders; they preserve the design until dedicated pose art exists.
    frames = []
    idle_a = frame.copy()
    idle_b = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    idle_b.alpha_composite(frame, (0, -5))
    frames.extend([("idle0000", idle_a), ("idle0001", idle_b)])
    for anim in ("singLEFT", "singDOWN", "singUP", "singRIGHT"):
        frames.append((anim + "0000", frame.copy()))

    atlas = Image.new("RGBA", (frame_w, frame_h * len(frames)), (0, 0, 0, 0))
    root = ET.Element("TextureAtlas", imagePath=f"{name}.png")
    for index, (frame_name, image) in enumerate(frames):
        y = index * frame_h
        atlas.alpha_composite(image, (0, y))
        ET.SubElement(root, "SubTexture", {
            "name": frame_name, "x": "0", "y": str(y),
            "width": str(frame_w), "height": str(frame_h)
        })
    OUT.mkdir(parents=True, exist_ok=True)
    atlas.save(OUT / f"{name}.png", optimize=True)
    ET.ElementTree(root).write(OUT / f"{name}.xml", encoding="utf-8", xml_declaration=True)
    print(f"Generated {name}: {len(frames)} atlas frames from approved reference art")

def main():
    source = Image.open(SOURCE).convert("RGBA")
    if source.size != (1536, 1024):
        print(f"Reference image dimensions: {source.size}")
    extract_character(source, (40, 0, 770, 1024), "nova")
    extract_character(source, (740, 0, 1490, 1024), "fizzgig")

if __name__ == "__main__":
    main()
