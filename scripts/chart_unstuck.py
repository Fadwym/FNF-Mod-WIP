#!/usr/bin/env python3
"""Generate a shared, rhythm-aware V-Slice chart from an MP3."""
import argparse
import json
from pathlib import Path

import librosa
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SR = 22050
HOP = 512


def nearest_strength(envelope, seconds):
    frame = int(round(seconds * SR / HOP))
    radius = max(1, int(round(0.035 * SR / HOP)))
    left = max(0, frame - radius)
    right = min(len(envelope), frame + radius + 1)
    return float(np.max(envelope[left:right])) if right > left else 0.0


def paired_notes(events):
    result = []
    for event in events:
        result.append({"t": int(event["t"]), "d": int(event["lane"])})
        result.append({"t": int(event["t"]), "d": int(event["lane"]) + 4})
    return sorted(result, key=lambda note: (note["t"], note["d"]))


def analyse(audio_path):
    audio, _ = librosa.load(str(audio_path), sr=SR, mono=True)
    duration = len(audio) / SR
    if not len(audio) or duration < 2:
        raise SystemExit(f"{audio_path.name} is empty or too short to chart.")

    _, percussive = librosa.effects.hpss(audio)
    onset_env = librosa.onset.onset_strength(
        y=percussive, sr=SR, hop_length=HOP, aggregate=np.median
    )
    if not len(onset_env) or float(np.max(onset_env)) <= 0:
        raise SystemExit(f"Could not detect usable rhythmic onsets in {audio_path.name}.")

    tempo_estimate, beat_times = librosa.beat.beat_track(
        y=percussive, sr=SR, hop_length=HOP, units="time", trim=False
    )
    beat_times = np.asarray(beat_times, dtype=float)
    beat_times = beat_times[np.isfinite(beat_times)]
    beat_times = beat_times[(beat_times >= 0) & (beat_times < duration - 0.08)]

    intervals = np.diff(beat_times)
    intervals = intervals[(intervals >= 0.25) & (intervals <= 1.2)]
    if len(intervals):
        beat_period = float(np.median(intervals))
    else:
        raw_tempo = float(np.asarray(tempo_estimate).reshape(-1)[0])
        if not np.isfinite(raw_tempo) or not 50 <= raw_tempo <= 240:
            raw_tempo = 120.0
        beat_period = 60.0 / raw_tempo

    bpm = float(np.clip(60.0 / beat_period, 50.0, 240.0))
    if len(beat_times) < 2:
        beat_times = np.arange(0.0, duration, 60.0 / bpm)

    candidates = {}
    for beat_index, beat_start in enumerate(beat_times):
        if beat_start >= duration - 0.08:
            continue
        if beat_index + 1 < len(beat_times):
            interval = beat_times[beat_index + 1] - beat_start
            if not 0.25 <= interval <= 1.2:
                interval = beat_period
        else:
            interval = beat_period

        for subdivision in range(4):
            seconds = float(beat_start + interval * subdivision / 4.0)
            if seconds >= duration - 0.08:
                continue
            key = int(round(seconds * 1000))
            candidates[key] = {
                "seconds": seconds,
                "beat": beat_index,
                "sub": subdivision,
                "strength": nearest_strength(onset_env, seconds),
            }

    if not candidates:
        raise SystemExit(f"No usable beat grid for {audio_path.name}.")

    maximum = max(item["strength"] for item in candidates.values()) or 1.0
    for item in candidates.values():
        item["score"] = item["strength"] / maximum

    lane_pattern = (0, 2, 1, 3)

    def build_events(difficulty):
        selected = []
        for item in sorted(candidates.values(), key=lambda value: value["seconds"]):
            sub, beat, score = item["sub"], item["beat"], item["score"]
            if difficulty == "easy":
                include = sub == 0
            elif difficulty == "normal":
                include = sub == 0 or (sub == 2 and score >= 0.22)
            else:
                include = sub == 0 or score >= 0.16
            if not include:
                continue
            lane_index = (beat + (sub // 2) + (beat // 4)) % 4
            selected.append({
                "t": int(round(item["seconds"] * 1000)),
                "lane": lane_pattern[lane_index],
            })
        unique = {event["t"]: event for event in selected}
        return [unique[t] for t in sorted(unique)]

    events = {name: build_events(name) for name in ("easy", "normal", "hard")}
    for name, notes in events.items():
        if not notes:
            raise SystemExit(f"Converter produced no {name} notes for {audio_path.name}.")
    return events, bpm, duration


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--audio", required=True, help="MP3 path relative to repository root")
    parser.add_argument("--song-id", required=True, help="V-Slice song folder/id")
    parser.add_argument("--song-name", required=True, help="Displayed song title")
    parser.add_argument("--artist", required=True, help="Displayed artist")
    args = parser.parse_args()

    audio_path = ROOT / args.audio
    song_id = args.song_id
    data_dir = ROOT / "mods/midnight-fuse/data/songs" / song_id
    metadata_path = data_dir / f"{song_id}-metadata.json"
    chart_path = data_dir / f"{song_id}-chart.json"
    if not audio_path.is_file():
        raise SystemExit(f"Missing source audio: {audio_path}")
    if not metadata_path.is_file():
        raise SystemExit(f"Missing V-Slice metadata template: {metadata_path}")

    events, bpm, duration = analyse(audio_path)
    chart = {
        "version": "2.0.0",
        "scrollSpeed": {"easy": 1.0, "normal": 1.0, "hard": 1.0},
        "events": [],
        "notes": {name: paired_notes(notes) for name, notes in events.items()},
        "generatedBy": "Midnight Fuse rhythm-aware audio chart converter",
    }
    data_dir.mkdir(parents=True, exist_ok=True)
    chart_path.write_text(json.dumps(chart, indent=2) + "\n", encoding="utf-8")

    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    metadata["songName"] = args.song_name
    metadata["artist"] = args.artist
    metadata["timeFormat"] = "ms"
    metadata["timeChanges"] = [{
        "t": 0, "bpm": round(bpm, 3), "n": 4, "d": 4, "bt": [4, 4, 4, 4]
    }]
    metadata["playData"]["previewStart"] = 0
    metadata["playData"]["previewEnd"] = min(20000, int(round(duration * 1000)))
    metadata["generatedBy"] = "Midnight Fuse rhythm-aware audio chart converter"
    metadata_path.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")

    counts = ", ".join(f"{name}={len(notes)}" for name, notes in events.items())
    print(f"{args.song_name}: {counts} events; {bpm:.2f} BPM; {duration:.2f}s")


if __name__ == "__main__":
    main()
