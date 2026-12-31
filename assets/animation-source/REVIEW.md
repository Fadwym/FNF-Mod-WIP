# Midnight Fuse animation sheet audit

Source archive: [release To](https://github.com/Fadwym/Example/releases/tag/To)

All original files remain unchanged. This document maps the artwork by what is visibly depicted, not by its original folder or filename.

## Confirmed / strong candidates

| Actual content | Source file | Assessment |
|---|---|---|
| Nova idle, 12 frames | `nova/idle_grid_v3.png` | Best current Nova idle candidate; 4×3 grid. White background still needs removal and cells need consistent crop/anchor validation. |
| Nova idle, 12 frames | `nova/idle_grid.png` | Alternate Nova idle grid; 4×3, grey background. Prefer v3 for first processing test. |
| Nova sing RIGHT, 8 frames | `nova/singRIGHT.png` | Nova sequence; direction still needs frame-by-frame confirmation against the project's body/head rule. |
| Nova sing UP, 8 frames | `nova/singUP.png` | Nova sequence; needs crop/anchor and orientation validation. |
| Fizzgig sing DOWN, 12 frames | `fizzgig/singDOWN.png` | Correct character and 4×3 grid. |
| Fizzgig sing UP, 8 frames | `fizzgig/singUP.png` | Correct character and 8-frame strip. |
| Fizzgig sing RIGHT, 8 frames | `fizzgig/singRIGHT_v2.png` | Correct character; revised 8-frame strip. Compare with the original before choosing. |
| Fizzgig sing RIGHT, 8 frames | `fizzgig/singRIGHT.png` | Correct character; earlier 8-frame strip. |

## Misfiled or incomplete

| Source file | What it actually contains |
|---|---|
| `nova/singLEFT.png` | Nova four-direction contact sheet labelled LEFT/DOWN/UP/RIGHT; one pose per direction, not an animation sequence. |
| `nova/singDOWN.png` | Fizzgig four-direction contact sheet labelled LEFT/DOWN/UP/RIGHT; one pose per direction, not an animation sequence. |
| `nova/idle_grid_v2.png` | Fizzgig 8-frame performance/pose strip, not a confirmed idle loop. |
| `fizzgig/idle_grid.png` | Nova 8-frame idle-like strip. |
| `fizzgig/singLEFT.png` | Nova 8-frame sequence; potential Nova LEFT candidate, but direction must be validated frame-by-frame. |
| `other/sheet_00.png`, `other/sheet_01.png`, `other/sheet_04.png` | Exact duplicate copies (same Git blob SHA); one large static illustration showing both characters, not animation grids. |

## Current usable coverage

- **Nova:** 12-frame idle candidate, 8-frame RIGHT candidate, 8-frame UP candidate. A possible LEFT sequence is misfiled under Fizzgig and needs orientation validation. No confirmed DOWN sequence.
- **Fizzgig:** 12-frame DOWN, 8-frame UP, and 8-frame RIGHT candidates. No confirmed idle loop or LEFT sequence. The 8-frame performance strip under `nova/idle_grid_v2.png` is not accepted as idle without confirmation.

## Integration gates

Do not replace the procedural in-game atlases yet. Before integration, each selected sequence must pass:
1. Correct character identity and exact animation direction.
2. Frame count/order confirmed; no labels or neighboring frames inside a crop.
3. Background removed cleanly with transparent RGBA output (no grey/white matte).
4. Same frame canvas, scale, baseline and foot anchor across every frame.
5. LEFT/RIGHT project rule: body leans toward the named screen side while head/gaze faces the opposite direction.
6. Visual loop review for idle and timing/recovery review for singing.

The original source files are preserved as reference material. No frame has been fabricated or silently reassigned.
