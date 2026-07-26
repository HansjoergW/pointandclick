"""Scene Manager — Loads and manages JSON scene definitions.

Responsibilities:
- Load scene JSON files from data/scenes/
- Validate against scene.schema.json
- Render background and foreground layers (Z-sorting)
- Manage hotspot polygons and their actions
- Handle scene transitions
"""

import json
import logging
from pathlib import Path
from typing import Any

from pacframework.exceptions import SceneNotFoundError

logger = logging.getLogger(__name__)

# Path to the project root (three levels up from src/pacframework/scene/)
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent


class SceneManager:
    """Loads, manages, and renders game scenes from JSON definitions."""

    def __init__(self) -> None:
        self.current_scene: dict[str, Any] | None = None
        self.scenes_path: Path = PROJECT_ROOT / "data" / "scenes"

    def load_scene(self, scene_id: str) -> dict[str, Any]:
        """Load a scene definition from JSON.

        Args:
            scene_id: The scene identifier (e.g. 'room_street').

        Returns:
            The parsed scene dictionary.

        Raises:
            SceneNotFoundError: If the scene file does not exist.
        """
        scene_file = self.scenes_path / f"{scene_id}.json"
        if not scene_file.exists():
            raise SceneNotFoundError(scene_id)

        with open(scene_file, encoding="utf-8") as f:
            scene: dict[str, Any] = json.load(f)

        self.current_scene = scene
        logger.info("Loaded scene: %s", scene_id)
        return scene

    def get_hotspot_at(self, x: float, y: float) -> dict[str, Any] | None:
        """Find a hotspot at the given screen coordinates.

        Args:
            x: X coordinate of the click.
            y: Y coordinate of the click.

        Returns:
            The hotspot dict if found, None otherwise.
        """
        if not self.current_scene:
            return None

        for hotspot in self.current_scene.get("hotspots", []):
            if self._point_in_polygon(x, y, hotspot["polygon"]):
                logger.debug("Hotspot hit: %s at (%s, %s)", hotspot["id"], x, y)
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
        return self._point_in_polygon(x, y, self.current_scene.get("walkbox", []))

    @staticmethod
    def _point_in_polygon(x: float, y: float, polygon: list[list[float]]) -> bool:
        """Ray-casting algorithm to check if a point is inside a polygon.

        Args:
            x: X coordinate.
            y: Y coordinate.
            polygon: List of [x, y] coordinate pairs.

        Returns:
            True if point is inside the polygon.
        """
        n = len(polygon)
        inside = False
        j = n - 1
        for i in range(n):
            xi, yi = polygon[i]
            xj, yj = polygon[j]
            if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
                inside = not inside
            j = i
        return inside
