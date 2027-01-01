"""Estimate when each word is sung. Writes word times and a confidence score.

Separates the voice with Demucs, then lines the given lyrics up with it using stable-ts.
The results are estimates and must be checked by ear.
"""
import os
import subprocess
import sys
from pathlib import Path

import stable_whisper

SONG, LANGUAGE = "kono-yubi-tomare", "ja"
AUDIO = Path("audio-source/このゆびとまれ - LonePi feat.重音テト_花隈千冬.mp3")
LYRICS = Path(f"charting/lyrics/{SONG}.txt")
OUT = Path("alignment")

def verdict(score):
    return "likely" if score >= 0.6 else "check" if score >= 0.3 else "doubtful"

def main():
    selftest = not LYRICS.is_file()
    if selftest:
        lines = ["あいうえお"]  # placeholder, only proves the tools run
    else:
        text = LYRICS.read_text(encoding="utf-8-sig").splitlines()
        lines = [x.strip() for x in text if x.strip() and not x.strip().startswith("[")]
    subprocess.run([sys.executable, "-m", "demucs", "--two-stems=vocals", "-n", "htdemucs",
                    "-o", "separated", str(AUDIO)], check=True)
    vocals = Path("separated/htdemucs") / AUDIO.stem / "vocals.wav"
    model = stable_whisper.load_model("medium")
    result = model.align(str(vocals), "\n".join(lines), language=LANGUAGE, original_split=True)

    title = "SELF-TEST (no lyrics file yet, ignore these times)" if selftest else SONG
    rows = [f"# Word times: {title}", "", "| Line | Word | Start | End | Confidence |",
            "|---|---|---|---|---|"]
    for number, segment in enumerate(result.segments, 1):
        for w in segment.words:
            score = w.probability or 0
            rows.append(f"| {number} | {w.word.strip()} | {w.start:.2f} | {w.end:.2f} | "
                        f"{score:.2f} {verdict(score)} |")
    report = "\n".join(rows) + "\n"
    OUT.mkdir(exist_ok=True)
    (OUT / f"{SONG}-words.md").write_text(report, encoding="utf-8")
    print(report)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        Path(os.environ["GITHUB_STEP_SUMMARY"]).write_text(report, encoding="utf-8")

if __name__ == "__main__":
    main()
