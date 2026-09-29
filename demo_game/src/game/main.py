"""Point & Click Adventure Engine — Game Application Entry Point

Initializes the Arcade window and launches the initial PACGameplayView.
"""

import logging
from pathlib import Path

import arcade

from pacframework import GameEnvironmentBuilder, PACGameConfig, PACGameplayView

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
        self.gameplay_view: PACGameplayView = GameEnvironmentBuilder.build_default(config=self.game_config)

    def setup(self) -> None:
        """Initialize and display starting view."""
        logger.info("Setting up starting scene: %s", self.game_config.starting_scene)
        self.show_view(new_view=self.gameplay_view)
        self.gameplay_view.setup()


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
