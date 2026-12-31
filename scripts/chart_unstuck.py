#!/usr/bin/env python3
"""Build a shared-track V-Slice chart from the Unstuck MP3."""
import json
from pathlib import Path
import numpy as np
import librosa

ROOT = Path(__file__).resolve().parents[1]
AUDIO = ROOT / "audio-source" / "Unstuck.mp3"
CHART = ROOT / "mods/midnight-fuse/data/songs/midnight-fuse/midnight-fuse-chart.json"
META = ROOT / "mods/midnight-fuse/data/songs/midnight-fuse/midnight-fuse-metadata.json"

def main():
    if not AUDIO.is_file():
        raise SystemExit(f"Missing source audio: {AUDIO}")
    y, sr = librosa.load(str(AUDIO), sr=22050, mono=True)
    if len(y) == 0:
        raise SystemExit("Unstuck.mp3 decoded as empty audio")
    tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr, units="frames", trim=False)
    bpm = float(np.asarray(tempo).reshape(-1)[0])
    if not np.isfinite(bpm) or bpm < 50 or bpm > 240:
        bpm = 120.0
    beat_times = librosa.frames_to_time(beat_frames, sr=sr)
    onset_env = librosa.onset.onset_strength(y=y, sr=sr)
    onset_frames = librosa.onset.onset_detect(onset_envelope=onset_env, sr=sr, hop_length=512, backtrack=False)
    onset_times = librosa.frames_to_time(onset_frames, sr=sr, hop_length=512)
    # Snap detected onsets to the nearest sixteenth-note grid, then deduplicate.
    step = 60.0 / bpm / 4.0
    raw = list(beat_times) + list(onset_times)
    snapped = sorted({round(max(0.0, float(t)) / step) * step for t in raw if float(t) < len(y) / sr - 0.12})
    notes = []
    for i, sec in enumerate(snapped):
        lane = (i * 3 + int(sec / step)) % 4
        ms = round(sec * 1000.0, 2)
        notes.append({"t": ms, "d": lane})
        notes.append({"t": ms, "d": lane + 4})
    chart = {
        "version": "2.0.0",
        "scrollSpeed": {"easy": 1, "normal": 1, "hard": 1},
        "events": [],
        "notes": {"easy": notes[::3], "normal": notes[::2], "hard": notes},
        "generatedBy": "Midnight Fuse Unstuck audio chart generator"
    }
    CHART.write_text(json.dumps(chart, indent=2) + "\n", encoding="utf-8")
    metadata = json.loads(META.read_text(encoding="utf-8"))
    metadata["timeChanges"] = [{"t": 0, "bpm": round(bpm, 3), "n": 4, "d": 4, "bt": [4, 4, 4, 4]}]
    metadata["songName"] = "Unstuck"
    metadata["artist"] = "Unstuck"
    metadata["playData"]["previewStart"] = 0
    metadata["playData"]["previewEnd"] = min(20000, round(len(y) / sr * 1000))
    metadata["generatedBy"] = "Unstuck audio onset/beat analysis"
    META.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(f"Charted Unstuck: {len(snapped)} timing points, {len(notes)} notes, estimated {bpm:.2f} BPM, {len(y)/sr:.2f}s")

if __name__ == "__main__":
    main()
