"""Tests for the layout file parser and serializer."""

from __future__ import annotations

from pathlib import Path

import pytest

from models.layout import LayoutFile, Layer, Macro, MacroStep, Remap, TapAndHold


FIXTURES = Path(__file__).parent / "fixtures"


class TestRemapParsing:
    def test_simple_remap(self) -> None:
        layout = LayoutFile.from_string("<base>\n[esc]>[caps]")
        remaps = layout.layers["base"].remaps
        assert len(remaps) == 1
        assert remaps[0].position == "esc"
        assert remaps[0].action == "caps"
        assert remaps[0].tap_and_hold is None

    def test_tap_and_hold(self) -> None:
        layout = LayoutFile.from_string("<base>\n[caps]>[caps][t&h500][esc]")
        remaps = layout.layers["base"].remaps
        assert len(remaps) == 1
        assert remaps[0].position == "caps"
        assert remaps[0].action == "caps"
        assert remaps[0].tap_and_hold is not None
        assert remaps[0].tap_and_hold.delay == 500
        assert remaps[0].tap_and_hold.hold_action == "esc"

    def test_remap_to_syntax(self) -> None:
        remap = Remap(position="esc", action="caps")
        assert remap.to_syntax() == "[esc]>[caps]"

    def test_tap_and_hold_to_syntax(self) -> None:
        remap = Remap(
            position="caps",
            action="caps",
            tap_and_hold=TapAndHold(delay=250, hold_action="esc"),
        )
        assert remap.to_syntax() == "[caps]>[caps][t&h250][esc]"


class TestMacroParsing:
    def test_simple_macro(self) -> None:
        layout = LayoutFile.from_string("<base>\n{tab}>{-lshf}{h}{+lshf}{i}")
        macros = layout.layers["base"].macros
        assert len(macros) == 1
        macro = macros[0]
        assert macro.trigger == "tab"
        assert len(macro.co_triggers) == 0
        assert len(macro.steps) == 4
        assert macro.steps[0].action == "lshf"
        assert macro.steps[0].step_type == "down"
        assert macro.steps[1].action == "h"
        assert macro.steps[1].step_type == "tap"
        assert macro.steps[2].action == "lshf"
        assert macro.steps[2].step_type == "up"
        assert macro.steps[3].action == "i"
        assert macro.steps[3].step_type == "tap"

    def test_macro_with_co_trigger(self) -> None:
        layout = LayoutFile.from_string("<base>\n{lctr}{hk4}>{s9}{q}{w}{e}{r}{t}{y}")
        macros = layout.layers["base"].macros
        assert len(macros) == 1
        macro = macros[0]
        assert macro.trigger == "lctr"
        assert macro.co_triggers == ["hk4"]
        assert macro.speed == 9
        assert macro.multiplay is None
        assert len(macro.steps) == 6

    def test_macro_with_multiplay(self) -> None:
        layout = LayoutFile.from_string("<base>\n{hk1}>{x3}{vol+}")
        macros = layout.layers["base"].macros
        assert len(macros) == 1
        macro = macros[0]
        assert macro.trigger == "hk1"
        assert macro.multiplay == 3
        assert macro.speed is None
        assert len(macro.steps) == 1
        assert macro.steps[0].action == "vol+"

    def test_macro_with_delay(self) -> None:
        layout = LayoutFile.from_string("<base>\n{hk1}>{a}{d250}{b}")
        macros = layout.layers["base"].macros
        macro = macros[0]
        assert len(macro.steps) == 3
        assert macro.steps[1].action == "d250"
        assert macro.steps[1].step_type == "delay"

    def test_macro_to_syntax(self) -> None:
        macro = Macro(
            trigger="tab",
            co_triggers=[],
            speed=None,
            multiplay=None,
            steps=[
                MacroStep(action="lshf", step_type="down"),
                MacroStep(action="h", step_type="tap"),
                MacroStep(action="lshf", step_type="up"),
                MacroStep(action="i", step_type="tap"),
            ],
        )
        assert macro.to_syntax() == "{tab}>{-lshf}{h}{+lshf}{i}"

    def test_macro_with_prefixes_to_syntax(self) -> None:
        macro = Macro(
            trigger="lctr",
            co_triggers=["hk4"],
            speed=9,
            multiplay=None,
            steps=[MacroStep(action=ch) for ch in "qwerty"],
        )
        assert macro.to_syntax() == "{lctr}{hk4}>{s9}{q}{w}{e}{r}{t}{y}"

    def test_macro_token_count(self) -> None:
        macro = Macro(
            trigger="hk1",
            speed=5,
            multiplay=3,
            steps=[MacroStep(action="a"), MacroStep(action="b")],
        )
        # 2 steps + speed prefix + multiplay prefix = 4
        assert macro.token_count == 4


class TestLayerParsing:
    def test_multiple_layers(self) -> None:
        content = "<base>\n[esc]>[caps]\n\n<keypad>\n[7]>[kp7]\n\n<function1>\n\n<function2>\n\n<function3>\n"
        layout = LayoutFile.from_string(content)
        assert len(layout.layers["base"].remaps) == 1
        assert len(layout.layers["keypad"].remaps) == 1
        assert len(layout.layers["function1"].remaps) == 0
        assert len(layout.layers["function2"].remaps) == 0
        assert len(layout.layers["function3"].remaps) == 0

    def test_disabled_lines(self) -> None:
        layout = LayoutFile.from_string("<base>\n*[lshf]>[rshf]")
        layer = layout.layers["base"]
        assert len(layer.remaps) == 0
        assert len(layer.disabled_lines) == 1
        assert layer.disabled_lines[0] == "[lshf]>[rshf]"

    def test_customization_count(self) -> None:
        layout = LayoutFile.from_string(
            "<base>\n[esc]>[caps]\n{tab}>{a}{b}\n\n<keypad>\n\n<function1>\n\n<function2>\n\n<function3>\n"
        )
        assert layout.layers["base"].customization_count == 2
        assert layout.layers["keypad"].customization_count == 0


class TestLayoutFile:
    def test_parse_sample_file(self) -> None:
        layout = LayoutFile.from_file(FIXTURES / "layout_sample.txt")
        base = layout.layers["base"]
        # 2 simple remaps + 1 tap-and-hold = 3 remaps (esc>caps, caps>esc, caps>caps t&h)
        # Wait: there are [esc]>[caps], [caps]>[esc], and [caps]>[caps][t&h500][esc]
        # That's 3 remaps
        assert len(base.remaps) == 3
        assert len(base.macros) == 3
        assert len(base.disabled_lines) == 1

        keypad = layout.layers["keypad"]
        assert len(keypad.remaps) == 3

        function1 = layout.layers["function1"]
        assert len(function1.remaps) == 2

    def test_parse_empty_file(self) -> None:
        layout = LayoutFile.from_file(FIXTURES / "layout_empty.txt")
        for layer in layout.layers.values():
            assert layer.customization_count == 0

    def test_round_trip_empty(self) -> None:
        layout = LayoutFile.from_file(FIXTURES / "layout_empty.txt")
        serialized = layout.serialize()
        layout2 = LayoutFile.from_string(serialized)
        for layer_name in layout.layers:
            assert layout2.layers[layer_name].customization_count == 0

    def test_round_trip_sample(self) -> None:
        layout = LayoutFile.from_file(FIXTURES / "layout_sample.txt")
        serialized = layout.serialize()
        layout2 = LayoutFile.from_string(serialized)

        for layer_name in layout.layers:
            original = layout.layers[layer_name]
            restored = layout2.layers[layer_name]
            assert len(original.remaps) == len(restored.remaps)
            assert len(original.macros) == len(restored.macros)
            assert len(original.disabled_lines) == len(restored.disabled_lines)

            # Check syntax matches
            for original_remap, restored_remap in zip(original.remaps, restored.remaps):
                assert original_remap.to_syntax() == restored_remap.to_syntax()
            for original_macro, restored_macro in zip(original.macros, restored.macros):
                assert original_macro.to_syntax() == restored_macro.to_syntax()

    def test_profile_summary(self) -> None:
        layout = LayoutFile.from_file(FIXTURES / "layout_sample.txt")
        summary = layout.get_profile_summary()
        assert summary["base"]["remaps"] == 3
        assert summary["base"]["macros"] == 3
        assert summary["keypad"]["remaps"] == 3

    def test_total_macros(self) -> None:
        layout = LayoutFile.from_file(FIXTURES / "layout_sample.txt")
        assert layout.total_macros == 3

    def test_nonexistent_file(self) -> None:
        layout = LayoutFile.from_file("/nonexistent/path/layout_1.txt")
        for layer in layout.layers.values():
            assert layer.customization_count == 0


class TestTapAndHoldValidation:
    def test_valid_delay(self) -> None:
        tah = TapAndHold(delay=250, hold_action="esc")
        assert tah.delay == 250

    def test_invalid_delay_too_low(self) -> None:
        with pytest.raises(ValueError):
            TapAndHold(delay=0, hold_action="esc")

    def test_invalid_delay_too_high(self) -> None:
        with pytest.raises(ValueError):
            TapAndHold(delay=1000, hold_action="esc")
