#!/usr/bin/env python3
"""Dependency-free sanity checks for the Midnight Fuse source tree."""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
errors = []

def check_json_files():
    data = ROOT / "data"
    if not data.exists():
        return
    for path in sorted(data.rglob("*.json")):
        try:
            json.loads(path.read_text(encoding="utf-8"))
            print(f"OK JSON: {path.relative_to(ROOT)}")
        except Exception as exc:
            errors.append(f"{path.relative_to(ROOT)}: {exc}")

def main():
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "assets").mkdir(exist_ok=True)
    check_json_files()
    for path in (ROOT / "README.md", ROOT / ".github/workflows/build.yml"):
        if not path.is_file():
            errors.append(f"Missing required file: {path.relative_to(ROOT)}")
    if errors:
        print("\n".join(f"ERROR: {e}" for e in errors), file=sys.stderr)
        return 1
    print("Midnight Fuse project checks passed.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
