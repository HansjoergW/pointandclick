"""Unit tests for ControlsConfig keybindings mappings."""

from pacframework.core.engine.controls_config import ControlsConfig


def test_controls_config_defaults() -> None:
    """Verifies default keybinding mapping dictionary."""
    cfg = ControlsConfig()

    assert cfg.keybindings["quick_save"] == "F5"
    assert cfg.keybindings["quick_load"] == "F9"
    assert cfg.keybindings["toggle_debug"] == "F3"
    assert cfg.keybindings["toggle_fullscreen"] == "F11"
    assert cfg.keybindings["toggle_pause"] == "P"


def test_controls_config_custom_bindings() -> None:
    """Verifies custom keybinding override."""
    cfg = ControlsConfig(keybindings={"custom_action": "SPACE", "quick_save": "CTRL+S"})

    assert cfg.keybindings["custom_action"] == "SPACE"
    assert cfg.keybindings["quick_save"] == "CTRL+S"
