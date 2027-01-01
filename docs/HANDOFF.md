# Handoff for the next assistant (ChatGPT or Claude), 1 January 2027

Read this, then `docs/PROJECT-STATUS.md` and `charting/README.md`. Work on branch `charting-system`
(`main` has none of it). The user works only from an Android phone.

## Rules set by the user
- V-Slice mod, not a website. Week 1: Unstuck (BBpanzu feat. starxrayne) and このゆびとまれ (LonePi).
- Hard only, 2.0x, both characters get the same notes, one shared audio file per song.
- Directions come from `charting/sound_map.json` and the user's own note chart. Do not guess; ask.
- Do not redesign Nova or Fizzgig. Sing LEFT: body left, head faces right. Sing RIGHT: the reverse.

## Do next, in this order
1. Check the "Word timing" run for `charting/lyrics/kono-yubi-tomare.txt`. Line 1 was heard at
   about 0:01.9; compare before trusting the times. Low confidence means check by ear.
2. Japanese chart: combine those times with the sound rules. Playtest 4 lines before the rest.
3. Unstuck chart: combine `charting/answers/unstuck-user-chart-2027-01-01.txt` with the times from the
   "Unstuck word timing" run. Line times end at 2:33; the song is about 3:25. Confirm with the user
   that the note chart is complete and current.
4. In `.github/workflows/build.yml`, replace the old `chart_unstuck.py` step only when both charts
   pass, or it overwrites them.
5. Playtest the stage fix. Then sprites: re-cut atlases (white boxes, neighbouring frames), draw the
   missing poses, sort the mixed-up source sheets. Then story-menu title image, menus, credits.

## Done but not tested in game
- Stage image scale and character positions, Unstuck artist name.
- `charting/drafts/`: line 1 of the Japanese song only, evenly spaced.

## Cautions
- Test package: "Draft chart test package" workflow (its Unstuck chart is still the old one).
- Do not claim compatibility with PeakSlice; unconfirmed.
- Ask before deleting anything. Avoid one-commit-per-word saving.
