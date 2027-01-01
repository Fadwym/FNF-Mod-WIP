# MIDNIGHT FUSE

An in-development Friday Night Funkin' V-Slice community mod.

> Not affiliated with Newgrounds and FNF team.

## Development status

**Vocal-chart repair in progress. Do not treat generated packages as a finished Alpha 1.0 release.**

- Week 1 contains **Unstuck** and **このゆびとまれ (Kono Yubi Tomare)**.
- Both songs use their shared full audio as the instrumental; no separate character vocal stems are required.
- The chart generator now analyses voiced regions and estimates vowel families instead of placing notes from the beat grid alone.
- Requested lane mapping: **A → UP**, **O → DOWN**, **EE → LEFT**, **I → RIGHT**.
- Both characters receive the same detected vocal timing and lane pattern.
- Only **Hard** difficulty is exposed. Hard scroll speed is set to **2.0x**.
- Partial drawn Nova and Fizzgig animation imports, generated health icons, and the custom stage are included.

### Important chart limitation

The vocal detector uses pYIN pitch/voicing detection and LPC formant estimates. This is a much more voice-focused starting point than beat-only charting, but it is still an acoustic heuristic, not a trained vocal-separation or phoneme-recognition model. Backing instruments can be mistaken for voice, and sung vowels can be classified incorrectly. The generated charts must be listened to and playtested; a successful Actions run only proves structural checks and packaging.

### Still unfinished

- Manual correction of vocal syllable timing and vowel lanes for both songs.
- In-game verification on the target FNF build.
- Story Mode dialogue, cutscenes, and a complete week presentation.
- Dedicated losing expressions for the health icons.
- Final drawn poses for every idle and singing direction.
- Complete custom menus, Freeplay presentation, Settings, Credits, and UI sound effects.

## Download a repair build

1. Open [GitHub Actions](https://github.com/Fadwym/FNF-Mod-WIP/actions).
2. Open the newest successful **Midnight Fuse - Validate and Package** run.
3. Download **Midnight-Fuse-Mod**.
4. Inside the downloaded artifact, use **Midnight-Fuse-PeakSlice.zip** for the mod manager. Its `_polymod_meta.json` is at the ZIP root (no extra wrapper folder).
5. The separate `package/midnight-fuse/` folder is for manual folder installation.
6. Treat it as a test build, not a finished release.

## Installing on Android

1. Download **Midnight-Fuse-PeakSlice.zip** from the artifact and extract it once.
2. Create/open a folder named `midnight-fuse` inside the game's `mods` folder.
3. Put the ZIP's contents directly inside `mods/midnight-fuse/`.
4. Make sure `_polymod_meta.json` is directly inside that folder, not inside another nested `midnight-fuse` folder.
5. Fully close and reopen the game, then check the mod manager.

If **Open Data Folder** is unavailable in your build, don't guess a storage path; check the installation-specific instructions before moving files.

## Project structure

- `mods/midnight-fuse/` — installable V-Slice mod root, songs, level, stage, characters, and audio.
- `assets/animation-source/` — preserved original animation source sheets.
- `scripts/` — asset generation and validation.
- `.github/workflows/` — automated checks and packaging.

No base-game files are bundled here.
