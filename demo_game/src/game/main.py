"""Point & Click Adventure Engine — Game Application Entry Point

Initializes the Arcade window and launches the configured starting view (Main Menu or Gameplay).
"""

import logging
from pathlib import Path

import arcade

from pacframework import GameContext, GameEnvironmentBuilder, PACGameConfig, PACGameplayView
from pacframework.presentation.views import MainMenuViewProtocol

# Configure application-wide logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

# Path to the project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


class GameWindow(arcade.Window):
    """Main game window launching the initial Arcade View."""

    def __init__(self, config_path: Path | None = None, *, visible: bool = True) -> None:
        """Initialize the main window with declarative game configuration.

        Args:
            config_path: Optional explicit configuration path.
            visible: Whether the window is visible (set to False for headless tests).
        """
        if config_path:
            config_file = config_path
        else:
            default_yaml = PROJECT_ROOT / "assets" / "config" / "game_config.yaml"
            config_file = (
                default_yaml if default_yaml.is_file() else (PROJECT_ROOT / "assets" / "config" / "game_config.json")
            )
        self.game_config: PACGameConfig = PACGameConfig.from_file(path=config_file, base_dir=PROJECT_ROOT)

        super().__init__(
            width=self.game_config.window_width,
            height=self.game_config.window_height,
            title=self.game_config.screen_title,
            fullscreen=self.game_config.fullscreen,
            visible=visible,
        )
        arcade.set_background_color(color=arcade.color.BLACK)
        logger.info(
            "Initializing GameWindow (%dx%d, title='%s', visible=%s)",
            self.game_config.window_width,
            self.game_config.window_height,
            self.game_config.screen_title,
            visible,
        )
        self.game_context: GameContext = GameEnvironmentBuilder.build_context_default(config=self.game_config)
        self.start_view: arcade.View = GameEnvironmentBuilder.create(config=self.game_config).build_start_view(
            context=self.game_context
        )

    @property
    def gameplay_view(self) -> PACGameplayView | None:
        """Return the active PACGameplayView once gameplay has started, or None while in the menu."""
        if isinstance(self.current_view, PACGameplayView):
            return self.current_view
        if isinstance(self.start_view, PACGameplayView):
            return self.start_view
        return None

    def setup(self) -> None:
        """Initialize and display the configured starting view (main menu or gameplay)."""
        logger.info("Setting up starting view: %s", type(self.start_view).__name__)
        self.show_view(new_view=self.start_view)
        if isinstance(self.start_view, (PACGameplayView, MainMenuViewProtocol)):
            self.start_view.setup()


def main(*, visible: bool = True) -> None:
    """Launch the game.

    Args:
        visible: Whether the game window is rendered visibly on screen.
    """
    logger.info("Starting Point & Click Adventure engine...")
    window = GameWindow(visible=visible)
    window.setup()
    arcade.run()


if __name__ == "__main__":
    main()
