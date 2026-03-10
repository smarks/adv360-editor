"""Tests for the Karabiner-Elements export module."""

from __future__ import annotations

from models.karabiner import (
    MULTI_MODIFIER_TOKENS,
    TOKEN_TO_CONSUMER_KEY,
    TOKEN_TO_KEY_CODE,
    TOKEN_TO_MODIFIER,
    TOKEN_TO_POINTING_BUTTON,
    ExportResult,
    _convert_macro,
    _convert_remap,
    _is_action_mappable,
    _is_position_mappable,
    _make_to_event,
    _token_to_key_event,
    _token_to_modifier_list,
    export_profile,
)
from models.layout import LayoutFile, Macro, MacroStep, Remap, TapAndHold


class TestTokenToKeyEvent:
    def test_letter(self) -> None:
        assert _token_to_key_event("a") == {"key_code": "a"}

    def test_number(self) -> None:
        assert _token_to_key_event("5") == {"key_code": "5"}

    def test_punctuation(self) -> None:
        assert _token_to_key_event("scol") == {"key_code": "semicolon"}
        assert _token_to_key_event("obrk") == {"key_code": "open_bracket"}

    def test_modifier(self) -> None:
        assert _token_to_key_event("lshf") == {"key_code": "left_shift"}
        assert _token_to_key_event("lwin") == {"key_code": "left_command"}

    def test_navigation(self) -> None:
        assert _token_to_key_event("up") == {"key_code": "up_arrow"}
        assert _token_to_key_event("rght") == {"key_code": "right_arrow"}

    def test_editing(self) -> None:
        assert _token_to_key_event("bspc") == {"key_code": "delete_or_backspace"}
        assert _token_to_key_event("ent") == {"key_code": "return_or_enter"}
        assert _token_to_key_event("spc") == {"key_code": "spacebar"}

    def test_function_key(self) -> None:
        assert _token_to_key_event("f1") == {"key_code": "f1"}
        assert _token_to_key_event("f12") == {"key_code": "f12"}

    def test_keypad(self) -> None:
        assert _token_to_key_event("kp5") == {"key_code": "keypad_5"}
        assert _token_to_key_event("kp+") == {"key_code": "keypad_plus"}

    def test_media_uses_consumer_key(self) -> None:
        result = _token_to_key_event("vol+")
        assert result == {"consumer_key_code": "volume_increment"}

    def test_mouse_uses_pointing_button(self) -> None:
        result = _token_to_key_event("lmou")
        assert result == {"pointing_button": "button1"}

    def test_unmappable_returns_none(self) -> None:
        assert _token_to_key_event("null") is None
        assert _token_to_key_event("Defs") is None
        assert _token_to_key_event("pro1") is None

    def test_case_insensitive(self) -> None:
        assert _token_to_key_event("ESC") == {"key_code": "escape"}
        assert _token_to_key_event("Esc") == {"key_code": "escape"}


class TestModifierList:
    def test_single_modifier(self) -> None:
        assert _token_to_modifier_list("lshf") == ["left_shift"]
        assert _token_to_modifier_list("lwin") == ["left_command"]

    def test_multi_modifier_hyper(self) -> None:
        result = _token_to_modifier_list("hypr")
        assert "left_control" in result
        assert "left_option" in result
        assert "left_command" in result
        assert "left_shift" in result

    def test_multi_modifier_meh(self) -> None:
        result = _token_to_modifier_list("meh")
        assert "left_control" in result
        assert "left_option" in result
        assert "left_shift" in result
        assert "left_command" not in result

    def test_non_modifier_returns_none(self) -> None:
        assert _token_to_modifier_list("a") is None
        assert _token_to_modifier_list("ent") is None


class TestPositionMappable:
    def test_regular_keys_mappable(self) -> None:
        assert _is_position_mappable("a")
        assert _is_position_mappable("esc")
        assert _is_position_mappable("tab")

    def test_modifier_positions_mappable(self) -> None:
        assert _is_position_mappable("lshf")
        assert _is_position_mappable("lctr")

    def test_special_positions_not_mappable(self) -> None:
        assert not _is_position_mappable("lfn")
        assert not _is_position_mappable("rfn")
        assert not _is_position_mappable("kp")
        assert not _is_position_mappable("hk1")
        assert not _is_position_mappable("pedl")


class TestConvertRemap:
    def test_simple_remap(self) -> None:
        remap = Remap(position="esc", action="caps")
        manipulator, warning = _convert_remap(remap)
        assert warning is None
        assert manipulator is not None
        assert manipulator["from"] == {"key_code": "escape"}
        assert manipulator["to"] == [{"key_code": "caps_lock"}]

    def test_remap_to_modifier(self) -> None:
        remap = Remap(position="caps", action="lctr")
        manipulator, warning = _convert_remap(remap)
        assert warning is None
        assert manipulator["to"] == [{"key_code": "left_control"}]

    def test_tap_and_hold_with_modifier_hold(self) -> None:
        remap = Remap(
            position="caps",
            action="esc",
            tap_and_hold=TapAndHold(delay=200, hold_action="lctr"),
        )
        manipulator, warning = _convert_remap(remap)
        assert warning is None
        assert manipulator is not None
        # Should use "to" with lazy modifier + "to_if_alone" for tap
        assert manipulator["to_if_alone"] == [{"key_code": "escape"}]
        assert manipulator["to"][0]["key_code"] == "left_control"
        assert manipulator["to"][0]["lazy"] is True
        assert manipulator["parameters"]["basic.to_if_alone_timeout_milliseconds"] == 200

    def test_tap_and_hold_with_regular_hold(self) -> None:
        remap = Remap(
            position="a",
            action="a",
            tap_and_hold=TapAndHold(delay=300, hold_action="ent"),
        )
        manipulator, warning = _convert_remap(remap)
        assert warning is None
        assert manipulator["to_if_alone"] == [{"key_code": "a"}]
        assert manipulator["to_if_held_down"] == [{"key_code": "return_or_enter", "repeat": False}]
        assert manipulator["to_delayed_action"]["to_if_canceled"] == [{"key_code": "a"}]

    def test_unmappable_position_skipped(self) -> None:
        remap = Remap(position="hk1", action="a")
        manipulator, warning = _convert_remap(remap)
        assert manipulator is None
        assert warning is not None
        assert "hk1" in warning.message

    def test_unmappable_action_skipped(self) -> None:
        remap = Remap(position="a", action="Defs")
        manipulator, warning = _convert_remap(remap)
        assert manipulator is None
        assert warning is not None

    def test_multi_modifier_action(self) -> None:
        remap = Remap(position="caps", action="hypr")
        manipulator, warning = _convert_remap(remap)
        assert warning is None
        assert manipulator is not None
        to_event = manipulator["to"][0]
        assert to_event["key_code"] == "vk_none"
        assert "left_control" in to_event["modifiers"]
        assert "left_shift" in to_event["modifiers"]


class TestConvertMacro:
    def test_simple_keystroke_macro(self) -> None:
        macro = Macro(
            trigger="tab",
            steps=[
                MacroStep(action="h", step_type="tap"),
                MacroStep(action="i", step_type="tap"),
            ],
        )
        manipulator, warning = _convert_macro(macro)
        assert warning is None
        assert manipulator["from"] == {"key_code": "tab"}
        assert manipulator["to"] == [
            {"key_code": "h"},
            {"key_code": "i"},
        ]

    def test_macro_with_modifier_hold(self) -> None:
        # {tab}>{-lshf}{h}{+lshf}{i} = types "Hi"
        macro = Macro(
            trigger="tab",
            steps=[
                MacroStep(action="lshf", step_type="down"),
                MacroStep(action="h", step_type="tap"),
                MacroStep(action="lshf", step_type="up"),
                MacroStep(action="i", step_type="tap"),
            ],
        )
        manipulator, warning = _convert_macro(macro)
        assert warning is None
        assert len(manipulator["to"]) == 2
        assert manipulator["to"][0] == {"key_code": "h", "modifiers": ["left_shift"]}
        assert manipulator["to"][1] == {"key_code": "i"}

    def test_macro_with_co_trigger(self) -> None:
        macro = Macro(
            trigger="a",
            co_triggers=["lshf"],
            steps=[MacroStep(action="b", step_type="tap")],
        )
        manipulator, warning = _convert_macro(macro)
        assert warning is None
        assert manipulator["from"]["modifiers"] == {"mandatory": ["left_shift"]}

    def test_macro_with_unmappable_trigger(self) -> None:
        macro = Macro(trigger="hk1", steps=[MacroStep(action="a", step_type="tap")])
        manipulator, warning = _convert_macro(macro)
        assert manipulator is None
        assert warning is not None

    def test_macro_with_delay(self) -> None:
        macro = Macro(
            trigger="a",
            steps=[
                MacroStep(action="h", step_type="tap"),
                MacroStep(action="d100", step_type="delay"),
                MacroStep(action="i", step_type="tap"),
            ],
        )
        manipulator, warning = _convert_macro(macro)
        assert warning is None
        assert len(manipulator["to"]) == 3
        assert manipulator["to"][1] == {"key_code": "vk_none", "hold_down_milliseconds": 100}


class TestExportProfile:
    def test_empty_profile(self) -> None:
        layout = LayoutFile.from_string("")
        result = export_profile(layout, 1)
        assert result.json_data["title"] == "ADV360 Profile 1"
        assert result.json_data["rules"] == []
        assert result.remap_count == 0

    def test_profile_with_remaps(self) -> None:
        content = """<base>
[esc]>[caps]
[caps]>[esc]
"""
        layout = LayoutFile.from_string(content)
        result = export_profile(layout, 1)
        assert len(result.json_data["rules"]) == 1
        assert result.remap_count == 2
        rule = result.json_data["rules"][0]
        assert "Base" in rule["description"]
        assert len(rule["manipulators"]) == 2

    def test_profile_with_mixed_layers(self) -> None:
        content = """<base>
[esc]>[caps]

<keypad>
[q]>[kp1]
"""
        layout = LayoutFile.from_string(content)
        result = export_profile(layout, 3)
        assert len(result.json_data["rules"]) == 2
        assert "P3" in result.json_data["rules"][0]["description"]
        assert "Base" in result.json_data["rules"][0]["description"]
        assert "Keypad" in result.json_data["rules"][1]["description"]

    def test_unmappable_counted_as_skipped(self) -> None:
        content = """<base>
[esc]>[Defs]
"""
        layout = LayoutFile.from_string(content)
        result = export_profile(layout, 1)
        assert result.skipped_count == 1
        assert len(result.warnings) > 0

    def test_profile_title(self) -> None:
        layout = LayoutFile.from_string("")
        result = export_profile(layout, 5)
        assert result.json_data["title"] == "ADV360 Profile 5"


class TestTokenCoverage:
    """Verify that common tokens all have mappings."""

    def test_all_letters_mapped(self) -> None:
        for letter in "abcdefghijklmnopqrstuvwxyz":
            assert letter in TOKEN_TO_KEY_CODE

    def test_all_digits_mapped(self) -> None:
        for digit in "0123456789":
            assert digit in TOKEN_TO_KEY_CODE

    def test_all_function_keys_mapped(self) -> None:
        for function_key_number in range(1, 25):
            assert f"f{function_key_number}" in TOKEN_TO_KEY_CODE

    def test_all_modifiers_have_modifier_mapping(self) -> None:
        for token in ["lshf", "rshf", "lctr", "rctr", "lalt", "ralt", "lwin", "rwin"]:
            assert token in TOKEN_TO_MODIFIER

    def test_all_multi_modifiers_mapped(self) -> None:
        for token in ["hypr", "meh", "caws", "caxx", "cxwx", "cxxs", "xawx", "xaxs", "xxws"]:
            assert token in MULTI_MODIFIER_TOKENS

    def test_media_keys_mapped(self) -> None:
        for token in ["vol+", "vol-", "mute", "play", "next", "prev"]:
            assert token in TOKEN_TO_CONSUMER_KEY

    def test_mouse_buttons_mapped(self) -> None:
        for token in ["lmou", "rmou", "mmou"]:
            assert token in TOKEN_TO_POINTING_BUTTON
