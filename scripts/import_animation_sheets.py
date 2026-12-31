#!/usr/bin/env python3
"""Replace available placeholder animations with the supplied drawn frame sheets.

Unprovided directions keep the existing generated fallback frames. Source sheets
are preserved unchanged under assets/animation-source/.
"""
from pathlib import Path
from PIL import Image, ImageDraw
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
MOD_IMAGES = ROOT / "mods/midnight-fuse/images/characters"
SOURCE = ROOT / "assets/animation-source"
FRAME_W, FRAME_H = 512, 640
COLUMNS, ROWS = 7, 6  # 42 frames; both atlases remain below 4096px per side.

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


def transparent_cell(cell):
    cell = cell.convert("RGBA")
    # Remove only the connected near-white sheet background.
    for point in ((0, 0), (cell.width - 1, 0), (0, cell.height - 1)):
        try:
            ImageDraw.floodfill(cell, point, (255, 255, 255, 0), thresh=38)
        except Exception:
            pass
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
            # The source sheets place frame numbers below the artwork.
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


def load_fallbacks(character):
    image_path = MOD_IMAGES / f"{character}.png"
    xml_path = MOD_IMAGES / f"{character}.xml"
    atlas = Image.open(image_path).convert("RGBA")
    root = ET.parse(xml_path).getroot()
    result = {}
    for node in root.findall("SubTexture"):
        name = node.attrib["name"]
        x, y = int(node.attrib["x"]), int(node.attrib["y"])
        w, h = int(node.attrib["width"]), int(node.attrib["height"])
        result[name] = atlas.crop((x, y, x+w, y+h))
    return result


def build(character):
    fallback = load_fallbacks(character)
    sequences = {}
    for prefix in ("idle", "singLEFT", "singDOWN", "singUP", "singRIGHT"):
        existing = sorted(
            ((name, frame) for name, frame in fallback.items()
             if name.startswith(prefix)),
            key=lambda item: int(item[0][len(prefix):])
        )
        sequences[prefix] = [frame for _, frame in existing]

    for prefix, (relative_path, cols, rows) in SHEETS.get(character, {}).items():
        sequences[prefix] = fit_sequence(read_sheet(relative_path, cols, rows))

    frames = []
    for prefix in ("idle", "singLEFT", "singDOWN", "singUP", "singRIGHT"):
        sequence = sequences[prefix]
        if not sequence:
            raise RuntimeError(f"{character} has no frames for {prefix}")
        frames.extend((f"{prefix}{i:04d}", frame) for i, frame in enumerate(sequence))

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
    ET.ElementTree(root).write(
        MOD_IMAGES / f"{character}.xml",
        encoding="utf-8", xml_declaration=True
    )
    print(f"{character}: " + ", ".join(
        f"{prefix}={len(sequences[prefix])}" for prefix in sequences
    ) + f" ({len(frames)} frames, atlas {atlas.width}x{atlas.height})")


def main():
    for character in ("nova", "fizzgig"):
        build(character)


if __name__ == "__main__":
    main()
