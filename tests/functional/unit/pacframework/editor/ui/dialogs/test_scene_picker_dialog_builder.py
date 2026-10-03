"""Unit tests for ScenePickerDialog builder helper functions."""

from pathlib import Path
from unittest.mock import MagicMock

import arcade.gui

from pacframework.editor.ui.dialogs.scene_picker_dialog import _ensure_active_window
from pacframework.editor.ui.dialogs.scene_picker_dialog_builder import (
    _create_dialog_layout,
    _find_clicked_item_index,
    _populate_scene_items,
)


def test_create_dialog_layout() -> None:
    _ensure_active_window()
    search_changed = MagicMock()
    confirm_cb = MagicMock()
    cancel_cb = MagicMock()

    root, dialog_box, search_input, items_box, footer = _create_dialog_layout(
        dialog_width=640,
        on_search_changed=search_changed,
        on_confirm=confirm_cb,
        on_cancel=cancel_cb,
    )

    assert isinstance(root, arcade.gui.UIAnchorLayout)
    assert isinstance(dialog_box, arcade.gui.UIBoxLayout)
    assert isinstance(search_input, arcade.gui.UIInputText)
    assert isinstance(items_box, arcade.gui.UIBoxLayout)
    assert isinstance(footer, arcade.gui.UIBoxLayout)


def test_populate_scene_items_and_find_clicked_index() -> None:
    _ensure_active_window()
    items_box = arcade.gui.UIBoxLayout(vertical=True, space_between=4, width=600)
    scenes = [
        ("room_1", Path("scenes/room_1.yaml")),
        ("room_2", Path("scenes/room_2.yaml")),
    ]
    select_cb = MagicMock()
    confirm_cb = MagicMock()

    _populate_scene_items(
        items_box=items_box,
        filtered_scenes=scenes,
        selected_index=0,
        dialog_width=640,
        item_height=30.0,
        on_select_item=select_cb,
        on_confirm_item=confirm_cb,
    )
    assert len(items_box.children) == 2

    # Click first item
    hit = _find_clicked_item_index(
        x=640.0,
        y=490.0,
        center_x=640.0,
        center_y=360.0,
        half_w=320.0,
        half_h=240.0,
        filtered_count=2,
        selected_index=0,
        item_height=30.0,
    )
    assert hit == 0

    # Outside bounds
    hit_outside = _find_clicked_item_index(
        x=10.0,
        y=10.0,
        center_x=640.0,
        center_y=360.0,
        half_w=320.0,
        half_h=240.0,
        filtered_count=2,
        selected_index=0,
        item_height=30.0,
    )
    assert hit_outside is None
