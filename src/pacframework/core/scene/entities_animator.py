"""Animator protocol for scene entities."""

from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class SpriteSheetAnimator(Protocol):
    """Protocol defining the expected interface for animation providers in the scene layer."""

    frame_width: int
    frame_height: int

    def get_animation_textures(self, *, action: Any, direction: Any = None) -> list[Any]:
        """Retrieve the list of texture frames for a specific action and direction.

        Args:
            action: The animation action identifier.
            direction: Optional direction identifier.

        Returns:
            List of texture objects for the frame sequence.
        """
        ...

    def get_idle_texture(self, *, direction: Any = None) -> Any:
        """Retrieve the idle/standing frame texture.

        Args:
            direction: Optional direction identifier.

        Returns:
            The idle texture frame.
        """
        ...


__all__ = ["SpriteSheetAnimator"]
