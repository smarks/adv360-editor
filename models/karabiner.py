"""Karabiner-Elements export for Kinesis Advantage360 layouts.

Converts SmartSet remaps, macros, and tap-and-hold configs into
Karabiner-Elements complex_modifications JSON format.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from models.layout import LayoutFile, Layer, Macro, MacroStep, Remap
from models.tokens import lookup_action

# ---------------------------------------------------------------------------
# SmartSet token → Karabiner key event mapping
# ---------------------------------------------------------------------------

# Standard key_code mappings (covers letters, numbers, punctuation, etc.)
TOKEN_TO_KEY_CODE: dict[str, str] = {
    # Letters (a-z map directly)
    **{ch: ch for ch in "abcdefghijklmnopqrstuvwxyz"},
    # Numbers (0-9 map directly)
    **{str(n): str(n) for n in range(10)},
    # Punctuation
    "hyph": "hyphen",
    "eql": "equal_sign",
    "obrk": "open_bracket",
    "cbrk": "close_bracket",
    "bsls": "backslash",
    "scol": "semicolon",
    "apos": "quote",
    "grav": "grave_accent_and_tilde",
    "comm": "comma",
    "perd": "period",
    "fsls": "slash",
    "int#": "non_us_pound",
    "int\\": "non_us_backslash",
    # Modifiers
    "lshf": "left_shift",
    "rshf": "right_shift",
    "lctr": "left_control",
    "rctr": "right_control",
    "lalt": "left_option",
    "ralt": "right_option",
    "lwin": "left_command",
    "rwin": "right_command",
    # Navigation
    "up": "up_arrow",
    "down": "down_arrow",
    "left": "left_arrow",
    "rght": "right_arrow",
    "home": "home",
    "end": "end",
    "pgup": "page_up",
    "pgdn": "page_down",
    "ins": "insert",
    # Editing
    "bspc": "delete_or_backspace",
    "del": "delete_forward",
    "ent": "return_or_enter",
    "tab": "tab",
    "spc": "spacebar",
    "esc": "escape",
    "caps": "caps_lock",
    # Function keys
    **{f"f{n}": f"f{n}" for n in range(1, 25)},
    # Keypad
    "nmlk": "keypad_num_lock",
    "kp/": "keypad_slash",
    "kp*": "keypad_asterisk",
    "kp-": "keypad_hyphen",
    "kp+": "keypad_plus",
    "kpen": "keypad_enter",
    **{f"kp{n}": f"keypad_{n}" for n in range(10)},
    "kp.": "keypad_period",
    "kp=": "keypad_equal_sign",
    # System
    "prnt": "print_screen",
    "sclk": "scroll_lock",
    "paus": "pause",
    "app": "application",
}

# Media tokens use consumer_key_code instead of key_code
TOKEN_TO_CONSUMER_KEY: dict[str, str] = {
    "vol+": "volume_increment",
    "vol-": "volume_decrement",
    "mute": "mute",
    "play": "play_or_pause",
    "plpa": "play_or_pause",
    "next": "fastforward",
    "prev": "rewind",
    "stop": "eject",
    "ejct": "eject",
    "fwrd": "fastforward",
    "rewd": "rewind",
}

# Mouse tokens use pointing_button
TOKEN_TO_POINTING_BUTTON: dict[str, str] = {
    "lmou": "button1",
    "rmou": "button2",
    "mmou": "button3",
    "4mou": "button4",
    "5mou": "button5",
}

# Modifier tokens that map to Karabiner modifier strings (for use in
# the "modifiers" array of a "to" event)
TOKEN_TO_MODIFIER: dict[str, str] = {
    "lshf": "left_shift",
    "rshf": "right_shift",
    "lctr": "left_control",
    "rctr": "right_control",
    "lalt": "left_option",
    "ralt": "right_option",
    "lwin": "left_command",
    "rwin": "right_command",
}

# Multi-modifier tokens expand to a list of modifier strings
MULTI_MODIFIER_TOKENS: dict[str, list[str]] = {
    "hypr": ["left_control", "left_option", "left_command", "left_shift"],
    "meh": ["left_control", "left_option", "left_shift"],
    "caws": ["left_control", "left_option", "left_command", "left_shift"],
    "xaws": ["left_control", "left_option", "left_command"],
    "cxws": ["left_control", "left_command", "left_shift"],
    "caxs": ["left_control", "left_option", "left_shift"],
    "cawx": ["left_option", "left_command", "left_shift"],
    "caxx": ["left_control", "left_option"],
    "cxwx": ["left_control", "left_command"],
    "cxxs": ["left_control", "left_shift"],
    "xawx": ["left_option", "left_command"],
    "xaxs": ["left_option", "left_shift"],
    "xxws": ["left_command", "left_shift"],
}

# Positions that don't produce a keycode visible to the OS
UNMAPPABLE_POSITIONS = {"lfn", "rfn", "kp", "pedl", "hk1", "hk2", "hk3", "hk4",
                        "ind1", "ind2", "ind3", "ind4", "ind5", "ind6"}

# Tokens that are SmartSet-internal and have no Karabiner equivalent
UNMAPPABLE_ACTIONS = {
    "null", "ss", "ledt", "led+", "led-", "mstp", "powr",
    "defs", "deft", "keys", "keyt",
    "fn1s", "fn1t", "fn2s", "fn2t", "fn3s", "fn3t",
    *(f"pro{n}" for n in range(10)),
    # Mouse movement (no direct Karabiner equivalent)
    "sumo", "sdmo", "moul", "mour", "mouu", "moud",
}


# ---------------------------------------------------------------------------
# Conversion helpers
# ---------------------------------------------------------------------------

@dataclass
class ConversionWarning:
    """A warning generated during export about a skipped or partial conversion."""

    position: str
    message: str


def _token_to_key_event(token: str) -> dict | None:
    """Convert a SmartSet token to a Karabiner key event dict.

    Returns a dict like {"key_code": "a"} or {"consumer_key_code": "mute"}
    or {"pointing_button": "button1"}, or None if unmappable.
    """
    token_lower = token.lower()

    if token_lower in TOKEN_TO_KEY_CODE:
        return {"key_code": TOKEN_TO_KEY_CODE[token_lower]}

    if token_lower in TOKEN_TO_CONSUMER_KEY:
        return {"consumer_key_code": TOKEN_TO_CONSUMER_KEY[token_lower]}

    if token_lower in TOKEN_TO_POINTING_BUTTON:
        return {"pointing_button": TOKEN_TO_POINTING_BUTTON[token_lower]}

    return None


def _token_to_modifier_list(token: str) -> list[str] | None:
    """Convert a modifier or multi-modifier token to a list of Karabiner modifiers.

    Returns None if the token is not a modifier.
    """
    token_lower = token.lower()

    if token_lower in TOKEN_TO_MODIFIER:
        return [TOKEN_TO_MODIFIER[token_lower]]

    if token_lower in MULTI_MODIFIER_TOKENS:
        return list(MULTI_MODIFIER_TOKENS[token_lower])

    return None


def _make_to_event(token: str) -> dict | None:
    """Create a Karabiner 'to' event for an action token.

    For modifiers, produces {"key_code": "left_shift"} (not as modifier).
    For multi-modifiers, produces {"key_code": "vk_none", "modifiers": [...]}.
    For regular keys, produces {"key_code": "..."}.
    """
    token_lower = token.lower()

    # Multi-modifiers: hold all modifiers simultaneously
    if token_lower in MULTI_MODIFIER_TOKENS:
        return {
            "key_code": "vk_none",
            "modifiers": MULTI_MODIFIER_TOKENS[token_lower],
        }

    return _token_to_key_event(token)


def _is_position_mappable(position: str) -> bool:
    """Check if a position can be expressed in Karabiner."""
    return (
        position.lower() not in UNMAPPABLE_POSITIONS
        and _token_to_key_event(position) is not None
    )


def _is_action_mappable(action: str) -> bool:
    """Check if an action token has a Karabiner equivalent."""
    token_lower = action.lower()
    if token_lower in UNMAPPABLE_ACTIONS:
        return False
    return (
        _make_to_event(action) is not None
        or _token_to_modifier_list(action) is not None
    )


# ---------------------------------------------------------------------------
# Remap conversion
# ---------------------------------------------------------------------------

def _convert_remap(remap: Remap) -> tuple[dict | None, ConversionWarning | None]:
    """Convert a SmartSet remap to a Karabiner manipulator dict."""
    position_lower = remap.position.lower()

    if not _is_position_mappable(remap.position):
        return None, ConversionWarning(
            remap.position,
            f"Position '{remap.position}' has no OS-visible keycode",
        )

    from_event = _token_to_key_event(remap.position)
    if not from_event:
        return None, ConversionWarning(
            remap.position,
            f"Cannot map position '{remap.position}' to Karabiner from-event",
        )

    # Simple remap (no tap-and-hold)
    if not remap.tap_and_hold:
        if not _is_action_mappable(remap.action):
            return None, ConversionWarning(
                remap.position,
                f"Action '{remap.action}' has no Karabiner equivalent",
            )

        to_event = _make_to_event(remap.action)
        if not to_event:
            return None, ConversionWarning(
                remap.position,
                f"Cannot create Karabiner to-event for '{remap.action}'",
            )

        return {
            "type": "basic",
            "from": from_event,
            "to": [to_event],
        }, None

    # Tap-and-hold remap
    tap_action = remap.action
    hold_action = remap.tap_and_hold.hold_action
    delay = remap.tap_and_hold.delay

    tap_event = _make_to_event(tap_action)
    hold_event = _make_to_event(hold_action)

    # Check if hold is a modifier — if so, use "to" (held) + "to_if_alone" (tap)
    hold_modifiers = _token_to_modifier_list(hold_action)

    if tap_event is None:
        return None, ConversionWarning(
            remap.position,
            f"Tap action '{tap_action}' has no Karabiner equivalent",
        )

    if hold_event is None and hold_modifiers is None:
        return None, ConversionWarning(
            remap.position,
            f"Hold action '{hold_action}' has no Karabiner equivalent",
        )

    manipulator: dict = {
        "type": "basic",
        "from": from_event,
        "parameters": {
            "basic.to_if_alone_timeout_milliseconds": delay,
            "basic.to_if_held_down_threshold_milliseconds": delay,
        },
    }

    if hold_modifiers:
        # Hold is a modifier — use "to" for modifier behavior and "to_if_alone" for tap
        manipulator["to"] = [{"key_code": TOKEN_TO_KEY_CODE.get(hold_action.lower(), "vk_none"),
                              "lazy": True}]
        manipulator["to_if_alone"] = [tap_event]
    else:
        # Hold is a regular key — use to_if_alone/to_if_held_down
        manipulator["to_if_alone"] = [tap_event]
        if hold_event:
            manipulator["to_if_held_down"] = [{**hold_event, "repeat": False}]
        manipulator["to_delayed_action"] = {
            "to_if_canceled": [tap_event],
        }

    return manipulator, None


# ---------------------------------------------------------------------------
# Macro conversion
# ---------------------------------------------------------------------------

def _convert_macro(macro: Macro) -> tuple[dict | None, ConversionWarning | None]:
    """Convert a SmartSet macro to a Karabiner manipulator dict.

    Tracks modifier down/up state to produce correct modifier arrays
    on subsequent tap events.
    """
    position = macro.trigger

    if not _is_position_mappable(position):
        return None, ConversionWarning(
            position,
            f"Macro trigger position '{position}' has no OS-visible keycode",
        )

    from_event = _token_to_key_event(position)
    if not from_event:
        return None, ConversionWarning(
            position,
            f"Cannot map macro trigger '{position}' to Karabiner from-event",
        )

    # Build the 'to' array by tracking modifier state
    to_events: list[dict] = []
    held_modifiers: list[str] = []
    skipped_steps: list[str] = []

    for step in macro.steps:
        action_lower = step.action.lower()

        if step.step_type == "down":
            modifier_name = TOKEN_TO_MODIFIER.get(action_lower)
            if modifier_name:
                if modifier_name not in held_modifiers:
                    held_modifiers.append(modifier_name)
            else:
                skipped_steps.append(f"down:{step.action}")
            continue

        if step.step_type == "up":
            modifier_name = TOKEN_TO_MODIFIER.get(action_lower)
            if modifier_name:
                if modifier_name in held_modifiers:
                    held_modifiers.remove(modifier_name)
            else:
                skipped_steps.append(f"up:{step.action}")
            continue

        if step.step_type == "delay":
            # Karabiner doesn't directly support inter-key delays,
            # but we can approximate with hold_down_milliseconds
            try:
                delay_ms = int(step.action[1:]) if step.action.lower().startswith("d") else 0
            except ValueError:
                delay_ms = 0
            if delay_ms > 0:
                to_events.append({"key_code": "vk_none", "hold_down_milliseconds": delay_ms})
            continue

        # step_type == "tap"
        key_event = _token_to_key_event(step.action)
        if key_event is None:
            skipped_steps.append(step.action)
            continue

        event = dict(key_event)
        if held_modifiers:
            event["modifiers"] = list(held_modifiers)
        to_events.append(event)

    if not to_events:
        return None, ConversionWarning(
            position,
            f"Macro produced no mappable key events (skipped: {skipped_steps})",
        )

    manipulator: dict = {
        "type": "basic",
        "from": from_event,
        "to": to_events,
    }

    # Add co-triggers as mandatory modifiers on the from event
    if macro.co_triggers:
        mandatory_modifiers = []
        for co_trigger in macro.co_triggers:
            modifier_name = TOKEN_TO_MODIFIER.get(co_trigger.lower())
            if modifier_name:
                mandatory_modifiers.append(modifier_name)
        if mandatory_modifiers:
            manipulator["from"]["modifiers"] = {"mandatory": mandatory_modifiers}

    warning = None
    if skipped_steps:
        warning = ConversionWarning(
            position,
            f"Some macro steps skipped (no Karabiner equivalent): {skipped_steps}",
        )

    return manipulator, warning


# ---------------------------------------------------------------------------
# Layer / profile export
# ---------------------------------------------------------------------------

@dataclass
class ExportResult:
    """Result of exporting a profile to Karabiner format."""

    json_data: dict
    warnings: list[ConversionWarning] = field(default_factory=list)
    remap_count: int = 0
    macro_count: int = 0
    skipped_count: int = 0


def _convert_layer(layer: Layer) -> tuple[list[dict], list[ConversionWarning], int, int, int]:
    """Convert all assignments in a layer to Karabiner manipulators.

    Returns (manipulators, warnings, remap_count, macro_count, skipped_count).
    """
    manipulators: list[dict] = []
    warnings: list[ConversionWarning] = []
    remap_count = 0
    macro_count = 0
    skipped_count = 0

    for remap in layer.remaps:
        manipulator, warning = _convert_remap(remap)
        if warning:
            warnings.append(warning)
        if manipulator:
            remap_count += 1
            manipulators.append(manipulator)
        else:
            skipped_count += 1

    for macro in layer.macros:
        manipulator, warning = _convert_macro(macro)
        if warning:
            warnings.append(warning)
        if manipulator:
            macro_count += 1
            manipulators.append(manipulator)
        else:
            skipped_count += 1

    return manipulators, warnings, remap_count, macro_count, skipped_count


LAYER_DISPLAY_NAMES = {
    "base": "Base",
    "keypad": "Keypad",
    "function1": "Fn1",
    "function2": "Fn2",
    "function3": "Fn3",
}


def export_profile(layout: LayoutFile, profile_number: int) -> ExportResult:
    """Export an entire profile to Karabiner complex_modifications JSON.

    Each layer with assignments becomes a separate rule that can be
    independently enabled/disabled in Karabiner-Elements.
    """
    rules: list[dict] = []
    all_warnings: list[ConversionWarning] = []
    total_remaps = 0
    total_macros = 0
    total_skipped = 0

    for layer_name, layer in layout.layers.items():
        if not layer.remaps and not layer.macros:
            continue

        manipulators, warnings, remap_count, macro_count, skipped_count = _convert_layer(layer)
        all_warnings.extend(warnings)
        total_remaps += remap_count
        total_macros += macro_count
        total_skipped += skipped_count

        if manipulators:
            display_name = LAYER_DISPLAY_NAMES.get(layer_name, layer_name)
            description = f"ADV360 P{profile_number} — {display_name} Layer"
            parts = []
            if remap_count:
                parts.append(f"{remap_count} remap{'s' if remap_count != 1 else ''}")
            if macro_count:
                parts.append(f"{macro_count} macro{'s' if macro_count != 1 else ''}")
            if parts:
                description += f" ({', '.join(parts)})"

            rules.append({
                "description": description,
                "manipulators": manipulators,
            })

    json_data = {
        "title": f"ADV360 Profile {profile_number}",
        "rules": rules,
    }

    return ExportResult(
        json_data=json_data,
        warnings=all_warnings,
        remap_count=total_remaps,
        macro_count=total_macros,
        skipped_count=total_skipped,
    )
