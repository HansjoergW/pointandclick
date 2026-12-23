"""Debug visualization renderer for scenes (walkboxes, hotspots, obstacles)."""

import logging
from collections.abc import Sequence

import arcade

from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.geometry import Polygon
from pacframework.core.scene.models import SceneModel
from pacframework.core.scene.scene_manager import SceneManager

logger = logging.getLogger(__name__)


class SceneDebugRenderer:
    """Renders debug outlines and labels for walkboxes, hotspots, and active obstacles."""

    def __init__(self, *, scene_manager: SceneManager) -> None:
        """Initialize SceneDebugRenderer.

        Args:
            scene_manager: SceneManager instance to resolve entities and obstacles.
        """
        self.scene_manager: SceneManager = scene_manager

    def draw_debug_walkboxes(self, *, walkboxes: Sequence[Polygon]) -> None:
        """Draw outlines and labels for active scene walkbox polygons.

        Args:
            walkboxes: Sequence of walkbox polygons to render.
        """
        for walkbox in walkboxes:
            if len(walkbox.vertices) < 3:
                continue
            points = [(float(p.x), float(p.y)) for p in walkbox.vertices]
            arcade.draw_polygon_outline(points, arcade.color.LIME, 2.0)
            cx = sum(p[0] for p in points) / len(points)
            cy = sum(p[1] for p in points) / len(points)
            arcade.draw_text("WALKBOX", cx, cy, arcade.color.LIME, 12, anchor_x="center", anchor_y="center")

    def _resolve_hotspot_debug_points(self, *, hotspot: HotspotModel) -> list[tuple[float, float]] | None:
        """Resolve absolute coordinates for a hotspot, taking dynamic entity offsets into account."""
        offset_x, offset_y = 0.0, 0.0
        entity = None
        if hotspot.target_entity_id:
            entity = self.scene_manager.get_entity(entity_id=hotspot.target_entity_id)
            if entity:
                offset_x, offset_y = float(entity.x), float(entity.y)

        if hotspot.polygon and len(hotspot.polygon.vertices) >= 3:
            return [(float(p.x) + offset_x, float(p.y) + offset_y) for p in hotspot.polygon.vertices]

        if not entity:
            return None

        min_x, min_y, max_x, max_y = entity.get_relative_bounding_box()

        return [
            (min_x + offset_x, min_y + offset_y),
            (max_x + offset_x, min_y + offset_y),
            (max_x + offset_x, max_y + offset_y),
            (min_x + offset_x, max_y + offset_y),
        ]

    def draw_debug_hotspots(self, *, hotspots: list[HotspotModel]) -> None:
        """Draw outlines and identifiers for visible hotspots.

        Args:
            hotspots: List of hotspot models.
        """
        from pacframework.core.scene.scene_manager import evaluate_condition

        for hotspot in hotspots:
            if not evaluate_condition(condition=hotspot.visible_if, evaluator=self.scene_manager.condition_evaluator):
                continue

            points = self._resolve_hotspot_debug_points(hotspot=hotspot)
            if not points:
                continue

            arcade.draw_polygon_outline(points, arcade.color.CYAN, 2.0)
            cx = sum(p[0] for p in points) / len(points)
            cy = sum(p[1] for p in points) / len(points)
            label = f"{hotspot.id} ({hotspot.name})" if hotspot.name else hotspot.id
            arcade.draw_text(label, cx, cy, arcade.color.CYAN, 11, anchor_x="center", anchor_y="center")

    def draw_debug_obstacles(self) -> None:
        """Draw outlines and identifiers for active scene obstacles."""
        for obs in self.scene_manager.get_active_obstacles():
            if len(obs.vertices) >= 3:
                obs_points = [(float(p.x), float(p.y)) for p in obs.vertices]
                arcade.draw_polygon_outline(obs_points, arcade.color.RED, 2.0)
                obs_cx = sum(p[0] for p in obs_points) / len(obs_points)
                obs_cy = sum(p[1] for p in obs_points) / len(obs_points)
                arcade.draw_text("OBSTACLE", obs_cx, obs_cy, arcade.color.RED, 9, anchor_x="center", anchor_y="center")

    def draw_debug(self, *, scene: SceneModel | None) -> None:
        """Render all debug overlays (walkbox, hotspots, obstacles) for the given scene.

        Args:
            scene: Current scene model instance.
        """
        if not scene:
            return

        try:
            self.draw_debug_walkboxes(walkboxes=self.scene_manager.get_active_walkboxes() or [])
            self.draw_debug_hotspots(hotspots=scene.hotspots)
            self.draw_debug_obstacles()
        except RuntimeError as e:
            logger.debug("Skipping draw_debug (no window context): %s", e)


__all__ = [
    "SceneDebugRenderer",
]
