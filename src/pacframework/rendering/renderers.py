"""Renderers for scenery models and objects."""

import contextlib
import logging

import arcade

from pacframework.core.json.models import (
    PatrollingCharacterDrawingModel,
    StaticImageDrawingModel,
)
from pacframework.core.navigation.character import SceneryCharacter
from pacframework.core.navigation.geometry import Drawable

logger = logging.getLogger(__name__)


class StaticImageSceneryRenderer(Drawable):
    """Renderer wrapper for StaticImageDrawingModel.

    Implements the Drawable protocol.
    """

    def __init__(self, model: StaticImageDrawingModel) -> None:
        """Initialize the renderer with its data model.

        Args:
            model: The StaticImageDrawingModel containing size, path, etc.
        """
        self.model: StaticImageDrawingModel = model
        self._texture: arcade.Texture | None = None

    def get_ground_pivot(self) -> int:
        """Get the Y coordinate of the drawing's bottom anchor point plus ground offset."""
        return self.model.drawbox.bottom_left.y + self.model.ground_offset

    def draw(self) -> None:
        """Render the static image drawing inside its BoundingBox using arcade."""
        if not self._texture:
            try:
                self._texture = arcade.load_texture(self.model.image)
            except Exception as e:
                logger.debug("Failed to load texture for %s: %s", self.model.image, e)
                return

        if self._texture:
            width = self.model.drawbox.top_right.x - self.model.drawbox.bottom_left.x
            height = self.model.drawbox.top_right.y - self.model.drawbox.bottom_left.y
            cx = self.model.drawbox.bottom_left.x + width / 2.0
            cy = self.model.drawbox.bottom_left.y + height / 2.0
            rect = arcade.rect.XYWH(cx, cy, width, height)

            with contextlib.suppress(RuntimeError):
                arcade.draw_texture_rect(self._texture, rect)


class PatrollingCharacterRenderer(Drawable):
    """Renderer and updater wrapper for PatrollingCharacterDrawingModel.

    Implements both Drawable and exposes update.
    """

    def __init__(self, model: PatrollingCharacterDrawingModel) -> None:
        self.model: PatrollingCharacterDrawingModel = model
        self.character: SceneryCharacter | None = None

    def _ensure_character(self) -> None:
        if self.character is not None:
            return

        # Setup SceneryCharacter
        waypoints = self.model.patrol.waypoints
        # Initial spawn position is the first waypoint
        start_x = float(waypoints[0].x) if waypoints else 0.0
        start_y = float(waypoints[0].y) if waypoints else 0.0

        animator = None
        try:
            from pacframework.rendering.animation.lpc import LPCSpriteSheet

            # We assume LPC character spritesheet setup
            animator = LPCSpriteSheet(
                self.model.image,
            )
        except Exception as e:
            logger.debug("Failed to load animator for %s: %s", self.model.image, e)

        self.character = SceneryCharacter(
            x=start_x,
            y=start_y,
            patrol_path=waypoints,
            patrol_mode=self.model.patrol.mode,
            speed=self.model.speed,
            scale=self.model.scale,
            ground_offset=self.model.ground_offset,
            animator=animator,
        )

    def update(self, delta_time: float) -> None:
        """Advance NPC patrol movement and animation."""
        self._ensure_character()
        if self.character:
            self.character.update(delta_time)

    def get_ground_pivot(self) -> int:
        self._ensure_character()
        if self.character:
            return self.character.get_ground_pivot()
        return 0

    def draw(self) -> None:
        self._ensure_character()
        if self.character:
            self.character.draw()
