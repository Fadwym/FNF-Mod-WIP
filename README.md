# MIDNIGHT FUSE

An in-development Friday Night Funkin' V-Slice community mod.

> Not affiliated with Newgrounds and FNF team.

## Project goals

- Build Midnight Fuse as a V-Slice mod.
- Preserve the approved Nova and Fizzgig character designs.
- Create the song, chart, stage, menu experience, and original UI presentation.
- Validate and package the mod automatically with GitHub Actions.

## Development status

**Mod version: Alpha 1.0 in development.**

**Implemented in the current development build:**
- V-Slice mod metadata and Story Mode level registration.
- Midnight Fuse song metadata and Easy, Normal, and Hard chart data.
- Generated original instrumental and chart-synchronised synthetic placeholder vocals.
- Neon Rooftop stage background and character staging positions.
- Nova and Fizzgig Sparrow character definitions and generated atlas files based on the exact approved reference image.
- Automated checks for song data, stage layering, chart data, and generated character atlas/XML consistency.
- A single GitHub Actions artifact containing the installable mod folder.

**Important animation note:** the current character atlas is a procedural integration placeholder made by spatially deforming the approved flattened illustration. It is not a hand-drawn animation pass and does not independently articulate limbs. The final idle and singing poses still need layered artwork or separately drawn frames. The approved character source is `5a820dd2-eb90-4996-b182-971aee1efe38.png`.

**Still missing or unfinished:** custom intro and menu states, custom Freeplay presentation, Story Mode artwork, Settings and Credits screens, UI sound effects, final hand-drawn character animation, final recorded character vocals, and in-game verification of the latest stage/art package. The current build is a playable-song integration target, not the finished Alpha 1.0 menu release.

## Download the mod

1. Open [GitHub Actions](https://github.com/Fadwym/FNF-Mod-WIP/actions).
2. Open the newest successful **Midnight Fuse - Validate and Package** run.
3. Download the artifact named **Midnight-Fuse-Mod**.
4. Extract that ZIP once. It contains the `midnight-fuse/` mod folder directly.
5. Copy the whole `midnight-fuse` folder into the game's `mods` folder.

## Installing the mod on Android

1. Download and extract **Midnight-Fuse-Mod**.
2. In Friday Night Funkin', open **Options → Open Data Folder**.
3. Open the `mods` folder and copy the whole `midnight-fuse` folder inside.
4. Make sure `_polymod_meta.json` is directly inside `mods/midnight-fuse/`.
5. Fully close and reopen the game, then check the mod list.

If **Open Data Folder** is unavailable in your build, don't guess a storage path; check the installation-specific instructions before moving files.

## Project structure

- `mods/midnight-fuse/` — installable V-Slice mod root, song data, level data, stage art, and generated audio.
- `data/` — engine-neutral authoring definitions and preserved source chart.
- `scripts/` — asset generation and project validation.
- `.github/workflows/` — automated checks and packaging.

No base-game files are bundled here. Game assets are expected to be supplied by the user's licensed game installation or added under the permissions described by their respective owners.
