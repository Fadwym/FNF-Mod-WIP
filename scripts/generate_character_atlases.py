#!/usr/bin/env python3
"""Generate multi-frame Sparrow atlases from the approved single-image character sheet.

Frames use spatial mesh deformation, not whole-image bouncing. This is a
procedural prototype: layered hand-drawn poses are still the final-art target.
"""
from pathlib import Path
from PIL import Image, ImageDraw
import xml.etree.ElementTree as ET
import math

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "5a820dd2-eb90-4996-b182-971aee1efe38.png"
OUT = ROOT / "mods/midnight-fuse/images/characters"
W, H = 512, 640
ATLAS_COLUMNS, ATLAS_ROWS = 4, 8
GX, GY = 8, 10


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
    frame = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    frame.alpha_composite(art, ((W-art.width)//2, H-art.height-12))
    return frame


def deform(base, direction=0.0, phase=0.0, energy=0.0, breath=0.0):
    mesh = []
    for gy in range(GY):
        y0, y1 = round(gy*H/GY), round((gy+1)*H/GY)
        for gx in range(GX):
            x0, x1 = round(gx*W/GX), round((gx+1)*W/GX)
            quad = []
            for x, y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1)):
                yn = y/H
                envelope = math.sin(math.pi*yn)**0.8
                sway = math.sin(phase + yn*2.8)*energy
                dx = direction*envelope*15 + sway*envelope*8
                dx += direction*max(0.0, yn-0.48)*8
                dy = -breath*math.sin(math.pi*min(1.0, yn*1.35))*4
                quad.extend((max(0,min(W,x-dx)), max(0,min(H,y-dy))))
            mesh.append(((x0,y0,x1,y1), tuple(quad)))
    return base.transform(base.size, Image.Transform.MESH, mesh,
                          resample=Image.Resampling.BICUBIC)


def make_frames(base, prefix):
    result = []
    if prefix == "idle":
        for i in range(8):
            phase = 2*math.pi*i/8
            result.append((f"idle{i:04d}", deform(
                base, direction=math.sin(phase)*0.18,
                phase=phase, energy=0.18, breath=math.sin(phase))))
        return result

    direction = {"singLEFT":-1.0, "singDOWN":0.0,
                 "singUP":0.0, "singRIGHT":1.0}[prefix]
    for i, amount in enumerate((0.18, 0.48, 0.78, 0.78, 0.48, 0.18)):
        pose_direction = direction*amount
        if prefix == "singDOWN":
            pose_direction = -0.55*amount
        elif prefix == "singUP":
            pose_direction = 0.65*amount
        result.append((f"{prefix}{i:04d}", deform(
            base, direction=pose_direction, phase=i/5*math.pi,
            energy=0.32*amount, breath=0.5 if i in (2,3) else 0.0)))
    return result


def build_atlas(source, box, name):
    base = fit_character(source, box, name)
    frames = make_frames(base, "idle")
    for prefix in ("singLEFT", "singDOWN", "singUP", "singRIGHT"):
        frames.extend(make_frames(base, prefix))
    if len(frames) > ATLAS_COLUMNS * ATLAS_ROWS:
        raise RuntimeError(f"{name} has too many frames for the atlas grid")
    # Compact grid avoids a 20,480px vertical texture on mobile GPUs.
    atlas = Image.new("RGBA", (W*ATLAS_COLUMNS, H*ATLAS_ROWS), (0,0,0,0))
    root = ET.Element("TextureAtlas", imagePath=f"{name}.png")
    for i, (frame_name, image) in enumerate(frames):
        x = (i % ATLAS_COLUMNS) * W
        y = (i // ATLAS_COLUMNS) * H
        atlas.alpha_composite(image, (x,y))
        ET.SubElement(root, "SubTexture", {
            "name":frame_name, "x":str(x), "y":str(y),
            "width":str(W), "height":str(H)})
    OUT.mkdir(parents=True, exist_ok=True)
    atlas.save(OUT/f"{name}.png", optimize=True)
    ET.ElementTree(root).write(OUT/f"{name}.xml",
                               encoding="utf-8", xml_declaration=True)
    print(f"Generated {name}: {len(frames)} frames (8 idle + 6 per direction)")


def main():
    source = Image.open(SOURCE).convert("RGBA")
    if source.size != (1536,1024):
        raise RuntimeError(f"Expected 1536x1024 reference sheet, got {source.size}")
    build_atlas(source, (40,0,780,1024), "nova")
    build_atlas(source, (750,0,1490,1024), "fizzgig")


if __name__ == "__main__":
    main()
