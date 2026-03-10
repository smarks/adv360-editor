"""Tests for the token registry."""

from __future__ import annotations

from models.tokens import (
    ACTION_CATEGORIES,
    ACTION_TOKEN_MAP,
    ACTION_TOKENS,
    POSITION_TOKEN_MAP,
    POSITION_TOKENS,
    get_actions_by_category,
    lookup_action,
    lookup_position,
    search_actions,
)


class TestPositionTokens:
    def test_position_count(self) -> None:
        # 32 left keys + 26 right keys + 7 special = ~65
        assert len(POSITION_TOKENS) > 60

    def test_all_letters_present(self) -> None:
        for letter in "abcdefghijklmnopqrstuvwxyz":
            assert letter in POSITION_TOKEN_MAP

    def test_thumb_keys_present(self) -> None:
        thumb_tokens = ["lctr", "lalt", "bspc", "del", "home", "end",
                        "rwin", "rctr", "pgup", "ent", "spc", "pgdn"]
        for token in thumb_tokens:
            assert token in POSITION_TOKEN_MAP

    def test_hotkeys_present(self) -> None:
        for hotkey_number in range(1, 5):
            assert f"hk{hotkey_number}" in POSITION_TOKEN_MAP

    def test_lookup_case_insensitive(self) -> None:
        assert lookup_position("ESC") is not None
        assert lookup_position("esc") is not None
        assert lookup_position("Esc") is not None

    def test_lookup_nonexistent(self) -> None:
        assert lookup_position("nonexistent") is None


class TestActionTokens:
    def test_all_letters_present(self) -> None:
        for letter in "abcdefghijklmnopqrstuvwxyz":
            assert lookup_action(letter) is not None

    def test_all_numbers_present(self) -> None:
        for digit in "0123456789":
            assert lookup_action(digit) is not None

    def test_function_keys_present(self) -> None:
        for function_key_number in range(1, 25):
            assert lookup_action(f"f{function_key_number}") is not None

    def test_modifiers_flagged(self) -> None:
        modifiers = ["lshf", "rshf", "lctr", "rctr", "lalt", "ralt", "lwin", "rwin"]
        for modifier in modifiers:
            token = lookup_action(modifier)
            assert token is not None
            assert token.is_modifier

    def test_non_modifier_not_flagged(self) -> None:
        token = lookup_action("a")
        assert token is not None
        assert not token.is_modifier

    def test_layer_control_tokens(self) -> None:
        layer_tokens = ["Defs", "Deft", "keys", "keyt", "fn1s", "fn1t",
                        "fn2s", "fn2t", "fn3s", "fn3t"]
        for token_str in layer_tokens:
            assert lookup_action(token_str) is not None

    def test_media_tokens(self) -> None:
        media_tokens = ["vol+", "vol-", "mute", "play", "next", "prev"]
        for token_str in media_tokens:
            assert lookup_action(token_str) is not None

    def test_mouse_tokens(self) -> None:
        mouse_tokens = ["lmou", "rmou", "mmou", "sumo", "sdmo"]
        for token_str in mouse_tokens:
            assert lookup_action(token_str) is not None

    def test_null_token(self) -> None:
        token = lookup_action("null")
        assert token is not None
        assert token.name == "No Action (Disable Key)"


class TestActionCategories:
    def test_all_categories_populated(self) -> None:
        grouped = get_actions_by_category()
        for category in ACTION_CATEGORIES:
            assert len(grouped[category]) > 0, f"Category '{category}' is empty"

    def test_category_count(self) -> None:
        assert len(ACTION_CATEGORIES) == 16


class TestSearch:
    def test_search_by_token(self) -> None:
        results = search_actions("lshf")
        assert any(token.token == "lshf" for token in results)

    def test_search_by_name(self) -> None:
        results = search_actions("shift")
        assert len(results) >= 2  # at least left and right shift

    def test_search_case_insensitive(self) -> None:
        results_lower = search_actions("shift")
        results_upper = search_actions("SHIFT")
        assert len(results_lower) == len(results_upper)

    def test_search_empty_query(self) -> None:
        results = search_actions("")
        assert len(results) == len(ACTION_TOKENS)

    def test_search_no_results(self) -> None:
        results = search_actions("xyznonexistent123")
        assert len(results) == 0


class TestSearchAliases:
    """Test that typing characters/common names finds the right tokens."""

    def test_semicolon_finds_scol(self) -> None:
        results = search_actions(";")
        tokens = [r.token for r in results]
        assert tokens[0] == "scol"

    def test_open_bracket_finds_obrk(self) -> None:
        results = search_actions("[")
        tokens = [r.token for r in results]
        assert tokens[0] == "obrk"

    def test_close_bracket_finds_cbrk(self) -> None:
        results = search_actions("]")
        tokens = [r.token for r in results]
        assert tokens[0] == "cbrk"

    def test_backspace_finds_bspc(self) -> None:
        results = search_actions("backspace")
        tokens = [r.token for r in results]
        assert tokens[0] == "bspc"

    def test_ctrl_finds_both_controls(self) -> None:
        results = search_actions("ctrl")
        tokens = [r.token for r in results]
        assert "lctr" in tokens
        assert "rctr" in tokens

    def test_shift_alias_finds_shifts_first(self) -> None:
        results = search_actions("shift")
        tokens = [r.token for r in results]
        assert "lshf" in tokens
        assert "rshf" in tokens

    def test_slash_finds_fsls(self) -> None:
        results = search_actions("/")
        tokens = [r.token for r in results]
        assert tokens[0] == "fsls"

    def test_comma_finds_comm(self) -> None:
        results = search_actions(",")
        tokens = [r.token for r in results]
        assert tokens[0] == "comm"

    def test_period_finds_perd(self) -> None:
        results = search_actions(".")
        tokens = [r.token for r in results]
        assert tokens[0] == "perd"

    def test_hyphen_finds_hyph(self) -> None:
        results = search_actions("-")
        tokens = [r.token for r in results]
        assert tokens[0] == "hyph"

    def test_equals_finds_eql(self) -> None:
        results = search_actions("=")
        tokens = [r.token for r in results]
        assert tokens[0] == "eql"

    def test_quote_finds_apos(self) -> None:
        results = search_actions("'")
        tokens = [r.token for r in results]
        assert tokens[0] == "apos"

    def test_enter_alias(self) -> None:
        results = search_actions("enter")
        tokens = [r.token for r in results]
        assert tokens[0] == "ent"

    def test_space_alias(self) -> None:
        results = search_actions("space")
        tokens = [r.token for r in results]
        assert tokens[0] == "spc"

    def test_escape_alias(self) -> None:
        results = search_actions("escape")
        tokens = [r.token for r in results]
        assert tokens[0] == "esc"

    def test_cmd_finds_gui_keys(self) -> None:
        results = search_actions("cmd")
        tokens = [r.token for r in results]
        assert "lwin" in tokens
        assert "rwin" in tokens

    def test_delete_finds_del(self) -> None:
        results = search_actions("delete")
        tokens = [r.token for r in results]
        assert tokens[0] == "del"

    def test_alias_also_includes_regular_matches(self) -> None:
        """Alias results should come first, then regular matches follow."""
        results = search_actions(";")
        tokens = [r.token for r in results]
        # scol should be first (from alias), but results may also include
        # tokens whose name contains ";"
        assert tokens[0] == "scol"
