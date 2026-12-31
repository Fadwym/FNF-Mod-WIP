#!/usr/bin/env python3
"""Generate V-Slice health-icon atlases from the approved character artwork."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "5a820dd2-eb90-4996-b182-971aee1efe38.png"
OUT = ROOT / "mods/midnight-fuse/images/icons"
SIZE = 150

# Head-and-hair crops from the approved 1536x1024 two-character reference.
# Two identical states are supplied until dedicated losing expressions are drawn.
CROPS = {
    "nova": (115, 35, 665, 585),
    "fizzgig": (835, 25, 1405, 585),
}

def remove_white(image):
    image = image.convert("RGBA")
    ImageDraw.floodfill(image, (0, 0), (255, 255, 255, 0), thresh=32)
    return image

def main():
    if not SOURCE.is_file():
        raise FileNotFoundError(f"Missing approved source artwork: {SOURCE}")
    source = Image.open(SOURCE).convert("RGBA")
    if source.size != (1536, 1024):
        raise RuntimeError(f"Expected approved 1536x1024 artwork, got {source.size}")
    OUT.mkdir(parents=True, exist_ok=True)
    for name, bounds in CROPS.items():
        head = remove_white(source.crop(bounds))
        alpha = head.getchannel("A")
        bbox = alpha.getbbox()
        if not bbox:
            raise RuntimeError(f"No visible artwork found for {name} icon")
        head = head.crop(bbox)
        icon = ImageOps.fit(head, (SIZE, SIZE), method=Image.Resampling.LANCZOS,
                            centering=(0.5, 0.42))
        atlas = Image.new("RGBA", (SIZE * 2, SIZE), (0, 0, 0, 0))
        atlas.alpha_composite(icon, (0, 0))
        atlas.alpha_composite(icon, (SIZE, 0))
        atlas.save(OUT / f"icon-{name}.png", optimize=True)
        print(f"Generated {name} health icon: 300x150 (normal + temporary duplicate state)")

if __name__ == "__main__":
    main()
