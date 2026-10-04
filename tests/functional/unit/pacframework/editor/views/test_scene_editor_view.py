"""Unit tests for SceneEditorView."""

from typing import Any
from unittest.mock import MagicMock

import arcade
import pytest

from pacframework.editor.state.editor_context import EditorContext, ElementType
from pacframework.editor.views.scene_editor_view import SceneEditorView


@pytest.fixture
def mock_window(headless_arcade_window: arcade.Window) -> arcade.Window:
    """Provide a headless arcade.Window for view testing."""
    return headless_arcade_window


def test_scene_editor_view_initialization(mock_window: MagicMock) -> None:
    """Verifies that SceneEditorView initializes components properly with mock window."""
    context = EditorContext.create_new(scene_id="view_test")
    view = SceneEditorView(context=context, window=mock_window)

    assert view.context == context
    assert view.camera.zoom == 1.0
    assert view.grid.visible is True


def test_scene_editor_view_mouse_selection_and_panning(mock_window: MagicMock) -> None:
    """Verifies mouse press, motion, and release interactions."""
    context = EditorContext.create_new(scene_id="interaction_test")
    view = SceneEditorView(context=context, window=mock_window)

    # Collapse tree dock so left-dock doesn't mask screen coordinate x=100
    view.ui_shell.tree_widget.toggle_panel_collapse()

    # Click on walkbox vertex 0 at world (100, 50) -> screen (100, 50) with zoom 1.0
    view.on_mouse_press(x=100, y=50, button=1, modifiers=0)
    assert context.selection.element_type == ElementType.WALKBOX_VERTEX
    assert context.selection.sub_index == 0

    # Drag vertex to (110, 60)
    view.on_mouse_motion(x=110, y=60, dx=10, dy=10)
    assert context.scene.player.walkbox.vertices[0].x == 110.0
    assert context.scene.player.walkbox.vertices[0].y == 60.0

    # Release
    view.on_mouse_release(x=110, y=60, button=1, modifiers=0)

    # Middle click to start pan
    view.on_mouse_press(x=200, y=200, button=arcade.MOUSE_BUTTON_MIDDLE, modifiers=0)
    assert view._is_panning is True
    view.on_mouse_motion(x=220, y=210, dx=20, dy=10)
    assert view.camera.pan_x == 20.0
    assert view.camera.pan_y == 10.0
    view.on_mouse_release(x=220, y=210, button=arcade.MOUSE_BUTTON_MIDDLE, modifiers=0)
    assert view._is_panning is False


def test_scene_editor_view_shortcuts(mock_window: MagicMock) -> None:
    """Verifies keyboard shortcuts for grid toggle, camera reset, and vertex delete."""
    import arcade

    context = EditorContext.create_new(scene_id="shortcut_test")
    view = SceneEditorView(context=context, window=mock_window)

    # Toggle grid: G
    assert view.layers.show_grid is True
    view.on_key_press(symbol=arcade.key.G, modifiers=0)
    assert view.layers.show_grid is False

    # Reset camera: R
    view.camera.pan_by(dx=100.0, dy=100.0)
    view.on_key_press(symbol=arcade.key.R, modifiers=0)
    assert view.camera.pan_x == 0.0
    assert view.camera.pan_y == 0.0

    # Delete selected vertex
    context.select(element_type=ElementType.WALKBOX_VERTEX, sub_index=0)
    initial_count = len(context.scene.player.walkbox.vertices)
    view.on_key_press(symbol=arcade.key.DELETE, modifiers=0)
    assert len(context.scene.player.walkbox.vertices) == initial_count - 1  # 4 vertices down to 3


def test_scene_editor_view_draw_and_lifecycle(mock_window: arcade.Window) -> None:
    """Verifies on_draw, on_show_view, on_resize, and scroll zoom."""
    from unittest.mock import patch

    context = EditorContext.create_new(scene_id="draw_test")
    view = SceneEditorView(context=context, window=mock_window)

    # on_show_view and on_resize
    view.on_show_view()
    view.on_resize(width=1600, height=900)
    assert view.camera.viewport_width == 1600.0
    assert view.camera.viewport_height == 900.0

    # on_draw
    with (
        patch.object(view, "clear") as mock_clear,
        patch.object(view.scenery_renderer, "draw_background") as mock_bg_draw,
        patch.object(view.scenery_renderer, "draw_foreground") as mock_fg_draw,
        patch("arcade.draw_line"),
        patch.object(view._walkbox_gizmo, "draw") as mock_wb_draw,
        patch.object(view._hotspot_gizmo, "draw") as mock_hs_draw,
        patch("arcade.draw_rect_filled") as mock_rect,
        patch("arcade.draw_text") as mock_text,
    ):
        view.on_draw()
        mock_clear.assert_called_once()
        mock_bg_draw.assert_called_once()
        mock_fg_draw.assert_called_once()
        mock_wb_draw.assert_called_once()
        mock_hs_draw.assert_called_once()
        assert mock_rect.called
        assert mock_text.called

    # on_mouse_scroll zoom
    initial_zoom = view.camera.zoom
    view.on_mouse_scroll(x=400, y=300, scroll_x=0, scroll_y=1)
    assert view.camera.zoom > initial_zoom


def test_scene_editor_view_save_shortcut(mock_window: MagicMock, tmp_path: Any) -> None:
    """Verifies Ctrl+S triggers save when file_path is bound."""
    target = tmp_path / "saved_scene.yaml"
    context = EditorContext.create_new(scene_id="save_test", file_path=target)
    view = SceneEditorView(context=context, window=mock_window)
    assert context.is_dirty is True

    view.on_key_press(symbol=arcade.key.S, modifiers=arcade.key.MOD_CTRL)
    assert context.is_dirty is False
    assert target.is_file()


def test_scene_editor_view_undo_redo_shortcuts(mock_window: MagicMock) -> None:
    """Verifies Ctrl+Z and Ctrl+Y shortcuts trigger context undo and redo."""
    context = EditorContext.create_new(scene_id="undo_test")
    context.clear_dirty()
    view = SceneEditorView(context=context, window=mock_window)

    # Move vertex to create history
    from pacframework.core.navigation.geometry import Point

    orig_pt = context.scene.player.walkbox.vertices[0]
    context.move_walkbox_vertex(index=0, new_point=Point(x=150, y=150))
    assert context.command_history.can_undo

    # Ctrl+Z
    view.on_key_press(symbol=arcade.key.Z, modifiers=arcade.key.MOD_CTRL)
    assert context.scene.player.walkbox.vertices[0] == orig_pt
    assert context.command_history.can_redo

    # Ctrl+Y
    view.on_key_press(symbol=arcade.key.Y, modifiers=arcade.key.MOD_CTRL)
    assert context.scene.player.walkbox.vertices[0] == Point(x=150, y=150)


def test_scene_editor_view_layer_and_help_shortcuts(mock_window: MagicMock) -> None:
    """Verifies layer toggle shortcuts and help overlay."""
    context = EditorContext.create_new(scene_id="layer_test")
    view = SceneEditorView(context=context, window=mock_window)

    # Help toggle: F1
    assert not view.hotkey_overlay.is_visible
    view.on_key_press(symbol=arcade.key.F1, modifiers=0)
    assert view.hotkey_overlay.is_visible

    # Esc closes overlay
    view.on_key_press(symbol=arcade.key.ESCAPE, modifiers=0)
    assert not view.hotkey_overlay.is_visible

    # Esc clears selection if overlay is closed
    context.select(element_type=ElementType.WALKBOX_VERTEX, sub_index=0)
    assert context.selection.element_type == ElementType.WALKBOX_VERTEX
    view.on_key_press(symbol=arcade.key.ESCAPE, modifiers=0)
    assert context.selection.element_type == ElementType.NONE

    # Layer toggles
    assert view.layers.show_background is True
    view.on_key_press(symbol=arcade.key.B, modifiers=0)
    assert view.layers.show_background is False

    assert view.layers.show_foreground is True
    view.on_key_press(symbol=arcade.key.F, modifiers=0)
    assert view.layers.show_foreground is False

    assert view.layers.show_walkbox is True
    view.on_key_press(symbol=arcade.key.W, modifiers=0)
    assert view.layers.show_walkbox is False

    assert view.layers.show_hotspots is True
    view.on_key_press(symbol=arcade.key.H, modifiers=0)
    assert view.layers.show_hotspots is False


def test_scene_editor_view_scene_switcher(mock_window: MagicMock, tmp_path: Any) -> None:
    """Verifies opening the scene picker and switching to another scene."""
    from pathlib import Path

    from pacframework.editor.state.project_context import ProjectRootContext
    from pacframework.editor.state.yaml_serializer import YAMLSerializer

    # Create dummy project with 2 valid scenes using YAMLSerializer
    proj_dir = Path(tmp_path) / "test_game"
    scenes_dir = proj_dir / "assets" / "data" / "scenes"
    scenes_dir.mkdir(parents=True)

    scene_a_model = YAMLSerializer.create_empty_scene(scene_id="scene_a")
    scene_b_model = YAMLSerializer.create_empty_scene(scene_id="scene_b")

    scene_a = scenes_dir / "scene_a.yaml"
    scene_b = scenes_dir / "scene_b.yaml"
    YAMLSerializer.save_scene(scene=scene_a_model, target_path=scene_a)
    YAMLSerializer.save_scene(scene=scene_b_model, target_path=scene_b)

    proj_ctx = ProjectRootContext.from_path(path=proj_dir)
    context = EditorContext.from_file(path=scene_a, project_context=proj_ctx)
    view = SceneEditorView(context=context, window=mock_window)

    assert view.context.scene.id == "scene_a"
    assert not view._scene_picker_dialog.is_visible

    # Press Ctrl+O to open scene switcher
    view.on_key_press(symbol=arcade.key.O, modifiers=arcade.key.MOD_CTRL)
    assert view._scene_picker_dialog.is_visible
    assert len(view._scene_picker_dialog.filtered_scenes) == 2

    # Type query via on_text
    view.on_text("scene_b")
    assert len(view._scene_picker_dialog.filtered_scenes) == 1

    # Confirm selection with Enter
    view.on_key_press(symbol=arcade.key.ENTER, modifiers=0)
    assert not view._scene_picker_dialog.is_visible
    assert view.context.scene.id == "scene_b"
    assert "scene_b" in mock_window.caption
