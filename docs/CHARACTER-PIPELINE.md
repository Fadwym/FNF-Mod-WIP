# Character art and animation pipeline

This project targets the official Friday Night Funkin' V-Slice mod format.

## Character production stages

1. **Design lock** — use the approved Nova and Fizzgig reference sheet in `assets/characters/character-reference.png`.
2. **Pose sheet** — draw neutral/idle plus LEFT, DOWN, UP and RIGHT singing poses. Check silhouette and readability at gameplay size.
3. **Frame animation** — build multiple frames for idle/dance and each singing direction; add hold/release timing where needed.
4. **Atlas export** — pack transparent PNG frames and matching Sparrow XML.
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

The approved reference sheet is committed. The atlas generator now creates four-frame idle loops and two-frame directional motion passes for Nova and Fizzgig. These are real animated atlas frames made from the approved art, but the directional passes are procedural movement accents rather than finished hand-drawn singing poses. The next art pass should replace those directional accents with dedicated pose drawings while preserving the same animation prefixes and pivots.
