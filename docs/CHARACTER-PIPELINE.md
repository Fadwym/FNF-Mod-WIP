# Character art and animation pipeline

This project targets the official Friday Night Funkin' V-Slice mod format.

## Character production stages

1. **Design lock** — use the approved root-level reference sheet `5a820dd2-eb90-4996-b182-971aee1efe38.png`.
2. **Pose sheet** — draw neutral/idle plus LEFT, DOWN, UP and RIGHT singing poses. Check silhouette and readability at gameplay size.
3. **Frame animation** — build multiple frames for idle/dance and each singing direction; add hold/release timing where needed.
4. **Atlas export** — pack transparent PNG frames and matching Sparrow XML.
5. **Character definition** — author V-Slice character JSON with animation names, frame prefixes, offsets, camera offsets, scale and dance behaviour.
6. **In-game verification** — test alignment, animation switching, note ownership and camera framing in the target game build.

## Asset rules

- Keep source drawings layered and editable; export transparent PNGs.
- Do not scale individual frames inconsistently.
- Keep a consistent pivot/origin across every frame.
- Name animation prefixes consistently and validate every referenced prefix against the atlas.
- Store original art sources separately from generated atlases.
- Use only assets permitted for this project; record credits and attribution in `CREDITS.md`.

## Current state

The approved source is one flattened illustration. The generator creates 32 atlas frames per character: an eight-frame idle loop and six frames for each singing direction. Frames use smooth spatial mesh deformation so the character bends and settles instead of simply rotating or scaling as one complete cutout.

This is still procedural animation, not hand-drawn character posing: it cannot independently articulate hidden limbs or invent unseen expressions. The next art pass should replace these procedural poses with dedicated layered drawings while preserving animation prefixes and pivots.
