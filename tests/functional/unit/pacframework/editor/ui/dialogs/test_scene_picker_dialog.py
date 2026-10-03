"""Unit tests for ScenePickerDialog."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import arcade

from pacframework.editor.ui.dialogs.scene_picker_dialog import ScenePickerDialog


def test_dialog_initial_state() -> None:
    dialog = ScenePickerDialog()
    assert not dialog.is_visible
    assert dialog.query == ""
    assert dialog.selected_index == 0
    assert dialog.filtered_scenes == []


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
    dialog = ScenePickerDialog(visible=False)
    with (
        patch("arcade.draw_rect_filled") as mock_rect,
        patch("arcade.draw_rect_outline") as mock_outline,
        patch("arcade.draw_text") as mock_text,
    ):
        # Drawing when hidden is a no-op
        dialog.draw(screen_width=1280.0, screen_height=720.0)
        mock_rect.assert_not_called()

        # Drawing when visible with scenes
        dialog.show(scenes=[("sc1", Path("sc1.yaml")), ("sc2", Path("sc2.yaml"))])
        dialog.draw(screen_width=1280.0, screen_height=720.0)
        assert mock_rect.call_count >= 2
        assert mock_outline.call_count >= 2
        assert mock_text.call_count >= 3

        # Drawing when visible but query filters out all scenes
        dialog.on_text(text="nonexistent")
        assert len(dialog.filtered_scenes) == 0
        dialog.draw(screen_width=1280.0, screen_height=720.0)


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

    with (
        patch("arcade.draw_rect_filled"),
        patch("arcade.draw_rect_outline"),
        patch("arcade.draw_text"),
    ):
        # Draw scrolled list
        dialog.draw(screen_width=1280.0, screen_height=720.0)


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
    # title_y = 360 + 240 - 28 = 572
    # search_box_y = 572 - 34 = 538
    # list_top_y = 538 - 28 = 510
    # item 0 y = 510 - 10 = 500
    # item 1 y = 510 - 26 - 10 = 474
    # Clicking item 1 selects it
    consumed = dialog.on_mouse_press(
        x=640.0,
        y=474.0,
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
        y=474.0,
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
