#!/usr/bin/env python3
"""Structural and generated-asset checks for the Midnight Fuse V-Slice mod."""
from pathlib import Path
import json
import struct
import sys
import xml.etree.ElementTree as ET
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / "mods" / "midnight-fuse"
ERRORS = []
DIRECTIONS = ("singLEFT", "singDOWN", "singUP", "singRIGHT")


def load_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        ERRORS.append(f"{path.relative_to(ROOT)}: {exc}")
        return None


def check_json_files():
    for base in (ROOT / "data", MOD):
        if not base.exists():
            continue
        for path in sorted(base.rglob("*.json")):
            if load_json(path) is not None:
                print(f"OK JSON: {path.relative_to(ROOT)}")


def check_character_atlas(character, char_data):
    image_path = MOD / f"images/characters/{character}.png"
    xml_path = MOD / f"images/characters/{character}.xml"
    if not image_path.is_file() or image_path.stat().st_size == 0:
        ERRORS.append(f"Missing generated character atlas: {image_path.relative_to(ROOT)}")
        return
    if not xml_path.is_file() or xml_path.stat().st_size == 0:
        ERRORS.append(f"Missing Sparrow XML: {xml_path.relative_to(ROOT)}")
        return

    try:
        with Image.open(image_path) as atlas_image:
            width, height = atlas_image.size
            if atlas_image.mode != "RGBA":
                ERRORS.append(f"{character} atlas must use RGBA transparency, got {atlas_image.mode}.")
        if width != 3584 or height != 3840:
            ERRORS.append(f"{character} atlas must be 3584x3840 (42 slots in a 7x6 grid), got {width}x{height}.")

        root = ET.parse(xml_path).getroot()
        nodes = root.findall("SubTexture")
        actual = {node.attrib.get("name") for node in nodes}
        for node in nodes:
            try:
                x, y = int(node.attrib["x"]), int(node.attrib["y"])
                fw, fh = int(node.attrib["width"]), int(node.attrib["height"])
                if fw != 512 or fh != 640 or x < 0 or y < 0 or x + fw > width or y + fh > height:
                    ERRORS.append(f"{character} frame {node.attrib.get('name')} has invalid bounds.")
            except (KeyError, ValueError):
                ERRORS.append(f"{character} frame {node.attrib.get('name')} has invalid Sparrow coordinates.")
        counts = ({"idle": 12, "singLEFT": 6, "singDOWN": 6, "singUP": 8, "singRIGHT": 8}
                  if character == "nova" else
                  {"idle": 8, "singLEFT": 6, "singDOWN": 12, "singUP": 8, "singRIGHT": 8})
        expected = {f"{prefix}{i:04d}" for prefix, count in counts.items() for i in range(count)}
        if actual != expected:
            missing = sorted(expected - actual)
            extra = sorted(actual - expected)
            ERRORS.append(f"{character} Sparrow atlas frame names mismatch; missing={missing}, extra={extra}.")
        for animation in char_data.get("animations", []):
            prefix = animation.get("prefix")
            if prefix and not any(name and name.startswith(prefix) for name in actual):
                ERRORS.append(f"{character} animation prefix '{prefix}' has no matching Sparrow frames.")
        print(f"OK atlas {character}: {len(actual)} named frames, {width}x{height}" )
    except Exception as exc:
        ERRORS.append(f"Could not validate {character} atlas: {exc}")


def check_song():
    meta_path = MOD / "data/songs/midnight-fuse/midnight-fuse-metadata.json"
    chart_path = MOD / "data/songs/midnight-fuse/midnight-fuse-chart.json"
    level_path = MOD / "data/levels/midnight-fuse.json"
    stage_path = MOD / "data/stages/midnight-fuse-stage.json"
    meta, chart, level, stage = load_json(meta_path), load_json(chart_path), load_json(level_path), load_json(stage_path)
    if not all((meta, chart, level, stage)):
        return

    if meta.get("version") != "2.2.4":
        ERRORS.append("Song metadata version must match V-Slice 2.2.4.")
    if chart.get("version") != "2.0.0":
        ERRORS.append("Song chart version must match V-Slice 2.0.0.")
    if "midnight-fuse" not in level.get("songs", []):
        ERRORS.append("Midnight Fuse level must register the midnight-fuse song.")
    if meta.get("playData", {}).get("stage") != "midnight-fuse-stage":
        ERRORS.append("Midnight Fuse song must reference its custom stage.")
    if stage.get("version") != "1.0.2" or not stage.get("props"):
        ERRORS.append("Midnight Fuse stage must use stage data 1.0.2 and contain props.")
    stage_characters = stage.get("characters", {})
    for role in ("bf", "dad", "gf"):
        if role not in stage_characters:
            ERRORS.append(f"Midnight Fuse stage is missing required V-Slice character role: {role}.")
    if stage_characters.get("gf", {}).get("zIndex", 0) >= min(
            stage_characters.get("bf", {}).get("zIndex", 0),
            stage_characters.get("dad", {}).get("zIndex", 0)):
        ERRORS.append("Girlfriend must render behind Nova and Fizzgig on this stage.")
    stage_props = stage.get("props", [])
    if len(stage_props) != 1 or stage_props[0].get("assetPath") != "stages/neon-rooftop":
        ERRORS.append("Stage must use the generated neon-rooftop background instead of placeholder color bars.")

    for character in ("nova", "fizzgig"):
        char_path = MOD / f"data/characters/{character}.json"
        char_data = load_json(char_path)
        if not char_data:
            continue
        if char_data.get("version") != "1.0.2" or char_data.get("renderType") != "sparrow":
            ERRORS.append(f"{character} must use V-Slice Sparrow character data 1.0.2.")
        if char_data.get("assetPath") != f"characters/{character}":
            ERRORS.append(f"{character} assetPath does not match its generated atlas.")
        animations = char_data.get("animations", [])
        animation_by_name = {a.get("name"): a for a in animations}
        required = {"idle", *DIRECTIONS}
        if not required.issubset(animation_by_name):
            ERRORS.append(f"{character} is missing one or more required animations.")
        for animation in animations:
            name = animation.get("name")
            expected_rate = 10 if name == "idle" else 12
            if animation.get("frameRate") != expected_rate:
                ERRORS.append(f"{character} {name} must use {expected_rate} FPS.")
        check_character_atlas(character, char_data)

    event_times = {}
    for difficulty in ("easy", "normal", "hard"):
        notes = chart.get("notes", {}).get(difficulty)
        if not isinstance(notes, list) or not notes:
            ERRORS.append(f"Missing chart notes for {difficulty}.")
            continue
        previous = -1
        lanes_by_time = {}
        for note in notes:
            if not isinstance(note.get("t"), (int, float)) or note["t"] < previous:
                ERRORS.append(f"{difficulty} notes must have sorted numeric timestamps.")
                break
            previous = note["t"]
            if note.get("d") not in range(8):
                ERRORS.append(f"{difficulty} note lane must be between 0 and 7.")
                break
            if note.get("l", 0) < 0:
                ERRORS.append(f"{difficulty} hold length cannot be negative.")
                break
            lanes_by_time.setdefault(note["t"], set()).add(note["d"])
        event_times[difficulty] = set(lanes_by_time)
        for timestamp, lanes in lanes_by_time.items():
            if len(lanes) != 2 or not any(lane < 4 for lane in lanes) or not any(lane >= 4 for lane in lanes):
                ERRORS.append(f"{difficulty} event at {timestamp}ms is not synchronized across Nova and Fizzgig.")
                break
        print(f"OK chart {difficulty}: {len(notes)} notes")
    if all(name in event_times for name in ("easy", "normal", "hard")):
        if not event_times["easy"].issubset(event_times["normal"]):
            ERRORS.append("Normal chart must retain every Easy timing.")
        if not event_times["normal"].issubset(event_times["hard"]):
            ERRORS.append("Hard chart must retain every Normal timing.")

    # Validate every additional song registered by this level (charts are
    # generated earlier in the workflow, before this structural check).
    for song_id in level.get("songs", []):
        if song_id == "midnight-fuse":
            continue
        extra_dir = MOD / "data/songs" / song_id
        extra_meta = load_json(extra_dir / f"{song_id}-metadata.json")
        extra_chart = load_json(extra_dir / f"{song_id}-chart.json")
        if not extra_meta or not extra_chart:
            ERRORS.append(f"Registered song '{song_id}' is missing metadata or chart data.")
            continue
        if extra_meta.get("version") != "2.2.4" or extra_chart.get("version") != "2.0.0":
            ERRORS.append(f"Registered song '{song_id}' has incompatible V-Slice data versions.")
        if extra_meta.get("playData", {}).get("stage") != "midnight-fuse-stage":
            ERRORS.append(f"Registered song '{song_id}' must use the Midnight Fuse stage.")
        extra_times = {}
        for difficulty in ("easy", "normal", "hard"):
            notes = extra_chart.get("notes", {}).get(difficulty)
            if not isinstance(notes, list) or not notes:
                ERRORS.append(f"Registered song '{song_id}' is missing {difficulty} notes.")
                continue
            grouped = {}
            previous = -1
            for note in notes:
                if not isinstance(note.get("t"), (int, float)) or note["t"] < previous:
                    ERRORS.append(f"{song_id} {difficulty} timestamps are not sorted.")
                    break
                previous = note["t"]
                lane = note.get("d")
                if lane not in range(8):
                    ERRORS.append(f"{song_id} {difficulty} has an invalid lane.")
                    break
                grouped.setdefault(note["t"], set()).add(lane)
            extra_times[difficulty] = set(grouped)
            if any(len(lanes) != 2 or not any(x < 4 for x in lanes) or not any(x >= 4 for x in lanes)
                   for lanes in grouped.values()):
                ERRORS.append(f"{song_id} {difficulty} is not synchronized across Nova and Fizzgig.")
            print(f"OK chart {song_id}/{difficulty}: {len(notes)} notes")
        if all(name in extra_times for name in ("easy", "normal", "hard")):
            if not extra_times["easy"].issubset(extra_times["normal"]):
                ERRORS.append(f"{song_id} Normal must retain every Easy timing.")
            if not extra_times["normal"].issubset(extra_times["hard"]):
                ERRORS.append(f"{song_id} Hard must retain every Normal timing.")


def main():
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "assets").mkdir(exist_ok=True)
    check_json_files()
    check_song()
    required_files = (
        ROOT / "README.md",
        ROOT / ".github/workflows/build.yml",
        ROOT / "scripts/generate_instrumental.py",
        ROOT / "scripts/generate_vocals.py",
        ROOT / "scripts/generate_character_atlases.py",
        ROOT / "scripts/generate_health_icons.py",
        ROOT / "5a820dd2-eb90-4996-b182-971aee1efe38.png",
        MOD / "data/characters/nova.json",
        MOD / "data/characters/fizzgig.json",
    )
    for path in required_files:
        if not path.is_file():
            ERRORS.append(f"Missing required file: {path.relative_to(ROOT)}")
    if ERRORS:
        print("\\n".join(f"ERROR: {e}" for e in ERRORS), file=sys.stderr)
        return 1
    print("Midnight Fuse structural checks passed (not an in-game runtime test).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
