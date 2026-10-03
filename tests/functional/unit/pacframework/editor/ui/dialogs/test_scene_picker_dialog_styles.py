"""Unit tests for ScenePickerDialog style definitions."""

from pacframework.editor.ui.dialogs.scene_picker_dialog_styles import (
    STYLE_ACTION_BUTTON,
    STYLE_ITEM_DEFAULT,
    STYLE_ITEM_SELECTED,
    STYLE_SEARCH_INPUT,
)


def test_styles_structure() -> None:
    for style_dict in (STYLE_ITEM_DEFAULT, STYLE_ITEM_SELECTED, STYLE_ACTION_BUTTON, STYLE_SEARCH_INPUT):
        assert "normal" in style_dict
        assert "hover" in style_dict
        assert "press" in style_dict
        assert "disabled" in style_dict
