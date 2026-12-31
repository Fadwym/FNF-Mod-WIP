# MIDNIGHT FUSE

An in-development Friday Night Funkin' V-Slice community mod.

> Not affiliated with Newgrounds and FNF team.

## Project goals

- Convert the existing Midnight Fuse prototype into a real V-Slice mod.
- Create original characters Nova and Fizzgig, including complete animation frame sets.
- Build the song chart, instrumental/vocal audio, stage, HUD presentation and scripted effects.
- Package and validate the mod with GitHub Actions.

## Development status

**Mod version: Alpha 1.0.** The target includes the intro, main menu, Story Mode, Freeplay, Settings, Credits, UI transitions, and sound effects.

**Implemented in the current development build:**
- V-Slice mod metadata and Story Mode level registration.
- Midnight Fuse song metadata and V-Slice chart data.
- Easy, Normal and Hard chart note sets converted from the preserved 132 BPM source patterns.
- A generated original instrumental, encoded as `Inst.ogg` by GitHub Actions.
- A chart-synchronised synthetic vocal stem, encoded as `Voices.ogg` by GitHub Actions. Player-side and opponent-side notes use distinct vowel-like synth timbres; these are placeholder vocals, not final recorded character performances.
- A first V-Slice stage definition (`midnight-fuse-stage`) with a layered neon-rooftop blockout, parallax layers, platform accents, and Nova/Fizzgig staging positions.
- V-Slice 1.0.2 Sparrow character definitions for Nova and Fizzgig, with transparent PNG atlases generated from the exact approved GitHub reference image during CI.
- Initial idle and four directional animation entries. The current generated poses preserve the approved character artwork but use procedural movement accents; dedicated drawn singing poses remain unfinished.
- Automated checks for song metadata, level registration, chart note lanes/timestamps, and packaged character/audio files.
- One GitHub Actions artifact containing the installable mod folder. The downloaded artifact ZIP is the mod package; there are no separate chart-editor or source-snapshot downloads.

**Still in development:** full Nova/Fizzgig idle and singing frame sequences, final painted stage art and animated props, final character voice performances, intro sequence, and replacement menu UI. The current stage is a geometric blockout using native V-Slice stage props. The song currently uses base-game character/stage identifiers as temporary compatibility placeholders. This build is a playable-song test target, not the finished Alpha 1.0 menu release.

## Download the mod

1. Open [GitHub Actions](https://github.com/Fadwym/FNF-Mod-WIP/actions).
2. Open the newest successful **Midnight Fuse - Validate and Package** run.
3. Download the single artifact named **Midnight-Fuse-Mod**.
4. Extract that ZIP once. It contains the `midnight-fuse/` mod folder directly.
5. Copy the whole `midnight-fuse` folder into the game's `mods` folder.

There is no separate Chart Editor file or source-snapshot artifact to choose from anymore.

## Installing the mod on Android

1. Download and extract **Midnight-Fuse-Mod**.
2. In Friday Night Funkin', open **Options → Open Data Folder**.
3. Open the `mods` folder and copy the whole `midnight-fuse` folder inside.
4. Make sure `_polymod_meta.json` is directly inside `mods/midnight-fuse/`.
5. Fully close and reopen the game, then check the mod list.

If **Open Data Folder** is unavailable in your build, don't guess a storage path; check the installation-specific instructions before moving files.

## Project structure

- `mods/midnight-fuse/` — installable V-Slice mod root, song data, level data and generated audio.
- `data/` — engine-neutral authoring definitions and preserved source chart.
- `scripts/` — audio generation and project validation.
- `.github/workflows/` — automated checks and packaging.

No base-game files are bundled here. Game assets are expected to be supplied by the user's licensed game installation or added under the permissions described by their respective owners.
