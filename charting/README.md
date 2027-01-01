# Charting system (sound dictionary)

Builds Hard-only V-Slice charts (2.0x, both characters identical) from timed lyric units.
It does not use audio detection. The old `scripts/chart_unstuck.py` is unchanged and still
runs in the main build, so charts made here are **not in the mod yet**.

## Files
- `sound_map.json`: which sounds press which direction.
- `songs/*.syllables.txt`: one file per song (English syllables or Japanese whole words).
- `chart_from_syllables.py`: writes `REPORT.md`, and `output/<song>-chart.json` once a song has no gaps.
- `test_charting.py`: checks every mapping.

## Add timings (on Android, in the GitHub website or app)
Open a file in `songs/`, tap the pencil, add one line per sung syllable, and commit.

    12.40 ka          checked against the audio
    12.85-13.60 o     held note
    1:02.5 te.ja      Japanese te
    ~14.10 see        not checked yet
    ? be              no time yet

These times are examples, not from either song. A completed syllable file is effectively the
lyrics in phonetic form, and this repository is public, so ask the artists before committing one.

## Change a mapping
Edit `sound_map.json`. A sound listed under two directions presses both. Then update
`CHORDS` or `SINGLE` in `test_charting.py` to match, or the test will fail.

## Split syllables
Sounds such as `nya`, `kya`, `gya` and `ryo` (consonant + y + vowel) are two notes: RIGHT,
then the vowel 0.12 seconds later. Enter them once with one time. `chi`, `shi`, `tsu`,
`cha` and `you` stay one note. The `THEN` block in `sound_map.json` lists split sounds.

## Japanese song
In `kono-yubi-tomare.syllables.txt`, enter one complete romanized lyric word per line.
Never split words into mora or syllables. Each whole word makes exactly one note, using
the last vowel in that word: a UP, i RIGHT, u DOWN, e LEFT, o DOWN. A standalone `n`
(ん) makes no note. Times marked with `~` are estimates and must be checked against audio.

## Sounds with two readings
`te.en` (tee) RIGHT, `te.ja` LEFT. `re.en` (ree) RIGHT, `re.ja` LEFT.
`ai` UP, `ai.time` RIGHT. Plain `te` and `re` are reported for you to choose.
Plain `ai` means UP.
Unassigned: `ga`, `n`, `nn`.

## English vowel sounds
Type the sound, not the spelling: "day" is `ay` (UP), "saw" is `aw` (UP), "her" is `er`
(LEFT), "boy" is `oy` or `oi` (DOWN and RIGHT). In Japanese, enter o and i as two lines.

## Run
The "Charting checks" workflow runs the tests and uploads the report and any charts.
