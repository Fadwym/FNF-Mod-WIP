# MIDNIGHT FUSE

An in-development Friday Night Funkin' V-Slice community mod.

> Not affiliated with Newgrounds and FNF team.

## Project goals

- Convert the existing Midnight Fuse prototype into a real V-Slice mod.
- Create original characters Nova and Fizzgig, including complete animation frame sets.
- Build the song chart, instrumental/vocal audio, stage, HUD presentation and scripted effects.
- Package and validate the mod with GitHub Actions.

## Development status

**Mod version: Alpha 1.0** — first menu and presentation milestone. The Alpha 1.0 target includes the intro, main menu, Story Mode, Freeplay, Settings, Credits, UI transitions, and sound effects. This is a development target, not a claim that those features are already playable.

**Current build:** project validation and mod-folder ZIP packaging are configured. The current archive is an early scaffold containing mod metadata; it is not yet a playable release. Song audio, chart data, character atlases and the in-game presentation still need to be implemented.

## Installing a future test build on Android

1. Download the `midnight-fuse-mod-<commit>.zip` artifact from a successful GitHub Actions run.
2. Extract the ZIP. It should produce one folder named `midnight-fuse`.
3. Open Friday Night Funkin' and go to **Options → Open Data Folder**.
4. Open the `mods` folder inside the game data folder.
5. Copy the whole `midnight-fuse` folder into `mods`. Make sure `_polymod_meta.json` is directly inside `mods/midnight-fuse/`, not buried in another folder.
6. Fully close and reopen the game, then check its mod list.

If **Open Data Folder** is unavailable in your build, don't guess a storage path; tell us which FNF version/build you have and we'll check the correct route.

## Planned structure

- `mods/midnight-fuse/` — installable V-Slice mod root and metadata.
- `assets/` — original character art, animation atlases, stage art and audio sources.
- `data/` — source chart and authoring definitions.
- `scripts/` — generators and validation.
- `.github/workflows/` — automated checks and packaging.

No base-game files are bundled here. Game assets are expected to be supplied by the user's licensed game installation or added under the permissions described by their respective owners.
