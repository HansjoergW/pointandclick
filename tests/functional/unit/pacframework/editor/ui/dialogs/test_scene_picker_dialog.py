"""Unit tests for ScenePickerDialog."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import arcade
import arcade.gui

from pacframework.editor.ui.dialogs.scene_picker_dialog import ScenePickerDialog


def test_dialog_initial_state() -> None:
    dialog = ScenePickerDialog()
    assert not dialog.is_visible
    assert dialog.query == ""
    assert dialog.selected_index == 0
    assert dialog.filtered_scenes == []
    assert dialog.ui_manager is not None


def test_dialog_filtering_and_navigation() -> None:
    scenes = [
        ("room_forest", Path("scenes/room_forest.yaml")),
        ("room_house", Path("scenes/room_house.yaml")),
        ("room_street", Path("scenes/room_street.yaml")),
    ]
    dialog = ScenePickerDialog(scenes=scenes, visible=True)
    assert len(dialog.filtered_scenes) == 3

    # Type query to filter
    dialog.on_text(text="street")
    assert len(dialog.filtered_scenes) == 1
    assert dialog.filtered_scenes[0][0] == "room_street"
    assert dialog.selected_index == 0

    # Backspace clears query
    for _ in range(6):
        dialog.on_key_press(symbol=arcade.key.BACKSPACE, modifiers=0)
    assert dialog.query == ""
    assert len(dialog.filtered_scenes) == 3

    # Navigation Down/Up
    dialog.on_key_press(symbol=arcade.key.DOWN, modifiers=0)
    assert dialog.selected_index == 1
    dialog.on_key_press(symbol=arcade.key.DOWN, modifiers=0)
    assert dialog.selected_index == 2
    dialog.on_key_press(symbol=arcade.key.UP, modifiers=0)
    assert dialog.selected_index == 1


def test_dialog_confirm_selection() -> None:
    callback = MagicMock()
    scenes = [
        ("room_one", Path("scenes/room_one.yaml")),
        ("room_two", Path("scenes/room_two.yaml")),
    ]
    dialog = ScenePickerDialog(scenes=scenes, on_scene_selected=callback, visible=True)

    # Press Down then Enter
    dialog.on_key_press(symbol=arcade.key.DOWN, modifiers=0)
    dialog.on_key_press(symbol=arcade.key.ENTER, modifiers=0)

    callback.assert_called_once_with(Path("scenes/room_two.yaml"))
    assert not dialog.is_visible


def test_dialog_escape_cancels() -> None:
    callback = MagicMock()
    dialog = ScenePickerDialog(on_scene_selected=callback, visible=True)
    consumed = dialog.on_key_press(symbol=arcade.key.ESCAPE, modifiers=0)
    assert consumed
    assert not dialog.is_visible
    callback.assert_not_called()


def test_dialog_set_scenes_and_show_hide() -> None:
    dialog = ScenePickerDialog()
    dialog.set_scenes(scenes=[("sc1", Path("sc1.yaml"))])
    assert len(dialog.filtered_scenes) == 1

    dialog.show(scenes=[("sc2", Path("sc2.yaml"))])
    assert dialog.is_visible
    assert dialog.filtered_scenes[0][0] == "sc2"

    dialog.hide()
    assert not dialog.is_visible


def test_dialog_draw_visible_and_hidden() -> None:
    mock_mgr = MagicMock(spec=arcade.gui.UIManager)
    dialog = ScenePickerDialog(visible=False, ui_manager=mock_mgr)

    with patch("arcade.draw_rect_filled") as mock_rect:
        # Drawing when hidden is a no-op
        dialog.draw(screen_width=1280.0, screen_height=720.0)
        mock_rect.assert_not_called()
        mock_mgr.draw.assert_not_called()

        # Drawing when visible
        dialog.show(scenes=[("sc1", Path("sc1.yaml")), ("sc2", Path("sc2.yaml"))])
        dialog.draw(screen_width=1280.0, screen_height=720.0)
        mock_rect.assert_called_once()
        mock_mgr.draw.assert_called_once()


def test_dialog_scrolling_and_keys_when_hidden() -> None:
    dialog = ScenePickerDialog(visible=False)
    assert not dialog.on_text(text="abc")
    assert not dialog.on_key_press(symbol=arcade.key.ENTER, modifiers=0)

    # Many scenes to test scroll offset
    many_scenes = [(f"scene_{i}", Path(f"scene_{i}.yaml")) for i in range(25)]
    dialog.show(scenes=many_scenes)
    for _ in range(20):
        dialog.on_key_press(symbol=arcade.key.DOWN, modifiers=0)
    assert dialog.selected_index == 20


def test_dialog_mouse_press_and_scroll() -> None:
    selected: list[Path] = []
    scenes = [
        ("scene_a", Path("scene_a.yaml")),
        ("scene_b", Path("scene_b.yaml")),
    ]
    dialog = ScenePickerDialog(
        scenes=scenes,
        on_scene_selected=selected.append,
        visible=True,
    )

    # Mouse scroll down
    dialog.on_mouse_scroll(x=640.0, y=360.0, scroll_x=0.0, scroll_y=-1.0)
    assert dialog.selected_index == 1

    # Mouse scroll up
    dialog.on_mouse_scroll(x=640.0, y=360.0, scroll_x=0.0, scroll_y=1.0)
    assert dialog.selected_index == 0

    # Click item 1
    # dialog_h = 480, center_y = 360, half_h = 240
    # list_top_y = 360 + 240 - 110 = 490
    # item 0 y = 490
    # item 1 y = 490 - (30 + 4) = 456
    consumed = dialog.on_mouse_press(
        x=640.0,
        y=456.0,
        button=arcade.MOUSE_BUTTON_LEFT,
        modifiers=0,
        screen_width=1280.0,
        screen_height=720.0,
    )
    assert consumed
    assert dialog.selected_index == 1

    # Clicking item 1 again confirms it
    dialog.on_mouse_press(
        x=640.0,
        y=456.0,
        button=arcade.MOUSE_BUTTON_LEFT,
        modifiers=0,
        screen_width=1280.0,
        screen_height=720.0,
    )
    assert not dialog.is_visible
    assert selected == [Path("scene_b.yaml")]

    # Click outside closes dialog
    dialog.show(scenes=scenes)
    assert dialog.is_visible
    dialog.on_mouse_press(
        x=10.0,
        y=10.0,
        button=arcade.MOUSE_BUTTON_LEFT,
        modifiers=0,
        screen_width=1280.0,
        screen_height=720.0,
    )
    assert not dialog.is_visible


def test_dialog_mouse_release_and_resize() -> None:
    mock_mgr = MagicMock(spec=arcade.gui.UIManager)
    dialog = ScenePickerDialog(visible=True, ui_manager=mock_mgr)

    dialog.on_mouse_release(x=640.0, y=360.0, button=arcade.MOUSE_BUTTON_LEFT, modifiers=0)
    mock_mgr.on_mouse_release.assert_called_once_with(640, 360, arcade.MOUSE_BUTTON_LEFT, 0)

    dialog.on_resize(width=1920, height=1080)
    mock_mgr.on_resize.assert_called_once_with(1920, 1080)


def test_dialog_search_input_change_event() -> None:
    scenes = [
        ("scene_forest", Path("forest.yaml")),
        ("scene_dungeon", Path("dungeon.yaml")),
    ]
    dialog = ScenePickerDialog(scenes=scenes, visible=True)
    assert len(dialog.filtered_scenes) == 2

    # Simulate UIOnChangeEvent on search input
    event = arcade.gui.UIOnChangeEvent(source=dialog._search_input, old_value="", new_value="dung")
    dialog._on_search_text_changed(event)
    assert dialog.query == "dung"
    assert len(dialog.filtered_scenes) == 1
    assert dialog.filtered_scenes[0][0] == "scene_dungeon"
