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

# Path to the project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


class GameWindow(arcade.Window):
    """Main game window launching the initial Arcade View."""

    def __init__(self, config_path: Path | None = None) -> None:
        """Initialize the main window with declarative game configuration."""
        config_file = config_path or (PROJECT_ROOT / "assets" / "config" / "game_config.json")
        self.game_config: PACGameConfig = PACGameConfig.from_json(config_file, base_dir=PROJECT_ROOT)

        super().__init__(
            self.game_config.window_width,
            self.game_config.window_height,
            self.game_config.screen_title,
            fullscreen=self.game_config.fullscreen,
        )
        arcade.set_background_color(arcade.color.BLACK)
        logger.info(
            "Initializing GameWindow (%dx%d, title='%s')",
            self.game_config.window_width,
            self.game_config.window_height,
            self.game_config.screen_title,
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
