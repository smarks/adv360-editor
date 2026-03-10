"""Application configuration for the ADV360 Editor."""

from __future__ import annotations

from pathlib import Path


# Default v-Drive mount point on macOS
VDRIVE_DEFAULT_PATH = Path("/Volumes/ADV360")

# Local working directory for offline editing
WORKING_DIR = Path(__file__).parent / "working"

# Flask settings
PORT = 5360
HOST = "127.0.0.1"
DEBUG = True

# Profile range (1-9, profile 0 is non-programmable)
PROFILE_RANGE = range(1, 10)

# Backup directory
BACKUP_DIR = Path(__file__).parent / "backups"

# Directories on the v-Drive to never touch
PROTECTED_DIRS = {"firmware", "settings"}

# Files to ignore
IGNORED_FILES = {".DS_Store", "._*", "Thumbs.db"}


def detect_vdrive() -> Path | None:
    """Check if the v-Drive is mounted and return its path."""
    if VDRIVE_DEFAULT_PATH.exists() and VDRIVE_DEFAULT_PATH.is_dir():
        layouts_dir = VDRIVE_DEFAULT_PATH / "layouts"
        if layouts_dir.exists():
            return VDRIVE_DEFAULT_PATH
    return None


def get_active_path(custom_path: str | None = None) -> Path:
    """Return the active working path — v-Drive if mounted, else working dir."""
    if custom_path:
        path = Path(custom_path)
        if path.exists():
            return path

    vdrive = detect_vdrive()
    if vdrive:
        return vdrive

    # Fall back to local working directory
    WORKING_DIR.mkdir(parents=True, exist_ok=True)
    return WORKING_DIR


def layout_path(base_path: Path, profile_number: int) -> Path:
    """Return the path to a layout file for a given profile."""
    return base_path / "layouts" / f"layout_{profile_number}.txt"


def lighting_path(base_path: Path, profile_number: int) -> Path:
    """Return the path to a lighting file for a given profile."""
    return base_path / "lighting" / f"led_{profile_number}.txt"
