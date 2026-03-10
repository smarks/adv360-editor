"""Parser and serializer for Kinesis Advantage360 LED lighting files.

Handles led_N.txt files which control the 6 RGB indicator LEDs
(3 per module).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path


LED_POSITIONS = ["IND1", "IND2", "IND3", "IND4", "IND5", "IND6"]

LED_FUNCTIONS = {
    "null": "Disabled",
    "prof": "Active Profile",
    "caps": "Caps Lock",
    "nmlk": "Num Lock",
    "sclk": "Scroll Lock",
    "layd": "Layer — Base",
    "layk": "Layer — Keypad",
    "lay1": "Layer — Fn1",
    "lay2": "Layer — Fn2",
    "lay": "Layer — Fn3",
}

# Layer functions (used together to define per-layer colors)
LAYER_FUNCTIONS = ["layd", "layk", "lay1", "lay2", "lay"]

LED_LINE_PATTERN = re.compile(
    r"^\[(\w+)\]>\[(\w+)\]\[(\d{3})\]\[(\d{3})\]\[(\d{3})\]$",
    re.IGNORECASE,
)

# Default LED assignments
DEFAULT_LED_FUNCTIONS = {
    "IND1": "caps",   # Left module, left — Caps Lock
    "IND2": "prof",   # Left module, middle — Profile
    "IND3": "layd",   # Left module, right — Layer
    "IND4": "nmlk",   # Right module, left — Num Lock
    "IND5": "sclk",   # Right module, middle — Scroll Lock
    "IND6": "layd",   # Right module, right — Layer
}

DEFAULT_LAYER_COLORS: dict[str, tuple[int, int, int]] = {
    "layd": (0, 0, 0),        # Base — off
    "layk": (0, 0, 255),      # Keypad — blue
    "lay1": (255, 255, 255),   # Fn1 — white
    "lay2": (0, 255, 0),       # Fn2 — green
    "lay": (255, 0, 0),        # Fn3 — red
}

DEFAULT_PROFILE_COLORS: dict[int, tuple[int, int, int]] = {
    0: (0, 0, 0),
    1: (255, 255, 255),
    2: (0, 255, 255),
    3: (0, 255, 0),
    4: (255, 0, 0),
    5: (0, 0, 255),
    6: (255, 255, 0),
    7: (255, 165, 0),
    8: (0, 255, 128),
    9: (255, 105, 180),
}


@dataclass
class LEDEntry:
    """A single LED configuration line: position, function, and color."""

    position: str  # "IND1" through "IND6"
    function: str  # "null", "prof", "caps", etc.
    red: int = 0
    green: int = 0
    blue: int = 0

    @property
    def color(self) -> tuple[int, int, int]:
        return (self.red, self.green, self.blue)

    @color.setter
    def color(self, value: tuple[int, int, int]) -> None:
        self.red, self.green, self.blue = value

    @property
    def hex_color(self) -> str:
        """Return CSS hex color string."""
        return f"#{self.red:02x}{self.green:02x}{self.blue:02x}"

    def to_syntax(self) -> str:
        """Generate the LED file syntax for this entry."""
        return (
            f"[{self.position}]>[{self.function}]"
            f"[{self.red:03d}][{self.green:03d}][{self.blue:03d}]"
        )


@dataclass
class LEDConfig:
    """Configuration for a single LED position (may have multiple entries for layers)."""

    position: str
    entries: list[LEDEntry] = field(default_factory=list)

    @property
    def is_layer_mode(self) -> bool:
        """Whether this LED uses per-layer color configuration."""
        return any(entry.function in LAYER_FUNCTIONS for entry in self.entries)

    @property
    def primary_function(self) -> str:
        """The primary function of this LED."""
        if not self.entries:
            return "null"
        if self.is_layer_mode:
            return "layer"
        return self.entries[0].function


@dataclass
class LightingFile:
    """Represents a single led_N.txt file."""

    filepath: Path
    indicators: dict[str, LEDConfig] = field(default_factory=dict)
    _unknown_lines: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.indicators:
            self.indicators = {
                position: LEDConfig(position=position)
                for position in LED_POSITIONS
            }

    def parse(self) -> None:
        """Parse the LED file into structured data."""
        if not self.filepath.exists():
            return

        content = self.filepath.read_text(encoding="utf-8")
        self._parse_content(content)

    def _parse_content(self, content: str) -> None:
        """Parse LED file content string."""
        self.indicators = {
            position: LEDConfig(position=position)
            for position in LED_POSITIONS
        }
        self._unknown_lines = []

        for raw_line in content.splitlines():
            line = raw_line.strip()
            if not line:
                continue

            match = LED_LINE_PATTERN.match(line)
            if not match:
                self._unknown_lines.append(raw_line)
                continue

            position = match.group(1).upper()
            function = match.group(2).lower()
            red = int(match.group(3))
            green = int(match.group(4))
            blue = int(match.group(5))

            # Clamp values to 0-255
            red = max(0, min(255, red))
            green = max(0, min(255, green))
            blue = max(0, min(255, blue))

            entry = LEDEntry(
                position=position,
                function=function,
                red=red,
                green=green,
                blue=blue,
            )

            if position in self.indicators:
                self.indicators[position].entries.append(entry)

    def serialize(self) -> str:
        """Generate the .txt file content from structured data."""
        lines: list[str] = []
        for position in LED_POSITIONS:
            config = self.indicators.get(position)
            if config:
                for entry in config.entries:
                    lines.append(entry.to_syntax())
        return "\n".join(lines) + "\n" if lines else ""

    def save(self) -> None:
        """Write serialized content to the file."""
        self.filepath.parent.mkdir(parents=True, exist_ok=True)
        self.filepath.write_text(self.serialize(), encoding="utf-8")

    @classmethod
    def from_file(cls, filepath: str | Path) -> LightingFile:
        """Create a LightingFile by parsing an existing file."""
        lighting = cls(filepath=Path(filepath))
        lighting.parse()
        return lighting

    @classmethod
    def from_string(cls, content: str, filepath: str | Path = Path("untitled.txt")) -> LightingFile:
        """Create a LightingFile from a content string."""
        lighting = cls(filepath=Path(filepath))
        lighting._parse_content(content)
        return lighting
