# Character art and animation pipeline

This project targets the official Friday Night Funkin' V-Slice mod format.

## Approved character source

Use only the approved root-level reference sheet:

`5a820dd2-eb90-4996-b182-971aee1efe38.png`

Keep Nova and Fizzgig's identities, colors, silhouettes, accessories, and costume details consistent with that source. Do not substitute unrelated artwork or redraw them from memory.

## Required final animation workflow

1. **Design lock** — preserve the approved character designs.
2. **Pose sheet** — create independently drawn neutral/idle plus LEFT, DOWN, UP, and RIGHT singing poses for each character.
3. **Frame animation** — draw multiple frames for idle/dance and each singing direction, including anticipation, held pose, and recovery where appropriate.
4. **Atlas export** — pack transparent PNG frames and matching Sparrow XML with consistent pivots.
5. **Character definition** — author V-Slice character JSON with animation names, frame prefixes, offsets, camera offsets, scale, and dance behaviour.
6. **In-game verification** — test alignment, animation switching, note ownership, and camera framing in the target game build.

## Asset rules

- Keep source drawings layered and editable; export transparent PNGs.
- Do not scale individual frames inconsistently.
- Keep a consistent pivot/origin across every frame.
- Name animation prefixes consistently and validate every referenced prefix against the atlas.
- Store original art sources separately from generated atlases.
- Use only assets permitted for this project; record credits and attribution in `CREDITS.md`.

## Honest current status

The approved source is one flattened illustration. The current generator produces a **procedural placeholder atlas** by spatially deforming that cutout. It does not create genuine new drawings, independently articulate limbs, or invent unseen expressions. It must not be described as finished hand-drawn animation.

The atlas remains a temporary integration test, not the requested redraw. Final poses still require layered artwork or separately drawn frames. The generator packs 32 frames into a 4-column by 8-row atlas (2048x5120), avoiding the old 20,480px vertical strip. Validation checks RGBA mode, atlas dimensions, all frame names, frame bounds, and every JSON animation prefix.
