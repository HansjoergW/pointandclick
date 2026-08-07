"""Scene Manager — Manages the state of the active gameplay scene.

Responsibilities:
- Manage the current scene state (SceneModel)
- Manage hotspot detection and walkable areas
"""

import logging
from pathlib import Path

from pacframework.core.json.loader import SceneLoader
from pacframework.core.json.models import HotspotModel, SceneModel
from pacframework.core.navigation.geometry import Point

logger = logging.getLogger(__name__)


class SceneManager:
    """Manages game scene state from Pydantic definitions."""

    def __init__(self, scenes_path: Path | str, assets_path: Path | str) -> None:
        self.current_scene: SceneModel | None = None
        self.scenes_path: Path = Path(scenes_path)
        self.assets_path: Path = Path(assets_path)

    def load_scene(self, scene_id: str) -> SceneModel:
        """Load a scene definition using SceneLoader and set as active.

        Args:
            scene_id: The scene identifier (e.g. 'room_street').

        Returns:
            The parsed SceneModel.

        Raises:
            SceneNotFoundError: If the scene file does not exist.
        """
        scene = SceneLoader.load_scene(self.scenes_path, scene_id)
        self.current_scene = scene
        logger.info("Activated scene: %s", scene_id)
        return scene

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
            if hotspot.polygon.inside(pt):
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
