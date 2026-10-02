"""Interactive walkbox polygon gizmo with vertex handles, edge highlight, and selection."""

import math
from typing import TYPE_CHECKING

import arcade

from pacframework.editor.canvas.gizmos.base_gizmo import BaseGizmo
from pacframework.editor.state.editor_context import ElementType, SelectionTarget

if TYPE_CHECKING:
    from pacframework.editor.canvas.viewport_camera import EditorCamera
    from pacframework.editor.state.editor_context import EditorContext


class WalkboxGizmo(BaseGizmo):
    """Visualizes and enables vertex/edge manipulation of the player walkable polygon."""

    def __init__(
        self,
        *,
        handle_radius_pixels: float = 6.0,
        fill_color: tuple[int, int, int, int] = (0, 200, 100, 60),
        outline_color: tuple[int, int, int] = (0, 255, 120),
        selected_handle_color: tuple[int, int, int] = (255, 220, 0),
        normal_handle_color: tuple[int, int, int] = (255, 255, 255),
    ) -> None:
        """Initialize WalkboxGizmo with styling parameters.

        Args:
            handle_radius_pixels: Radius of vertex handles on screen in pixels.
            fill_color: Semi-transparent RGBA color for walkbox interior.
            outline_color: RGB color for walkbox perimeter lines.
            selected_handle_color: RGB color for the currently selected vertex handle.
            normal_handle_color: RGB color for unselected vertex handles.
        """
        self._handle_radius = handle_radius_pixels
        self._fill_color = fill_color
        self._outline_color = outline_color
        self._selected_handle_color = selected_handle_color
        self._normal_handle_color = normal_handle_color

    def draw(self, *, camera: "EditorCamera", context: "EditorContext") -> None:
        """Draw the walkbox outline, fill, and vertex handles.

        Args:
            camera: Active EditorCamera for coordinate projection.
            context: Active EditorContext providing scene data.
        """
        walkbox = context.scene.player.walkbox
        if not walkbox.vertices or len(walkbox.vertices) < 3:
            return

        # Map vertices from world to screen
        screen_points: list[tuple[float, float]] = [
            camera.world_to_screen(world_x=v.x, world_y=v.y) for v in walkbox.vertices
        ]

        # Draw semi-transparent filled polygon
        arcade.draw_polygon_filled(point_list=screen_points, color=self._fill_color)

        # Draw polygon outline connecting consecutive vertices and wrapping around
        num_points = len(screen_points)
        for i in range(num_points):
            p1 = screen_points[i]
            p2 = screen_points[(i + 1) % num_points]
            arcade.draw_line(
                start_x=p1[0],
                start_y=p1[1],
                end_x=p2[0],
                end_y=p2[1],
                color=self._outline_color,
                line_width=2.0,
            )

        # Draw vertex handles
        selected_idx = (
            context.selection.sub_index if context.selection.element_type == ElementType.WALKBOX_VERTEX else None
        )
        for idx, pt in enumerate(screen_points):
            color = self._selected_handle_color if idx == selected_idx else self._normal_handle_color
            arcade.draw_circle_filled(
                center_x=pt[0],
                center_y=pt[1],
                radius=self._handle_radius,
                color=color,
            )
            arcade.draw_circle_outline(
                center_x=pt[0],
                center_y=pt[1],
                radius=self._handle_radius,
                color=(0, 0, 0),
                border_width=1.5,
            )

    def hit_test(
        self,
        *,
        world_x: float,
        world_y: float,
        camera: "EditorCamera",
        context: "EditorContext",
    ) -> SelectionTarget | None:
        """Hit-test for vertex handles first, then polygon interior.

        Args:
            world_x: Scene world horizontal coordinate.
            world_y: Scene world vertical coordinate.
            camera: Active EditorCamera for zoom scaling.
            context: Active EditorContext providing scene data.

        Returns:
            SelectionTarget if an element was hit, or None.
        """
        walkbox = context.scene.player.walkbox
        if not walkbox.vertices:
            return None

        # Calculate handle radius in world space
        handle_radius_world = self._handle_radius / camera.zoom

        # 1. Test vertex handles (highest priority)
        for idx, vertex in enumerate(walkbox.vertices):
            dist = math.hypot(world_x - vertex.x, world_y - vertex.y)
            if dist <= handle_radius_world:
                return SelectionTarget(
                    element_type=ElementType.WALKBOX_VERTEX,
                    sub_index=idx,
                )

        # 2. Test inside walkbox polygon
        from pacframework.core.navigation.geometry import Point

        test_pt = Point(x=world_x, y=world_y)
        if walkbox.inside(target_point=test_pt):
            return SelectionTarget(
                element_type=ElementType.WALKBOX_VERTEX,
                sub_index=None,
            )

        return None
