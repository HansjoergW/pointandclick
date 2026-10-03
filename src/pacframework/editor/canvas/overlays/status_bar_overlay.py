"""Status bar overlay rendering scene info, coordinates, zoom, and active shortcuts."""

import arcade
from arcade.types.rect import XYWH

from pacframework.editor.canvas.overlays.layer_filters import LayerVisibility
from pacframework.editor.canvas.viewport_camera import EditorCamera
from pacframework.editor.state.editor_context import EditorContext


class StatusBarOverlay:
    """Bottom HUD bar displaying status, layer flags, coordinates, and hotkey hints."""

    def __init__(self, *, height: float = 24.0) -> None:
        """Initialize StatusBarOverlay.

        Args:
            height: Height of the status bar in screen pixels.
        """
        self._height = height

    @property
    def height(self) -> float:
        """Height of the status bar in screen pixels."""
        return self._height

    def draw(
        self,
        *,
        camera: EditorCamera,
        context: EditorContext,
        layers: LayerVisibility,
        mouse_x: float,
        mouse_y: float,
    ) -> None:
        """Draw the status bar in screen space.

        Args:
            camera: Active EditorCamera.
            context: Active EditorContext.
            layers: Active LayerVisibility.
            mouse_x: Current screen mouse X coordinate.
            mouse_y: Current screen mouse Y coordinate.
        """
        v_w = camera.viewport_width
        # Dark status bar background
        arcade.draw_rect_filled(
            rect=XYWH(v_w / 2.0, self._height / 2.0, v_w, self._height),
            color=(30, 30, 35, 230),
        )

        world_x, world_y = camera.screen_to_world(screen_x=mouse_x, screen_y=mouse_y)
        dirty_indicator = "*" if context.is_dirty else ""
        scene_id = context.scene.id
        status_text = (
            f"Scene: {scene_id}{dirty_indicator} | "
            f"Layers: {layers.summary_string()} | "
            f"Zoom: {camera.zoom:.2f}x | "
            f"World: ({int(world_x)}, {int(world_y)}) | "
            f"[Ctrl+O] Open | [F1] Help | [F5] Play"
        )
        arcade.draw_text(
            text=status_text,
            x=10,
            y=6,
            color=(220, 220, 225),
            font_size=11,
        )
