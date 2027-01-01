# Project status (1 January 2027)

Read this first in a new conversation. Charting details: `charting/README.md`.

## Goal
A V-Slice mod, playable from an Android phone. Week 1: Unstuck (Starxrayne) and
このゆびとまれ (LonePi feat. 重音テト). Hard only, 2.0x, Nova and Fizzgig in sync,
one shared audio file per song, no vocal stems.

## Character rules (do not redesign)
Reference art: `5a820dd2-eb90-4996-b182-971aee1efe38.png`. Real drawn frames, not
rotated or stretched stills. Sing LEFT: body leans left, head and gaze face right.
Sing RIGHT: body leans right, head and gaze face left. Applies to idle too.

## Known problems (found by reading the code; not tested in game)
- Stage prop `scale` [3000, 1900] multiplies the image size. Try [2, 2].
- Character positions mark the feet and are too high. Base game floor: bf [990, 885],
  dad [335, 885], gf [750, 787].
- Built sprite atlases have white boxes, frame numbers and slices of other frames.
- Nova LEFT and DOWN, and Fizzgig idle and LEFT, are a single still image.
- Source sheets are mixed up, e.g. `nova/singDOWN.png` shows Fizzgig and
  `fizzgig/singLEFT.png` shows Nova.
- `images/storymenu/titles/week1.png` is missing.
- Unstuck metadata gives the artist as "Unstuck"; it is Starxrayne. BPMs unverified.
- The old chart generator puts drum and instrument hits in the vowel lanes.
- PeakSlice v1.5 compatibility is unconfirmed.

## Next steps
1. Enter syllables and timings (`charting/songs/`). Neither song has any yet.
2. When a chart passes, replace the `chart_unstuck.py` step in `build.yml`, or it will
   overwrite the new chart. Keep both lines until both songs are ready.
3. Fix stage and positions as a separate change, then the sprites.
4. Check permission for both songs and fill in `CREDITS.md`.

## Unstuck: where we are
- The user pasted the lyrics in chat on 1 January 2027. They are deliberately not stored
  here, so keep your own copy.
- Next: start and end times for each line of Verse 1. The chart data then holds only
  times and directions, and evenly spaced times within a line are a draft to correct.

## Sound decisions (English), settled by the user
"day" UP, "saw" UP, "her" LEFT, "boy" DOWN and RIGHT.

## Lyrics handling (both songs)
- Lyrics for both songs were pasted in chat on 1 January 2027 and are deliberately not
  stored here. Keep your own copy.
- Unstuck: leave out section headings and the echoes in brackets.

## Open questions for このゆびとまれ
1. Should every Japanese E-row sound be LEFT? As written, `e`, `me`, `se` and `be`
   are the English "ee" readings (RIGHT).
2. Should other unlisted Japanese syllables (for example `su`) follow their vowel:
   A UP, I RIGHT, U DOWN, E LEFT, O DOWN?
3. Where do `ga` and `n` (ん) go? A note, or no note?

## Split rule (set by the user)
`nya` is RIGHT then UP, as two notes. Applied to consonant + y + vowel only.
Confirmed by the user: Japanese syllables follow their vowel (`n` alone makes no note).
The user reports beats and sound effects at the start (song not specified). They get no notes;
measure all times from the very start of the audio file.

## Timing collected
- このゆびとまれ: line 1 starts at about 0:01.9 (user, by ear).
- Line 2 starts at about 0:05.8. A draft chart of line 1 only is in `charting/drafts/` (evenly spaced, not checked in game).
- Playtest 1: the draft was "a bit late" in game. Line 1 moved 200 ms earlier (first note 1.7 s).

## Word timing tool
`charting/align.py` (workflow "Word timing") estimates word times for the Japanese song from
`charting/lyrics/kono-yubi-tomare.txt`, which the user adds. The user is fine with that being public.
