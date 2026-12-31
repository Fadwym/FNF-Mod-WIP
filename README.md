# MIDNIGHT FUSE

An in-development Friday Night Funkin' V-Slice community mod.

> Not affiliated with Newgrounds and FNF team.

## Development status

**Repair build in progress. Do not treat generated packages as a finished Alpha 1.0 release.**

Currently present:
- V-Slice mod metadata, two registered songs in the Week 1 level, chart data, and a custom stage definition.
- The shared **Unstuck** track and **このゆびとまれ (Kono Yubi Tomare)**, both encoded as V-Slice instrumentals.
- Automatically generated rhythm-aware charts for both tracks, with synchronized note timings for Nova and Fizzgig. No separate character vocal stems are generated.
- Partial drawn Nova and Fizzgig animation imports.
- Registered Nova and Fizzgig health icons generated from the approved character artwork.
- Automated structural checks and a GitHub Actions packaging workflow.

### Animation status

Supplied drawn sheets are imported where available. Missing directions now use one stable fallback pose repeated for the required frame count; they no longer use the old whole-image mesh deformation as a fake animation. Those directions remain placeholders until proper drawn frames are supplied. Imported sheet orientation and alignment still require in-game review.

### Still unfinished

- In-game verification and manual refinement of the automatically generated charts for Unstuck and このゆびとまれ.
- Story Mode dialogue, cutscenes, and a complete week presentation.
- Dedicated losing expressions for the health icons.
- Final drawn poses for every idle and singing direction.
- Complete custom menus, Freeplay presentation, Settings, Credits, and UI sound effects.
- In-game verification on the target FNF build, including stage loading and icon rendering.

A green GitHub Actions run confirms only that automated structural checks and packaging passed. It does not prove that the game loads or plays every asset correctly.

## Download a repair build

1. Open [GitHub Actions](https://github.com/Fadwym/FNF-Mod-WIP/actions).
2. Open the newest successful **Midnight Fuse - Validate and Package** run.
3. Download **Midnight-Fuse-Mod**.
4. Extract the ZIP once. It contains the `midnight-fuse/` mod folder.
5. Treat it as a test build, not a finished release.

## Installing on Android

1. Download and extract **Midnight-Fuse-Mod**.
2. In Friday Night Funkin', open **Options → Open Data Folder**.
3. Open the `mods` folder and copy the whole `midnight-fuse` folder inside.
4. Make sure `_polymod_meta.json` is directly inside `mods/midnight-fuse/`.
5. Fully close and reopen the game, then check the mod list.

If **Open Data Folder** is unavailable in your build, don't guess a storage path; check the installation-specific instructions before moving files.

## Project structure

- `mods/midnight-fuse/` — installable V-Slice mod root, song, level, stage, characters, and generated audio.
- `assets/animation-source/` — preserved original animation source sheets.
- `data/` — engine-neutral authoring definitions and source chart.
- `scripts/` — asset generation and validation.
- `.github/workflows/` — automated checks and packaging.

No base-game files are bundled here.
