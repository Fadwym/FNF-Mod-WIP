#!/usr/bin/env python3
"""Generate animated Sparrow atlases for Midnight Fuse from the approved character sheet.

The motion frames are procedural animation passes over the approved art. They preserve
the source designs; dedicated drawn singing poses can replace these passes later.
"""
from pathlib import Path
from PIL import Image, ImageDraw
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "assets/characters/character-reference.png"
OUT = ROOT / "mods/midnight-fuse/images/characters"
FRAME_W, FRAME_H = 512, 640


def remove_canvas(source):
    art = source.copy().convert("RGBA")
    ImageDraw.floodfill(art, (0, 0), (255, 255, 255, 0), thresh=28)
    return art


def fit_character(source, box, name):
    art = remove_canvas(source).crop(box)
    bounds = art.getchannel("A").getbbox()
    if not bounds:
        raise RuntimeError(f"No character pixels found for {name}")
    art = art.crop(bounds)
    art.thumbnail((488, 602), Image.Resampling.LANCZOS)
    frame = Image.new("RGBA", (FRAME_W, FRAME_H), (0, 0, 0, 0))
    frame.alpha_composite(art, ((FRAME_W-art.width)//2, FRAME_H-art.height-12))
    return frame


def motion_frame(base, angle=0, dx=0, dy=0, sx=1.0, sy=1.0):
    # Transform around a stable foot pivot so the character does not slide in the atlas.
    scaled = base.resize((max(1, round(FRAME_W*sx)), max(1, round(FRAME_H*sy))),
                         Image.Resampling.BICUBIC)
    canvas = Image.new("RGBA", base.size, (0, 0, 0, 0))
    canvas.alpha_composite(scaled, ((FRAME_W-scaled.width)//2, FRAME_H-scaled.height))
    rotated = canvas.rotate(angle, resample=Image.Resampling.BICUBIC,
                            center=(FRAME_W//2, FRAME_H-12), expand=False)
    result = Image.new("RGBA", base.size, (0, 0, 0, 0))
    result.alpha_composite(rotated, (dx, dy))
    return result


def build_atlas(source, box, name):
    base = fit_character(source, box, name)
    frames = [
        ("idle0000", motion_frame(base, angle=-1.0, dy=-1)),
        ("idle0001", motion_frame(base, angle=0.0, dy=-5, sy=1.008)),
        ("idle0002", motion_frame(base, angle=1.0, dy=-2)),
        ("idle0003", motion_frame(base, angle=0.0, dy=0, sy=0.995)),
    ]

    # Directional accents are animated transforms of the approved pose, not claims
    # that the final hand-drawn directional poses are complete.
    singing = {
        "singLEFT":  [(-4.0, -5, -1, 1.00, 1.00), (-2.0, -2, -3, 1.01, 0.995)],
        "singDOWN": [(0.0, 0, 3, 1.015, 0.975), (0.0, 0, 1, 1.00, 0.985)],
        "singUP":   [(0.0, 0, -7, 0.99, 1.025), (0.0, 0, -4, 1.00, 1.015)],
        "singRIGHT":[(4.0, 5, -1, 1.00, 1.00), (2.0, 2, -3, 1.01, 0.995)],
    }
    for prefix, variants in singing.items():
        for index, (angle, dx, dy, sx, sy) in enumerate(variants):
            frames.append((f"{prefix}{index:04d}",
                           motion_frame(base, angle, dx, dy, sx, sy)))

    atlas = Image.new("RGBA", (FRAME_W, FRAME_H * len(frames)), (0, 0, 0, 0))
    root = ET.Element("TextureAtlas", imagePath=f"{name}.png")
    for index, (frame_name, image) in enumerate(frames):
        y = index * FRAME_H
        atlas.alpha_composite(image, (0, y))
        ET.SubElement(root, "SubTexture", {
            "name": frame_name, "x": "0", "y": str(y),
            "width": str(FRAME_W), "height": str(FRAME_H)
        })
    OUT.mkdir(parents=True, exist_ok=True)
    atlas.save(OUT / f"{name}.png", optimize=True)
    ET.ElementTree(root).write(OUT / f"{name}.xml", encoding="utf-8", xml_declaration=True)
    print(f"Generated {name}: {len(frames)} animated frames (4 idle + 2 per singing direction)")


def main():
    source = Image.open(SOURCE).convert("RGBA")
    if source.size != (1536, 1024):
        raise RuntimeError(f"Expected 1536x1024 reference sheet, got {source.size}")
    build_atlas(source, (40, 0, 770, 1024), "nova")
    build_atlas(source, (740, 0, 1490, 1024), "fizzgig")


if __name__ == "__main__":
    main()
