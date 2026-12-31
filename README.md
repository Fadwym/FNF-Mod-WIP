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
- A separate FNFC Chart Editor playtest package with a root-level `manifest.json`.
- A first V-Slice stage definition (`midnight-fuse-stage`) with a layered neon-rooftop blockout, parallax layers, platform accents, and Nova/Fizzgig staging positions.
- V-Slice 1.0.2 Sparrow character definitions for Nova and Fizzgig, with transparent PNG atlases generated from the approved character reference during CI.
- Initial idle and four directional animation entries so both characters can be loaded in-game. These are one-pose placeholders: all five entries currently reference the same source pose; proper singing and idle frame sequences remain to be drawn.
- Automated checks for song metadata, level registration, chart note lanes/timestamps, and FNFC archive contents.
- Separate ZIP artifacts for the installable mod folder and Chart Editor playtest file.

**Still in development:** full Nova/Fizzgig idle and singing frame sequences, final painted stage art and animated props, final character voice performances, intro sequence, and replacement menu UI. The current character atlases are first-pass cutouts from the approved single-pose reference, not finished animation sheets. The current stage is a geometric blockout using native V-Slice stage props. The song currently uses base-game character/stage identifiers as temporary compatibility placeholders. This build is a playable-song test target, not the finished Alpha 1.0 menu release.

## Choose the correct download

Open a successful run under [GitHub Actions](https://github.com/Fadwym/FNF-Mod-WIP/actions). It produces two different packages:

- **`midnight-fuse-chart-fnfc-<commit>`** — the `.fnfc` file for the game's Chart Editor/playtest flow. Use this when you want to open the chart file. It contains `manifest.json` at the archive root.
- **`midnight-fuse-mod-<commit>`** — the mod folder ZIP for installing through the game's mod system. Do **not** open this ZIP in the Chart Editor; extract it and install the folder as described below.

If the Chart Editor reports **“Could not locate manifest”**, make sure you downloaded the `midnight-fuse-chart-fnfc` artifact from the newest successful run, not an older chart export or the mod ZIP.

## Installing the mod folder on Android

1. Download the `midnight-fuse-mod-<commit>` artifact from a successful Actions run.
2. Extract the ZIP; it contains a folder named `midnight-fuse`.
3. In Friday Night Funkin', open **Options → Open Data Folder**.
4. Open the `mods` folder and copy the whole `midnight-fuse` folder inside.
5. Make sure `_polymod_meta.json` is directly inside `mods/midnight-fuse/`.
6. Fully close and reopen the game, then check the mod list.

If **Open Data Folder** is unavailable in your build, don't guess a storage path; check the installation-specific instructions before moving files.

## Project structure

- `mods/midnight-fuse/` — installable V-Slice mod root, song data, level data and generated audio.
- `data/` — engine-neutral authoring definitions and preserved source chart.
- `scripts/` — audio generation and project validation.
- `.github/workflows/` — automated checks and packaging.

No base-game files are bundled here. Game assets are expected to be supplied by the user's licensed game installation or added under the permissions described by their respective owners.
