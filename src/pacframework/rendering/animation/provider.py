"""Animation Provider — Protocol defining interface for animation suppliers."""

from enum import Enum
from typing import Protocol, runtime_checkable

import arcade

from pacframework.core.navigation.geometry import Direction


class AnimationAction(Enum):
    """Standard actions supported by the Point & Click engine spritesheets."""

    CAST = "cast"
    THRUST = "thrust"
    WALK = "walk"
    SLASH = "slash"
    SHOOT = "shoot"
    HURT = "hurt"
    DIE = "die"
    ROLL = "roll"
    WAIT = "wait"


@runtime_checkable
class SpriteSheetAnimationProvider(Protocol):
    """Protocol defining the interface for obtaining animation frames."""

    frame_width: int
    frame_height: int

    def get_animation_textures(
        self, *, action: AnimationAction | str, direction: Direction | None = None
    ) -> list[arcade.Texture]:
        """Retrieve the list of textures for a specific action and direction.

        Args:
            action: The AnimationAction enum value or custom action string.
            direction: Optional Direction enum value.

        Returns:
            List of arcade.Texture frames for the animation sequence.

        Raises:
            ActionNotAvailableError: If the requested action is not supported by this sprite.
        """
        ...

    def get_idle_texture(self, *, direction: Direction = Direction.SOUTH) -> arcade.Texture:
        """Retrieve the idle texture for a specific direction.

        Args:
            direction: Direction enum value. Default SOUTH.

        Returns:
            An arcade.Texture representing the idle/standing frame.

        Raises:
            ActionNotAvailableError: If the idle animation/action is not supported by this sprite.
        """
        ...
