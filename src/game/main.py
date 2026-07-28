"""Point & Click Adventure Engine — Game Application Entry Point

Initializes the Arcade window and launches the initial GameplayView.
"""

import logging

import arcade

from game.views.gameplay_view import GameplayView
from pacframework.scene.scene_manager import SceneManager
from pacframework.ui.dialog_ui import DialogUI

# Configure application-wide logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

# Game constants
SCREEN_WIDTH = 640
SCREEN_HEIGHT = 360
SCREEN_TITLE = "Point & Click Adventure"
STARTING_SCENE = "room_street"


class GameWindow(arcade.Window):
    """Main game window launching the initial Arcade View."""

    def __init__(self) -> None:
        """Initialize the main window."""
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
        arcade.set_background_color(arcade.color.BLACK)
        logger.info("Initializing GameWindow (%dx%d)", SCREEN_WIDTH, SCREEN_HEIGHT)
        self.scene_manager: SceneManager = SceneManager()
        self.dialog_ui: DialogUI = DialogUI()
        self.gameplay_view: GameplayView = GameplayView(self.scene_manager, self.dialog_ui)

    def setup(self) -> None:
        """Initialize starting view."""
        logger.info("Setting up starting scene: %s", STARTING_SCENE)
        self.gameplay_view.setup(STARTING_SCENE)
        self.show_view(self.gameplay_view)


def main() -> None:
    """Launch the game."""
    logger.info("Starting Point & Click Adventure engine...")
    window = GameWindow()
    window.setup()
    arcade.run()


if __name__ == "__main__":
    main()
