"""LPC Sprite Sheet — Parser and texture supplier for Liberated Pixel Cup layout spritesheets.

Provides parsing for the standard 21-row LPC character sheet layout, allowing retrieval
of individual animation frame sequences for all standard actions and directions.
"""

import logging
from pathlib import Path
from typing import Any

import arcade

from pacframework.exceptions import ActionNotAvailableError
from pacframework.rendering.animation.provider import AnimationAction, AnimationDirection

logger = logging.getLogger(__name__)


# Mapping from standard direction names to LPC row indices within an action block
DIRECTION_ROW_MAP = {
    AnimationDirection.NORTH: 0,
    AnimationDirection.WEST: 1,
    AnimationDirection.SOUTH: 2,
    AnimationDirection.EAST: 3,
}


# Mapping of actions to their starting row indices (top-down) and frame counts
ACTION_CONFIG = {
    AnimationAction.CAST: {"start_row": 0, "frames": 7},
    AnimationAction.THRUST: {"start_row": 4, "frames": 8},
    AnimationAction.WALK: {"start_row": 8, "frames": 9},
    AnimationAction.SLASH: {"start_row": 12, "frames": 6},
    AnimationAction.SHOOT: {"start_row": 16, "frames": 13},
    AnimationAction.HURT: {"start_row": 20, "frames": 6},
    AnimationAction.DIE: {"start_row": 20, "frames": 6},
}


class LPCSpriteSheet:
    """Parser and loader for Liberated Pixel Cup (LPC) standard character spritesheets."""

    def __init__(
        self,
        *,
        sheet_path: Path | str,
        frame_width: int = 64,
        frame_height: int = 64,
    ) -> None:
        """Initialize and parse the LPC spritesheet.

        Args:
            sheet_path: Path to the spritesheet PNG file.
            frame_width: Width of each animation frame in pixels. Default 64.
            frame_height: Height of each animation frame in pixels. Default 64.
        """
        self.sheet_path = Path(sheet_path)
        self.frame_width = frame_width
        self.frame_height = frame_height
        self._textures_loaded = False
        self.full_sheet: arcade.Texture | None = None
        self._cache: dict[tuple[AnimationAction, int], list[arcade.Texture]] = {}

    def _crop_row_frames(self, *, row: int, frame_count: int) -> list[arcade.Texture]:
        if self.full_sheet is None:
            return []
        y = row * self.frame_height
        frames: list[arcade.Texture] = []
        for col in range(frame_count):
            x = col * self.frame_width
            tex = self.full_sheet.crop(x, y, self.frame_width, self.frame_height)
            frames.append(tex)
        return frames

    def _load_action_frames(self, *, action: AnimationAction, config: dict[str, Any]) -> None:
        start_row = config["start_row"]
        frame_count = config["frames"]

        if action in (AnimationAction.HURT, AnimationAction.DIE):
            self._cache[action, 0] = self._crop_row_frames(row=start_row, frame_count=frame_count)
            return

        for dir_idx in range(4):
            self._cache[action, dir_idx] = self._crop_row_frames(row=start_row + dir_idx, frame_count=frame_count)

    def _generate_wait_animations(self) -> None:
        for dir_idx in range(4):
            cast_frames = self._cache.get((AnimationAction.CAST, dir_idx), [])
            if len(cast_frames) >= 2:
                self._cache[AnimationAction.WAIT, dir_idx] = [
                    cast_frames[0],
                    cast_frames[0],
                    cast_frames[0],
                    cast_frames[1],
                ]
            else:
                self._cache[AnimationAction.WAIT, dir_idx] = cast_frames

    def _load_textures(self) -> None:
        """Load and crop all sprite frames from the sheet.

        Raises:
            FileNotFoundError: If the spritesheet image file does not exist.
        """
        if self._textures_loaded:
            return

        if not self.sheet_path.exists():
            raise FileNotFoundError(f"LPC spritesheet not found at: {self.sheet_path}")

        try:
            self.full_sheet = arcade.load_texture(self.sheet_path)
            for action, config in ACTION_CONFIG.items():
                self._load_action_frames(action=action, config=config)
            self._generate_wait_animations()
            self._textures_loaded = True
            logger.info("LPCSpriteSheet: Successfully parsed LPC spritesheet from %s", self.sheet_path)
        except Exception:
            logger.exception("Failed to load and parse LPC spritesheet from %s", self.sheet_path)
            raise

    def get_animation_textures(
        self, *, action: AnimationAction, direction: AnimationDirection | None = None
    ) -> list[arcade.Texture]:
        """Retrieve the list of textures for a specific action and direction.

        Args:
            action: The AnimationAction enum value.
            direction: Optional AnimationDirection enum value.
                Optional/ignored for single-direction actions like HURT/DIE.

        Returns:
            List of arcade.Texture frames for the requested animation sequence.

        Raises:
            ActionNotAvailableError: If the requested action is not supported.
        """
        self._load_textures()

        if action not in ACTION_CONFIG and action != AnimationAction.WAIT:
            raise ActionNotAvailableError(
                action=action.value,
                message=f"LPC spritesheet does not support action '{action}'",
            )

        if action in (AnimationAction.HURT, AnimationAction.DIE):
            return self._cache.get((action, 0), [])

        if not direction:
            raise ValueError(f"Direction is required for LPC action: {action.name}")

        if direction not in DIRECTION_ROW_MAP:
            raise ValueError(f"Invalid direction: {direction}. Must be one of {list(DIRECTION_ROW_MAP.keys())}")

        dir_idx = DIRECTION_ROW_MAP[direction]
        return self._cache.get((action, dir_idx), [])

    def get_idle_texture(self, *, direction: AnimationDirection = AnimationDirection.SOUTH) -> arcade.Texture:
        """Retrieve the idle texture (first column of WALK action) for a specific direction.

        Args:
            direction: AnimationDirection enum value. Default SOUTH.

        Returns:
            An arcade.Texture representing the idle/standing frame.

        Raises:
            ActionNotAvailableError: If the walk animation is not supported or empty.
        """
        walk_textures = self.get_animation_textures(action=AnimationAction.WALK, direction=direction)
        if not walk_textures:
            raise ActionNotAvailableError(
                action="walk",
                message=f"Idle texture unavailable because walk animation is empty on {self.sheet_path}",
            )
        return walk_textures[0]
