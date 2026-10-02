"""Canvas overlay rendering a coordinate grid and origin axis lines."""

from typing import TYPE_CHECKING

import arcade

if TYPE_CHECKING:
    from pacframework.editor.canvas.viewport_camera import EditorCamera


class GridOverlay:
    """Renders world-aligned grid lines and origin axes on the canvas."""

    def __init__(
        self,
        *,
        grid_size: float = 50.0,
        grid_color: tuple[int, int, int, int] = (255, 255, 255, 25),
        axis_color: tuple[int, int, int, int] = (255, 80, 80, 100),
    ) -> None:
        """Initialize GridOverlay with spacing and color configurations.

        Args:
            grid_size: Spacing between grid lines in world units.
            grid_color: RGBA color of standard grid lines.
            axis_color: RGBA color of the (0, 0) origin axis lines.
        """
        self._grid_size = grid_size
        self._grid_color = grid_color
        self._axis_color = axis_color
        self._visible = True

    @property
    def visible(self) -> bool:
        """Return whether grid lines are rendered."""
        return self._visible

    def toggle(self) -> None:
        """Toggle grid visibility on/off."""
        self._visible = not self._visible

    def draw(self, *, camera: "EditorCamera") -> None:
        """Draw grid lines within the visible screen rectangle.

        Args:
            camera: Active EditorCamera for viewport bounds and coordinate projection.
        """
        if not self._visible or camera.zoom < 0.2:
            return

        # Find visible world bounds
        min_world_x, min_world_y = camera.screen_to_world(screen_x=0.0, screen_y=0.0)
        max_world_x, max_world_y = camera.screen_to_world(
            screen_x=camera.viewport_width,
            screen_y=camera.viewport_height,
        )

        start_x = (int(min_world_x) // int(self._grid_size)) * self._grid_size
        end_x = max_world_x + self._grid_size

        start_y = (int(min_world_y) // int(self._grid_size)) * self._grid_size
        end_y = max_world_y + self._grid_size

        # Draw vertical lines
        curr_x = start_x
        while curr_x <= end_x:
            sx, _ = camera.world_to_screen(world_x=curr_x, world_y=0.0)
            col = self._axis_color if abs(curr_x) < 0.001 else self._grid_color
            arcade.draw_line(
                start_x=sx,
                start_y=0.0,
                end_x=sx,
                end_y=camera.viewport_height,
                color=col,
                line_width=1.5 if abs(curr_x) < 0.001 else 1.0,
            )
            curr_x += self._grid_size

        # Draw horizontal lines
        curr_y = start_y
        while curr_y <= end_y:
            _, sy = camera.world_to_screen(world_x=0.0, world_y=curr_y)
            col = self._axis_color if abs(curr_y) < 0.001 else self._grid_color
            arcade.draw_line(
                start_x=0.0,
                start_y=sy,
                end_x=camera.viewport_width,
                end_y=sy,
                color=col,
                line_width=1.5 if abs(curr_y) < 0.001 else 1.0,
            )
            curr_y += self._grid_size
