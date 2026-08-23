"""Point & Click Adventure Engine — Game Application Entry Point

Initializes the Arcade window and launches the initial GameplayView.
"""

import logging
from pathlib import Path

import arcade

from game.views.gameplay_view import GameplayView
from pacframework.core.scene.scene_manager import SceneManager
from pacframework.presentation.ui.dialog_ui import DefaultDialogUI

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

# Path to the project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


class GameWindow(arcade.Window):
    """Main game window launching the initial Arcade View."""

    def __init__(self) -> None:
        """Initialize the main window."""
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
        arcade.set_background_color(arcade.color.BLACK)
        logger.info("Initializing GameWindow (%dx%d)", SCREEN_WIDTH, SCREEN_HEIGHT)
        scenes_path = PROJECT_ROOT / "assets" / "data" / "scenes"
        assets_path = PROJECT_ROOT / "assets"
        self.scene_manager: SceneManager = SceneManager(scenes_path, assets_path)
        self.dialog_ui: DefaultDialogUI = DefaultDialogUI()
        self.gameplay_view: GameplayView = GameplayView(self.scene_manager, self.dialog_ui)

    def update_camera_viewport(self) -> None:
        """Ensure default camera viewport covers full physical framebuffer for DPI scaling."""
        fb_w, fb_h = self.get_framebuffer_size()
        self.default_camera.viewport = arcade.rect.LBWH(0, 0, fb_w, fb_h)

    def on_resize(self, width: int, height: int) -> None:
        """Handle window resize events."""
        super().on_resize(width, height)
        self.update_camera_viewport()

    def setup(self) -> None:
        """Initialize starting view."""
        logger.info("Setting up starting scene: %s", STARTING_SCENE)
        self.update_camera_viewport()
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
