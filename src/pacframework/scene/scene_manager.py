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

import arcade

from pacframework.exceptions import SceneNotFoundError

logger = logging.getLogger(__name__)


class SceneManager:
    """Loads, manages, and renders game scenes from JSON definitions."""

    def __init__(self, scenes_path: Path | str, assets_path: Path | str) -> None:
        self.current_scene: dict[str, Any] | None = None
        self.scenes_path: Path = Path(scenes_path)
        self.assets_path: Path = Path(assets_path)
        self.background_texture: arcade.Texture | None = None
        self.foreground_texture: arcade.Texture | None = None
        self.debug_mode: bool = False

    def load_scene(self, scene_id: str) -> dict[str, Any]:
        """Load a scene definition from JSON and load layer textures.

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

        # Load background texture
        bg_rel_path = scene.get("background_image")
        if bg_rel_path:
            p = Path(bg_rel_path)
            if p.parts and p.parts[0] == self.assets_path.name:
                bg_path = self.assets_path / Path(*p.parts[1:])
            else:
                bg_path = self.assets_path / p

            if bg_path.exists():
                self.background_texture = arcade.load_texture(bg_path)
            else:
                self.background_texture = None
        else:
            self.background_texture = None

        # Load foreground texture
        fg_rel_path = scene.get("foreground_image")
        if fg_rel_path:
            p = Path(fg_rel_path)
            if p.parts and p.parts[0] == self.assets_path.name:
                fg_path = self.assets_path / Path(*p.parts[1:])
            else:
                fg_path = self.assets_path / p

            if fg_path.exists():
                self.foreground_texture = arcade.load_texture(fg_path)
            else:
                self.foreground_texture = None
        else:
            self.foreground_texture = None

        logger.info("Loaded scene: %s", scene_id)
        return scene

    def draw_background(self, screen_width: int = 800, screen_height: int = 600) -> None:
        """Render the scene background layer.

        Args:
            screen_width: Target rendering width.
            screen_height: Target rendering height.
        """
        if self.background_texture:
            try:
                rect = arcade.rect.LBWH(0, 0, screen_width, screen_height)
                arcade.draw_texture_rect(self.background_texture, rect)
            except RuntimeError as e:
                logger.debug("Skipping draw_background (no window context): %s", e)

    def draw_foreground(self, screen_width: int = 800, screen_height: int = 600) -> None:
        """Render the scene foreground layer (on top of player for parallax depth).

        Args:
            screen_width: Target rendering width.
            screen_height: Target rendering height.
        """
        if self.foreground_texture:
            try:
                rect = arcade.rect.LBWH(0, 0, screen_width, screen_height)
                arcade.draw_texture_rect(self.foreground_texture, rect)
            except RuntimeError as e:
                logger.debug("Skipping draw_foreground (no window context): %s", e)

    def draw_debug(self) -> None:
        """Render debug overlays (walkbox and hotspot outlines with ID labels) if debug_mode is enabled."""
        if not self.debug_mode or not self.current_scene:
            return

        try:
            # Draw walkbox outline (lime)
            walkbox = self.current_scene.get("walkbox", [])
            if len(walkbox) >= 3:
                points: list[tuple[float, float]] = [(float(p[0]), float(p[1])) for p in walkbox]
                arcade.draw_polygon_outline(points, arcade.color.LIME, 2.0)
                # Label at center of walkbox
                cx = sum(p[0] for p in points) / len(points)
                cy = sum(p[1] for p in points) / len(points)
                arcade.draw_text("WALKBOX", cx, cy, arcade.color.LIME, 12, anchor_x="center", anchor_y="center")

            # Draw hotspot outlines and labels (cyan)
            for hotspot in self.current_scene.get("hotspots", []):
                polygon = hotspot.get("polygon", [])
                if len(polygon) >= 3:
                    points = [(float(p[0]), float(p[1])) for p in polygon]
                    arcade.draw_polygon_outline(points, arcade.color.CYAN, 2.0)
                    # Label at center of hotspot
                    cx = sum(p[0] for p in points) / len(points)
                    cy = sum(p[1] for p in points) / len(points)
                    label = hotspot.get("id", "")
                    if "name" in hotspot:
                        label += f" ({hotspot['name']})"
                    arcade.draw_text(label, cx, cy, arcade.color.CYAN, 11, anchor_x="center", anchor_y="center")
        except RuntimeError as e:
            logger.debug("Skipping draw_debug (no window context): %s", e)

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
