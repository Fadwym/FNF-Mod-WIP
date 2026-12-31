# MIDNIGHT FUSE

An in-development Friday Night Funkin' V-Slice community mod.

> Not affiliated with Newgrounds or the Friday Night Funkin' team.

## Project goals

- Convert the existing Midnight Fuse prototype into a real V-Slice mod.
- Create original characters Nova and Fizzgig, including complete animation frame sets.
- Build the song chart, instrumental/vocal audio, stage, HUD presentation and scripted effects.
- Package and validate the mod with GitHub Actions.

## Development status

**Mod version: Alpha 1.0** — first menu and presentation milestone. The Alpha 1.0 target includes the intro, main menu, Story Mode, Freeplay, Settings, Credits, UI transitions, and sound effects. This is a development target, not a claim that those features are already playable.

**Phase 0 — project bootstrap.** This repository is being set up for reproducible builds. The HTML prototype is a design/reference source, not the finished game.

### Planned structure

- `assets/` — original character art, animation atlases, stage art and audio sources.
- `data/` — V-Slice song, character, stage and level definitions.
- `scripts/` — generators and validation.
- `.github/workflows/` — automated checks and packaging.

No base-game files are bundled here. Game assets are expected to be supplied by the user's licensed game installation or added under the permissions described by their respective owners.
