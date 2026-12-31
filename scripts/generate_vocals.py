#!/usr/bin/env python3
"""Generate a chart-synchronised, original synthetic vocal stem for Midnight Fuse.

This is a placeholder vocal performance: vowel-like synth syllables, not lyrics
or recorded human voices. Player lanes (0-3) and opponent lanes (4-7) use
separate formant profiles so the two sides are distinguishable.
"""
from array import array
import json
import math
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHART = ROOT / "mods/midnight-fuse/data/songs/midnight-fuse/midnight-fuse-chart.json"
OUT = ROOT / "dist/midnight-fuse-voices.wav"
RATE = 22050
DURATION = 34 * 4 * (60.0 / 132.0)
TAU = 2.0 * math.pi

# Four note lanes per singer. The opponent sits lower; the player sits higher.
PLAYER_MIDI = (60, 64, 67, 72)
OPPONENT_MIDI = (55, 59, 62, 67)

# Approximate vowel resonances. The profiles are deliberately stylised.
PROFILES = {
    "player": ((800, 1200, 2800), (120, 150, 500), 0.18),
    "opponent": ((520, 1750, 2500), (100, 220, 420), 0.13),
}

def midi_hz(note):
    return 440.0 * (2.0 ** ((note - 69) / 12.0))

def render_note(buffer, start_ms, length_ms, lane):
    player = lane < 4
    local_lane = lane if player else lane - 4
    base = midi_hz((PLAYER_MIDI if player else OPPONENT_MIDI)[local_lane])
    formants, widths, vibrato = PROFILES["player" if player else "opponent"]
    start = max(0, int(start_ms * RATE / 1000))
    count = min(int(length_ms * RATE / 1000), len(buffer) - start)
    if count <= 0:
        return

    # A note has a short consonant-like onset, a voiced centre and a soft release.
    for i in range(count):
        t = i / RATE
        progress = i / max(1, count - 1)
        attack = min(1.0, i / max(1.0, RATE * 0.018))
        release = min(1.0, (count - i) / max(1.0, RATE * 0.045))
        envelope = attack * release
        vowel = 0.5 + 0.5 * math.sin(math.pi * min(1.0, progress))
        f1 = formants[0] * (0.90 + 0.12 * vowel)
        f2 = formants[1] * (1.06 - 0.10 * vowel)
        f3 = formants[2]
        fundamental = base * (1.0 + vibrato * math.sin(TAU * 5.2 * t))
        sample = 0.0
        # Harmonic source shaped by three broad formant peaks.
        for harmonic in range(1, 13):
            freq = fundamental * harmonic
            spectral = (
                0.62 * math.exp(-0.5 * ((freq - f1) / widths[0]) ** 2)
                + 0.82 * math.exp(-0.5 * ((freq - f2) / widths[1]) ** 2)
                + 0.45 * math.exp(-0.5 * ((freq - f3) / widths[2]) ** 2)
            )
            sample += math.sin(TAU * freq * t) * spectral / harmonic
        # A little breath/noise at the onset gives each syllable definition.
        onset = math.exp(-progress * 24.0) * math.sin(TAU * 3100.0 * t) * 0.10
        buffer[start + i] += (sample * 0.17 + onset * 0.025) * envelope

def main():
    chart = json.loads(CHART.read_text(encoding="utf-8"))
    notes = chart["notes"]["hard"]
    total = int(DURATION * RATE)
    mix = array("f", [0.0]) * total
    rendered = 0
    for note in notes:
        # Keep vocal notes short enough to articulate rapid patterns; sustain holds.
        duration_ms = max(145.0, min(850.0, 175.0 + float(note.get("l", 0))))
        render_note(mix, float(note["t"]), duration_ms, int(note["d"]))
        rendered += 1

    pcm = array("h")
    for value in mix:
        # Leave headroom for overlapping notes and convert to 16-bit PCM.
        shaped = math.tanh(value * 1.8) * 0.72
        pcm.append(int(max(-1.0, min(1.0, shaped)) * 32767))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(OUT), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(RATE)
        wav.writeframes(pcm.tobytes())
    print(f"Generated {rendered} chart-synced synthetic vocal notes: {OUT}")

if __name__ == "__main__":
    main()
