"""Scene Manager — Manages the state of the active gameplay scene.

Responsibilities:
- Manage the current scene state (SceneModel)
- Manage hotspot detection and walkable areas
"""

import logging
from collections.abc import Callable
from pathlib import Path
from typing import Any

from pacframework.core.interactions.models import HotspotModel
from pacframework.core.json.loader import SceneLoader
from pacframework.core.navigation.geometry import Point, Polygon, create_ground_obstacle
from pacframework.core.scene.models import SceneModel

logger = logging.getLogger(__name__)


def evaluate_condition(*, condition: str | None, evaluator: Callable[[str], Any] | None) -> bool:
    """Evaluate a boolean condition string (e.g. 'has_ring', '!has_ring', 'not has_ring').

    Args:
        condition: Condition string or None.
        evaluator: Callback that resolves a variable name to its value.

    Returns:
        True if condition is None, empty, or evaluates to truthy; False otherwise.
    """
    if not condition or not condition.strip():
        return True
    if not evaluator:
        return True

    cond = condition.strip()
    negated = False
    if cond.startswith("!"):
        negated = True
        var_name = cond[1:].strip()
    elif cond.lower().startswith("not "):
        negated = True
        var_name = cond[4:].strip()
    else:
        var_name = cond

    try:
        val = evaluator(var_name)
        bool_val = bool(val)
    except Exception as e:
        logger.debug("Failed to evaluate condition '%s': %s", condition, e)
        bool_val = False

    return not bool_val if negated else bool_val


class SceneManager:
    """Manages game scene state from Pydantic definitions."""

    def __init__(
        self,
        *,
        scenes_path: Path | str,
        assets_path: Path | str,
        condition_evaluator: Callable[[str], Any] | None = None,
    ) -> None:
        self.current_scene: SceneModel | None = None
        self.scenes_path: Path = Path(scenes_path)
        self.assets_path: Path = Path(assets_path)
        self.entities: dict[str, Any] = {}
        self.condition_evaluator: Callable[[str], Any] | None = condition_evaluator

    @property
    def current_scene_id(self) -> str | None:
        """Identifier of the currently active scene."""
        return self.current_scene.id if self.current_scene else None

    def load_scene(self, *, scene_id: str) -> SceneModel:
        """Load a scene definition using SceneLoader and set as active.

        Args:
            scene_id: The scene identifier (e.g. 'room_street').

        Returns:
            The parsed SceneModel.

        Raises:
            SceneNotFoundError: If the scene file does not exist.
        """
        self.entities.clear()
        scene = SceneLoader.load_scene(scenes_path=self.scenes_path, scene_id=scene_id)
        self.current_scene = scene
        logger.info("Activated scene: %s", scene_id)
        return scene

    def register_entity(self, *, entity_id: str, entity: Any) -> None:
        """Register an active visual scene entity (character, object, etc.).

        Args:
            entity_id: The unique identifier.
            entity: The entity instance.
        """
        self.entities[entity_id] = entity
        logger.debug("Registered entity: %s", entity_id)

    def get_entrance(self, *, entrance_id: str, fallback_point: Point | None = None) -> Point | None:
        """Retrieve an entrance coordinate from the current scene.

        Args:
            entrance_id: The unique identifier.
            fallback_point: Optional fallback point if not found.

        Returns:
            The Point instance if found, fallback_point otherwise.
        """
        if self.current_scene and self.current_scene.player.entrances:
            entrance = self.current_scene.player.entrances.get(entrance_id)
            if entrance:
                return entrance.position
        return fallback_point

    def get_entity(self, *, entity_id: str) -> Any | None:
        """Retrieve a registered entity.

        Args:
            entity_id: The unique identifier.

        Returns:
            The entity instance if registered, None otherwise.
        """
        return self.entities.get(entity_id)

    def get_resolved_walk_to(self, *, hotspot: HotspotModel) -> Point | None:
        """Get the absolute walk_to coordinate for a hotspot, resolving entity relative offsets if needed.

        Args:
            hotspot: The hotspot model.

        Returns:
            The absolute Point to walk to, or None.
        """
        if not hotspot.walk_to:
            return None

        if hotspot.target_entity_id:
            entity = self.get_entity(entity_id=hotspot.target_entity_id)
            if entity:
                return Point(
                    x=int(entity.x + hotspot.walk_to.x),
                    y=int(entity.y + hotspot.walk_to.y),
                )
            else:
                logger.warning(
                    "Hotspot %s references entity %s, but it was not found.", hotspot.id, hotspot.target_entity_id
                )

        return hotspot.walk_to

    def _check_entity_bbox_hit(self, *, entity: Any, rel_pt: Point) -> bool:
        """Check if relative point falls inside entity bounding box."""
        bbox = None
        if hasattr(entity, "get_relative_bounding_box") and callable(entity.get_relative_bounding_box):
            try:
                bbox = entity.get_relative_bounding_box()
            except Exception:
                bbox = None

        if isinstance(bbox, (tuple, list)) and len(bbox) == 4:
            min_x, min_y, max_x, max_y = bbox
        else:
            r = float(getattr(entity, "radius", 16.0))
            h = r * 4.0
            min_x, max_x, min_y, max_y = -r, r, 0.0, h

        return min_x <= rel_pt.x <= max_x and min_y <= rel_pt.y <= max_y

    def _check_dynamic_hotspot(self, *, hotspot: HotspotModel, x: float, y: float) -> bool:
        """Hit-test a dynamic hotspot attached to an entity."""
        if not hotspot.target_entity_id:
            return False
        entity = self.get_entity(entity_id=hotspot.target_entity_id)
        if not entity:
            logger.warning(
                "Hotspot %s references entity %s, but it was not found.",
                hotspot.id,
                hotspot.target_entity_id,
            )
            return False

        rel_pt = Point(x=int(x - entity.x), y=int(y - entity.y))
        if hotspot.polygon:
            return hotspot.polygon.inside(target_point=rel_pt)
        return self._check_entity_bbox_hit(entity=entity, rel_pt=rel_pt)

    def get_hotspot_at(self, *, position: Point) -> HotspotModel | None:
        """Find a hotspot at the given screen coordinates.

        Args:
            position: Point coordinate of the click.

        Returns:
            The HotspotModel if found, None otherwise.
        """
        if not self.current_scene:
            return None

        for hotspot in self.current_scene.hotspots:
            if not evaluate_condition(condition=hotspot.visible_if, evaluator=self.condition_evaluator):
                continue

            if hotspot.target_entity_id:
                if self._check_dynamic_hotspot(hotspot=hotspot, x=position.x, y=position.y):
                    logger.debug(
                        "Dynamic Hotspot hit: %s relative to %s at (%s, %s)",
                        hotspot.id,
                        hotspot.target_entity_id,
                        position.x,
                        position.y,
                    )
                    return hotspot
            elif hotspot.polygon and hotspot.polygon.inside(target_point=position):
                logger.debug("Hotspot hit: %s at (%s, %s)", hotspot.id, position.x, position.y)
                return hotspot

        return None

    def get_active_obstacles(self) -> list[Polygon]:
        """Collect all active obstacle polygons from drawings in the current scene.

        Returns:
            List of Polygon obstacles representing physical blocking areas at ground baselines.
        """
        if not self.current_scene:
            return []

        obstacles: list[Polygon] = []
        for drawing in self.current_scene.scenery.drawings:
            if not getattr(drawing, "blocks_movement", False):
                continue

            if not evaluate_condition(condition=drawing.visible_if, evaluator=self.condition_evaluator):
                continue

            # Check if drawing has a registered entity with ground pivot
            entity = self.get_entity(entity_id=drawing.id) if drawing.id else None
            depth_y = float(getattr(drawing, "obstacle_depth_y", 6.0))
            drawbox = getattr(drawing, "drawbox", None)
            custom_w = getattr(drawing, "obstacle_width", None)
            width = float(custom_w) if custom_w is not None else None

            if drawbox is not None:
                ground_offset = float(getattr(drawing, "ground_offset", 0.0))
                ground_pivot_y = (
                    float(entity.get_ground_pivot()) if entity else float(drawbox.bottom_left.y + ground_offset)
                )
                obstacles.append(
                    drawbox.to_obstacle_polygon(ground_pivot_y=ground_pivot_y, depth_y=depth_y, width=width)
                )
            elif entity:
                ground_pivot_y = float(entity.get_ground_pivot())
                # Use entity width / radius
                ent_width = width if width is not None else float(getattr(entity, "radius", 16.0)) * 2.0
                obstacles.append(
                    create_ground_obstacle(
                        center_x=float(entity.x),
                        ground_pivot_y=ground_pivot_y,
                        width=ent_width,
                        depth_y=depth_y,
                    )
                )

        return obstacles

    def is_walkable(self, *, position: Point) -> bool:
        """Check if a position is within the walkbox polygon and outside any blocking obstacles.

        Args:
            position: Point coordinate to check.

        Returns:
            True if the position is walkable.
        """
        if not self.current_scene:
            return False
        if not self.current_scene.player.walkbox.inside(target_point=position):
            return False

        return all(not obs.inside(target_point=position) for obs in self.get_active_obstacles())

    def get_walkbox(self) -> Polygon | None:
        """Get current scene walkbox polygon.

        Returns:
            The Polygon walkbox of the current scene or None.
        """
        if self.current_scene:
            return self.current_scene.player.walkbox
        return None
