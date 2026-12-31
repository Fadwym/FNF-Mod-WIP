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
- Automated checks for the song metadata, level registration, chart note lanes and timestamps.
- A ZIP artifact containing the installable mod folder.

**Still in development:** custom Nova/Fizzgig in-game sprite atlases and animations, final stage art, vocals, intro sequence, and replacement menu UI. The song currently uses base-game character/stage identifiers as temporary compatibility placeholders. This build is a playable-song test target, not the finished Alpha 1.0 menu release.

## Installing a test build on Android

1. Open a successful run under [GitHub Actions](https://github.com/Fadwym/FNF-Mod-WIP/actions).
2. Download the `midnight-fuse-mod-<commit>` artifact.
3. Extract the ZIP; it contains a folder named `midnight-fuse`.
4. In Friday Night Funkin', open **Options → Open Data Folder**.
5. Open the `mods` folder and copy the whole `midnight-fuse` folder inside.
6. Make sure `_polymod_meta.json` is directly inside `mods/midnight-fuse/`.
7. Fully close and reopen the game, then check the mod list.

If **Open Data Folder** is unavailable in your build, don't guess a storage path; check the installation-specific instructions before moving files.

## Project structure

- `mods/midnight-fuse/` — installable V-Slice mod root, song data, level data and generated audio.
- `data/` — engine-neutral authoring definitions and preserved source chart.
- `scripts/` — audio generation and project validation.
- `.github/workflows/` — automated checks and packaging.

No base-game files are bundled here. Game assets are expected to be supplied by the user's licensed game installation or added under the permissions described by their respective owners.
