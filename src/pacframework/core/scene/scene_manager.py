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
from pacframework.core.json.loader import SCENE_FILE_NAMES, SceneLoader
from pacframework.core.navigation.geometry import Point, Polygon, create_ground_obstacle
from pacframework.core.scene.entities import Entity
from pacframework.core.scene.models import SceneModel
from pacframework.exceptions import SceneNotFoundError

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
        self.current_scene_bundle_dir: Path | None = None
        self.scenes_path: Path = Path(scenes_path)
        self.assets_path: Path = Path(assets_path)
        self.entities: dict[str, Entity] = {}
        self.condition_evaluator: Callable[[str], Any] | None = condition_evaluator

    @property
    def current_scene_id(self) -> str | None:
        """Identifier of the currently active scene."""
        return self.current_scene.id if self.current_scene else None

    def load_scene(self, *, scene_id: str) -> SceneModel:
        """Load and activate a scene by identifier.

        Args:
            scene_id: The scene identifier (e.g. 'room_street').

        Returns:
            The parsed SceneModel.

        Raises:
            SceneNotFoundError: If the scene file does not exist.
        """
        self.entities.clear()
        bundle = SceneLoader.find_scene_bundle(scenes_path=self.scenes_path, scene_id=scene_id)
        scene = SceneLoader.load_scene_from_file(path=bundle.scene_file)
        if scene.id != bundle.bundle_dir.name:
            msg = (
                f"Scene ID mismatch in '{bundle.scene_file}': "
                f"scene.id='{scene.id}' does not match Scene Bundle directory '{bundle.bundle_dir.name}'."
            )
            raise ValueError(msg)
        self.current_scene = scene
        self.current_scene_bundle_dir = bundle.bundle_dir.resolve()
        logger.info("Activated scene: %s (bundle: %s)", scene_id, self.current_scene_bundle_dir)
        return scene

    def load_scene_from_file(self, *, path: Path | str, bundle_dir: Path | None = None) -> SceneModel:
        """Load and activate a scene directly from an explicit file path.

        Args:
            path: Target file path to JSON or YAML scene definition.
            bundle_dir: Optional explicit Scene Bundle directory (used for staged previews).

        Returns:
            The parsed SceneModel.
        """
        self.entities.clear()
        target = Path(path).resolve()
        scene = SceneLoader.load_scene_from_file(path=target)
        self.current_scene = scene

        if bundle_dir is not None:
            self.current_scene_bundle_dir = Path(bundle_dir).resolve()
        elif target.name in SCENE_FILE_NAMES:
            self.current_scene_bundle_dir = target.parent
        else:
            try:
                discovered = SceneLoader.find_scene_bundle(scenes_path=self.scenes_path, scene_id=scene.id)
                self.current_scene_bundle_dir = discovered.bundle_dir.resolve()
            except SceneNotFoundError:
                self.current_scene_bundle_dir = None

        logger.info("Activated scene from file: %s (id: %s, bundle: %s)", path, scene.id, self.current_scene_bundle_dir)
        return scene

    def activate_scene_model(self, *, scene: SceneModel) -> None:
        """Activate an in-memory SceneModel directly without loading from disk.

        Args:
            scene: The SceneModel to activate.
        """
        self.entities.clear()
        self.current_scene = scene
        logger.info("Activated in-memory scene model: %s", scene.id)

    def register_entity(self, *, entity_id: str, entity: Entity) -> None:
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
                return entrance.position.to_point()
        return fallback_point

    def get_entity(self, *, entity_id: str) -> Entity | None:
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

        return hotspot.walk_to.to_point()

    def _check_entity_bbox_hit(self, *, entity: Entity, rel_pt: Point) -> bool:
        """Check if relative point falls inside entity bounding box."""
        min_x, min_y, max_x, max_y = entity.get_relative_bounding_box()
        return min_x <= rel_pt.x <= max_x and min_y <= rel_pt.y <= max_y

    def _check_dynamic_hotspot(
        self,
        *,
        hotspot: HotspotModel,
        position: Point | None = None,
        x: float | None = None,
        y: float | None = None,
    ) -> bool:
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

        pt_x = position.x if position is not None else (x if x is not None else 0.0)
        pt_y = position.y if position is not None else (y if y is not None else 0.0)
        rel_pt = Point(x=pt_x - entity.x, y=pt_y - entity.y)
        if hotspot.polygon:
            return hotspot.polygon.inside(target_point=rel_pt)
        return self._check_entity_bbox_hit(entity=entity, rel_pt=rel_pt)

    def _check_drawing_hotspot(
        self,
        *,
        drawing: Any,
        target_point: Point,
    ) -> HotspotModel | None:
        """Evaluate if an embedded hotspot on a scenery drawing is hit at the given position."""
        if drawing.hotspot is None or not drawing.hotspot.enabled:
            return None

        cond = drawing.hotspot.visible_if if drawing.hotspot.visible_if is not None else drawing.visible_if
        if not evaluate_condition(condition=cond, evaluator=self.condition_evaluator):
            return None

        drawing_id = drawing.id or "drawing"
        candidate = drawing.hotspot.to_hotspot_model(
            default_id=drawing_id,
            default_visible_if=drawing.visible_if,
        )

        entity = self.get_entity(entity_id=drawing_id)
        if entity is not None:
            rel_pt = Point(x=target_point.x - entity.x, y=target_point.y - entity.y)
            if candidate.polygon and candidate.polygon.inside(target_point=rel_pt):
                return candidate
            if self._check_entity_bbox_hit(entity=entity, rel_pt=rel_pt):
                return candidate
            return None

        ground_pos = drawing.get_ground_position()
        if ground_pos is not None:
            w = float(drawing.width) if drawing.width is not None else 32.0
            h = float(drawing.height) if drawing.height is not None else 32.0
            eff_elev = float(drawing.elevation) if drawing.elevation is not None else 0.0
            eff_anchor = float(drawing.anchor_offset_y) if drawing.anchor_offset_y is not None else 0.0
            min_x = float(ground_pos.x) - (w / 2.0)
            max_x = float(ground_pos.x) + (w / 2.0)
            min_y = float(ground_pos.y) + eff_elev - eff_anchor
            max_y = min_y + h
            if min_x <= target_point.x <= max_x and min_y <= target_point.y <= max_y:
                return candidate

        return None

    def get_hotspot_at(
        self,
        *,
        position: Point,
    ) -> HotspotModel | None:
        """Find the topmost active hotspot that contains the given coordinates.

        Supports both standard static polygon hotspots and dynamic entity-attached hotspots.

        Args:
            position: Coordinate Point of the click.

        Returns:
            HotspotModel if hit, None otherwise.
        """
        if not self.current_scene:
            return None

        target_point = position

        # Iterate in reverse order so topmost (latest defined) hotspots take priority
        for hotspot in reversed(self.current_scene.hotspots):
            if not hotspot.enabled:
                continue

            if not evaluate_condition(condition=hotspot.visible_if, evaluator=self.condition_evaluator):
                continue

            # Dynamic hotspot attached to an entity
            if hotspot.target_entity_id:
                if self._check_dynamic_hotspot(hotspot=hotspot, position=target_point):
                    return hotspot
                continue

            # Standard static polygon hotspot
            if hotspot.polygon and hotspot.polygon.inside(target_point=target_point):
                return hotspot

        # Embedded hotspots directly defined on scenery drawings
        for drawing in reversed(self.current_scene.scenery.drawings):
            hit = self._check_drawing_hotspot(drawing=drawing, target_point=target_point)
            if hit is not None:
                return hit

        return None

    def get_active_obstacles(self) -> list[Polygon]:
        """Generate obstacle polygons from blocking scene drawings and scenery objects.

        Returns:
            List of Polygon obstacles representing physical blocking areas at ground baselines.
        """
        if not self.current_scene:
            return []

        obstacles: list[Polygon] = []
        for drawing in self.current_scene.scenery.drawings:
            if not drawing.blocks_movement:
                continue

            if not evaluate_condition(condition=drawing.visible_if, evaluator=self.condition_evaluator):
                continue

            # Check if drawing has a registered entity with ground pivot
            entity = self.get_entity(entity_id=drawing.id) if drawing.id else None
            depth_y = float(drawing.obstacle_depth_y)
            custom_w = drawing.obstacle_width
            width = float(custom_w) if custom_w is not None else None
            ground_pos = drawing.get_ground_position()

            if entity is not None:
                ground_pivot_y = float(entity.get_ground_pivot())
                fallback_w = float(drawing.width) if drawing.width is not None else float(entity.radius) * 2.0
                ent_width = width if width is not None else fallback_w
                obstacles.append(
                    create_ground_obstacle(
                        center_x=float(entity.x),
                        ground_pivot_y=ground_pivot_y,
                        width=ent_width,
                        depth_y=depth_y,
                    )
                )
            elif ground_pos is not None:
                ent_width = (
                    width if width is not None else (float(drawing.width) if drawing.width is not None else 32.0)
                )
                obstacles.append(
                    create_ground_obstacle(
                        center_x=float(ground_pos.x),
                        ground_pivot_y=float(ground_pos.y),
                        width=ent_width,
                        depth_y=depth_y,
                    )
                )

        return obstacles

    def is_walkable(self, *, position: Point) -> bool:
        """Check if a position is within any active walkbox polygon and outside any blocking obstacles.

        Args:
            position: Point coordinate to check.

        Returns:
            True if the position is walkable.
        """
        active_walkboxes = self.get_active_walkboxes()
        if not active_walkboxes:
            return False
        if not any(wb.inside(target_point=position) for wb in active_walkboxes):
            return False

        return all(not obs.inside(target_point=position) for obs in self.get_active_obstacles())

    def get_active_walkboxes(self) -> list[Polygon] | None:
        """Get all currently enabled walkbox polygons for the active scene.

        Returns:
            List of active Polygon walkboxes matching enabled_if conditions, or None if no scene is loaded.
        """
        if not self.current_scene:
            return None
        return [
            wb.polygon.to_polygon()
            for wb in self.current_scene.player.walkboxes
            if evaluate_condition(condition=wb.enabled_if, evaluator=self.condition_evaluator)
        ]
