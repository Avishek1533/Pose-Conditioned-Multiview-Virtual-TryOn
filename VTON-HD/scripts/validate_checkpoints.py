#!/usr/bin/env python3
"""Validate checkpoints directory."""
import sys
from pathlib import Path


def main():
    repo_root = Path(__file__).parent.parent.resolve()
    checkpoints_dir = repo_root / "checkpoints"

    print("Checking checkpoints...")
    print(f"Path: {checkpoints_dir}")
    print()

    if not checkpoints_dir.exists():
        print("ERROR: checkpoints directory not found")
        print()
        print("To setup checkpoints:")
        print("  1. Download from GitHub repo: https://github.com/Punith2608/VTON-HD")
        print("  2. Extract to: ./checkpoints/")
        print("  3. Run this script again")
        print()
        return 1

    items = list(checkpoints_dir.iterdir())

    if not items:
        print("ERROR: checkpoints directory is empty")
        print()
        print("Download checkpoints from GitHub repo and extract to ./checkpoints/")
        print()
        return 1

    print("Checkpoints found:")
    checkpoints = []
    for item in sorted(items):
        if item.is_dir():
            size_gb = sum(f.stat().st_size for f in item.rglob("*")) / (1024**3)
            print(f"  Folder: {item.name} ({size_gb:.2f} GB)")
            checkpoints.append(item.name)
        elif item.is_file():
            size_mb = item.stat().st_size / (1024**2)
            print(f"  File: {item.name} ({size_mb:.1f} MB)")
            checkpoints.append(item.stem)

    print()

    if not checkpoints:
        print("ERROR: No checkpoint files or folders found")
        return 1

    print(f"Available checkpoints ({len(checkpoints)}):")
    for i, cp in enumerate(checkpoints, 1):
        print(f"  {i}. {cp}")

    print()
    print("Use with: python scripts/run_inference.py --name <checkpoint_name>")
    print()

    return 0


if __name__ == "__main__":
    sys.exit(main())
