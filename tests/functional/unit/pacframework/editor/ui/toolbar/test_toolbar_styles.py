"""Unit tests for toolbar styling tokens."""

from pacframework.editor.ui.toolbar.toolbar_styles import (
    COLOR_CARD_BG,
    COLOR_PANEL_BG,
    COLOR_PANEL_BORDER,
    COLOR_ROW_HOVER,
    COLOR_ROW_SELECTED,
    COLOR_TEXT_ACCENT,
    COLOR_TEXT_MUTED,
    COLOR_TEXT_PRIMARY,
    COLOR_UI_BG_DARK,
    STYLE_TOOLBAR_BUTTON,
    STYLE_TOOLBAR_TOGGLE_ACTIVE,
)


def test_toolbar_colors_defined() -> None:
    """Verify that expected color constants exist with valid RGBA tuples."""
    for color in (
        COLOR_UI_BG_DARK,
        COLOR_PANEL_BG,
        COLOR_PANEL_BORDER,
        COLOR_CARD_BG,
        COLOR_ROW_HOVER,
        COLOR_ROW_SELECTED,
        COLOR_TEXT_PRIMARY,
        COLOR_TEXT_MUTED,
        COLOR_TEXT_ACCENT,
    ):
        assert isinstance(color, tuple)
        assert len(color) == 4
        assert all(0 <= channel <= 255 for channel in color)


def test_toolbar_button_styles() -> None:
    """Verify toolbar button and toggle styles contain standard states."""
    for style_dict in (STYLE_TOOLBAR_BUTTON, STYLE_TOOLBAR_TOGGLE_ACTIVE):
        assert "normal" in style_dict
        assert "hover" in style_dict
        assert "press" in style_dict
        assert "disabled" in style_dict
