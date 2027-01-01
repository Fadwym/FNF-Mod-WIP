#!/usr/bin/env python3
"""Build a Hard-only V-Slice chart from timed whole words and sound_map.json.

Syllable file, one per line:  TIME SOUND
  12.40 ka          checked against the audio
  12.85-13.60 o     held note
  1:02.5 te.ja      variant of a sound that has two readings
  ~14.10 see        draft time, not checked yet
  ? be              no time yet (no chart is written)
"""
import argparse, json, re, sys
from pathlib import Path

LANES = {"LEFT": 0, "DOWN": 1, "UP": 2, "RIGHT": 3}
MIN_GAP_MS = 105  # same limit as scripts/validate_project.py
SPLIT_MS = 120  # delay before the second note of a split syllable

def ms(text):
    m, _, s = text.rpartition(":")
    return round((int(m or 0) * 60 + float(s)) * 1000)

MORA = re.compile(r"(?:sh|ch|ts|[kgsztdnhbpmyrwfj])?([aiueo])")
VOWEL_LANE = {"a": 2, "i": 3, "u": 1, "e": 0, "o": 1}

def japanese_moras(sound):
    """Split romanized Japanese into mora units."""
    units, i = [], 0
    consonants = "kgsztdnhbpmyrwfj"
    while i < len(sound):
        ch = sound[i]
        if ch in consonants and i + 1 < len(sound) and sound[i + 1] == ch and ch != "n":
            units.append("Q")  # small っ
            i += 1
            continue
        if ch == "n" and (i + 1 == len(sound) or sound[i + 1] not in "aiueo"):
            units.append("n")
            i += 1
            continue
        if ch in "aiueo":
            units.append(ch)
            i += 1
            continue
        onset = ""
        if sound.startswith(("sh", "ch", "ts"), i):
            onset = sound[i:i + 2] if sound.startswith(("sh", "ch"), i) else "ts"
            i += len(onset)
        elif ch in consonants:
            onset = ch
            i += 1
        if i < len(sound) and sound[i] == "y" and i + 1 < len(sound) and sound[i + 1] in "aiueo":
            onset += "y"
            i += 1
        if i < len(sound) and sound[i] in "aiueo":
            units.append(onset + sound[i])
            i += 1
        else:
            units.append(onset or sound[i:])
            if not onset:
                i = len(sound)
    return units

def japanese_steps(sound, table):
    """Return one lane per mora; ん follows the previous lane, っ the next."""
    units = japanese_moras(sound)
    steps = []
    for index, unit in enumerate(units):
        vowel = next((c for c in reversed(unit) if c in "aiueo"), None)
        if vowel:
            lane = VOWEL_LANE[vowel]
        elif unit == "n" and steps:
            lane = next(iter(steps[-1]))
        elif unit == "Q" and index + 1 < len(units):
            next_vowel = next((c for c in reversed(units[index + 1]) if c in "aiueo"), None)
            lane = VOWEL_LANE[next_vowel] if next_vowel else (next(iter(steps[-1])) if steps else 1)
        elif steps:
            lane = next(iter(steps[-1]))
        else:
            lane = 1
        steps.append({lane})
    return steps

def load_map(path):
    """sound -> list of steps; each step is the set of lanes pressed together."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    then = data.pop("THEN", {})
    table = {}
    for direction, sounds in data.items():
        for sound in sounds:
            table.setdefault(sound.lower(), [set()])[0].add(LANES[direction])
    for sound, directions in then.items():
        table[sound.lower()] = [{LANES[x]} for x in directions]
    return table

HERE = Path(__file__).resolve().parent
# word file name -> song id used by the mod
SONGS = {"unstuck": "midnight-fuse", "kono-yubi-tomare": "kono-yubi-tomare"}

def build(path, table, japanese=False):
    """Read one syllable file. Returns the notes and everything still unresolved."""
    entries, unknown, untimed, errors, drafts = [], {}, [], [], 0
    for n, raw in enumerate(Path(path).read_text(encoding="utf-8-sig").splitlines(), 1):
        line = raw.split("#")[0].strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) != 2:
            errors.append(f"line {n}: expected TIME SOUND, got '{line}'")
            continue
        when, sound = parts[0], parts[1].lower()
        steps = japanese_steps(sound, table) if japanese else table.get(sound)
        if steps is None:
            unknown.setdefault(sound, []).append(n)
        if when == "?":
            untimed.append(n)
            continue
        drafts += when.startswith("~")
        try:
            start, _, end = when.lstrip("~").partition("-")
            t = ms(start)
            length = ms(end) - t if end else 0
            if end and length <= 0:
                raise ValueError
        except ValueError:
            errors.append(f"line {n}: bad time '{when}'")
            continue
        entries.append((t, length, sound, n, steps or []))

    notes, busy = [], {}
    entries.sort(key=lambda e: (e[0], e[3]))
    for index, (t, length, sound, n, steps) in enumerate(entries):
        if japanese and len(steps) > 1:
            next_t = entries[index + 1][0] if index + 1 < len(entries) else t + SPLIT_MS * len(steps)
            spacing = min(SPLIT_MS, max(45, (next_t - t) / len(steps)))
        else:
            spacing = SPLIT_MS
        for step, lanes in enumerate(steps):
            start = t + round(step * spacing)
            # only the last part of a split syllable is held
            hold = max(0, length - step * SPLIT_MS) if step == len(steps) - 1 else 0
            for lane in sorted(lanes):
                if japanese:
                    start = max(start, busy.get(lane, -10**9) + MIN_GAP_MS)
                elif start - busy.get(lane, -10**9) < MIN_GAP_MS:
                    errors.append(f"line {n}: '{sound}' overlaps the previous note in the same direction")
                    continue
                busy[lane] = start + hold
                for side in (0, 4):  # both characters
                    note = {"t": start, "d": lane + side}
                    if hold:
                        note["l"] = hold
                    notes.append(note)
    notes.sort(key=lambda x: (x["t"], x["d"]))

    return {"notes": notes, "words": len(entries), "unknown": unknown,
            "untimed": untimed, "errors": errors, "drafts": drafts}

def problems(result, table):
    out = []
    if not (result["words"] or result["untimed"] or result["errors"]):
        out.append("MISSING LYRICS: no words entered yet")
    for sound, lines in result["unknown"].items():
        variants = [k for k in table if k.startswith(sound + ".") or sound.startswith(k + ".")]
        hint = f" (choose one of: {', '.join(sorted(variants))})" if variants else ""
        out.append(f"NEEDS YOUR DECISION: '{sound}' on line(s) {', '.join(map(str, lines))}{hint}")
    if result["untimed"]:
        out.append(f"NEEDS A TIME: {len(result['untimed'])} word(s), first on line {result['untimed'][0]}")
    out += [f"ERROR: {e}" for e in result["errors"]]
    return out

def to_chart(notes):
    return {"version": "2.0.0", "scrollSpeed": {"hard": 2.0}, "events": [],
            "notes": {"hard": notes}, "generatedBy": "Midnight Fuse sound dictionary"}

def main():
    p = argparse.ArgumentParser(description="Check lyric-unit files and build draft charts.")
    p.add_argument("--report", default=HERE / "REPORT.md")
    p.add_argument("--out", default=HERE / "output")
    p.add_argument("--map", default=HERE / "sound_map.json")
    a = p.parse_args()
    table = load_map(a.map)
    report = ["# Charting report", "", "Generated by `chart_from_syllables.py`.", ""]
    failed = False
    for name, song_id in SONGS.items():
        result = build(HERE / "songs" / f"{name}.syllables.txt", table, name == "kono-yubi-tomare")
        found = problems(result, table)
        report += [f"## {name} (`{song_id}`)", ""]
        if found:
            report += ["No chart written.", ""] + [f"- {x}" for x in found]
            failed = failed or bool(result["errors"])
        else:
            Path(a.out).mkdir(parents=True, exist_ok=True)
            target = Path(a.out) / f"{song_id}-chart.json"
            target.write_text(json.dumps(to_chart(result["notes"]), indent=2) + "\n", encoding="utf-8")
            report.append(f"- Chart written: {result['words']} words, {len(result['notes'])} notes")
        report.append(f"- Timestamps marked unchecked (`~`): {result['drafts']}")
        report.append("")
    Path(a.report).write_text("\n".join(report), encoding="utf-8")
    print("\n".join(report))
    if failed:
        sys.exit(1)

if __name__ == "__main__":
    main()
