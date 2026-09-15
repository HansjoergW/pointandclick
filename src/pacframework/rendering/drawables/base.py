"""Base abstraction for scene drawables."""

from pacframework.core.navigation.geometry import Drawable, Point


class BaseDrawable(Drawable):
    """Base interface for scenery object drawables."""

    def update(self, *, delta_time: float) -> None:
        """Optional update step for animated/moving drawables.

        Args:
            delta_time: Time elapsed in seconds since the last frame.
        """
        pass

    def ensure_entity(self) -> None:
        """Ensure the internal entity is instantiated and registered in SceneManager."""
        pass

    @property
    def position(self) -> Point | None:
        """Return position of the drawable or its associated entity."""
        return None
