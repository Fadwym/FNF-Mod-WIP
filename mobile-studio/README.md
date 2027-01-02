# FNF Mod Studio

A mobile-first browser/PWA workspace for importing and editing complete Friday Night Funkin' mod projects.

## Supported project families

The workspace is designed to recognize and preserve projects from:
- **Psych Engine**
- **Codename Engine**
- **Official FNF / Polymod**

Detection is heuristic and based on common metadata and directory signatures. A label is a best-effort identification, not proof that every engine feature is supported. If signatures overlap, the workspace reports multiple signatures rather than silently converting the project.

## Current workflow

1. **Import** a mod as a ZIP archive, or choose a folder where the browser supports directory selection.
2. **Explore** the full file list and search paths.
3. **Edit** text, JSON, XML, scripts and configuration files in the built-in editor. Images and audio can be previewed. Other file types are preserved unchanged and can be downloaded.
4. **Charts** lists likely chart/song JSON files for quick access; opening one takes you to its original file.
5. **Export ZIP** rebuilds the project with the same relative paths, retaining files that were not edited.

The app does not install or patch a mod into a game. Exported projects should be tested with the exact engine/version they target.

## Mobile and storage

- Import/export runs in the browser on the device.
- ZIP reading and writing use the bundled JSZip library; the library is included locally for offline use.
- Large projects may exceed available browser memory, especially on phones. Export a backup before experimenting and keep the original archive.
- Imported data is held in the current page session. Closing or reloading the page can discard edits; export your edited ZIP before leaving.
- Folder import depends on browser support for directory file selection. ZIP import is the recommended route.

## Current limitations

This is the first multi-engine workspace foundation, not a complete visual editor for every engine feature. Arbitrary text/JSON/script files are editable, and common assets can be previewed, but specialized character, stage, animation, dialogue, atlas, event and engine-specific chart editors are not yet implemented. Scripts are edited as source text; they are not executed in the browser. Unknown/binary files are preserved as-is in exports.

The project explorer does not guarantee that an imported mod will run. Keep engine-specific structure and metadata intact, and validate exported mods in the matching FNF engine.

## Assets and disclaimer

The editor includes FNF visual assets for use in this FNF modding workspace. Opening disclaimer: **Not affiliated with Newgrounds or the Friday Night Funkin' team.**

JSZip is bundled under its MIT license; see `assets/JSZIP-LICENSE.txt`.
