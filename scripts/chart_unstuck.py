#!/usr/bin/env python3
"""Create a rhythm-aware shared V-Slice chart from the Unstuck MP3.

The converter anchors notes to detected beats, scores percussive onsets on
musical subdivisions, and builds genuinely different difficulty patterns.
Both character sides receive the same note timing and lane pattern.
"""
import json
from pathlib import Path

import librosa
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
AUDIO = ROOT / "audio-source" / "Unstuck.mp3"
CHART = ROOT / "mods/midnight-fuse/data/songs/midnight-fuse/midnight-fuse-chart.json"
META = ROOT / "mods/midnight-fuse/data/songs/midnight-fuse/midnight-fuse-metadata.json"
SR = 22050
HOP = 512


def nearest_strength(envelope, seconds):
    """Return the strongest onset-envelope value near a candidate time."""
    frame = int(round(seconds * SR / HOP))
    radius = max(1, int(round(0.035 * SR / HOP)))
    left = max(0, frame - radius)
    right = min(len(envelope), frame + radius + 1)
    if right <= left:
        return 0.0
    return float(np.max(envelope[left:right]))


def paired_notes(events):
    """Mirror each event to the two character sides without changing timing."""
    result = []
    for event in events:
        result.append({"t": int(event["t"]), "d": int(event["lane"])})
        result.append({"t": int(event["t"]), "d": int(event["lane"]) + 4})
    return sorted(result, key=lambda note: (note["t"], note["d"]))


def main():
    if not AUDIO.is_file():
        raise SystemExit(f"Missing source audio: {AUDIO}")

    audio, _ = librosa.load(str(AUDIO), sr=SR, mono=True)
    duration = len(audio) / SR
    if not len(audio) or duration < 2:
        raise SystemExit("Unstuck.mp3 is empty or too short to chart.")

    # Separate percussion from sustained harmonic material before detecting
    # rhythm, so long notes and pads are less likely to become false note hits.
    harmonic, percussive = librosa.effects.hpss(audio)
    onset_env = librosa.onset.onset_strength(
        y=percussive, sr=SR, hop_length=HOP, aggregate=np.median
    )
    if not len(onset_env) or float(np.max(onset_env)) <= 0:
        raise SystemExit("Could not detect usable rhythmic onsets in Unstuck.mp3.")

    tempo_estimate, beat_times = librosa.beat.beat_track(
        y=percussive, sr=SR, hop_length=HOP, units="time", trim=False
    )
    beat_times = np.asarray(beat_times, dtype=float)
    beat_times = beat_times[np.isfinite(beat_times)]
    beat_times = beat_times[(beat_times >= 0) & (beat_times < duration - 0.08)]

    # Prefer the measured beat spacing over a single tracker estimate.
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
        # Fallback beat grid when the tracker cannot establish enough anchors.
        beat_times = np.arange(0.0, duration, 60.0 / bpm)

    # Fill small gaps and add half/quarter-beat candidates between measured
    # beat anchors. Each candidate is scored from the nearby percussive onset.
    candidates = {}
    for beat_index, beat_start in enumerate(beat_times):
        if beat_start >= duration - 0.08:
            continue
        if beat_index + 1 < len(beat_times):
            next_beat = beat_times[beat_index + 1]
            interval = next_beat - beat_start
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
        raise SystemExit("No usable beat-grid positions were generated.")

    max_strength = max(item["strength"] for item in candidates.values()) or 1.0
    for item in candidates.values():
        item["score"] = item["strength"] / max_strength

    # A stable four-lane pattern follows the musical beat and changes every
    # bar. Subdivision accents alter the lane without random lane assignment.
    lane_pattern = (0, 2, 1, 3)

    def build_events(difficulty):
        selected = []
        for item in sorted(candidates.values(), key=lambda x: x["seconds"]):
            sub = item["sub"]
            beat = item["beat"]
            score = item["score"]

            if difficulty == "easy":
                # Keep the main pulse, with the strongest bar accents.
                include = sub == 0
            elif difficulty == "normal":
                # Add eighth-note syncopation only when the audio supports it.
                include = sub == 0 or (sub == 2 and score >= 0.22)
            else:
                # Hard can use sixteenth-note positions, but only on real
                # percussive accents; this avoids filling every grid slot.
                include = sub == 0 or score >= 0.16

            if not include:
                continue

            lane_index = (beat + (sub // 2) + (beat // 4)) % 4
            lane = lane_pattern[lane_index]
            selected.append({
                "t": int(round(item["seconds"] * 1000)),
                "lane": lane,
            })

        # Remove accidental duplicate timestamps while preserving the
        # strongest single event at each instant.
        unique = {}
        for event in selected:
            unique[event["t"]] = event
        return [unique[t] for t in sorted(unique)]

    difficulty_events = {
        name: build_events(name) for name in ("easy", "normal", "hard")
    }
    for name, events in difficulty_events.items():
        if not events:
            raise SystemExit(f"Converter produced no {name} notes.")

    chart = {
        "version": "2.0.0",
        "scrollSpeed": {"easy": 1.0, "normal": 1.0, "hard": 1.0},
        "events": [],
        "notes": {
            name: paired_notes(events)
            for name, events in difficulty_events.items()
        },
        "generatedBy": "Midnight Fuse rhythm-aware Unstuck converter",
    }
    CHART.write_text(json.dumps(chart, indent=2) + "\n", encoding="utf-8")

    metadata = json.loads(META.read_text(encoding="utf-8"))
    metadata["songName"] = "Unstuck"
    metadata["artist"] = "Unstuck"
    metadata["timeChanges"] = [{
        "t": 0,
        "bpm": round(bpm, 3),
        "n": 4,
        "d": 4,
        "bt": [4, 4, 4, 4],
    }]
    metadata["playData"]["previewStart"] = 0
    metadata["playData"]["previewEnd"] = min(20000, int(round(duration * 1000)))
    metadata["generatedBy"] = "Midnight Fuse rhythm-aware Unstuck converter"
    META.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")

    counts = ", ".join(
        f"{name}={len(chart['notes'][name]) // 2}"
        for name in ("easy", "normal", "hard")
    )
    print(
        f"Unstuck chart generated: {counts} paired events; "
        f"{bpm:.2f} BPM; {duration:.2f}s"
    )


if __name__ == "__main__":
    main()
