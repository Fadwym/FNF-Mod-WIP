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

    # align_words uses the TTML-derived start/end of each line as boundaries.
    # Overlapping lines remain separate segments; background vocals are kept too.
    model = stable_whisper.load_model("medium")
    segments = [
        {"start": row["start"], "end": row["end"], "text": row["text"]}
        for row in data["segments"]
    ]
    result = model.align_words(str(vocals), segments, language="English")

    OUT.mkdir(exist_ok=True)
    words = []
    for idx, segment in enumerate(result.segments):
        source_row = data["segments"][idx] if idx < len(data["segments"]) else {}
        for word in (segment.words or []):
            words.append({
                "line": source_row.get("line"),
                "kind": source_row.get("kind", "main"),
                "word": word.word.strip(),
                "start": round(float(word.start), 3),
                "end": round(float(word.end), 3),
                "confidence": round(float(word.probability or 0), 3)
            })

    payload = {
        "song": data["title"],
        "timing_source": data["timing_source"],
        "method": "Demucs vocal isolation + stable-ts align_words constrained by TTML line timestamps",
        "warning": "Word times are estimates. Check low-confidence words and playtest before chart use.",
        "words": words
    }
    (OUT / "unstuck-words.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    rows = [
        "# Unstuck word alignment",
        "",
        "Source: BetterLyrics TTML line timestamps supplied by the user.",
        "Method: Demucs vocal isolation + stable-ts word alignment inside each timed line.",
        "",
        "| Line | Type | Word | Start | End | Confidence |",
        "|---:|---|---|---:|---:|---:|"
    ]
    for item in words:
        rows.append(
            f"| {item['line']} | {item['kind']} | {item['word']} | "
            f"{item['start']:.3f} | {item['end']:.3f} | {item['confidence']:.3f} |"
        )
    report = "\n".join(rows) + "\n"
    (OUT / "unstuck-words.md").write_text(report, encoding="utf-8")
    print(report)

if __name__ == "__main__":
    main()
