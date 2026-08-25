"""Point & Click Adventure Engine — Game Application Entry Point

Initializes the Arcade window and launches the initial PACGameplayView.
"""

import logging
from pathlib import Path

import arcade

from pacframework import PACGameConfig, PACGameplayView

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

        assets_path = PROJECT_ROOT / "assets"
        self.game_config = PACGameConfig(
            assets_dir=assets_path,
            scenes_dir=assets_path / "data" / "scenes",
            items_file=assets_path / "data" / "items.json",
            player_spritesheet=assets_path / "sprites" / "player" / "player_sheet.png",
            ink_story_file=assets_path / "story" / "main_story.json",
            i18n_dir=PROJECT_ROOT / "data" / "i18n",
            default_language="en",
            screen_width=SCREEN_WIDTH,
            screen_height=SCREEN_HEIGHT,
            screen_title=SCREEN_TITLE,
            starting_scene=STARTING_SCENE,
            initial_items=["small_key"],
        )
        self.gameplay_view: PACGameplayView = PACGameplayView(self.game_config)

    def update_camera_viewport(self) -> None:
        """Ensure default camera viewport covers full physical framebuffer for DPI scaling."""
        fb_w, fb_h = self.get_framebuffer_size()
        self.default_camera.viewport = arcade.rect.LBWH(0, 0, fb_w, fb_h)

    def on_resize(self, width: int, height: int) -> None:
        """Handle window resize events and forward to active view."""
        super().on_resize(width, height)
        self.update_camera_viewport()
        if self.current_view and hasattr(self.current_view, "on_resize"):
            self.current_view.on_resize(width, height)

    def setup(self) -> None:
        """Initialize starting view."""
        logger.info("Setting up starting scene: %s", self.game_config.starting_scene)
        self.update_camera_viewport()
        self.gameplay_view.setup(self.game_config.starting_scene)
        self.show_view(self.gameplay_view)


def main() -> None:
    """Launch the game."""
    logger.info("Starting Point & Click Adventure engine...")
    window = GameWindow()
    window.setup()
    arcade.run()


if __name__ == "__main__":
    main()
