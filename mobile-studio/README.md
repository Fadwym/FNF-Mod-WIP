# FNF Mobile Studio

A mobile-first PWA for making and editing Friday Night Funkin' charts.

## Simple workflow

1. **Song:** choose an MP3, WAV or OGG, listen to it, set song name, BPM and difficulty. You can also import an existing chart JSON.
2. **Edit chart:** use the vertical four-lane chart. Time runs downward. Scrolling the chart is safe by default. Turn on **PLACE** before tapping an empty lane to add a note. Tap a note to select it; drag it vertically or to another lane to move it. Use zoom and the millisecond jump controls to navigate precisely.
3. **Export:** export chart JSON, save a studio backup, or create a starter mod ZIP.

## Controls

- Arrow lanes: left, down, up, right.
- Empty chart space does not create notes unless **PLACE** mode is enabled. This prevents accidental notes while scrolling.
- Tap an existing note to select it; drag it to change its time and lane.
- Use **− / +** to zoom the timeline and **JUMP TO TIME (MS)** to seek to an exact timestamp.
- Playback speed can be reduced to 0.25×; chart timestamps remain in the original audio timebase.
- Drag a note to change its time and lane.
- Selected notes can have their time, lane and hold length edited below the chart.
- Undo, redo, duplicate, delete and mirrored player notes are available in the chart section.
- Play the song from the chart section to hear it while viewing the notes. Playback speed is adjustable without rewriting note timestamps. During playback, notes appear in the embedded playtest preview. Tap the receptors to register hits.

## Android

The PWA is intended to be deployed at `https://fadwym.github.io/FNF-Mod-WIP/`. Open it in Chrome and use **Install app** or **⋮ → Add to Home screen**. An Android APK workflow is also configured in the repository; test the APK on a real device before treating it as a release.

## Limitations

This is an early editor, not the official FNF engine. The vertical chart and playtest are simplified previews; exact engine timing, note types, events, BPM changes, assets and judgement behavior are not fully reproduced. Custom note graphics are not exported as in-game assets. The starter ZIP must be checked against the exact V-Slice/Polymod version. Audio playback depends on the browser being able to decode the chosen file. Project data is saved in browser storage on that device, so export backups regularly.


## Official FNF charting sprites
The editor now loads the actual note spritesheet (assets/notes.png) and receptor/strumline spritesheet (assets/noteStrumline.png) with their atlas XML metadata. The original hold-assets sheet is included at assets/NOTE_hold_assets.png. These are sourced from FunkinCrew/funkin.assets and are used for Friday Night Funkin' chart editing.

Opening disclaimer: Not affiliated with Newgrounds or the Friday Night Funkin' team.


Official hold-note assets: `assets/NOTE_hold_assets.png` is the sustain-note sprite sheet. Direction-specific hold-cover animation sheets and their XML atlases are included as `holdCoverBlue`, `holdCoverGreen`, `holdCoverPurple`, and `holdCoverRed`. Direction mapping follows the official Funkin' note style: down=blue, up=green, left=purple, right=red.
