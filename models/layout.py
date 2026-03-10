"""Parser and serializer for Kinesis Advantage360 layout files.

Handles layout_N.txt files which contain key remaps, macros,
and tap-and-hold configurations organized by layer.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path


LAYER_NAMES = ["base", "keypad", "function1", "function2", "function3"]
LAYER_HEADERS = {
    "base": "<base>",
    "keypad": "<keypad>",
    "function1": "<function1>",
    "function2": "<function2>",
    "function3": "<function3>",
}

# Regex patterns for parsing
REMAP_PATTERN = re.compile(
    r"^\[([^\]]+)\]>\[([^\]]+)\](?:\[t&h(\d+)\]\[([^\]]+)\])?$",
    re.IGNORECASE,
)
MACRO_PATTERN = re.compile(
    r"^(\{[^}]+\}(?:\{[^}]+\})*)>(.+)$",
    re.IGNORECASE,
)
MACRO_TOKEN_PATTERN = re.compile(r"\{([^}]+)\}")
LAYER_HEADER_PATTERN = re.compile(r"^<(\w+)>$")


@dataclass
class TapAndHold:
    """Tap-and-hold configuration for a remap."""

    delay: int  # milliseconds (1-999)
    hold_action: str  # action token for hold

    def __post_init__(self) -> None:
        if not 1 <= self.delay <= 999:
            raise ValueError(f"Tap-and-hold delay must be 1-999, got {self.delay}")


@dataclass
class Remap:
    """A single-action remap: [position]>[action] with optional tap-and-hold."""

    position: str
    action: str
    tap_and_hold: TapAndHold | None = None

    def to_syntax(self) -> str:
        """Generate the layout file syntax for this remap."""
        if self.tap_and_hold:
            return (
                f"[{self.position}]>[{self.action}]"
                f"[t&h{self.tap_and_hold.delay}]"
                f"[{self.tap_and_hold.hold_action}]"
            )
        return f"[{self.position}]>[{self.action}]"


@dataclass
class MacroStep:
    """A single step in a macro sequence."""

    action: str
    step_type: str = "tap"  # "tap", "down", "up", "delay"

    def to_syntax(self) -> str:
        """Generate the syntax for this step."""
        if self.step_type == "down":
            return f"{{-{self.action}}}"
        elif self.step_type == "up":
            return f"{{+{self.action}}}"
        else:
            # "tap" and "delay" both use plain braces
            return f"{{{self.action}}}"


@dataclass
class Macro:
    """A multi-action macro: {trigger}{co-trigger}>{prefixes}{actions}."""

    trigger: str = ""
    co_triggers: list[str] = field(default_factory=list)
    speed: int | None = None  # 1-9 or None
    multiplay: int | None = None  # 1-9 or None
    steps: list[MacroStep] = field(default_factory=list)

    def to_syntax(self) -> str:
        """Generate the layout file syntax for this macro."""
        left = f"{{{self.trigger}}}"
        for co_trigger in self.co_triggers:
            left += f"{{{co_trigger}}}"
        right = ""
        if self.speed is not None:
            right += f"{{s{self.speed}}}"
        if self.multiplay is not None:
            right += f"{{x{self.multiplay}}}"
        for step in self.steps:
            right += step.to_syntax()
        return f"{left}>{right}"

    @property
    def token_count(self) -> int:
        """Count the number of action tokens in this macro."""
        count = len(self.steps)
        if self.speed is not None:
            count += 1
        if self.multiplay is not None:
            count += 1
        return count


@dataclass
class Layer:
    """One of 5 layers within a profile."""

    name: str
    remaps: list[Remap] = field(default_factory=list)
    macros: list[Macro] = field(default_factory=list)
    disabled_lines: list[str] = field(default_factory=list)

    @property
    def customization_count(self) -> int:
        """Total number of customizations (remaps + macros)."""
        return len(self.remaps) + len(self.macros)


@dataclass
class LayoutFile:
    """Represents a single layout_N.txt file (one profile)."""

    filepath: Path
    layers: dict[str, Layer] = field(default_factory=dict)
    _unknown_lines: list[tuple[str, str]] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.layers:
            self.layers = {name: Layer(name) for name in LAYER_NAMES}

    def parse(self) -> None:
        """Parse the layout file into structured data."""
        if not self.filepath.exists():
            return

        content = self.filepath.read_text(encoding="utf-8")
        self._parse_content(content)

    def _parse_content(self, content: str) -> None:
        """Parse layout file content string."""
        # Reset layers
        self.layers = {name: Layer(name) for name in LAYER_NAMES}
        self._unknown_lines = []

        current_layer: str | None = None

        for raw_line in content.splitlines():
            line = raw_line.strip()

            if not line:
                continue

            # Check for layer header
            header_match = LAYER_HEADER_PATTERN.match(line)
            if header_match:
                layer_name = header_match.group(1).lower()
                # Map header names to our internal names
                header_map = {
                    "base": "base",
                    "keypad": "keypad",
                    "function1": "function1",
                    "function2": "function2",
                    "function3": "function3",
                }
                current_layer = header_map.get(layer_name)
                continue

            if current_layer is None:
                # Lines before any layer header — preserve them
                self._unknown_lines.append(("preamble", raw_line))
                continue

            layer = self.layers[current_layer]

            # Check for disabled line
            if line.startswith("*"):
                layer.disabled_lines.append(line[1:])
                continue

            # Try to parse as remap
            remap = self._parse_remap(line)
            if remap:
                layer.remaps.append(remap)
                continue

            # Try to parse as macro
            macro = self._parse_macro(line)
            if macro:
                layer.macros.append(macro)
                continue

            # Unknown line — preserve it
            self._unknown_lines.append((current_layer, raw_line))

    @staticmethod
    def _parse_remap(line: str) -> Remap | None:
        """Parse a remap line like [esc]>[caps] or [caps]>[caps][t&h500][esc]."""
        match = REMAP_PATTERN.match(line)
        if not match:
            return None

        position = match.group(1)
        action = match.group(2)
        delay_str = match.group(3)
        hold_action = match.group(4)

        tap_and_hold = None
        if delay_str and hold_action:
            tap_and_hold = TapAndHold(delay=int(delay_str), hold_action=hold_action)

        return Remap(position=position, action=action, tap_and_hold=tap_and_hold)

    @staticmethod
    def _parse_macro(line: str) -> Macro | None:
        """Parse a macro line like {tab}>{-lshf}{h}{+lshf}{i}."""
        match = MACRO_PATTERN.match(line)
        if not match:
            return None

        left_side = match.group(1)
        right_side = match.group(2)

        # Parse trigger and co-triggers from left side
        left_tokens = MACRO_TOKEN_PATTERN.findall(left_side)
        if not left_tokens:
            return None

        macro = Macro(trigger=left_tokens[0])
        macro.co_triggers = left_tokens[1:]

        # Parse right side — prefixes and steps
        right_tokens = MACRO_TOKEN_PATTERN.findall(right_side)

        index = 0
        # Check for speed prefix
        if index < len(right_tokens) and re.match(r"^s[1-9]$", right_tokens[index], re.IGNORECASE):
            macro.speed = int(right_tokens[index][1])
            index += 1

        # Check for multiplay prefix
        if index < len(right_tokens) and re.match(r"^x[1-9]$", right_tokens[index], re.IGNORECASE):
            macro.multiplay = int(right_tokens[index][1])
            index += 1

        # Parse remaining action steps
        for token_str in right_tokens[index:]:
            if token_str.startswith("-"):
                macro.steps.append(MacroStep(action=token_str[1:], step_type="down"))
            elif token_str.startswith("+"):
                macro.steps.append(MacroStep(action=token_str[1:], step_type="up"))
            elif re.match(r"^d\d{3}$", token_str, re.IGNORECASE) or token_str.lower() == "dran":
                macro.steps.append(MacroStep(action=token_str, step_type="delay"))
            else:
                macro.steps.append(MacroStep(action=token_str, step_type="tap"))

        return macro

    def serialize(self) -> str:
        """Generate the .txt file content from structured data."""
        lines: list[str] = []

        for layer_name in LAYER_NAMES:
            layer = self.layers[layer_name]
            lines.append(LAYER_HEADERS[layer_name])

            # Write remaps
            for remap in layer.remaps:
                lines.append(remap.to_syntax())

            # Write macros
            for macro in layer.macros:
                lines.append(macro.to_syntax())

            # Write disabled lines
            for disabled_line in layer.disabled_lines:
                lines.append(f"*{disabled_line}")

            # Blank line between layers
            lines.append("")

        return "\n".join(lines)

    def save(self) -> None:
        """Write serialized content to the file."""
        self.filepath.parent.mkdir(parents=True, exist_ok=True)
        self.filepath.write_text(self.serialize(), encoding="utf-8")

    @classmethod
    def from_file(cls, filepath: str | Path) -> LayoutFile:
        """Create a LayoutFile by parsing an existing file."""
        layout = cls(filepath=Path(filepath))
        layout.parse()
        return layout

    @classmethod
    def from_string(cls, content: str, filepath: str | Path = Path("untitled.txt")) -> LayoutFile:
        """Create a LayoutFile from a content string (useful for testing)."""
        layout = cls(filepath=Path(filepath))
        layout._parse_content(content)
        return layout

    def get_profile_summary(self) -> dict[str, dict[str, int]]:
        """Return a summary of customizations per layer."""
        summary = {}
        for layer_name, layer in self.layers.items():
            summary[layer_name] = {
                "remaps": len(layer.remaps),
                "macros": len(layer.macros),
                "disabled": len(layer.disabled_lines),
                "total": layer.customization_count,
            }
        return summary

    @property
    def total_macro_tokens(self) -> int:
        """Total macro token count across all layers."""
        total = 0
        for layer in self.layers.values():
            for macro in layer.macros:
                total += macro.token_count
        return total

    @property
    def total_macros(self) -> int:
        """Total number of macros across all layers."""
        return sum(len(layer.macros) for layer in self.layers.values())
