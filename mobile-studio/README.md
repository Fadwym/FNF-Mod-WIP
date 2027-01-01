# FNF Mobile Studio

A mobile-first PWA for editing Friday Night Funkin' V-Slice chart JSON, previewing a song, and exporting a starter mod ZIP.

## Current early-build features

- Import/export chart JSON with the V-Slice `notes.easy`, `notes.normal`, and `notes.hard` structure.
- Eight chart lanes, timestamp editing, lane changes, hold lengths, snapping, zoom, horizontal song navigation, add, drag, duplicate, delete, undo and redo.
- Custom per-note visual style preview (classic, outline, diamond, circle) and a selectable palette.
- Local audio loading and playback.
- A basic falling-note playtest with touch receptors and keyboard controls.
- Local autosave, studio-project backup, and starter ZIP export.
- Import a mod ZIP to extract its first matching `*-chart.json` for editing.
- Installable PWA with a service worker for offline app-shell use.

## Open on Android

The deployed app URL will be:

`https://fadwym.github.io/FNF-Mod-WIP/`

The Pages workflow attempts to enable GitHub Pages automatically. If GitHub asks for setup, open repository **Settings → Pages** and set **Source** to **GitHub Actions**. Then let the Mobile Studio Pages workflow deploy. Then open the URL in Chrome and use **Install app** or Chrome's **⋮ → Add to Home screen**.

## How to use

1. Open **Chart editor** and import a V-Slice chart JSON, or start a new chart.
2. Select a difficulty, BPM and snap division.
3. Tap an empty lane to add a note. Drag a note to move it. Use the timeline seek slider to move through the song.
4. Select a note to change its timestamp, lane, hold length, custom label and preview shape.
5. Choose an audio file to listen while editing.
6. Use **Playtest** for a simple visual timing preview. Tap the four receptors or use A/S/W/D or arrow keys.
7. Use **Mod maker** to create a starter ZIP. Keep a separate backup of your original project.

## Important limitations

This is an early editor, not the official FNF engine. It does not yet render all FNF note types, events, BPM changes, character/stage assets, shaders, receptors, or the exact in-game judgement/scroll physics. The note style and custom label controls are studio preview metadata; only standard note time, lane and hold length are written into the V-Slice chart JSON. The mod ZIP is a starter template and must be checked against the exact V-Slice/Polymod version you use. Importing a mod ZIP extracts a chart for editing; it does not yet preserve every asset when rebuilding.

Audio preview and chart playtest are approximate; verify exported charts in the actual game before sharing. Your project is saved in browser storage on that device, so export backups regularly. The ZIP feature loads JSZip from a CDN and needs an internet connection the first time.

## Android APK

The Capacitor wrapper configuration and APK workflow are included as the next packaging step. The PWA is the first target; the APK should be tested on a real Android device before it is treated as a release.
