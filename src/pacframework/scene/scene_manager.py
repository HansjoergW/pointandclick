"""Scene Manager — Loads and manages JSON scene definitions.

Responsibilities:
- Load scene JSON files from data/scenes/
- Validate against scene.schema.json (via Pydantic)
- Render background and foreground layers (Z-sorting)
- Manage hotspot polygons and their actions
- Handle scene transitions
"""

import json
import logging
from pathlib import Path

from pacframework.exceptions import SceneNotFoundError
from pacframework.json.models import HotspotModel, SceneModel
from pacframework.navigation.geometry import Point

logger = logging.getLogger(__name__)


class SceneManager:
    """Loads and manages game scenes from Pydantic definitions."""

    def __init__(self, scenes_path: Path | str, assets_path: Path | str) -> None:
        self.current_scene: SceneModel | None = None
        self.scenes_path: Path = Path(scenes_path)
        self.assets_path: Path = Path(assets_path)
        self.debug_mode: bool = False

    def load_scene(self, scene_id: str) -> SceneModel:
        """Load a scene definition from JSON.

        Args:
            scene_id: The scene identifier (e.g. 'room_street').

        Returns:
            The parsed SceneModel.

        Raises:
            SceneNotFoundError: If the scene file does not exist.
        """
        scene_file = self.scenes_path / f"{scene_id}.json"
        if not scene_file.exists():
            raise SceneNotFoundError(scene_id)

        with open(scene_file, encoding="utf-8") as f:
            data = json.load(f)
            scene = SceneModel.model_validate(data)

        self.current_scene = scene
        logger.info("Loaded scene: %s", scene_id)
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
