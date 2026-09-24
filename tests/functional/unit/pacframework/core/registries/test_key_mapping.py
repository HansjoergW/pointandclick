"""Tests for KeyBinding and key mapping helpers."""

import pytest

from pacframework.core.registries.key_mapping import (
    MOD_ALT,
    MOD_CTRL,
    MOD_SHIFT,
    KeyBinding,
)


class TestKeyBinding:
    """Test suite for KeyBinding parsing and data representation."""

    def test_from_str_single_key(self) -> None:
        """Verify parsing single keys."""
        binding_f5 = KeyBinding.from_str(value="F5")
        assert binding_f5.symbol == 65474
        assert binding_f5.modifiers == 0

        binding_esc = KeyBinding.from_str(value="ESCAPE")
        assert binding_esc.symbol == 65307

        binding_space = KeyBinding.from_str(value="space")
        assert binding_space.symbol == 32

        binding_letter = KeyBinding.from_str(value="s")
        assert binding_letter.symbol == ord("s")

    def test_from_str_with_modifiers(self) -> None:
        """Verify parsing key bindings with modifier combinations."""
        binding_ctrl_s = KeyBinding.from_str(value="CTRL+S")
        assert binding_ctrl_s.symbol == ord("s")
        assert binding_ctrl_s.modifiers == MOD_CTRL

        binding_shift_f3 = KeyBinding.from_str(value="SHIFT+F3")
        assert binding_shift_f3.symbol == 65472
        assert binding_shift_f3.modifiers == MOD_SHIFT

        binding_ctrl_alt_d = KeyBinding.from_str(value="CTRL+ALT+d")
        assert binding_ctrl_alt_d.symbol == ord("d")
        assert binding_ctrl_alt_d.modifiers == (MOD_CTRL | MOD_ALT)

    def test_from_str_invalid_inputs(self) -> None:
        """Verify errors on empty or invalid key strings."""
        with pytest.raises(ValueError, match="Empty key binding"):
            KeyBinding.from_str(value="")

        with pytest.raises(ValueError, match="Multiple key symbols"):
            KeyBinding.from_str(value="F5+F6")

        with pytest.raises(ValueError, match="Unknown key name"):
            KeyBinding.from_str(value="CTRL+UNKNOWNKEY")

        with pytest.raises(ValueError, match="No key symbol"):
            KeyBinding.from_str(value="CTRL+SHIFT")
