"""Point & Click Framework Package."""

# Central auto-registration of built-in components
import pacframework.core.navigation.controllers.destination
import pacframework.core.navigation.controllers.ellipse
import pacframework.core.navigation.controllers.patrol
import pacframework.core.navigation.controllers.stationary
import pacframework.rendering.drawables.animated_sprite
import pacframework.rendering.drawables.moving_image
import pacframework.rendering.drawables.static_image  # noqa: F401
from pacframework.core.engine import PACGameConfig
from pacframework.presentation.views.gameplay_view import PACGameplayView

__all__ = ["PACGameConfig", "PACGameplayView"]
