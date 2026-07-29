"""Animation Provider — Protocol defining interface for animation suppliers."""

from enum import Enum
from typing import Protocol, runtime_checkable

import arcade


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


@runtime_checkable
class SpriteSheetAnimationProvider(Protocol):
    """Protocol defining the interface for obtaining animation frames."""

    def get_animation_textures(
        self, action: AnimationAction | str, direction: str | None = None
    ) -> list[arcade.Texture]:
        """Retrieve the list of textures for a specific action and direction.

        Args:
            action: The animation action name (e.g. 'walk', 'slash').
            direction: Optional direction name string (e.g. 'north', 'west', 'south', 'east').

        Returns:
            List of arcade.Texture frames for the animation sequence.

        Raises:
            ActionNotAvailable: If the requested action is not supported by this sprite.
        """
        ...

    def get_idle_texture(self, direction: str = "south") -> arcade.Texture:
        """Retrieve the idle texture for a specific direction.

        Args:
            direction: Direction name string (e.g. 'north', 'west', 'south', 'east'). Default 'south'.

        Returns:
            An arcade.Texture representing the idle/standing frame.

        Raises:
            ActionNotAvailable: If the idle animation/action is not supported by this sprite.
        """
        ...
