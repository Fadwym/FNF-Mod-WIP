# Character art and animation pipeline

This project targets the official Friday Night Funkin' V-Slice mod format.

## Character production stages

1. **Design lock** — approve front/three-quarter silhouette, palette, outfit, face and stage scale for Nova and Fizzgig.
2. **Pose sheet** — draw neutral/idle plus LEFT, DOWN, UP and RIGHT singing poses. Check silhouette and readability at gameplay size.
3. **Frame animation** — create multiple frames for idle/dance and each singing direction; add hold/release timing where needed.
4. **Atlas export** — pack transparent PNG frames and matching Sparrow XML (or the atlas format supported by the selected game build).
5. **Character definition** — author the V-Slice character JSON with animation names, frame prefixes, offsets, camera offsets, scale and dance behaviour.
6. **In-game verification** — test alignment, animation switching, note ownership and camera framing in the target game build.

## Asset rules

- Keep source drawings layered and editable; export transparent PNGs.
- Do not scale individual frames inconsistently.
- Keep a consistent pivot/origin across every frame.
- Name animation prefixes consistently and validate every referenced prefix against the atlas.
- Store original art sources separately from generated atlases.
- Use only assets permitted for this project; record credits and attribution in `CREDITS.md`.

## Current state

No approved character reference sheet has been committed yet. Do not invent final character appearance from names alone. The HTML prototype is the reference for the song and presentation; the character designs need to be recovered/confirmed before final sprite production.
