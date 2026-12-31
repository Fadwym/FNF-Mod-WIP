#!/usr/bin/env python3
"""Dependency-free structural checks for the Midnight Fuse V-Slice mod."""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / "mods" / "midnight-fuse"
ERRORS = []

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
    for character in ("bf", "dad", "gf"):
        if character not in stage.get("characters", {}):
            ERRORS.append(f"Midnight Fuse stage is missing {character} positioning data.")
    for difficulty in ("easy", "normal", "hard"):
        notes = chart.get("notes", {}).get(difficulty)
        if not isinstance(notes, list) or not notes:
            ERRORS.append(f"Missing chart notes for {difficulty}.")
            continue
        previous = -1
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
        print(f"OK chart {difficulty}: {len(notes)} notes")

def main():
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "assets").mkdir(exist_ok=True)
    check_json_files()
    check_song()
    for path in (ROOT / "README.md", ROOT / ".github/workflows/build.yml",
                 ROOT / "scripts/generate_instrumental.py",
                 ROOT / "scripts/generate_vocals.py"):
        if not path.is_file():
            ERRORS.append(f"Missing required file: {path.relative_to(ROOT)}")
    if ERRORS:
        print("\\n".join(f"ERROR: {e}" for e in ERRORS), file=sys.stderr)
        return 1
    print("Midnight Fuse V-Slice project checks passed.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
