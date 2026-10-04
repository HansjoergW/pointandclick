"""Input handling and dispatch helper for SceneEditorView."""

from typing import TYPE_CHECKING

import arcade

from pacframework.core.navigation.geometry import Point
from pacframework.editor.state.editor_context import ElementType

if TYPE_CHECKING:
    from pacframework.editor.views.scene_editor_view import SceneEditorView


class EditorInputHandler:
    """Encapsulates mouse and keyboard input dispatching for SceneEditorView."""

    def __init__(self, *, view: "SceneEditorView") -> None:
        """Initialize EditorInputHandler bound to an editor view."""
        self._view = view

    def handle_mouse_press(self, *, x: float, y: float, button: int, modifiers: int) -> None:
        """Handle mouse clicks for selection and dragging.

        Args:
            x: Screen X coordinate.
            y: Screen Y coordinate.
            button: Mouse button identifier.
            modifiers: Key modifier bitmask.
        """
        view = self._view
        view._current_mouse_x, view._current_mouse_y = x, y
        view._last_mouse_x, view._last_mouse_y = x, y

        if view._scene_picker_dialog.is_visible:
            consumed = view._scene_picker_dialog.on_mouse_press(
                x=x,
                y=y,
                button=button,
                modifiers=modifiers,
                screen_width=view.camera.viewport_width,
                screen_height=view.camera.viewport_height,
            )
            if consumed:
                return

        # Check if click is inside UI docks
        if view.ui_shell.is_point_in_ui(
            x=x,
            y=y,
            screen_width=view.camera.viewport_width,
            screen_height=view.camera.viewport_height,
        ):
            return

        is_pan = button == arcade.MOUSE_BUTTON_MIDDLE or (
            button == arcade.MOUSE_BUTTON_LEFT and bool(modifiers & arcade.key.MOD_SHIFT)
        )
        if is_pan:
            view._is_panning = True
            return

        if button == arcade.MOUSE_BUTTON_LEFT:
            world_x, world_y = view.camera.screen_to_world(screen_x=x, screen_y=y)
            hit = view._hit_test_gizmos(world_x=world_x, world_y=world_y)
            if hit is not None:
                view.context.select(
                    element_type=hit.element_type,
                    element_id=hit.element_id,
                    sub_index=hit.sub_index,
                )
                view.ui_shell.sync_selection_from_context()
                if (
                    hit.element_type in (ElementType.WALKBOX_VERTEX, ElementType.HOTSPOT_VERTEX)
                    and hit.sub_index is not None
                ):
                    view._dragged_element_type = hit.element_type
                    view._dragged_vertex_idx = hit.sub_index
            else:
                view.context.clear_selection()
                view.ui_shell.sync_selection_from_context()
                view._dragged_vertex_idx, view._dragged_element_type = None, ElementType.NONE

    def handle_mouse_release(self, *, x: float, y: float, button: int, modifiers: int) -> None:
        """Release pan and drag operations.

        Args:
            x: Screen X coordinate.
            y: Screen Y coordinate.
            button: Mouse button identifier.
            modifiers: Key modifier bitmask.
        """
        view = self._view
        if view._scene_picker_dialog.is_visible:
            view._scene_picker_dialog.on_mouse_release(x=x, y=y, button=button, modifiers=modifiers)
        if button == arcade.MOUSE_BUTTON_MIDDLE or (button == arcade.MOUSE_BUTTON_LEFT and view._is_panning):
            view._is_panning = False
        if button == arcade.MOUSE_BUTTON_LEFT and view._dragged_vertex_idx is not None:
            view._dragged_vertex_idx = None
            view._dragged_element_type = ElementType.NONE

    def handle_mouse_motion(self, *, x: float, y: float, dx: float, dy: float) -> None:
        """Handle mouse movement for panning, hover tracking, and vertex dragging.

        Args:
            x: Current screen X coordinate.
            y: Current screen Y coordinate.
            dx: Horizontal mouse movement delta.
            dy: Vertical mouse movement delta.
        """
        view = self._view
        view._current_mouse_x, view._current_mouse_y = x, y
        if view._is_panning:
            view.camera.pan_by(dx=dx, dy=dy)
            view._last_mouse_x, view._last_mouse_y = x, y
            return

        if view._dragged_vertex_idx is not None:
            world_x, world_y = view.camera.screen_to_world(screen_x=x, screen_y=y)
            new_pos = Point(x=world_x, y=world_y)
            if view._dragged_element_type == ElementType.WALKBOX_VERTEX:
                view.context.move_walkbox_vertex(index=view._dragged_vertex_idx, new_point=new_pos)
            elif view._dragged_element_type == ElementType.HOTSPOT_VERTEX:
                hs_id = view.context.selection.element_id
                if hs_id is not None:
                    view.context.move_hotspot_vertex(
                        hotspot_id=hs_id,
                        vertex_index=view._dragged_vertex_idx,
                        new_point=new_pos,
                    )
            view.ui_shell.inspector_panel.update_selection()
        view._last_mouse_x, view._last_mouse_y = x, y

    def handle_mouse_scroll(self, *, x: float, y: float, scroll_x: float, scroll_y: float) -> None:
        """Handle mouse wheel zoom centered at cursor.

        Args:
            x: Screen X coordinate.
            y: Screen Y coordinate.
            scroll_x: Horizontal scroll delta.
            scroll_y: Vertical scroll delta.
        """
        view = self._view
        if view._scene_picker_dialog.is_visible:
            return
        if view.ui_shell.is_point_in_ui(
            x=x,
            y=y,
            screen_width=view.camera.viewport_width,
            screen_height=view.camera.viewport_height,
        ):
            return
        factor = 1.1 if scroll_y > 0 else (0.9 if scroll_y < 0 else 1.0)
        if factor != 1.0:
            view.camera.zoom_at(factor=factor, screen_x=x, screen_y=y)

    def handle_key_press(self, *, symbol: int, modifiers: int) -> None:
        """Dispatch keyboard shortcuts.

        Args:
            symbol: Pressed key symbol.
            modifiers: Key modifier bitmask.
        """
        view = self._view
        if view._scene_picker_dialog.is_visible and view._scene_picker_dialog.on_key_press(
            symbol=symbol, modifiers=modifiers
        ):
            return

        if (modifiers & arcade.key.MOD_CTRL) and symbol == arcade.key.O:
            view.open_scene_switcher()
            return

        if view._handle_history_and_save_keys(symbol=symbol, modifiers=modifiers):
            return

        if (
            symbol in (arcade.key.DELETE, arcade.key.BACKSPACE)
            and view.context.selection.element_type == ElementType.WALKBOX_VERTEX
            and view.context.selection.sub_index is not None
        ):
            view.context.remove_walkbox_vertex(index=view.context.selection.sub_index)
            view.ui_shell.rebuild_tree_for_scene()
            return

        if symbol in (arcade.key.F1, arcade.key.QUESTION):
            view.hotkey_overlay.toggle()
            return

        if symbol == arcade.key.F5:
            view.launch_debug_simulation()
            return

        if symbol == arcade.key.ESCAPE:
            if view._scene_picker_dialog.is_visible:
                view._scene_picker_dialog.hide()
            elif view.hotkey_overlay.is_visible:
                view.hotkey_overlay.hide()
            else:
                view.context.clear_selection()
                view.ui_shell.sync_selection_from_context()
            return

        if view._handle_layer_keys(symbol=symbol):
            return

        if symbol == arcade.key.R:
            view.camera.reset_view()
