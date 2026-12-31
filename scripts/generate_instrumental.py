#!/usr/bin/env python3
"""Generate an original, chart-synced Midnight Fuse instrumental WAV."""
from array import array
import math
import random
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist" / "midnight-fuse-inst.wav"
RATE = 22050
BPM = 132
BEAT = 60.0 / BPM
BARS = 34
DURATION = BARS * 4 * BEAT
random.seed(21)

# Original synth palette: warm sub-bass, bright plucks, and a soft pad.
CHORDS = [
    (146.83, 174.61, 220.00), (130.81, 164.81, 196.00),
    (110.00, 146.83, 174.61), (123.47, 155.56, 185.00),
]
MELODY = [587.33, 659.25, 739.99, 880.00, 739.99, 659.25, 523.25, 587.33]

def env(t, attack=0.008, decay=0.18):
    return min(1.0, t / attack) * math.exp(-t / decay)

def render():
    total = int(DURATION * RATE)
    pcm = array("h")
    step = BEAT / 4
    for n in range(total):
        t = n / RATE
        bar = int(t / (4 * BEAT))
        beat_pos = (t / BEAT) % 4
        chord = CHORDS[(max(0, bar - 2) // 2) % len(CHORDS)]
        # Gentle stereo movement and a steady kick pulse.
        kick_phase = (t % BEAT) / BEAT
        kick = math.sin(2 * math.pi * (48 - 22 * kick_phase) * t) * math.exp(-kick_phase * 10)
        bass_freq = chord[0] / 2
        bass = math.sin(2 * math.pi * bass_freq * t) * (0.18 + 0.06 * math.sin(2 * math.pi * 0.25 * t))
        pad = sum(math.sin(2 * math.pi * f * t) for f in chord) / 3
        pad *= 0.10
        # A short pluck on the eighth-note grid, with a restrained melody.
        local = t % (step * 2)
        pluck_env = env(local, 0.004, 0.10)
        beat_index = int(t / (step * 2))
        note = MELODY[(beat_index + bar) % len(MELODY)]
        pluck = (math.sin(2 * math.pi * note * local)
                 + 0.28 * math.sin(2 * math.pi * note * 2 * local)) * pluck_env * 0.12
        # Soft noise-like hi-hat tick, synthesized deterministically.
        hat_phase = t % (BEAT / 2)
        hat = (math.sin(2 * math.pi * 7100 * t) * math.exp(-hat_phase * 55)) * 0.025
        intro_gain = 0.58 if bar < 2 else 1.0
        sample = (kick * 0.24 + bass + pad + pluck + hat) * intro_gain
        # Smooth fade-in/out prevents clicks at file boundaries.
        fade_in = min(1.0, t / 0.35)
        fade_out = min(1.0, (DURATION - t) / 1.2)
        sample *= fade_in * fade_out
        sample = math.tanh(sample * 1.55)
        value = int(max(-1.0, min(1.0, sample)) * 32767)
        pcm.append(value)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(OUT), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(RATE)
        wav.writeframes(pcm.tobytes())
    print(f"Generated {OUT} ({DURATION:.2f}s at {BPM} BPM)")

if __name__ == "__main__":
    render()
