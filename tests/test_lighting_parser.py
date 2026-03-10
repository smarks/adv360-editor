"""Tests for the LED lighting file parser and serializer."""

from __future__ import annotations

from pathlib import Path

from models.lighting import LEDEntry, LightingFile


FIXTURES = Path(__file__).parent / "fixtures"


class TestLEDEntryParsing:
    def test_parse_sample_file(self) -> None:
        lighting = LightingFile.from_file(FIXTURES / "led_sample.txt")
        ind1 = lighting.indicators["IND1"]
        assert len(ind1.entries) == 1
        assert ind1.entries[0].function == "caps"
        assert ind1.entries[0].color == (255, 0, 0)

    def test_parse_layer_mode(self) -> None:
        lighting = LightingFile.from_file(FIXTURES / "led_sample.txt")
        ind3 = lighting.indicators["IND3"]
        assert ind3.is_layer_mode
        assert len(ind3.entries) == 5

    def test_parse_profile_indicator(self) -> None:
        lighting = LightingFile.from_file(FIXTURES / "led_sample.txt")
        ind2 = lighting.indicators["IND2"]
        assert len(ind2.entries) == 1
        assert ind2.entries[0].function == "prof"
        assert ind2.entries[0].color == (0, 255, 0)

    def test_single_function_not_layer_mode(self) -> None:
        lighting = LightingFile.from_file(FIXTURES / "led_sample.txt")
        ind1 = lighting.indicators["IND1"]
        assert not ind1.is_layer_mode

    def test_primary_function(self) -> None:
        lighting = LightingFile.from_file(FIXTURES / "led_sample.txt")
        assert lighting.indicators["IND1"].primary_function == "caps"
        assert lighting.indicators["IND2"].primary_function == "prof"
        assert lighting.indicators["IND3"].primary_function == "layer"


class TestLEDEntrySerialization:
    def test_entry_to_syntax(self) -> None:
        entry = LEDEntry(position="IND1", function="caps", red=255, green=0, blue=0)
        assert entry.to_syntax() == "[IND1]>[caps][255][000][000]"

    def test_entry_hex_color(self) -> None:
        entry = LEDEntry(position="IND1", function="caps", red=255, green=128, blue=0)
        assert entry.hex_color == "#ff8000"

    def test_zero_color_hex(self) -> None:
        entry = LEDEntry(position="IND1", function="null", red=0, green=0, blue=0)
        assert entry.hex_color == "#000000"


class TestLightingFileRoundTrip:
    def test_round_trip(self) -> None:
        lighting = LightingFile.from_file(FIXTURES / "led_sample.txt")
        serialized = lighting.serialize()
        lighting2 = LightingFile.from_string(serialized)

        for position in lighting.indicators:
            original_entries = lighting.indicators[position].entries
            restored_entries = lighting2.indicators[position].entries
            assert len(original_entries) == len(restored_entries)
            for original_entry, restored_entry in zip(original_entries, restored_entries):
                assert original_entry.to_syntax() == restored_entry.to_syntax()

    def test_serialize_empty(self) -> None:
        lighting = LightingFile.from_string("")
        serialized = lighting.serialize()
        assert serialized == ""

    def test_nonexistent_file(self) -> None:
        lighting = LightingFile.from_file("/nonexistent/led_1.txt")
        for config in lighting.indicators.values():
            assert len(config.entries) == 0


class TestLEDColorClamping:
    def test_color_values_clamped(self) -> None:
        # Values should be clamped to 0-255 range
        lighting = LightingFile.from_string("[IND1]>[caps][300][000][000]")
        ind1 = lighting.indicators["IND1"]
        assert len(ind1.entries) == 1
        assert ind1.entries[0].red == 255  # clamped from 300
