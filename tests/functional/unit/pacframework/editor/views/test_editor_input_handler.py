"""Functional unit tests for EditorInputHandler."""

import arcade

from pacframework.editor.state.editor_context import EditorContext, ElementType
from pacframework.editor.views.editor_input_handler import EditorInputHandler
from pacframework.editor.views.scene_editor_view import SceneEditorView


def test_editor_input_handler_delegation(headless_arcade_window: arcade.Window) -> None:
    """Verify EditorInputHandler processes mouse clicks and pan/drag correctly."""
    context = EditorContext.create_new(scene_id="handler_test")
    view = SceneEditorView(context=context, window=headless_arcade_window)

    # Collapse tree dock so click at (100, 50) hits the canvas walkbox vertex
    view.ui_shell.tree_widget.toggle_panel_collapse()

    handler = EditorInputHandler(view=view)

    # Mouse press at walkbox vertex 0 (100, 50)
    handler.handle_mouse_press(x=100, y=50, button=1, modifiers=0)
    assert context.selection.element_type == ElementType.WALKBOX_VERTEX
    assert context.selection.sub_index == 0

    # Drag
    handler.handle_mouse_motion(x=120, y=70, dx=20, dy=20)
    assert context.scene.player.walkbox.vertices[0].x == 120.0
    assert context.scene.player.walkbox.vertices[0].y == 70.0

    # Release
    handler.handle_mouse_release(x=120, y=70, button=1, modifiers=0)

    # Mouse scroll
    handler.handle_mouse_scroll(x=400, y=300, scroll_x=0, scroll_y=1)
    assert view.camera.zoom > 1.0
