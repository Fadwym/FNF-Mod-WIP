#!/usr/bin/env python3
"""Generate a Hard-only V-Slice chart using vocal, percussion and instrument detectors.

Voice classification uses pYIN + LPC formant estimates. Percussion uses HPSS,
spectral-band energy and percussive onsets. Harmonic instrument attacks are
detected separately. This is an audio heuristic, not true source separation.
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
MIN_GAP_MS = 105

# Requested vocal mapping: A -> UP, O -> DOWN, EE -> LEFT, I -> RIGHT.
VOWELS = {
    "A": (800.0, 1300.0, 2),
    "O": (500.0, 900.0, 1),
    "EE": (300.0, 2300.0, 0),
    "E": (450.0, 1900.0, 0),
    "I": (400.0, 1800.0, 3),
}


def estimate_formants(signal):
    if len(signal) < 512 or float(np.max(np.abs(signal))) < 1e-5:
        return None
    x = librosa.resample(signal.astype(np.float64), orig_sr=SR, target_sr=10000)
    x = librosa.effects.preemphasis(x) * np.hamming(len(x))
    try:
        roots = np.roots(librosa.lpc(x, order=16))
    except Exception:
        return None
    freqs = sorted(
        float(np.angle(r) * 10000 / (2 * np.pi))
        for r in roots if np.imag(r) > 0.01
        and 180 < np.angle(r) * 10000 / (2 * np.pi) < 3800
    )
    return (freqs[0], freqs[1]) if len(freqs) >= 2 else None


def classify_vowel(signal):
    formants = estimate_formants(signal)
    if formants is None:
        return "A", VOWELS["A"][2]
    f1, f2 = formants
    best = min(VOWELS, key=lambda name:
               ((f1 - VOWELS[name][0]) / 350.0) ** 2 +
               ((f2 - VOWELS[name][1]) / 650.0) ** 2)
    return best, VOWELS[best][2]


def frame_time(frame):
    return max(0, int(round(int(frame) * HOP * 1000 / SR)))


def nearby_voice(voice_events, timestamp, window=90):
    return any(abs(e["t"] - timestamp) <= window for e in voice_events)


def detect_voice(harmonic):
    _, voiced, probability = librosa.pyin(
        harmonic, fmin=90, fmax=1250, sr=SR, frame_length=FRAME,
        hop_length=HOP, fill_na=np.nan
    )
    voiced = np.asarray(voiced, dtype=bool)
    probability = np.nan_to_num(np.asarray(probability), nan=0.0)
    rms = librosa.feature.rms(y=harmonic, frame_length=FRAME, hop_length=HOP)[0]
    usable = voiced & (probability >= 0.20)
    if len(rms):
        usable &= rms >= max(float(np.max(rms)) * 0.004, 0.00045)
    indices = np.flatnonzero(usable)
    if not len(indices):
        return []

    onset_frames = librosa.onset.onset_detect(
        y=harmonic, sr=SR, hop_length=HOP, units="frames",
        backtrack=False, pre_max=3, post_max=3, pre_avg=3, post_avg=3,
        delta=0.10, wait=3
    )
    runs = []
    first = previous = int(indices[0])
    for idx in indices[1:]:
        idx = int(idx)
        if idx - previous > 12:
            if previous - first >= 2:
                runs.append((first, previous))
            first = idx
        previous = idx
    if previous - first >= 2:
        runs.append((first, previous))

    candidates = []
    for start, end in runs:
        inside = [int(f) for f in onset_frames if start - 2 <= f <= end + 2]
        if inside:
            candidates.extend(inside)
        else:
            # Add multiple syllable nuclei to longer voiced runs using local
            # energy peaks, rather than only one note for an entire phrase.
            segment = rms[start:min(end + 1, len(rms))]
            peaks = librosa.util.peak_pick(
                segment, pre_max=3, post_max=3, pre_avg=4, post_avg=4,
                delta=max(float(np.max(segment)) * 0.08, 0.0001), wait=5
            )
            candidates.extend(start + int(p) for p in peaks)
            if not len(peaks):
                candidates.append(start)

    events = []
    for frame in sorted(set(candidates)):
        center = int((frame * HOP / SR + 0.065) * SR)
        half = int(0.055 * SR)
        window = harmonic[max(0, center-half):min(len(harmonic), center+half)]
        if len(window) < 512:
            continue
        vowel, lane = classify_vowel(window)
        events.append({"t": frame_time(frame), "lane": lane,
                       "kind": "voice", "label": vowel})
    return deduplicate(events)


def band_energy(signal, center, low, high):
    half = int(0.045 * SR)
    chunk = signal[max(0, center-half):min(len(signal), center+half)]
    if len(chunk) < 256:
        return 0.0
    spectrum = np.abs(np.fft.rfft(chunk * np.hanning(len(chunk))))
    freqs = np.fft.rfftfreq(len(chunk), 1 / SR)
    mask = (freqs >= low) & (freqs < high)
    return float(np.mean(spectrum[mask] ** 2)) if np.any(mask) else 0.0


def detect_percussion(percussive, voice_events):
    onset_frames = librosa.onset.onset_detect(
        y=percussive, sr=SR, hop_length=HOP, units="frames",
        backtrack=False, pre_max=3, post_max=3, pre_avg=4, post_avg=4,
        delta=0.16, wait=5
    )
    events = []
    for frame in onset_frames:
        timestamp = frame_time(frame)
        if nearby_voice(voice_events, timestamp, 85):
            continue
        center = int(frame * HOP)
        low = band_energy(percussive, center, 35, 180)
        mid = band_energy(percussive, center, 180, 2500)
        high = band_energy(percussive, center, 2500, 10000)
        total = low + mid + high
        if total <= 1e-10:
            continue
        values = {"kick": low, "snare": mid, "hat": high}
        label = max(values, key=values.get)
        # Kick -> DOWN, snare -> LEFT, hat/cymbal -> UP.
        lane = {"kick": 1, "snare": 0, "hat": 2}[label]
        events.append({"t": timestamp, "lane": lane,
                       "kind": "percussion", "label": label})
    return deduplicate(events)


def detect_instrument_attacks(harmonic, voice_events, percussion_events):
    onset_frames = librosa.onset.onset_detect(
        y=harmonic, sr=SR, hop_length=HOP, units="frames",
        backtrack=False, pre_max=3, post_max=3, pre_avg=4, post_avg=4,
        delta=0.22, wait=7
    )
    events = []
    blocked = voice_events + percussion_events
    for frame in onset_frames:
        timestamp = frame_time(frame)
        if nearby_voice(blocked, timestamp, 95):
            continue
        center = int(frame * HOP)
        low = band_energy(harmonic, center, 100, 700)
        high = band_energy(harmonic, center, 700, 5000)
        if low + high <= 1e-10:
            continue
        # A distinct pitched/instrument attack uses RIGHT, kept separate
        # from the vowel detector's I classification in the event metadata.
        events.append({"t": timestamp, "lane": 3,
                       "kind": "instrument", "label": "pitched-attack"})
    return deduplicate(events)


def deduplicate(events):
    """Keep one event per lane in a short time window; never stack duplicates."""
    result = []
    last_by_lane = {}
    for event in sorted(events, key=lambda e: (e["t"], e["lane"])):
        lane = int(event["lane"])
        previous = last_by_lane.get(lane)
        if previous is not None and event["t"] - previous < MIN_GAP_MS:
            continue
        result.append(event)
        last_by_lane[lane] = int(event["t"])
    return result


def paired_notes(events):
    # One synchronized note on each strumline for each unique musical event.
    notes = []
    seen = set()
    for event in events:
        t, lane = int(event["t"]), int(event["lane"])
        for direction in (lane, lane + 4):
            key = (t, direction)
            if key not in seen:
                notes.append({"t": t, "d": direction})
                seen.add(key)
    return sorted(notes, key=lambda n: (n["t"], n["d"]))


def analyse_audio(audio_path):
    audio, _ = librosa.load(str(audio_path), sr=SR, mono=True)
    duration = len(audio) / SR
    if not len(audio) or duration < 2:
        raise SystemExit(f"{audio_path.name} is empty or too short.")
    harmonic, percussive = librosa.effects.hpss(audio)
    voice = detect_voice(harmonic)
    percussion = detect_percussion(percussive, voice)
    instruments = detect_instrument_attacks(harmonic, voice, percussion)
    events = deduplicate(voice + percussion + instruments)
    if not events:
        raise SystemExit(f"No usable musical events detected in {audio_path.name}.")
    return events, duration, {
        "voice": len(voice), "percussion": len(percussion),
        "instruments": len(instruments)
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--audio", required=True)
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

    events, duration, counts = analyse_audio(audio_path)
    chart = {
        "version": "2.0.0",
        "scrollSpeed": {"hard": args.scroll_speed},
        "events": [],
        "notes": {"hard": paired_notes(events)},
        "generatedBy": "Midnight Fuse multi-detector (pYIN/LPC + percussion bands + harmonic onsets)",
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
    metadata["generatedBy"] = "Midnight Fuse multi-detector (voice + percussion + instruments)"
    metadata_path.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")

    print(f"{args.song_name}: {len(events)} unique events; "
          f"voice={counts['voice']}, percussion={counts['percussion']}, "
          f"instruments={counts['instruments']}; "
          f"notes={len(chart['notes']['hard'])}; scroll={args.scroll_speed:.2f}x")


if __name__ == "__main__":
    main()
