"""Word-level alignment for Unstuck, constrained by BetterLyrics line timings."""
import json
import subprocess
import sys
from pathlib import Path

import stable_whisper

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "lyrics" / "unstuck-lines.json"
AUDIO = Path("audio-source/Unstuck.mp3")
OUT = Path("alignment")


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

    # stable-ts requires ascending, non-overlapping segments in each call.
    # Split the source lines into parallel lanes so overlapping vocals are
    # aligned independently without changing or discarding their timestamps.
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
    words = []
    for lane in lanes:
        timed_segments = [
            {"start": row["start"], "end": row["end"], "text": row["text"]}
            for row in lane
        ]
        aligned = model.align_words(str(vocals), timed_segments, language="English")
        for row, segment in zip(lane, aligned.segments):
            for word in (segment.words or []):
                words.append({
                    "line": row.get("line"),
                    "kind": row.get("kind", "main"),
                    "word": word.word.strip(),
                    "start": round(float(word.start), 3),
                    "end": round(float(word.end), 3),
                    "confidence": round(float(word.probability or 0), 3)
                })

    words.sort(key=lambda item: (item["start"], item["end"], item["line"] or 0))
    OUT.mkdir(exist_ok=True)

    payload = {
        "song": data["title"],
        "timing_source": data["timing_source"],
        "method": "Demucs vocal isolation + stable-ts align_words constrained by TTML line timestamps; overlapping lines processed in separate lanes",
        "warning": "Word times are estimates. Check low-confidence words and playtest before chart use.",
        "overlap_lanes": len(lanes),
        "words": words
    }
    (OUT / "unstuck-words.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    report_rows = [
        "# Unstuck word alignment",
        "",
        "Source: BetterLyrics TTML line timestamps supplied by the user.",
        "Method: Demucs vocal isolation + stable-ts word alignment inside each timed line.",
        f"Overlapping source lines were preserved using {len(lanes)} independent alignment lanes.",
        "",
        "| Line | Type | Word | Start | End | Confidence |",
        "|---:|---|---|---:|---:|---:|"
    ]
    for item in words:
        report_rows.append(
            f"| {item['line']} | {item['kind']} | {item['word']} | "
            f"{item['start']:.3f} | {item['end']:.3f} | {item['confidence']:.3f} |"
        )
    report = "\n".join(report_rows) + "\n"
    (OUT / "unstuck-words.md").write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
