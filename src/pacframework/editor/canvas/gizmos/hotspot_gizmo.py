"""Interactive hotspot polygon and label gizmo for scene authoring."""

import math
from typing import TYPE_CHECKING

import arcade

from pacframework.editor.canvas.gizmos.base_gizmo import BaseGizmo
from pacframework.editor.state.editor_context import ElementType, SelectionTarget

if TYPE_CHECKING:
    from pacframework.editor.canvas.viewport_camera import EditorCamera
    from pacframework.editor.state.editor_context import EditorContext


class HotspotGizmo(BaseGizmo):
    """Visualizes hotspot polygons and names with interactive selection."""

    def __init__(
        self,
        *,
        fill_color: tuple[int, int, int, int] = (255, 100, 0, 40),
        selected_fill_color: tuple[int, int, int, int] = (255, 160, 0, 90),
        outline_color: tuple[int, int, int] = (255, 120, 0),
        selected_outline_color: tuple[int, int, int] = (255, 240, 50),
        handle_radius_pixels: float = 5.0,
    ) -> None:
        """Initialize HotspotGizmo with visual styling properties."""
        self._fill_color = fill_color
        self._selected_fill_color = selected_fill_color
        self._outline_color = outline_color
        self._selected_outline_color = selected_outline_color
        self._handle_radius = handle_radius_pixels

    def draw(self, *, camera: "EditorCamera", context: "EditorContext") -> None:
        """Render all scene hotspots with polygon boundaries and labels.

        Args:
            camera: Active EditorCamera for coordinate projection.
            context: Active EditorContext providing scene data.
        """
        selected_id = (
            context.selection.element_id
            if context.selection.element_type in (ElementType.HOTSPOT, ElementType.HOTSPOT_VERTEX)
            else None
        )

        for hotspot in context.scene.hotspots:
            if hotspot.polygon is None or not hotspot.polygon.vertices:
                continue

            is_selected = hotspot.id == selected_id
            fill = self._selected_fill_color if is_selected else self._fill_color
            outline = self._selected_outline_color if is_selected else self._outline_color

            screen_points = [camera.world_to_screen(world_x=v.x, world_y=v.y) for v in hotspot.polygon.vertices]

            if len(screen_points) >= 3:
                arcade.draw_polygon_filled(point_list=screen_points, color=fill)

            num_points = len(screen_points)
            for i in range(num_points):
                p1 = screen_points[i]
                p2 = screen_points[(i + 1) % num_points]
                arcade.draw_line(
                    start_x=p1[0],
                    start_y=p1[1],
                    end_x=p2[0],
                    end_y=p2[1],
                    color=outline,
                    line_width=2.0 if is_selected else 1.0,
                )

            # Draw vertex handles if hotspot is selected
            if is_selected:
                for idx, pt in enumerate(screen_points):
                    is_vertex_sel = (
                        context.selection.element_type == ElementType.HOTSPOT_VERTEX
                        and context.selection.sub_index == idx
                    )
                    handle_col = (255, 255, 0) if is_vertex_sel else (255, 255, 255)
                    arcade.draw_circle_filled(
                        center_x=pt[0],
                        center_y=pt[1],
                        radius=self._handle_radius,
                        color=handle_col,
                    )
                    arcade.draw_circle_outline(
                        center_x=pt[0],
                        center_y=pt[1],
                        radius=self._handle_radius,
                        color=(0, 0, 0),
                        border_width=1.0,
                    )

            # Draw hotspot ID label at first vertex
            if screen_points:
                first_pt = screen_points[0]
                label_text = hotspot.id
                arcade.draw_text(
                    text=label_text,
                    x=first_pt[0] + 8,
                    y=first_pt[1] + 4,
                    color=(255, 255, 255) if is_selected else (220, 220, 220),
                    font_size=10,
                )

    def hit_test(
        self,
        *,
        world_x: float,
        world_y: float,
        camera: "EditorCamera",
        context: "EditorContext",
    ) -> SelectionTarget | None:
        """Hit test for hotspot vertices (if currently selected) or hotspot polygon body.

        Args:
            world_x: Scene world horizontal coordinate.
            world_y: Scene world vertical coordinate.
            camera: Active EditorCamera for zoom scaling.
            context: Active EditorContext providing scene data.

        Returns:
            SelectionTarget if a hotspot or vertex was hit, or None.
        """
        from pacframework.core.navigation.geometry import Point

        test_pt = Point(x=world_x, y=world_y)
        handle_radius_world = self._handle_radius / camera.zoom

        # If a hotspot is currently selected, check its vertices first
        if context.selection.element_type in (ElementType.HOTSPOT, ElementType.HOTSPOT_VERTEX):
            selected_hs = context.get_hotspot_by_id(hotspot_id=context.selection.element_id or "")
            if selected_hs is not None and selected_hs.polygon is not None:
                for idx, vertex in enumerate(selected_hs.polygon.vertices):
                    dist = math.hypot(world_x - vertex.x, world_y - vertex.y)
                    if dist <= handle_radius_world:
                        return SelectionTarget(
                            element_type=ElementType.HOTSPOT_VERTEX,
                            element_id=selected_hs.id,
                            sub_index=idx,
                        )

        # Check inside any hotspot polygon
        for hotspot in context.scene.hotspots:
            if hotspot.polygon is not None and hotspot.polygon.inside(target_point=test_pt):
                return SelectionTarget(
                    element_type=ElementType.HOTSPOT,
                    element_id=hotspot.id,
                    sub_index=None,
                )

        return None
