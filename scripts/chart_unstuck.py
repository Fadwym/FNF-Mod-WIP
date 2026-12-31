#!/usr/bin/env python3
"""Build a hard-only V-Slice chart from detected sung-vocal syllables.

This is an acoustic heuristic, not a trained source-separation model: pYIN finds
voiced regions, then LPC formants estimate the vowel family for each region.
"""
import argparse
import json
from pathlib import Path

import librosa
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SR = 22050
HOP = 256
FRAME = 2048

# Approximate vowel prototypes (F1, F2 in Hz).  The requested game mapping is:
# A -> UP, O -> DOWN, EE -> LEFT, half-O/AH -> RIGHT.
VOWELS = {
    "A": (800.0, 1300.0, 2),
    "O": (500.0, 900.0, 1),
    "EE": (300.0, 2300.0, 0),
    "E": (450.0, 1900.0, 0),
    "AH": (600.0, 1200.0, 3),
    "HALF_O": (600.0, 1000.0, 3),
}


def paired_notes(events):
    result = []
    for event in events:
        result.append({"t": int(event["t"]), "d": int(event["lane"])})
        result.append({"t": int(event["t"]), "d": int(event["lane"]) + 4})
    return sorted(result, key=lambda note: (note["t"], note["d"]))


def estimate_formants(signal):
    """Return rough first two LPC formants for a short voiced window."""
    if len(signal) < 512 or float(np.max(np.abs(signal))) < 1e-5:
        return None
    x = librosa.resample(signal.astype(np.float64), orig_sr=SR, target_sr=10000)
    x = librosa.effects.preemphasis(x)
    x = x * np.hamming(len(x))
    try:
        coeff = librosa.lpc(x, order=16)
        roots = np.roots(coeff)
    except Exception:
        return None
    roots = [r for r in roots if np.imag(r) > 0.01]
    freqs = sorted(float(np.angle(r) * 10000 / (2 * np.pi))
                   for r in roots if 180 < np.angle(r) * 10000 / (2 * np.pi) < 3800)
    # LPC can produce spurious peaks; retain plausible low/mid formants.
    if len(freqs) < 2:
        return None
    return freqs[0], freqs[1]


def classify_vowel(signal):
    formants = estimate_formants(signal)
    if formants is None:
        return "AH", 3
    f1, f2 = formants
    # Relative distance keeps F1/F2 scale differences from dominating.
    best = min(VOWELS, key=lambda name:
               ((f1 - VOWELS[name][0]) / 350.0) ** 2 +
               ((f2 - VOWELS[name][1]) / 650.0) ** 2)
    return best, VOWELS[best][2]


def analyse_vocals(audio_path):
    audio, _ = librosa.load(str(audio_path), sr=SR, mono=True)
    duration = len(audio) / SR
    if not len(audio) or duration < 2:
        raise SystemExit(f"{audio_path.name} is empty or too short.")

    # Keep harmonic energy and use pitch confidence as a voice-likelihood gate.
    harmonic, _ = librosa.effects.hpss(audio)
    _, voiced, probability = librosa.pyin(
        harmonic, fmin=90, fmax=1250, sr=SR, frame_length=FRAME,
        hop_length=HOP, fill_na=np.nan
    )
    voiced = np.asarray(voiced, dtype=bool)
    probability = np.nan_to_num(np.asarray(probability), nan=0.0)
    rms = librosa.feature.rms(y=harmonic, frame_length=FRAME, hop_length=HOP)[0]
    usable = voiced & (probability >= 0.22)
    if len(rms):
        usable &= rms >= max(float(np.max(rms)) * 0.006, 0.0007)

    indices = np.flatnonzero(usable)
    if not len(indices):
        raise SystemExit(
            f"No pitch-supported vocal regions found in {audio_path.name}. "
            "The audio may need a separated vocal stem."
        )

    # Split long held notes at acoustic onsets, but only keep onsets close to
    # a pitch-supported region so drums alone do not become chart notes.
    onset_frames = librosa.onset.onset_detect(
        y=harmonic, sr=SR, hop_length=HOP, units="frames",
        backtrack=False, pre_max=3, post_max=3, pre_avg=3, post_avg=3,
        delta=0.12, wait=4
    )
    candidates = []
    for frame in onset_frames:
        frame = int(frame)
        lo, hi = max(0, frame - 3), min(len(usable), frame + 15)
        if np.any(usable[lo:hi]):
            candidates.append(frame)

    # Always include the beginning of each sustained voiced run.
    groups = []
    run_start = previous = int(indices[0])
    for idx in indices[1:]:
        idx = int(idx)
        if idx - previous > 15:  # ~174 ms unvoiced gap
            if previous - run_start >= 2:
                groups.append((run_start, previous))
            run_start = idx
        previous = idx
    if previous - run_start >= 2:
        groups.append((run_start, previous))

    for first, last in groups:
        if not any(first - 2 <= c <= last + 2 for c in candidates):
            candidates.append(first)
    candidates.sort()

    events = []
    for frame in candidates:
        # Sample a short window after the onset, avoiding the initial consonant.
        center = int((frame * HOP / SR + 0.055) * SR)
        half = int(0.060 * SR)
        window = harmonic[max(0, center-half):min(len(harmonic), center+half)]
        if len(window) < 512:
            continue
        vowel, lane = classify_vowel(window)
        timestamp = max(0, int(round(frame * HOP * 1000 / SR)))
        if events and timestamp - events[-1]["t"] < 95:
            continue
        events.append({"t": timestamp, "lane": lane, "vowel": vowel})

    if not events:
        # Retain one honest candidate per voiced run rather than failing the
        # whole package or fabricating beat-grid notes.
        for first, last in groups:
            frame = (first + last) // 2
            center = int(frame * HOP / SR * SR)
            half = int(0.060 * SR)
            window = harmonic[max(0, center-half):min(len(harmonic), center+half)]
            vowel, lane = classify_vowel(window)
            events.append({"t": int(frame * HOP * 1000 / SR),
                           "lane": lane, "vowel": vowel})

    return events, duration


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--audio", required=True, help="Audio path relative to repository root")
    parser.add_argument("--song-id", required=True)
    parser.add_argument("--song-name", required=True)
    parser.add_argument("--artist", required=True)
    parser.add_argument("--scroll-speed", type=float, default=2.0)
    args = parser.parse_args()
    if not 0.5 <= args.scroll_speed <= 5.0:
        raise SystemExit("--scroll-speed must be between 0.5 and 5.0")

    audio_path = ROOT / args.audio
    data_dir = ROOT / "mods/midnight-fuse/data/songs" / args.song_id
    metadata_path = data_dir / f"{args.song_id}-metadata.json"
    chart_path = data_dir / f"{args.song_id}-chart.json"
    if not audio_path.is_file() or not metadata_path.is_file():
        raise SystemExit(f"Missing audio or metadata template for {args.song_id}")

    events, duration = analyse_vocals(audio_path)
    chart = {
        "version": "2.0.0",
        "scrollSpeed": {"hard": args.scroll_speed},
        "events": [],
        "notes": {"hard": paired_notes(events)},
        "generatedBy": "Midnight Fuse vocal onset/vowel estimator (pYIN + LPC)",
    }
    data_dir.mkdir(parents=True, exist_ok=True)
    chart_path.write_text(json.dumps(chart, indent=2) + "\n", encoding="utf-8")

    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    metadata["songName"] = args.song_name
    metadata["artist"] = args.artist
    metadata["timeFormat"] = "ms"
    metadata["playData"]["difficulties"] = ["hard"]
    metadata["playData"]["ratings"] = {"hard": 3}
    metadata["playData"]["previewStart"] = 0
    metadata["playData"]["previewEnd"] = min(20000, int(round(duration * 1000)))
    metadata["generatedBy"] = "Midnight Fuse vocal vowel detector (pYIN + LPC)"
    metadata_path.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")

    counts = {}
    for event in events:
        counts[event["vowel"]] = counts.get(event["vowel"], 0) + 1
    print(f"{args.song_name}: {len(events)} vocal events; vowels={counts}; "
          f"scroll speed={args.scroll_speed:.2f}x")


if __name__ == "__main__":
    main()
