"""Base abstraction for drawable scenery renderers."""

from pacframework.core.navigation.geometry import Drawable


class BaseDrawableRenderer(Drawable):
    """Base interface for scenery object renderers."""

    def update(self, delta_time: float) -> None:
        """Optional update step for animated/moving drawables."""
        pass
