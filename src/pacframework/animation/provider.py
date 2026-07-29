"""Animation Provider — Protocol defining interface for animation suppliers."""

from typing import Protocol, runtime_checkable

import arcade


@runtime_checkable
class SpriteSheetAnimationProvider(Protocol):
    """Protocol defining the interface for obtaining animation frames."""

    def get_animation_textures(self, action: str, direction: str | None = None) -> list[arcade.Texture]:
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
