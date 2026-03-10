#!/usr/bin/env python3
"""Detect whether the Kinesis Advantage360 v-Drive is mounted on macOS."""

from __future__ import annotations

import sys
from pathlib import Path

VDRIVE_PATH = Path("/Volumes/ADV360")


def detect() -> bool:
    """Check if the v-Drive is mounted and has the expected structure."""
    if not VDRIVE_PATH.exists():
        return False

    layouts_dir = VDRIVE_PATH / "layouts"
    lighting_dir = VDRIVE_PATH / "lighting"

    return layouts_dir.exists() and lighting_dir.exists()


if __name__ == "__main__":
    if detect():
        print(f"v-Drive detected at {VDRIVE_PATH}")
        # List contents
        for subdir in ["layouts", "lighting"]:
            path = VDRIVE_PATH / subdir
            files = sorted(path.glob("*.txt"))
            print(f"  {subdir}/: {len(files)} files")
            for file_path in files:
                print(f"    {file_path.name}")
    else:
        print("v-Drive not detected.")
        print("To mount: hold SmartSet + Hotkey 3 on the keyboard.")
        sys.exit(1)
