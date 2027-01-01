"""Two-pass word alignment for Unstuck using BetterLyrics line boundaries."""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import stable_whisper

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "lyrics" / "unstuck-lines.json"
AUDIO = Path("audio-source/Unstuck.mp3")
OUT = Path("alignment")


def clean_word(value):
    return re.sub(r"[^a-z0-9']", "", value.casefold())


def extract_words(segment, offset=0.0, method="align_words"):
    result = []
    for word in (segment.words or []):
        result.append({
            "word": word.word.strip(),
            "start": round(float(word.start) + offset, 3),
            "end": round(float(word.end) + offset, 3),
            "confidence": round(float(word.probability or 0), 3),
            "alignment_method": method,
        })
    return result


def quality(items):
    valid = [item for item in items if item["end"] > item["start"]]
    mean_confidence = (
        sum(item["confidence"] for item in valid) / len(valid) if valid else 0.0
    )
    return len(valid), mean_confidence


def main():
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    if not AUDIO.is_file():
        raise FileNotFoundError(f"Audio not found: {AUDIO}")

    subprocess.run([
        sys.executable, "-m", "demucs", "--two-stems=vocals",
        "-n", "htdemucs", "-o", "separated", str(AUDIO)
    ], check=True)

    vocals = Path("separated/htdemucs") / AUDIO.stem / "vocals.wav"
    if not vocals.is_file():
        raise FileNotFoundError(f"Demucs vocals stem not found: {vocals}")

    source_rows = sorted(
        data["segments"],
        key=lambda row: (row["start"], row["end"], row["line"])
    )
    lanes = []
    for row in source_rows:
        for lane in lanes:
            if lane[-1]["end"] <= row["start"]:
                lane.append(row)
                break
        else:
            lanes.append([row])

    model = stable_whisper.load_model("medium")
    aligned_by_key = {}

    # Pass 1: fast alignment constrained to the TTML line windows.
    for lane in lanes:
        timed_segments = [
            {"start": row["start"], "end": row["end"], "text": row["text"]}
            for row in lane
        ]
        aligned = model.align_words(str(vocals), timed_segments, language="English")
        for row, segment in zip(lane, aligned.segments):
            key = (row["line"], row.get("kind", "main"), row["start"])
            aligned_by_key[key] = extract_words(segment)

    # Pass 2: retry only weak lines with stable-ts' fallback-capable align().
    # A short padded audio crop keeps each retry focused on its TTML line.
    fallback_lines = 0
    with tempfile.TemporaryDirectory() as temp_dir:
        for index, row in enumerate(source_rows):
            key = (row["line"], row.get("kind", "main"), row["start"])
            baseline = aligned_by_key.get(key, [])
            baseline_valid, _ = quality(baseline)
            weak = any(
                item["end"] <= item["start"] or item["confidence"] < 0.15
                for item in baseline
            )
            if not weak:
                continue

            crop_start = max(0.0, row["start"] - 0.45)
            crop_end = min(float(data["duration"]), row["end"] + 0.45)
            crop_path = Path(temp_dir) / f"line-{index:02d}.wav"
            subprocess.run([
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                "-ss", f"{crop_start:.3f}", "-i", str(vocals),
                "-t", f"{crop_end - crop_start:.3f}",
                "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le",
                str(crop_path)
            ], check=True)

            candidate_result = model.align(
                str(crop_path), row["text"], language="English",
                original_split=True, remove_instant_words=False
            )
            candidate = []
            for segment in candidate_result.segments:
                candidate.extend(extract_words(segment, crop_start, "align_fallback"))

            # Only compare like-for-like token sequences; never silently lose
            # or reorder lyric words during a fallback attempt.
            expected = [clean_word(part) for part in row["text"].split()]
            actual = [clean_word(item["word"]) for item in candidate]
            if not candidate or actual != expected:
                continue

            candidate_valid, candidate_confidence = quality(candidate)
            _, baseline_confidence = quality(baseline)
            if (
                candidate_valid > baseline_valid
                or (
                    candidate_valid == baseline_valid
                    and candidate_confidence > baseline_confidence + 0.03
                )
            ):
                aligned_by_key[key] = candidate
                fallback_lines += 1

    words = []
    for row in source_rows:
        key = (row["line"], row.get("kind", "main"), row["start"])
        for item in aligned_by_key.get(key, []):
            words.append({
                "line": row["line"],
                "kind": row.get("kind", "main"),
                **item,
            })

    words.sort(key=lambda item: (item["start"], item["end"], item["line"] or 0))
    zero_duration = sum(item["end"] <= item["start"] for item in words)
    low_confidence = sum(item["confidence"] < 0.10 for item in words)

    OUT.mkdir(exist_ok=True)
    payload = {
        "song": data["title"],
        "timing_source": data["timing_source"],
        "method": (
            "Demucs vocal isolation; pass 1 stable-ts align_words constrained "
            "by TTML line windows; pass 2 stable-ts align fallback on weak lines"
        ),
        "warning": (
            "Word times are estimates. Review low-confidence or zero-duration "
            "words and playtest before chart use."
        ),
        "overlap_lanes": len(lanes),
        "fallback_lines_improved": fallback_lines,
        "review_summary": {
            "word_count": len(words),
            "low_confidence_below_0_10": low_confidence,
            "zero_duration": zero_duration,
        },
        "words": words,
    }
    (OUT / "unstuck-words.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8"
    )

    report_rows = [
        "# Unstuck word alignment",
        "",
        "Source: BetterLyrics TTML line timestamps supplied by the user.",
        "Method: Demucs vocal isolation; stable-ts constrained alignment plus "
        "fallback alignment on weak lines.",
        f"Overlapping source lines preserved in {len(lanes)} independent lanes.",
        f"Fallback improved {fallback_lines} lines.",
        f"Words: {len(words)}; low confidence (<0.10): {low_confidence}; "
        f"zero duration: {zero_duration}.",
        "",
        "| Line | Type | Word | Start | End | Confidence | Method |",
        "|---:|---|---|---:|---:|---:|---|",
    ]
    for item in words:
        report_rows.append(
            f"| {item['line']} | {item['kind']} | {item['word']} | "
            f"{item['start']:.3f} | {item['end']:.3f} | "
            f"{item['confidence']:.3f} | {item['alignment_method']} |"
        )
    (OUT / "unstuck-words.md").write_text(
        "\n".join(report_rows) + "\n", encoding="utf-8"
    )
    print("\n".join(report_rows))


if __name__ == "__main__":
    main()
