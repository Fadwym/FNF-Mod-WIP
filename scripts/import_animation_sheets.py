#!/usr/bin/env python3
"""Import approved drawn sheets and use a single stable pose where art is missing.

Missing directions deliberately repeat one centered idle frame. This avoids
the old mesh-deformed whole-image animation that looked like a glitch.
"""
from pathlib import Path
from PIL import Image, ImageDraw
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
MOD_IMAGES = ROOT / "mods/midnight-fuse/images/characters"
SOURCE = ROOT / "assets/animation-source"
FRAME_W, FRAME_H = 512, 640
COLUMNS, ROWS = 7, 6

SHEETS = {
    "nova": {
        "idle": ("nova/idle_grid_v3.png", 4, 3),
        "singUP": ("nova/singUP.png", 8, 1),
        "singRIGHT": ("nova/singRIGHT.png", 8, 1),
    },
    "fizzgig": {
        "singDOWN": ("fizzgig/singDOWN.png", 4, 3),
        "singUP": ("fizzgig/singUP.png", 8, 1),
        "singRIGHT": ("fizzgig/singRIGHT_v2.png", 8, 1),
    },
}

# Only these drawn sequences are trusted. Everything else uses one static pose.
EXPECTED = {
    "nova": {"idle": 12, "singLEFT": 6, "singDOWN": 6, "singUP": 8, "singRIGHT": 8},
    "fizzgig": {"idle": 8, "singLEFT": 6, "singDOWN": 12, "singUP": 8, "singRIGHT": 8},
}

def transparent_cell(cell):
    cell = cell.convert("RGBA")
    ImageDraw.floodfill(cell, (0, 0), (255, 255, 255, 0), thresh=38)
    alpha = cell.getchannel("A")
    bounds = alpha.getbbox()
    if not bounds:
        raise RuntimeError("An animation cell contains no visible character pixels.")
    return cell.crop(bounds)

def read_sheet(relative_path, cols, rows):
    path = SOURCE / relative_path
    if not path.is_file():
        raise FileNotFoundError(f"Missing animation source sheet: {path}")
    sheet = Image.open(path).convert("RGBA")
    cw, ch = sheet.width // cols, sheet.height // rows
    if cw * cols != sheet.width or ch * rows != sheet.height:
        raise RuntimeError(f"{relative_path} dimensions do not divide into {cols}x{rows} cells: {sheet.size}")
    frames = []
    for row in range(rows):
        for col in range(cols):
            cell = sheet.crop((col*cw, row*ch, (col+1)*cw, (row+1)*ch))
            cell = cell.crop((0, 0, cw, int(ch * 0.86)))
            frames.append(transparent_cell(cell))
    return frames

def fit_sequence(cells):
    max_w = max(im.width for im in cells)
    max_h = max(im.height for im in cells)
    scale = min(488 / max_w, 602 / max_h)
    output = []
    for art in cells:
        size = (max(1, round(art.width * scale)), max(1, round(art.height * scale)))
        art = art.resize(size, Image.Resampling.LANCZOS)
        frame = Image.new("RGBA", (FRAME_W, FRAME_H), (0, 0, 0, 0))
        frame.alpha_composite(art, ((FRAME_W-art.width)//2, FRAME_H-art.height-12))
        output.append(frame)
    return output

def load_fallback_idle(character):
    atlas = Image.open(MOD_IMAGES / f"{character}.png").convert("RGBA")
    root = ET.parse(MOD_IMAGES / f"{character}.xml").getroot()
    node = next((n for n in root.findall("SubTexture")
                 if n.attrib.get("name") == "idle0000"), None)
    if node is None:
        raise RuntimeError(f"{character}: generated base atlas has no idle0000 frame")
    x, y = int(node.attrib["x"]), int(node.attrib["y"])
    w, h = int(node.attrib["width"]), int(node.attrib["height"])
    return atlas.crop((x, y, x+w, y+h))

def build(character):
    static_pose = load_fallback_idle(character)
    sequences = {prefix: [static_pose.copy() for _ in range(count)]
                 for prefix, count in EXPECTED[character].items()}
    for prefix, (relative_path, cols, rows) in SHEETS.get(character, {}).items():
        drawn = fit_sequence(read_sheet(relative_path, cols, rows))
        if len(drawn) != EXPECTED[character][prefix]:
            raise RuntimeError(f"{character} {prefix}: expected {EXPECTED[character][prefix]} drawn frames, got {len(drawn)}")
        sequences[prefix] = drawn

    frames = []
    for prefix, count in EXPECTED[character].items():
        frames.extend((f"{prefix}{i:04d}", frame)
                      for i, frame in enumerate(sequences[prefix]))
    if len(frames) > COLUMNS * ROWS:
        raise RuntimeError(f"{character} needs {len(frames)} frames; atlas capacity is {COLUMNS*ROWS}")

    atlas = Image.new("RGBA", (FRAME_W*COLUMNS, FRAME_H*ROWS), (0, 0, 0, 0))
    root = ET.Element("TextureAtlas", imagePath=f"{character}.png")
    for index, (name, frame) in enumerate(frames):
        x, y = (index % COLUMNS) * FRAME_W, (index // COLUMNS) * FRAME_H
        atlas.alpha_composite(frame, (x, y))
        ET.SubElement(root, "SubTexture", {
            "name": name, "x": str(x), "y": str(y),
            "width": str(FRAME_W), "height": str(FRAME_H)
        })
    atlas.save(MOD_IMAGES / f"{character}.png", optimize=True)
    ET.ElementTree(root).write(MOD_IMAGES / f"{character}.xml",
                               encoding="utf-8", xml_declaration=True)
    print(f"{character}: " + ", ".join(
        f"{prefix}={len(sequences[prefix])}" for prefix in EXPECTED[character]
    ) + " (missing directions use a stable static pose)")

def main():
    for character in ("nova", "fizzgig"):
        build(character)

if __name__ == "__main__":
    main()
