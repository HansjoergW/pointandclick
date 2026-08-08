"""Scene Manager — Manages the state of the active gameplay scene.

Responsibilities:
- Manage the current scene state (SceneModel)
- Manage hotspot detection and walkable areas
"""

import logging
from pathlib import Path
from typing import Any

from pacframework.core.json.loader import SceneLoader
from pacframework.core.json.models import HotspotModel, SceneModel
from pacframework.core.navigation.geometry import Point, Polygon

logger = logging.getLogger(__name__)


class SceneManager:
    """Manages game scene state from Pydantic definitions."""

    def __init__(self, scenes_path: Path | str, assets_path: Path | str) -> None:
        self.current_scene: SceneModel | None = None
        self.scenes_path: Path = Path(scenes_path)
        self.assets_path: Path = Path(assets_path)
        self.entities: dict[str, Any] = {}

    def load_scene(self, scene_id: str) -> SceneModel:
        """Load a scene definition using SceneLoader and set as active.

        Args:
            scene_id: The scene identifier (e.g. 'room_street').

        Returns:
            The parsed SceneModel.

        Raises:
            SceneNotFoundError: If the scene file does not exist.
        """
        self.entities.clear()
        scene = SceneLoader.load_scene(self.scenes_path, scene_id)
        self.current_scene = scene
        logger.info("Activated scene: %s", scene_id)
        return scene

    def register_entity(self, entity_id: str, entity: Any) -> None:
        """Register an active visual scene entity (character, object, etc.).

        Args:
            entity_id: The unique identifier.
            entity: The entity instance.
        """
        self.entities[entity_id] = entity
        logger.debug("Registered entity: %s", entity_id)

    def get_entity(self, entity_id: str) -> Any | None:
        """Retrieve a registered entity.

        Args:
            entity_id: The unique identifier.

        Returns:
            The entity instance if registered, None otherwise.
        """
        return self.entities.get(entity_id)

    def get_resolved_walk_to(self, hotspot: HotspotModel) -> Point | None:
        """Get the absolute walk_to coordinate for a hotspot, resolving entity relative offsets if needed.

        Args:
            hotspot: The hotspot model.

        Returns:
            The absolute Point to walk to, or None.
        """
        if not hotspot.walk_to:
            return None

        if hotspot.target_entity_id:
            entity = self.get_entity(hotspot.target_entity_id)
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

    def get_hotspot_at(self, x: float, y: float) -> HotspotModel | None:
        """Find a hotspot at the given screen coordinates.

        Args:
            x: X coordinate of the click.
            y: Y coordinate of the click.

        Returns:
            The HotspotModel if found, None otherwise.
        """
        if not self.current_scene:
            return None

        pt = Point(x=int(x), y=int(y))
        for hotspot in self.current_scene.hotspots:
            if hotspot.target_entity_id:
                entity = self.get_entity(hotspot.target_entity_id)
                if entity:
                    rel_pt = Point(x=int(x - entity.x), y=int(y - entity.y))
                    if hotspot.polygon:
                        if hotspot.polygon.inside(rel_pt):
                            logger.debug(
                                "Dynamic Hotspot hit: %s relative to %s at (%s, %s)",
                                hotspot.id,
                                hotspot.target_entity_id,
                                x,
                                y,
                            )
                            return hotspot
                    else:
                        # Fallback to default bounding box relative to entity pivot (foot point at x, y)
                        r = entity.radius
                        h = r * 4.0
                        if -r <= rel_pt.x <= r and 0.0 <= rel_pt.y <= h:
                            logger.debug(
                                "Dynamic Hotspot hit (default bbox): %s relative to %s at (%s, %s)",
                                hotspot.id,
                                hotspot.target_entity_id,
                                x,
                                y,
                            )
                            return hotspot
                else:
                    logger.warning(
                        "Hotspot %s references entity %s, but it was not found.", hotspot.id, hotspot.target_entity_id
                    )
            else:
                if hotspot.polygon and hotspot.polygon.inside(pt):
                    logger.debug("Hotspot hit: %s at (%s, %s)", hotspot.id, x, y)
                    return hotspot
        return None

    def is_walkable(self, x: float, y: float) -> bool:
        """Check if a position is within the walkbox polygon.

        Args:
            x: X coordinate to check.
            y: Y coordinate to check.

        Returns:
            True if the position is walkable.
        """
        if not self.current_scene:
            return False
        return self.current_scene.player.walkbox.inside(Point(x=int(x), y=int(y)))

    def get_walkbox(self) -> Polygon | None:
        """Get current scene walkbox polygon."""
        if self.current_scene:
            return self.current_scene.player.walkbox
        return None
