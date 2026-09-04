"""Base abstraction for scene drawables."""

from pacframework.core.navigation.geometry import Drawable


class BaseDrawable(Drawable):
    """Base interface for scenery object drawables."""

    def update(self, *, delta_time: float) -> None:
        """Optional update step for animated/moving drawables.

        Args:
            delta_time: Time elapsed in seconds since the last frame.
        """
        pass
