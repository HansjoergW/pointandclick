"""LPC Sprite Sheet — Parser and texture supplier for Liberated Pixel Cup layout spritesheets.

Provides parsing for the standard 21-row LPC character sheet layout, allowing retrieval
of individual animation frame sequences for all standard actions and directions.
"""

import logging
from pathlib import Path

import arcade

from pacframework.animation.provider import AnimationAction
from pacframework.exceptions import ActionNotAvailable

logger = logging.getLogger(__name__)


LPCAction = AnimationAction


# Mapping from standard direction names to LPC row indices within an action block
DIRECTION_ROW_MAP = {
    "north": 0,
    "up": 0,
    "west": 1,
    "left": 1,
    "south": 2,
    "down": 2,
    "east": 3,
    "right": 3,
}

# Mapping of actions to their starting row indices (top-down) and frame counts
ACTION_CONFIG = {
    LPCAction.CAST: {"start_row": 0, "frames": 7},
    LPCAction.THRUST: {"start_row": 4, "frames": 8},
    LPCAction.WALK: {"start_row": 8, "frames": 9},
    LPCAction.SLASH: {"start_row": 12, "frames": 6},
    LPCAction.SHOOT: {"start_row": 16, "frames": 13},
    LPCAction.HURT: {"start_row": 20, "frames": 6},
    LPCAction.DIE: {"start_row": 20, "frames": 6},
}


class LPCSpriteSheet:
    """Parser and loader for Liberated Pixel Cup (LPC) standard character spritesheets."""

    def __init__(
        self,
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
        self._cache: dict[tuple[LPCAction, int], list[arcade.Texture]] = {}

    def _load_textures(self) -> None:
        """Load and crop all sprite frames from the sheet."""
        if self._textures_loaded:
            return

        if not self.sheet_path.exists():
            raise FileNotFoundError(f"LPC spritesheet not found at: {self.sheet_path}")

        try:
            self.full_sheet = arcade.load_texture(self.sheet_path)
            height = self.full_sheet.height

            # Parse each action
            for action, config in ACTION_CONFIG.items():
                start_row = config["start_row"]
                frame_count = config["frames"]

                # HURT and DIE share row 20 and do not have direction blocks
                if action in (LPCAction.HURT, LPCAction.DIE):
                    y = height - (start_row + 1) * self.frame_height
                    frames = []
                    for col in range(frame_count):
                        x = col * self.frame_width
                        tex = self.full_sheet.crop(x, y, self.frame_width, self.frame_height)
                        frames.append(tex)
                    # Cache under direction index 0
                    self._cache[(action, 0)] = frames
                else:
                    # Parse all 4 direction blocks
                    for dir_idx in range(4):
                        row = start_row + dir_idx
                        y = height - (row + 1) * self.frame_height
                        frames = []
                        for col in range(frame_count):
                            x = col * self.frame_width
                            tex = self.full_sheet.crop(x, y, self.frame_width, self.frame_height)
                            frames.append(tex)
                        self._cache[(action, dir_idx)] = frames

            self._textures_loaded = True
            logger.info("LPCSpriteSheet: Successfully parsed LPC spritesheet from %s", self.sheet_path)
        except Exception as e:
            logger.error("Failed to load and parse LPC spritesheet: %s", e)
            raise

    def get_animation_textures(self, action: LPCAction | str, direction: str | None = None) -> list[arcade.Texture]:
        """Retrieve the list of textures for a specific action and direction.

        Args:
            action: The LPCAction enum value or corresponding action name string (e.g. 'walk', 'slash').
            direction: Direction name string (e.g. 'north', 'west', 'south', 'east', 'left', etc.).
                Optional/ignored for single-direction actions like HURT/DIE.

        Returns:
            List of arcade.Texture frames for the requested animation sequence.

        Raises:
            ActionNotAvailable: If the requested action is not supported.
        """
        self._load_textures()

        # Parse string action to LPCAction enum
        if isinstance(action, str):
            try:
                lpc_action = LPCAction(action.lower())
            except ValueError:
                raise ActionNotAvailable(action, f"LPC spritesheet does not support action '{action}'") from None
        else:
            lpc_action = action

        if lpc_action not in ACTION_CONFIG:
            raise ActionNotAvailable(
                lpc_action.value if hasattr(lpc_action, "value") else str(lpc_action),
                f"LPC spritesheet does not support action '{lpc_action}'",
            )

        if lpc_action in (LPCAction.HURT, LPCAction.DIE):
            return self._cache.get((lpc_action, 0), [])

        if not direction:
            raise ValueError(f"Direction is required for LPC action: {lpc_action.name}")

        normalized_dir = direction.lower()
        if normalized_dir not in DIRECTION_ROW_MAP:
            raise ValueError(f"Invalid direction: {direction}. Must be one of {list(DIRECTION_ROW_MAP.keys())}")

        dir_idx = DIRECTION_ROW_MAP[normalized_dir]
        return self._cache.get((lpc_action, dir_idx), [])

    def get_idle_texture(self, direction: str = "south") -> arcade.Texture:
        """Retrieve the idle texture (first column of WALK action) for a specific direction.

        Args:
            direction: Direction name string (e.g. 'north', 'west', 'south', 'east'). Default 'south'.

        Returns:
            An arcade.Texture representing the idle/standing frame.

        Raises:
            ActionNotAvailable: If the walk animation is not supported or empty.
        """
        walk_textures = self.get_animation_textures(LPCAction.WALK, direction)
        if not walk_textures:
            raise ActionNotAvailable(
                "walk",
                f"Idle texture unavailable because walk animation is empty on {self.sheet_path}",
            )
        return walk_textures[0]
