"""Unit tests for SceneEditorView."""

from typing import Any
from unittest.mock import MagicMock

import arcade
import pytest

from pacframework.editor.state.editor_context import EditorContext, ElementType
from pacframework.editor.views.scene_editor_view import SceneEditorView


@pytest.fixture
def mock_window() -> MagicMock:
    """Provide a mock arcade.Window for headless view testing."""
    win = MagicMock()
    win.width = 1280
    win.height = 720
    return win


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
    assert view.grid.visible is True
    view.on_key_press(symbol=arcade.key.G, modifiers=0)
    assert view.grid.visible is False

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


def test_scene_editor_view_draw_and_lifecycle(mock_window: MagicMock) -> None:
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
        patch("arcade.draw_line"),
        patch.object(view._walkbox_gizmo, "draw") as mock_wb_draw,
        patch.object(view._hotspot_gizmo, "draw") as mock_hs_draw,
        patch("arcade.draw_rect_filled") as mock_rect,
        patch("arcade.draw_text") as mock_text,
    ):
        view.on_draw()
        mock_clear.assert_called_once()
        mock_wb_draw.assert_called_once()
        mock_hs_draw.assert_called_once()
        mock_rect.assert_called_once()
        mock_text.assert_called_once()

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
