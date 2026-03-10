"""Physical keyboard model and metadata for the Kinesis Advantage360.

Geometry data derived from the Adv360 Pro ZMK info.json layout definition
(KinesisCorporation/Adv360-Pro-ZMK), which provides accurate physical key
positions including column stagger, 1.25u edge keys, rotated thumb clusters,
and 2u tall thumb keys.

The SmartSet (non-Pro) Advantage360 has the same physical layout.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from models.tokens import POSITION_TOKENS, PositionToken


@dataclass(frozen=True)
class KeyDimensions:
    """SVG rendering dimensions for a key."""

    x: float
    y: float
    width: float = 54
    height: float = 54
    rotation: float = 0  # degrees
    rotation_origin_x: float = 0  # SVG transform-origin
    rotation_origin_y: float = 0
    rx: float = 6  # border radius

    @property
    def is_rotated(self) -> bool:
        return self.rotation != 0

    @property
    def center_x(self) -> float:
        return self.x + self.width / 2

    @property
    def center_y(self) -> float:
        return self.y + self.height / 2

    @property
    def svg_transform(self) -> str:
        """Return SVG transform attribute string for rotation."""
        if not self.is_rotated:
            return ""
        return f"rotate({self.rotation} {self.rotation_origin_x} {self.rotation_origin_y})"


# Scale factor: pixels per key unit from the info.json coordinate system
UNIT_SIZE = 60
UNIT_GAP = 4
PADDING = 30  # viewport padding

# ---------------------------------------------------------------------------
# Geometry from Adv360 Pro ZMK info.json
# Maps info.json label → (x, y, w, h, r, rx, ry)
# where x/y are in key units, w/h in key units, r in degrees, rx/ry origin
# ---------------------------------------------------------------------------

_RAW_LAYOUT: list[dict] = [
    # Left module — Row 0 (number row)
    {"label": "eql",  "x": 0.00, "y": 0.25, "w": 1.25},
    {"label": "1",    "x": 1.25, "y": 0.25},
    {"label": "2",    "x": 2.25, "y": 0.00},
    {"label": "3",    "x": 3.25, "y": 0.00},
    {"label": "4",    "x": 4.25, "y": 0.00},
    {"label": "5",    "x": 5.25, "y": 0.00},
    {"label": "kp",   "x": 6.25, "y": 0.00},
    # Left module — Row 1 (top alpha)
    {"label": "tab",  "x": 0.00, "y": 1.25, "w": 1.25},
    {"label": "q",    "x": 1.25, "y": 1.25},
    {"label": "w",    "x": 2.25, "y": 1.00},
    {"label": "e",    "x": 3.25, "y": 1.00},
    {"label": "r",    "x": 4.25, "y": 1.00},
    {"label": "t",    "x": 5.25, "y": 1.00},
    {"label": "hk1",  "x": 6.25, "y": 1.00},
    # Left module — Row 2 (home row)
    {"label": "esc",  "x": 0.00, "y": 2.25, "w": 1.25},
    {"label": "a",    "x": 1.25, "y": 2.25},
    {"label": "s",    "x": 2.25, "y": 2.00},
    {"label": "d",    "x": 3.25, "y": 2.00},
    {"label": "f",    "x": 4.25, "y": 2.00},
    {"label": "g",    "x": 5.25, "y": 2.00},
    {"label": "hk2",  "x": 6.25, "y": 2.00},
    # Left module — Row 3 (bottom alpha)
    {"label": "lshf", "x": 0.00, "y": 3.25, "w": 1.25},
    {"label": "z",    "x": 1.25, "y": 3.25},
    {"label": "x",    "x": 2.25, "y": 3.00},
    {"label": "c",    "x": 3.25, "y": 3.00},
    {"label": "v",    "x": 4.25, "y": 3.00},
    {"label": "b",    "x": 5.25, "y": 3.00},
    # Left module — Row 4 (bottom row)
    {"label": "lfn",  "x": 0.00, "y": 4.25, "w": 1.25},
    {"label": "grav", "x": 1.25, "y": 4.25},
    {"label": "caps", "x": 2.25, "y": 4.00},
    {"label": "left", "x": 3.25, "y": 4.00},
    {"label": "rght", "x": 4.25, "y": 4.00},
    # Left thumb cluster (rotated 15° around 5.25, 4)
    {"label": "lctr", "x": 6.75, "y": 4.00, "r": 15, "rx": 5.25, "ry": 4},
    {"label": "lalt", "x": 7.75, "y": 4.00, "r": 15, "rx": 5.25, "ry": 4},
    {"label": "bspc", "x": 5.75, "y": 5.00, "h": 2, "r": 15, "rx": 5.25, "ry": 4},
    {"label": "del",  "x": 6.75, "y": 5.00, "h": 2, "r": 15, "rx": 5.25, "ry": 4},
    {"label": "home", "x": 7.75, "y": 5.00, "r": 15, "rx": 5.25, "ry": 4},
    {"label": "end",  "x": 7.75, "y": 6.00, "r": 15, "rx": 5.25, "ry": 4},
    # Right module — Row 0 (number row)
    {"label": "6",    "x": 11.75, "y": 0.00},
    {"label": "7",    "x": 12.75, "y": 0.00},
    {"label": "8",    "x": 13.75, "y": 0.00},
    {"label": "9",    "x": 14.75, "y": 0.00},
    {"label": "0",    "x": 15.75, "y": 0.25},
    {"label": "hyph", "x": 16.75, "y": 0.25, "w": 1.25},
    # Right module — Row 1 (top alpha)
    {"label": "hk3",  "x": 10.75, "y": 1.00},
    {"label": "y",    "x": 11.75, "y": 1.00},
    {"label": "u",    "x": 12.75, "y": 1.00},
    {"label": "i",    "x": 13.75, "y": 1.00},
    {"label": "o",    "x": 14.75, "y": 1.00},
    {"label": "p",    "x": 15.75, "y": 1.25},
    {"label": "bsls", "x": 16.75, "y": 1.25, "w": 1.25},
    # Right module — Row 2 (home row)
    {"label": "hk4",  "x": 10.75, "y": 2.00},
    {"label": "h",    "x": 11.75, "y": 2.00},
    {"label": "j",    "x": 12.75, "y": 2.00},
    {"label": "k",    "x": 13.75, "y": 2.00},
    {"label": "l",    "x": 14.75, "y": 2.00},
    {"label": "scol", "x": 15.75, "y": 2.25},
    {"label": "apos", "x": 16.75, "y": 2.25, "w": 1.25},
    # Right module — Row 3 (bottom alpha)
    {"label": "n",    "x": 11.75, "y": 3.00},
    {"label": "m",    "x": 12.75, "y": 3.00},
    {"label": "comm", "x": 13.75, "y": 3.00},
    {"label": "perd", "x": 14.75, "y": 3.00},
    {"label": "fsls", "x": 15.75, "y": 3.25},
    {"label": "rshf", "x": 16.75, "y": 3.25, "w": 1.25},
    # Right module — Row 4 (bottom row)
    {"label": "up",   "x": 12.75, "y": 4.00},
    {"label": "down", "x": 13.75, "y": 4.00},
    {"label": "obrk", "x": 14.75, "y": 4.00},
    {"label": "cbrk", "x": 15.75, "y": 4.25},
    {"label": "rfn",  "x": 16.75, "y": 4.25, "w": 1.25},
    # Right thumb cluster (rotated -15° around 12.75, 4)
    {"label": "rwin", "x": 9.25,  "y": 4.00, "r": -15, "rx": 12.75, "ry": 4},
    {"label": "rctr", "x": 10.25, "y": 4.00, "r": -15, "rx": 12.75, "ry": 4},
    {"label": "ent",  "x": 10.25, "y": 5.00, "h": 2, "r": -15, "rx": 12.75, "ry": 4},
    {"label": "spc",  "x": 11.25, "y": 5.00, "h": 2, "r": -15, "rx": 12.75, "ry": 4},
    {"label": "pgup", "x": 9.25,  "y": 5.00, "r": -15, "rx": 12.75, "ry": 4},
    {"label": "pgdn", "x": 9.25,  "y": 6.00, "r": -15, "rx": 12.75, "ry": 4},
]


def _build_key_positions() -> dict[str, KeyDimensions]:
    """Convert raw layout data into SVG pixel coordinates.

    Applies UNIT_SIZE scaling and PADDING offset to the key-unit coordinates
    from the Adv360 info.json layout definition.
    """
    positions: dict[str, KeyDimensions] = {}

    for key in _RAW_LAYOUT:
        token = key["label"]
        unit_x = key["x"]
        unit_y = key["y"]
        unit_w = key.get("w", 1)
        unit_h = key.get("h", 1)
        rotation = key.get("r", 0)
        rot_origin_x = key.get("rx", 0)
        rot_origin_y = key.get("ry", 0)

        # Convert key units to pixels
        pixel_x = PADDING + unit_x * (UNIT_SIZE + UNIT_GAP)
        pixel_y = PADDING + unit_y * (UNIT_SIZE + UNIT_GAP)
        pixel_w = unit_w * UNIT_SIZE + (unit_w - 1) * UNIT_GAP
        pixel_h = unit_h * UNIT_SIZE + (unit_h - 1) * UNIT_GAP

        # Convert rotation origin to pixels
        pixel_rot_x = PADDING + rot_origin_x * (UNIT_SIZE + UNIT_GAP)
        pixel_rot_y = PADDING + rot_origin_y * (UNIT_SIZE + UNIT_GAP)

        positions[token] = KeyDimensions(
            x=pixel_x,
            y=pixel_y,
            width=pixel_w,
            height=pixel_h,
            rotation=rotation,
            rotation_origin_x=pixel_rot_x,
            rotation_origin_y=pixel_rot_y,
        )

    return positions


def _compute_bounding_box(
    positions: dict[str, KeyDimensions],
) -> tuple[float, float, float, float]:
    """Compute the bounding box of all keys, accounting for rotation.

    Returns (min_x, min_y, max_x, max_y) in pixels.
    """
    all_min_x = float("inf")
    all_min_y = float("inf")
    all_max_x = float("-inf")
    all_max_y = float("-inf")

    for dim in positions.values():
        # Four corners of the key rectangle
        corners = [
            (dim.x, dim.y),
            (dim.x + dim.width, dim.y),
            (dim.x, dim.y + dim.height),
            (dim.x + dim.width, dim.y + dim.height),
        ]

        if dim.is_rotated:
            rad = math.radians(dim.rotation)
            cos_r = math.cos(rad)
            sin_r = math.sin(rad)
            origin_x = dim.rotation_origin_x
            origin_y = dim.rotation_origin_y

            rotated_corners = []
            for corner_x, corner_y in corners:
                dx = corner_x - origin_x
                dy = corner_y - origin_y
                rotated_x = origin_x + dx * cos_r - dy * sin_r
                rotated_y = origin_y + dx * sin_r + dy * cos_r
                rotated_corners.append((rotated_x, rotated_y))
            corners = rotated_corners

        for corner_x, corner_y in corners:
            all_min_x = min(all_min_x, corner_x)
            all_min_y = min(all_min_y, corner_y)
            all_max_x = max(all_max_x, corner_x)
            all_max_y = max(all_max_y, corner_y)

    return all_min_x, all_min_y, all_max_x, all_max_y


# Pre-built position map for SVG rendering
KEY_POSITIONS: dict[str, KeyDimensions] = _build_key_positions()

# Compute SVG viewBox from actual key extents
_bbox = _compute_bounding_box(KEY_POSITIONS)
SVG_WIDTH = _bbox[2] + PADDING
SVG_HEIGHT = _bbox[3] + PADDING

# Module bounding boxes for background rectangles
# Left module: keys with x < gap midpoint
_GAP_MID_X = PADDING + 9.0 * (UNIT_SIZE + UNIT_GAP)
LEFT_MODULE_BBOX = (
    PADDING - 10,
    PADDING - 10,
    _GAP_MID_X - PADDING + 10,
    _bbox[3] - PADDING + 20,
)
RIGHT_MODULE_BBOX = (
    _GAP_MID_X + 10,
    PADDING - 10,
    _bbox[2] - _GAP_MID_X + PADDING - 20,
    _bbox[3] - PADDING + 20,
)

# Non-programmable keys (show but disable in UI)
NON_PROGRAMMABLE = {"ss"}

# Default key labels for display (short text inside key caps)
DISPLAY_LABELS: dict[str, str] = {
    "eql": "=",
    "tab": "Tab",
    "esc": "Esc",
    "lshf": "Shift",
    "lfn": "Fn",
    "grav": "`",
    "caps": "Caps",
    "left": "\u2190",
    "rght": "\u2192",
    "lctr": "Ctrl",
    "lalt": "Alt",
    "bspc": "Bksp",
    "del": "Del",
    "home": "Home",
    "end": "End",
    "kp": "KP",
    "hk1": "HK1",
    "hk2": "HK2",
    "hk3": "HK3",
    "hk4": "HK4",
    "hyph": "-",
    "bsls": "\\",
    "scol": ";",
    "apos": "'",
    "rshf": "Shift",
    "up": "\u2191",
    "down": "\u2193",
    "obrk": "[",
    "cbrk": "]",
    "rfn": "Fn",
    "rwin": "Cmd",
    "rctr": "Ctrl",
    "ent": "Enter",
    "spc": "Space",
    "pgup": "PgUp",
    "pgdn": "PgDn",
    "comm": ",",
    "perd": ".",
    "fsls": "/",
}

# For single-letter keys, use the uppercase letter
for _pt in POSITION_TOKENS:
    if len(_pt.token) == 1 and _pt.token.isalpha():
        DISPLAY_LABELS[_pt.token] = _pt.token.upper()
    elif len(_pt.token) == 1 and _pt.token.isdigit():
        DISPLAY_LABELS[_pt.token] = _pt.token
