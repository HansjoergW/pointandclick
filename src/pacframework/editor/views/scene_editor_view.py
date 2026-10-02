"""Interactive scene editor view hosting viewport canvas, gizmos, and user inputs."""

from pathlib import Path

import arcade

from pacframework.core.navigation.geometry import Dimension, Point
from pacframework.editor.canvas.gizmos.hotspot_gizmo import HotspotGizmo
from pacframework.editor.canvas.gizmos.walkbox_gizmo import WalkboxGizmo
from pacframework.editor.canvas.overlays.grid_overlay import GridOverlay
from pacframework.editor.canvas.overlays.hotkey_overlay import HotkeyOverlay
from pacframework.editor.canvas.overlays.layer_filters import LayerVisibility
from pacframework.editor.canvas.viewport_camera import EditorCamera
from pacframework.editor.state.debug_config import DebugLaunchConfig
from pacframework.editor.state.editor_context import EditorContext, ElementType


class SceneEditorView(arcade.View):
    """Arcade View for interactive editing of scenes, walkboxes, and hotspots."""

    def __init__(self, *, context: EditorContext, window: arcade.Window | None = None) -> None:
        """Initialize SceneEditorView with an active EditorContext.

        Args:
            context: The EditorContext instance containing active SceneModel.
            window: Optional Arcade window instance.
        """
        try:
            super().__init__(window)
        except RuntimeError:
            self.window = window
        self._context = context
        self._camera = EditorCamera(viewport_width=1280.0, viewport_height=720.0)
        self._grid = GridOverlay()
        self._layers = LayerVisibility()
        self._hotkey_overlay = HotkeyOverlay()
        self._debug_config = DebugLaunchConfig()
        self._walkbox_gizmo = WalkboxGizmo()
        self._hotspot_gizmo = HotspotGizmo()

        # Interaction tracking
        self._is_panning = False
        self._last_mouse_x: float = 0.0
        self._last_mouse_y: float = 0.0
        self._dragged_vertex_idx: int | None = None
        self._dragged_element_type: ElementType = ElementType.NONE
        self._current_mouse_x: float = 0.0
        self._current_mouse_y: float = 0.0

        # Optional background texture
        self._bg_texture: arcade.Texture | None = None
        self._load_background_texture()

    @property
    def context(self) -> EditorContext:
        """Active EditorContext."""
        return self._context

    @property
    def camera(self) -> EditorCamera:
        """Active EditorCamera."""
        return self._camera

    @property
    def grid(self) -> GridOverlay:
        """Active GridOverlay."""
        return self._grid

    @property
    def layers(self) -> LayerVisibility:
        """Active LayerVisibility configuration."""
        return self._layers

    @property
    def hotkey_overlay(self) -> HotkeyOverlay:
        """Active HotkeyOverlay instance."""
        return self._hotkey_overlay

    @property
    def debug_config(self) -> DebugLaunchConfig:
        """Active DebugLaunchConfig instance."""
        return self._debug_config

    def _load_background_texture(self) -> None:
        """Attempt loading background texture from scene path."""
        bg_path_str = self._context.scene.scenery.background_image
        if not bg_path_str:
            return

        bg_path = Path(bg_path_str)
        if not bg_path.is_file() and self._context.file_path is not None:
            # Try resolving relative to scene directory or game root
            candidate = self._context.file_path.parent / bg_path_str
            if candidate.is_file():
                bg_path = candidate

        if bg_path.is_file():
            try:
                self._bg_texture = arcade.load_texture(str(bg_path))
            except Exception:
                self._bg_texture = None

    def on_show_view(self) -> None:
        """Update viewport dimensions when view becomes active."""
        if self.window is not None:
            self._camera.set_viewport_size(
                size=Dimension(width=float(self.window.width), height=float(self.window.height))
            )

    def on_draw(self) -> None:
        """Render all scene layers, grid, gizmos, and status bar overlay."""
        self.clear()

        # 1. Draw background image if available and visible
        if self._layers.show_background and self._bg_texture is not None:
            # Draw texture at world (0, 0) bottom-left
            tex_w = self._bg_texture.width
            tex_h = self._bg_texture.height
            # Texture center in world coordinates
            center_wx = tex_w / 2.0
            center_wy = tex_h / 2.0
            screen_cx, screen_cy = self._camera.world_to_screen(world_x=center_wx, world_y=center_wy)
            scaled_w = tex_w * self._camera.zoom
            scaled_h = tex_h * self._camera.zoom
            arcade.draw_texture_rect(
                texture=self._bg_texture,
                rect=arcade.XYWH(screen_cx, screen_cy, scaled_w, scaled_h),
            )

        # 2. Draw grid overlay if visible
        if self._layers.show_grid:
            self._grid.draw(camera=self._camera)

        # 3. Draw gizmos if respective layers are visible
        if self._layers.show_walkbox:
            self._walkbox_gizmo.draw(camera=self._camera, context=self._context)
        if self._layers.show_hotspots:
            self._hotspot_gizmo.draw(camera=self._camera, context=self._context)

        # 4. Draw HUD / Status bar (screen space)
        self._draw_status_bar()

        # 5. Draw modal hotkey cheat sheet overlay if active
        if self._hotkey_overlay.is_visible:
            self._hotkey_overlay.draw(
                screen_width=self._camera.viewport_width,
                screen_height=self._camera.viewport_height,
            )

    def _draw_status_bar(self) -> None:
        """Draw bottom status bar with coordinates, active tool, and scene title."""
        status_h = 24.0
        v_w = self._camera.viewport_width
        # Dark status bar background
        arcade.draw_rect_filled(
            rect=arcade.XYWH(v_w / 2.0, status_h / 2.0, v_w, status_h),
            color=(30, 30, 35, 230),
        )

        world_x, world_y = self._camera.screen_to_world(
            screen_x=self._current_mouse_x,
            screen_y=self._current_mouse_y,
        )
        dirty_indicator = "*" if self._context.is_dirty else ""
        scene_id = self._context.scene.id
        status_text = (
            f"Scene: {scene_id}{dirty_indicator} | "
            f"Layers: {self._layers.summary_string()} | "
            f"Zoom: {self._camera.zoom:.2f}x | "
            f"World: ({int(world_x)}, {int(world_y)}) | "
            f"Sel: {self._context.selection.element_type.value} | "
            f"[F1] Help | [F5] Play"
        )
        arcade.draw_text(
            text=status_text,
            x=10,
            y=6,
            color=(220, 220, 225),
            font_size=11,
        )

    def on_resize(self, width: int, height: int) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Handle window resizing.

        Args:
            width: New window width in pixels.
            height: New window height in pixels.
        """
        self._camera.set_viewport_size(size=Dimension(width=float(width), height=float(height)))

    def on_mouse_press(  # ruff: ignore[too-many-positional-arguments]
        self, x: int, y: int, button: int, modifiers: int
    ) -> None:
        """Handle mouse clicks for selection and dragging.

        Args:
            x: Screen X coordinate of mouse press.
            y: Screen Y coordinate of mouse press.
            button: Mouse button pressed.
            modifiers: Active modifier keys bitmask.
        """
        self._current_mouse_x = float(x)
        self._current_mouse_y = float(y)
        self._last_mouse_x = float(x)
        self._last_mouse_y = float(y)

        # Middle mouse button or Space+Left click: Pan
        if button == arcade.MOUSE_BUTTON_MIDDLE or (
            button == arcade.MOUSE_BUTTON_LEFT and (modifiers & arcade.key.MOD_SHIFT)
        ):
            self._is_panning = True
            return

        if button == arcade.MOUSE_BUTTON_LEFT:
            world_x, world_y = self._camera.screen_to_world(screen_x=float(x), screen_y=float(y))

            # Hit test gizmos (hotspots first if visible, then walkbox if visible)
            hit = None
            if self._layers.show_hotspots:
                hit = self._hotspot_gizmo.hit_test(
                    world_x=world_x,
                    world_y=world_y,
                    camera=self._camera,
                    context=self._context,
                )
            if hit is None and self._layers.show_walkbox:
                hit = self._walkbox_gizmo.hit_test(
                    world_x=world_x,
                    world_y=world_y,
                    camera=self._camera,
                    context=self._context,
                )

            if hit is not None:
                self._context.select(
                    element_type=hit.element_type,
                    element_id=hit.element_id,
                    sub_index=hit.sub_index,
                )
                if (
                    hit.element_type in (ElementType.WALKBOX_VERTEX, ElementType.HOTSPOT_VERTEX)
                    and hit.sub_index is not None
                ):
                    self._dragged_element_type = hit.element_type
                    self._dragged_vertex_idx = hit.sub_index
            else:
                self._context.clear_selection()
                self._dragged_vertex_idx = None
                self._dragged_element_type = ElementType.NONE

    def on_mouse_release(  # ruff: ignore[too-many-positional-arguments]
        self, x: int, y: int, button: int, modifiers: int
    ) -> None:
        """Release pan and drag operations.

        Args:
            x: Screen X coordinate of mouse release.
            y: Screen Y coordinate of mouse release.
            button: Mouse button released.
            modifiers: Active modifier keys bitmask.
        """
        if button == arcade.MOUSE_BUTTON_MIDDLE or (button == arcade.MOUSE_BUTTON_LEFT and self._is_panning):
            self._is_panning = False
        self._dragged_vertex_idx = None
        self._dragged_element_type = ElementType.NONE

    def on_mouse_motion(  # ruff: ignore[too-many-positional-arguments]
        self, x: int, y: int, dx: int, dy: int
    ) -> None:
        """Update cursor tracking and handle vertex dragging or panning.

        Args:
            x: Screen X coordinate of cursor.
            y: Screen Y coordinate of cursor.
            dx: Horizontal mouse movement delta.
            dy: Vertical mouse movement delta.
        """
        self._current_mouse_x = float(x)
        self._current_mouse_y = float(y)

        if self._is_panning:
            self._camera.pan_by(dx=float(dx), dy=float(dy))
            return

        if self._dragged_vertex_idx is not None:
            world_x, world_y = self._camera.screen_to_world(screen_x=float(x), screen_y=float(y))
            if self._dragged_element_type == ElementType.WALKBOX_VERTEX:
                self._context.move_walkbox_vertex(
                    index=self._dragged_vertex_idx,
                    new_point=Point(x=round(world_x), y=round(world_y)),
                )
            elif self._dragged_element_type == ElementType.HOTSPOT_VERTEX and self._context.selection.element_id:
                self._context.move_hotspot_vertex(
                    hotspot_id=self._context.selection.element_id,
                    vertex_index=self._dragged_vertex_idx,
                    new_point=Point(x=round(world_x), y=round(world_y)),
                )

    def on_mouse_scroll(  # ruff: ignore[too-many-positional-arguments]
        self, x: int, y: int, scroll_x: int, scroll_y: int
    ) -> None:
        """Zoom canvas centered at cursor position.

        Args:
            x: Screen X coordinate of cursor during scroll.
            y: Screen Y coordinate of cursor during scroll.
            scroll_x: Horizontal scroll delta.
            scroll_y: Vertical scroll delta.
        """
        factor = 1.1 if scroll_y > 0 else 0.9
        self._camera.zoom_at(factor=factor, screen_x=float(x), screen_y=float(y))

    def _handle_layer_keys(self, *, symbol: int) -> bool:
        """Handle layer visibility shortcut toggles."""
        if symbol == arcade.key.B:
            self._layers.toggle_background()
            return True
        if symbol == arcade.key.F:
            self._layers.toggle_foreground()
            return True
        if symbol == arcade.key.W:
            self._layers.toggle_walkbox()
            return True
        if symbol == arcade.key.H:
            self._layers.toggle_hotspots()
            return True
        if symbol == arcade.key.G:
            self._layers.toggle_grid()
            self._grid.toggle()
            return True
        return False

    def _handle_history_and_save_keys(self, *, symbol: int, modifiers: int) -> bool:
        """Handle save, undo, and redo command shortcuts."""
        if not (modifiers & arcade.key.MOD_CTRL):
            return False
        if symbol == arcade.key.S and self._context.file_path is not None:
            self._context.save()
            return True
        if symbol == arcade.key.Z:
            self._context.undo()
            return True
        if symbol == arcade.key.Y:
            self._context.redo()
            return True
        return False

    def on_key_press(  # ruff: ignore[too-many-positional-arguments]
        self, symbol: int, modifiers: int
    ) -> None:
        """Handle keyboard shortcuts (Save Ctrl+S, Undo/Redo, Delete vertex, Layer toggles).

        Args:
            symbol: Virtual key code.
            modifiers: Active modifier keys bitmask.
        """
        if self._handle_history_and_save_keys(symbol=symbol, modifiers=modifiers):
            return

        # Delete selected vertex
        if symbol in (arcade.key.DELETE, arcade.key.BACKSPACE):
            if (
                self._context.selection.element_type == ElementType.WALKBOX_VERTEX
                and self._context.selection.sub_index is not None
            ):
                self._context.remove_walkbox_vertex(index=self._context.selection.sub_index)
            return

        # Toggle Help legend: F1 or QUESTION
        if symbol in (arcade.key.F1, arcade.key.QUESTION):
            self._hotkey_overlay.toggle()
            return

        # Toggle Debug simulation mode: F5
        if symbol == arcade.key.F5:
            self.launch_debug_simulation()
            return

        # Escape: Hide help overlay or clear selection
        if symbol == arcade.key.ESCAPE:
            if self._hotkey_overlay.is_visible:
                self._hotkey_overlay.hide()
            else:
                self._context.clear_selection()
            return

        # Layer toggles
        if self._handle_layer_keys(symbol=symbol):
            return

        # Reset camera: R
        if symbol == arcade.key.R:
            self._camera.reset_view()

    def launch_debug_simulation(self) -> None:
        """Launch the in-engine debug simulation mode with headless HUD."""
        from pacframework.editor.views.simulation_launcher import DebugSimulationLauncher

        DebugSimulationLauncher.launch(editor_view=self)
