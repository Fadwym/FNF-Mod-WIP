# Midnight Fuse — Menu & Presentation Design

**Mod milestone: Alpha 1.0** — first menu and presentation release target.


Status: implementation blueprint; visual direction locked.

## Art direction

- Keep Nova and Fizzgig's approved concept design unchanged.
- Core palette: near-black plum, deep violet, electric purple, hot pink, and warm atomic gold.
- Use bold outlines, clean high-contrast shapes, restrained glow, star/spark accents, and readable typography.
- The interface should feel like a polished rhythm-game menu, not a website or a mobile app mock-up.
- Keep important controls comfortably spaced and readable at 16:9 and on smaller screens.

## Opening sequence

Target length: approximately 6–8 seconds, skippable after the first beat.

1. Fade up from black with a quiet electrical hum.
2. A small violet spark traces a circular ring.
3. Nova enters from the left with a quick festive flourish; Fizzgig's gold orbit lines draw in from the right.
4. Their silhouettes briefly overlap behind the MIDNIGHT FUSE title.
5. The title snaps into focus with a short impact sound and a two-beat musical sting.
6. Transition to the title/menu screen. Confirm/Start skips the remainder.

Opening splash disclaimer, readable and not hidden:
"Not affiliated with Newgrounds and FNF team."

## Main menu

Primary entries, in this order:
1. STORY MODE
2. FREEPLAY
3. SETTINGS
4. CREDITS

The selected entry gets a clear highlight, small scale/position response, and a short scroll cue. Confirm plays a distinct accept sound and transitions with a brief violet/gold wipe. Back returns to the previous screen.

Menu composition:
- Left/center: large stacked menu choices.
- Right: Nova and Fizzgig as animated menu characters, with subtle idle motion.
- Background: dark plum gradient, soft star particles, faint orbit/ring motifs.
- Footer: version/build label and control hints.

## Story Mode

- Week/level card with title, short description, and character art.
- Song list for the selected level.
- Difficulty selector: EASY / NORMAL / HARD.
- Best score display only when a score exists.
- Confirm enters the selected song/level; Back returns to main menu.
- Initial content: Midnight Fuse / first song. Keep the structure expandable for future weeks.

## Freeplay

- Scrollable song list with a visible selection cursor.
- Song title, opponent/player preview, difficulty selector, best score and song length when known.
- Up/down changes selection; left/right changes difficulty where supported.
- Confirm starts the selected song; Back returns to main menu.
- Empty/unavailable song slots must not appear as fake playable entries.

## Settings

Use the engine's settings/options where possible rather than creating duplicate settings that do not affect gameplay.

Menu-specific presentation:
- Scroll speed / scroll direction: show the actual engine option if supported.
- Menu music volume and sound-effect volume: route to the engine audio settings.
- Controls: open the engine controls screen.
- Accessibility: preserve engine-supported options and readable contrast.
- Reset-to-defaults must ask for confirmation.

Every displayed setting must be connected to a real setting. Do not ship decorative toggles.

## Credits

Scrollable, grouped credits:
- Funkin' Crew / original game attribution as required by the game's terms.
- Midnight Fuse project and original character/art contributors.
- Music, sound, fonts, and external asset contributors.
- Special thanks.
Use explicit placeholders until contributor names and asset licenses are confirmed. Never invent credits.

## UI sound language

Create original short cues; do not use placeholder silence as if an effect were finished.

- ui_scroll: soft tick / sparkle, played only when selection changes.
- ui_confirm: warm low hit plus bright chime.
- ui_back: short descending airy tone.
- ui_cancel: muted click.
- ui_transition: short filtered whoosh.
- intro_sting: original two-beat logo sting.
- menu_music: original loop, seamless if possible.

All menu SFX and music must respect the game's volume settings. Avoid excessive loudness and repeated sounds while a key is held.

## Input and navigation

- Keyboard: arrows/WASD to navigate; Enter confirm; Escape back.
- Controller: D-pad/stick navigate; confirm/back buttons follow engine conventions.
- Touch: large tap targets; scrolling lists support touch drag; no hover-only information.
- Selection changes must be deterministic and must not trigger multiple sounds per frame.

## Technical implementation notes

- Target the official V-Slice mod format and its supported scripted menu/state APIs.
- Keep menu assets under the current V-Slice UI asset layout and scripts in the supported source/script location for the target game version.
- Use the engine's native transitions, input, audio, save data, and options APIs wherever possible.
- Query/preload all custom assets used by scripted states before transitions to avoid loading stalls.
- Do not replace the game with an HTML page. HTML remains a reference/prototype only.
- Keep each screen navigable with keyboard, controller, and touch where the engine supports them.

## Build order

1. Confirm the target V-Slice game/API version and script compiler format.
2. Implement title/intro and main menu navigation.
3. Implement Story Mode and Freeplay selection flows.
4. Wire Settings and Credits.
5. Add original UI sound assets and menu music.
6. Add character idle animations and screen transitions.
7. Validate in-game at desktop and mobile aspect ratios; test every button and Back path.
