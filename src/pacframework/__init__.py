"""Point & Click Framework Package."""

# Central auto-registration of built-in components
import pacframework.core.navigation.controllers.destination as _destination  # ruff: ignore[unused-import]
import pacframework.core.navigation.controllers.ellipse as _ellipse  # ruff: ignore[unused-import]
import pacframework.core.navigation.controllers.patrol as _patrol  # ruff: ignore[unused-import]
import pacframework.core.navigation.controllers.stationary as _stationary  # ruff: ignore[unused-import]
import pacframework.rendering.drawables.animated_sprite as _animated_sprite  # ruff: ignore[unused-import]
import pacframework.rendering.drawables.moving_image as _moving_image  # ruff: ignore[unused-import]
import pacframework.rendering.drawables.static_image as _static_image  # ruff: ignore[unused-import]
from pacframework.builder.environment_builder import GameEnvironmentBuilder
from pacframework.core.context import GameContext
from pacframework.core.engine import MainMenuConfig, PACGameConfig
from pacframework.presentation.views.gameplay_view import PACGameplayView
from pacframework.presentation.views.main_menu_view import PACMainMenuView

__version__ = "0.1.0"

__all__ = [
    "GameContext",
    "GameEnvironmentBuilder",
    "MainMenuConfig",
    "PACGameConfig",
    "PACGameplayView",
    "PACMainMenuView",
    "__version__",
]
