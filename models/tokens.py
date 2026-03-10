"""Position and action token registries for the Kinesis Advantage360.

Contains the complete set of physical key position tokens and
assignable action tokens, organized by category for UI display
and lookup during parsing/serialization.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class ActionToken:
    """A single assignable action (what a key does)."""

    token: str
    name: str
    category: str
    is_modifier: bool = False


@dataclass(frozen=True)
class PositionToken:
    """A physical key position on the keyboard."""

    token: str
    name: str
    module: str  # "left", "right", or "special"
    group: str  # "main", "thumb", "bottom", "hotkey", "indicator"
    row: int = 0  # row index for SVG layout
    col: int = 0  # column index for SVG layout


# ---------------------------------------------------------------------------
# Position tokens — physical key locations
# ---------------------------------------------------------------------------

POSITION_TOKENS: list[PositionToken] = [
    # Left module — main keys
    # Number row (row 0)
    PositionToken("eql", "Equal/Plus", "left", "main", row=0, col=0),
    PositionToken("1", "1", "left", "main", row=0, col=1),
    PositionToken("2", "2", "left", "main", row=0, col=2),
    PositionToken("3", "3", "left", "main", row=0, col=3),
    PositionToken("4", "4", "left", "main", row=0, col=4),
    PositionToken("5", "5", "left", "main", row=0, col=5),
    PositionToken("kp", "Keypad Toggle", "left", "main", row=0, col=6),
    # Top alpha (row 1)
    PositionToken("tab", "Tab", "left", "main", row=1, col=0),
    PositionToken("q", "Q", "left", "main", row=1, col=1),
    PositionToken("w", "W", "left", "main", row=1, col=2),
    PositionToken("e", "E", "left", "main", row=1, col=3),
    PositionToken("r", "R", "left", "main", row=1, col=4),
    PositionToken("t", "T", "left", "main", row=1, col=5),
    PositionToken("hk1", "Hotkey 1", "left", "hotkey", row=1, col=6),
    # Home row (row 2)
    PositionToken("esc", "Escape", "left", "main", row=2, col=0),
    PositionToken("a", "A", "left", "main", row=2, col=1),
    PositionToken("s", "S", "left", "main", row=2, col=2),
    PositionToken("d", "D", "left", "main", row=2, col=3),
    PositionToken("f", "F", "left", "main", row=2, col=4),
    PositionToken("g", "G", "left", "main", row=2, col=5),
    PositionToken("hk2", "Hotkey 2", "left", "hotkey", row=2, col=6),
    # Bottom alpha (row 3)
    PositionToken("lshf", "Left Shift", "left", "main", row=3, col=0),
    PositionToken("z", "Z", "left", "main", row=3, col=1),
    PositionToken("x", "X", "left", "main", row=3, col=2),
    PositionToken("c", "C", "left", "main", row=3, col=3),
    PositionToken("v", "V", "left", "main", row=3, col=4),
    PositionToken("b", "B", "left", "main", row=3, col=5),
    # Bottom row (row 4)
    PositionToken("lfn", "Left Fn", "left", "bottom", row=4, col=0),
    PositionToken("grav", "Grave/Tilde", "left", "bottom", row=4, col=1),
    PositionToken("caps", "Caps Lock", "left", "bottom", row=4, col=2),
    PositionToken("left", "Left Arrow", "left", "bottom", row=4, col=3),
    PositionToken("rght", "Right Arrow", "left", "bottom", row=4, col=4),
    # Left thumb cluster
    PositionToken("lctr", "Left Control", "left", "thumb", row=5, col=0),
    PositionToken("lalt", "Left Alt", "left", "thumb", row=5, col=1),
    PositionToken("bspc", "Backspace", "left", "thumb", row=6, col=0),
    PositionToken("del", "Delete", "left", "thumb", row=6, col=1),
    PositionToken("home", "Home", "left", "thumb", row=7, col=0),
    PositionToken("end", "End", "left", "thumb", row=7, col=1),
    # Right module — main keys
    # Number row (row 0)
    PositionToken("6", "6", "right", "main", row=0, col=0),
    PositionToken("7", "7", "right", "main", row=0, col=1),
    PositionToken("8", "8", "right", "main", row=0, col=2),
    PositionToken("9", "9", "right", "main", row=0, col=3),
    PositionToken("0", "0", "right", "main", row=0, col=4),
    PositionToken("hyph", "Hyphen/Underscore", "right", "main", row=0, col=5),
    # Top alpha (row 1)
    PositionToken("hk3", "Hotkey 3", "right", "hotkey", row=1, col=0),
    PositionToken("y", "Y", "right", "main", row=1, col=1),
    PositionToken("u", "U", "right", "main", row=1, col=2),
    PositionToken("i", "I", "right", "main", row=1, col=3),
    PositionToken("o", "O", "right", "main", row=1, col=4),
    PositionToken("p", "P", "right", "main", row=1, col=5),
    PositionToken("bsls", "Backslash/Pipe", "right", "main", row=1, col=6),
    # Home row (row 2)
    PositionToken("hk4", "Hotkey 4", "right", "hotkey", row=2, col=0),
    PositionToken("h", "H", "right", "main", row=2, col=1),
    PositionToken("j", "J", "right", "main", row=2, col=2),
    PositionToken("k", "K", "right", "main", row=2, col=3),
    PositionToken("l", "L", "right", "main", row=2, col=4),
    PositionToken("scol", "Semicolon/Colon", "right", "main", row=2, col=5),
    PositionToken("apos", "Apostrophe/Quote", "right", "main", row=2, col=6),
    # Bottom alpha (row 3)
    PositionToken("n", "N", "right", "main", row=3, col=1),
    PositionToken("m", "M", "right", "main", row=3, col=2),
    PositionToken("comm", "Comma/Less", "right", "main", row=3, col=3),
    PositionToken("perd", "Period/Greater", "right", "main", row=3, col=4),
    PositionToken("fsls", "Forward Slash/Question", "right", "main", row=3, col=5),
    PositionToken("rshf", "Right Shift", "right", "main", row=3, col=6),
    # Bottom row (row 4)
    PositionToken("up", "Up Arrow", "right", "bottom", row=4, col=2),
    PositionToken("down", "Down Arrow", "right", "bottom", row=4, col=3),
    PositionToken("obrk", "Open Bracket", "right", "bottom", row=4, col=4),
    PositionToken("cbrk", "Close Bracket", "right", "bottom", row=4, col=5),
    PositionToken("rfn", "Right Fn", "right", "bottom", row=4, col=6),
    # Right thumb cluster
    PositionToken("rwin", "Right Gui (Cmd)", "right", "thumb", row=5, col=0),
    PositionToken("rctr", "Right Control", "right", "thumb", row=5, col=1),
    PositionToken("pgup", "Page Up", "right", "thumb", row=7, col=0),
    PositionToken("ent", "Enter", "right", "thumb", row=6, col=0),
    PositionToken("spc", "Space", "right", "thumb", row=6, col=1),
    PositionToken("pgdn", "Page Down", "right", "thumb", row=7, col=1),
    # Special positions
    PositionToken("pedl", "Foot Pedal", "special", "special"),
    PositionToken("ind1", "LED Indicator 1", "special", "indicator"),
    PositionToken("ind2", "LED Indicator 2", "special", "indicator"),
    PositionToken("ind3", "LED Indicator 3", "special", "indicator"),
    PositionToken("ind4", "LED Indicator 4", "special", "indicator"),
    PositionToken("ind5", "LED Indicator 5", "special", "indicator"),
    PositionToken("ind6", "LED Indicator 6", "special", "indicator"),
]

# Lookup by token string (case-insensitive)
POSITION_TOKEN_MAP: dict[str, PositionToken] = {
    pt.token.lower(): pt for pt in POSITION_TOKENS
}

# ---------------------------------------------------------------------------
# Action tokens — what a key can do
# ---------------------------------------------------------------------------

ACTION_TOKENS: list[ActionToken] = [
    # Letters
    *[ActionToken(ch, f"keyboard {ch}/{ch.upper()}", "Letters") for ch in "abcdefghijklmnopqrstuvwxyz"],
    # Numbers
    ActionToken("1", "keyboard 1/!", "Numbers"),
    ActionToken("2", "keyboard 2/@", "Numbers"),
    ActionToken("3", "keyboard 3/#", "Numbers"),
    ActionToken("4", "keyboard 4/$", "Numbers"),
    ActionToken("5", "keyboard 5/%", "Numbers"),
    ActionToken("6", "keyboard 6/^", "Numbers"),
    ActionToken("7", "keyboard 7/&", "Numbers"),
    ActionToken("8", "keyboard 8/*", "Numbers"),
    ActionToken("9", "keyboard 9/(", "Numbers"),
    ActionToken("0", "keyboard 0/)", "Numbers"),
    # Punctuation & Symbols
    ActionToken("hyph", "- and _", "Punctuation"),
    ActionToken("eql", "= and +", "Punctuation"),
    ActionToken("obrk", "[ and {", "Punctuation"),
    ActionToken("cbrk", "] and }", "Punctuation"),
    ActionToken("bsls", "\\ and |", "Punctuation"),
    ActionToken("scol", "; and :", "Punctuation"),
    ActionToken("apos", "' and \"", "Punctuation"),
    ActionToken("grav", "` and ~", "Punctuation"),
    ActionToken("comm", ", and <", "Punctuation"),
    ActionToken("perd", ". and >", "Punctuation"),
    ActionToken("fsls", "/ and ?", "Punctuation"),
    ActionToken("int#", "non-US # and ~", "Punctuation"),
    ActionToken("int\\", "non-US \\ and |", "Punctuation"),
    # Modifiers
    ActionToken("lshf", "Left Shift", "Modifiers", is_modifier=True),
    ActionToken("rshf", "Right Shift", "Modifiers", is_modifier=True),
    ActionToken("lctr", "Left Control", "Modifiers", is_modifier=True),
    ActionToken("rctr", "Right Control", "Modifiers", is_modifier=True),
    ActionToken("lalt", "Left Alt", "Modifiers", is_modifier=True),
    ActionToken("ralt", "Right Alt", "Modifiers", is_modifier=True),
    ActionToken("lwin", "Left Gui (Cmd)", "Modifiers", is_modifier=True),
    ActionToken("rwin", "Right Gui (Cmd)", "Modifiers", is_modifier=True),
    # Navigation
    ActionToken("up", "Up Arrow", "Navigation"),
    ActionToken("down", "Down Arrow", "Navigation"),
    ActionToken("left", "Left Arrow", "Navigation"),
    ActionToken("rght", "Right Arrow", "Navigation"),
    ActionToken("home", "Home", "Navigation"),
    ActionToken("end", "End", "Navigation"),
    ActionToken("pgup", "Page Up", "Navigation"),
    ActionToken("pgdn", "Page Down", "Navigation"),
    ActionToken("ins", "Insert", "Navigation"),
    # Editing
    ActionToken("bspc", "Backspace", "Editing"),
    ActionToken("del", "Delete", "Editing"),
    ActionToken("ent", "Return/Enter", "Editing"),
    ActionToken("tab", "Tab", "Editing"),
    ActionToken("spc", "Spacebar", "Editing"),
    ActionToken("esc", "Escape", "Editing"),
    ActionToken("caps", "Caps Lock", "Editing"),
    # Function keys
    *[ActionToken(f"f{n}", f"F{n}", "Function Keys") for n in range(1, 25)],
    # Keypad
    ActionToken("nmlk", "Num Lock", "Keypad"),
    ActionToken("kp/", "Keypad /", "Keypad"),
    ActionToken("kp*", "Keypad *", "Keypad"),
    ActionToken("kp-", "Keypad -", "Keypad"),
    ActionToken("kp+", "Keypad +", "Keypad"),
    ActionToken("kpen", "Keypad Enter", "Keypad"),
    *[ActionToken(f"kp{n}", f"Keypad {n}", "Keypad") for n in range(10)],
    ActionToken("kp.", "Keypad .", "Keypad"),
    ActionToken("kp=", "Keypad =", "Keypad"),
    # System
    ActionToken("prnt", "Print Screen", "System"),
    ActionToken("sclk", "Scroll Lock", "System"),
    ActionToken("paus", "Pause", "System"),
    ActionToken("app", "Application/Menu", "System"),
    ActionToken("powr", "Power", "System"),
    # Media / Consumer
    ActionToken("next", "Scan Next Track", "Media"),
    ActionToken("prev", "Scan Previous Track", "Media"),
    ActionToken("play", "Play", "Media"),
    ActionToken("stop", "Stop", "Media"),
    ActionToken("mute", "Mute", "Media"),
    ActionToken("vol+", "Volume Up", "Media"),
    ActionToken("vol-", "Volume Down", "Media"),
    ActionToken("fwrd", "Forward", "Media"),
    ActionToken("rewd", "Rewind", "Media"),
    ActionToken("cpau", "Pause", "Media"),
    ActionToken("ejct", "Eject", "Media"),
    ActionToken("plpa", "Play/Pause", "Media"),
    ActionToken("recr", "Record", "Media"),
    ActionToken("ranp", "Random Play", "Media"),
    ActionToken("plsk", "Play/Skip", "Media"),
    ActionToken("calc", "Calculator", "Media"),
    ActionToken("mmut", "Microphone Mute", "Media"),
    # Mouse
    ActionToken("lmou", "Left Click", "Mouse"),
    ActionToken("rmou", "Right Click", "Mouse"),
    ActionToken("mmou", "Middle Click", "Mouse"),
    ActionToken("4mou", "Mouse Button 4", "Mouse"),
    ActionToken("5mou", "Mouse Button 5", "Mouse"),
    ActionToken("sumo", "Scroll Up", "Mouse"),
    ActionToken("sdmo", "Scroll Down", "Mouse"),
    ActionToken("moul", "Mouse Move Left", "Mouse"),
    ActionToken("mour", "Mouse Move Right", "Mouse"),
    ActionToken("mouu", "Mouse Move Up", "Mouse"),
    ActionToken("moud", "Mouse Move Down", "Mouse"),
    # Layer Control
    ActionToken("Defs", "Default Layer Shift", "Layer Control"),
    ActionToken("Deft", "Default Layer Toggle", "Layer Control"),
    ActionToken("keys", "Keypad Layer Shift", "Layer Control"),
    ActionToken("keyt", "Keypad Layer Toggle", "Layer Control"),
    ActionToken("fn1s", "Fn1 Layer Shift", "Layer Control"),
    ActionToken("fn1t", "Fn1 Layer Toggle", "Layer Control"),
    ActionToken("fn2s", "Fn2 Layer Shift", "Layer Control"),
    ActionToken("fn2t", "Fn2 Layer Toggle", "Layer Control"),
    ActionToken("fn3s", "Fn3 Layer Shift", "Layer Control"),
    ActionToken("fn3t", "Fn3 Layer Toggle", "Layer Control"),
    # Profile Switching
    *[ActionToken(f"pro{n}", f"Load Profile {n}", "Profile Switching") for n in range(10)],
    # Multi-Modifiers
    ActionToken("hypr", "Hyper (Ctrl+Alt+Win+Shift)", "Multi-Modifiers", is_modifier=True),
    ActionToken("meh", "Meh (Ctrl+Alt+Shift)", "Multi-Modifiers", is_modifier=True),
    ActionToken("caws", "Ctrl+Alt+Win+Shift", "Multi-Modifiers", is_modifier=True),
    ActionToken("xaws", "Ctrl+Alt+Win", "Multi-Modifiers", is_modifier=True),
    ActionToken("cxws", "Ctrl+Win+Shift", "Multi-Modifiers", is_modifier=True),
    ActionToken("caxs", "Ctrl+Alt+Shift", "Multi-Modifiers", is_modifier=True),
    ActionToken("cawx", "Alt+Win+Shift", "Multi-Modifiers", is_modifier=True),
    ActionToken("caxx", "Ctrl+Alt", "Multi-Modifiers", is_modifier=True),
    ActionToken("cxwx", "Ctrl+Win", "Multi-Modifiers", is_modifier=True),
    ActionToken("cxxs", "Ctrl+Shift", "Multi-Modifiers", is_modifier=True),
    ActionToken("xawx", "Alt+Win", "Multi-Modifiers", is_modifier=True),
    ActionToken("xaxs", "Alt+Shift", "Multi-Modifiers", is_modifier=True),
    ActionToken("xxws", "Win+Shift", "Multi-Modifiers", is_modifier=True),
    # Special
    ActionToken("null", "No Action (Disable Key)", "Special"),
    ActionToken("ss", "SmartSet Key", "Special"),
    ActionToken("ledt", "LED Toggle On/Off", "Special"),
    ActionToken("led+", "LED Brightness Up", "Special"),
    ActionToken("led-", "LED Brightness Down", "Special"),
    ActionToken("mstp", "Stop Macro Playback", "Special"),
    # International
    *[ActionToken(f"int{n}", f"International {n}", "International") for n in range(1, 10)],
    *[ActionToken(f"lng{n}", f"Language {n}", "International") for n in range(1, 10)],
]

# Lookup by token string (case-insensitive)
ACTION_TOKEN_MAP: dict[str, ActionToken] = {
    at.token.lower(): at for at in ACTION_TOKENS
}

# Ordered list of categories for UI display
ACTION_CATEGORIES: list[str] = [
    "Letters",
    "Numbers",
    "Punctuation",
    "Modifiers",
    "Navigation",
    "Editing",
    "Function Keys",
    "Keypad",
    "System",
    "Media",
    "Mouse",
    "Layer Control",
    "Profile Switching",
    "Multi-Modifiers",
    "Special",
    "International",
]


def get_actions_by_category() -> dict[str, list[ActionToken]]:
    """Return action tokens grouped by category, in display order."""
    grouped: dict[str, list[ActionToken]] = {cat: [] for cat in ACTION_CATEGORIES}
    for action_token in ACTION_TOKENS:
        grouped[action_token.category].append(action_token)
    return grouped


def lookup_action(token: str) -> ActionToken | None:
    """Look up an action token by string (case-insensitive)."""
    return ACTION_TOKEN_MAP.get(token.lower())


def lookup_position(token: str) -> PositionToken | None:
    """Look up a position token by string (case-insensitive)."""
    return POSITION_TOKEN_MAP.get(token.lower())


# ---------------------------------------------------------------------------
# Search aliases — maps typed characters / common names → token strings
# so users can type ";" to find "scol", "[" to find "obrk", etc.
# ---------------------------------------------------------------------------

SEARCH_ALIASES: dict[str, list[str]] = {
    # Punctuation characters → token
    ";": ["scol"], ":": ["scol"],
    "'": ["apos"], '"': ["apos"],
    "`": ["grav"], "~": ["grav"],
    ",": ["comm"], "<": ["comm"],
    ".": ["perd"], ">": ["perd"],
    "/": ["fsls"], "?": ["fsls"],
    "\\": ["bsls"], "|": ["bsls"],
    "[": ["obrk"], "{": ["obrk"],
    "]": ["cbrk"], "}": ["cbrk"],
    "-": ["hyph"], "_": ["hyph"],
    "=": ["eql"], "+": ["eql"],
    "!": ["1"], "@": ["2"], "#": ["3"], "$": ["4"],
    "%": ["5"], "^": ["6"], "&": ["7"], "*": ["8"],
    "(": ["9"], ")": ["0"],
    # Common English names → token
    "backspace": ["bspc"],
    "back": ["bspc"],
    "delete": ["del"],
    "enter": ["ent"],
    "return": ["ent"],
    "space": ["spc"],
    "spacebar": ["spc"],
    "escape": ["esc"],
    "capslock": ["caps"],
    "caps lock": ["caps"],
    "shift": ["lshf", "rshf"],
    "left shift": ["lshf"],
    "right shift": ["rshf"],
    "control": ["lctr", "rctr"],
    "ctrl": ["lctr", "rctr"],
    "left ctrl": ["lctr"],
    "left control": ["lctr"],
    "right ctrl": ["rctr"],
    "right control": ["rctr"],
    "alt": ["lalt", "ralt"],
    "option": ["lalt", "ralt"],
    "left alt": ["lalt"],
    "right alt": ["ralt"],
    "cmd": ["lwin", "rwin"],
    "command": ["lwin", "rwin"],
    "gui": ["lwin", "rwin"],
    "super": ["lwin", "rwin"],
    "win": ["lwin", "rwin"],
    "left cmd": ["lwin"],
    "right cmd": ["rwin"],
    "up": ["up"],
    "down": ["down"],
    "left": ["left"],
    "right": ["rght"],
    "home": ["home"],
    "end": ["end"],
    "page up": ["pgup"],
    "pageup": ["pgup"],
    "page down": ["pgdn"],
    "pagedown": ["pgdn"],
    "insert": ["ins"],
    "tab": ["tab"],
    "numlock": ["nmlk"],
    "num lock": ["nmlk"],
    "scroll lock": ["sclk"],
    "scrolllock": ["sclk"],
    "print screen": ["prnt"],
    "printscreen": ["prnt"],
    "pause": ["paus"],
    "play/pause": ["plpa"],
    "mute": ["mute"],
    "volume up": ["vol+"],
    "volume down": ["vol-"],
    "brightness up": ["led+"],
    "brightness down": ["led-"],
    "semicolon": ["scol"],
    "apostrophe": ["apos"],
    "quote": ["apos"],
    "grave": ["grav"],
    "tilde": ["grav"],
    "comma": ["comm"],
    "period": ["perd"],
    "dot": ["perd"],
    "slash": ["fsls"],
    "backslash": ["bsls"],
    "bracket": ["obrk", "cbrk"],
    "hyphen": ["hyph"],
    "minus": ["hyph"],
    "dash": ["hyph"],
    "equal": ["eql"],
    "equals": ["eql"],
    "plus": ["eql"],
    "pipe": ["bsls"],
}


def search_actions(query: str) -> list[ActionToken]:
    """Search action tokens by token string, name, or alias (case-insensitive)."""
    query_lower = query.lower().strip()
    if not query_lower:
        return list(ACTION_TOKENS)

    # Check aliases first for exact character/name matches
    alias_tokens = SEARCH_ALIASES.get(query_lower, [])
    if alias_tokens:
        results = []
        seen = set()
        for token_str in alias_tokens:
            action_token = ACTION_TOKEN_MAP.get(token_str.lower())
            if action_token and action_token.token not in seen:
                results.append(action_token)
                seen.add(action_token.token)
        # Also include regular search results after alias matches
        for action_token in ACTION_TOKENS:
            if action_token.token not in seen and (
                query_lower in action_token.token.lower()
                or query_lower in action_token.name.lower()
            ):
                results.append(action_token)
                seen.add(action_token.token)
        return results

    # Standard search: match against token string or name
    results = []
    for action_token in ACTION_TOKENS:
        if (
            query_lower in action_token.token.lower()
            or query_lower in action_token.name.lower()
        ):
            results.append(action_token)
    return results


# Default key labels — maps position token to its default action label
DEFAULT_KEY_LABELS: dict[str, str] = {
    pt.token: pt.name for pt in POSITION_TOKENS
}
