#!/usr/bin/env python3
"""Structural checks for the Midnight Fuse V-Slice mod."""
from pathlib import Path
import json, sys, xml.etree.ElementTree as ET
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
MOD=ROOT/"mods"/"midnight-fuse"
ERRORS=[]
DIRECTIONS=("singLEFT","singDOWN","singUP","singRIGHT")

def load(path):
    try: return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        ERRORS.append(f"{path.relative_to(ROOT)}: {exc}")
        return None

def check_atlas(character,data):
    image=MOD/f"images/characters/{character}.png"
    xml=MOD/f"images/characters/{character}.xml"
    if not image.is_file() or not xml.is_file():
        ERRORS.append(f"Missing {character} atlas or XML."); return
    try:
        with Image.open(image) as im:
            if im.mode!="RGBA" or im.size!=(3584,3840):
                ERRORS.append(f"{character} atlas must be RGBA 3584x3840.")
        root=ET.parse(xml).getroot()
        actual={n.attrib.get("name") for n in root.findall("SubTexture")}
        counts=({"idle":12,"singLEFT":6,"singDOWN":6,"singUP":8,"singRIGHT":8}
                if character=="nova" else
                {"idle":8,"singLEFT":6,"singDOWN":12,"singUP":8,"singRIGHT":8})
        expected={f"{p}{i:04d}" for p,count in counts.items() for i in range(count)}
        if actual!=expected: ERRORS.append(f"{character} atlas frame names mismatch.")
        for a in data.get("animations",[]):
            if a.get("prefix") and not any(n and n.startswith(a["prefix"]) for n in actual):
                ERRORS.append(f"{character} animation prefix {a['prefix']} missing.")
    except Exception as exc: ERRORS.append(f"Could not validate {character} atlas: {exc}")

def check_chart(song_id):
    folder=MOD/"data/songs"/song_id
    meta=load(folder/f"{song_id}-metadata.json")
    chart=load(folder/f"{song_id}-chart.json")
    if not meta or not chart: return
    if meta.get("version")!="2.2.4" or chart.get("version")!="2.0.0":
        ERRORS.append(f"{song_id} has incompatible V-Slice versions.")
    if meta.get("playData",{}).get("difficulties")!=["hard"]:
        ERRORS.append(f"{song_id} must expose Hard difficulty only.")
    if set(chart.get("notes",{}))!={"hard"}:
        ERRORS.append(f"{song_id} chart must contain Hard notes only.")
        return
    notes=chart["notes"]["hard"]
    if not isinstance(notes,list) or len(notes)<16:
        ERRORS.append(f"{song_id} Hard chart has too few notes."); return
    previous=-1
    seen=set()
    last_by_lane={}
    for note in notes:
        t,d=note.get("t"),note.get("d")
        if not isinstance(t,(int,float)) or t<previous:
            ERRORS.append(f"{song_id} notes are not timestamp-sorted."); break
        previous=t
        if d not in range(8):
            ERRORS.append(f"{song_id} has invalid lane {d}."); break
        key=(t,d)
        if key in seen:
            ERRORS.append(f"{song_id} has an exact duplicate note at {t}ms lane {d}."); break
        seen.add(key)
        if d in last_by_lane and t-last_by_lane[d]<105:
            ERRORS.append(f"{song_id} has repeated lane {d} notes less than 105ms apart.")
            break
        last_by_lane[d]=t
    grouped={}
    for n in notes: grouped.setdefault(n["t"],set()).add(n["d"])
    for t,lanes in grouped.items():
        bases={lane % 4 for lane in lanes}
        for base in bases:
            if base not in lanes or base+4 not in lanes:
                ERRORS.append(f"{song_id} note at {t}ms is not synchronized across both characters.")
                break
        if ERRORS: break
    if chart.get("scrollSpeed",{}).get("hard",0)<1.5:
        ERRORS.append(f"{song_id} Hard scroll speed must be at least 1.5x.")
    print(f"OK multi-detector chart {song_id}: {len(notes)} notes; hard only; duplicates checked")

def main():
    for base in (ROOT/"data",MOD):
        if base.exists():
            for path in base.rglob("*.json"):
                load(path)
    level=load(MOD/"data/levels/midnight-fuse.json")
    stage=load(MOD/"data/stages/midnight-fuse-stage.json")
    if level:
        songs=level.get("songs",[])
        if set(songs)!={"midnight-fuse","kono-yubi-tomare"}:
            ERRORS.append("Week 1 must register exactly the two planned songs.")
        for song in songs: check_chart(song)
    if stage:
        if stage.get("version")!="1.0.2" or not stage.get("props"):
            ERRORS.append("Stage data must be 1.0.2 and contain props.")
        chars=stage.get("characters",{})
        if not all(x in chars for x in ("bf","dad","gf")):
            ERRORS.append("Stage is missing required V-Slice character roles.")
        elif chars["gf"].get("zIndex",0)>=min(chars["bf"].get("zIndex",0),chars["dad"].get("zIndex",0)):
            ERRORS.append("Girlfriend must render behind Nova and Fizzgig.")
        if len(stage.get("props",[]))!=1 or stage["props"][0].get("assetPath")!="stages/neon-rooftop":
            ERRORS.append("Stage must use the neon-rooftop background.")
    for character in ("nova","fizzgig"):
        data=load(MOD/f"data/characters/{character}.json")
        if not data: continue
        if data.get("version")!="1.0.2" or data.get("renderType")!="sparrow" or data.get("assetPath")!=f"characters/{character}":
            ERRORS.append(f"{character} character definition is invalid.")
        names={a.get("name") for a in data.get("animations",[])}
        if not {"idle",*DIRECTIONS}.issubset(names): ERRORS.append(f"{character} is missing animations.")
        check_atlas(character,data)
    required=[ROOT/"README.md",ROOT/".github/workflows/build.yml",
      ROOT/"scripts/generate_instrumental.py",ROOT/"scripts/generate_vocals.py",
      ROOT/"scripts/generate_character_atlases.py",ROOT/"scripts/generate_health_icons.py",
      ROOT/"scripts/chart_unstuck.py",ROOT/"5a820dd2-eb90-4996-b182-971aee1efe38.png",
      MOD/"data/characters/nova.json",MOD/"data/characters/fizzgig.json"]
    for path in required:
        if not path.is_file(): ERRORS.append(f"Missing required file: {path.relative_to(ROOT)}")
    if ERRORS:
        print("\\n".join("ERROR: "+e for e in ERRORS),file=sys.stderr); return 1
    print("Midnight Fuse structural checks passed (not an in-game runtime test).")
    return 0
if __name__=="__main__": raise SystemExit(main())
