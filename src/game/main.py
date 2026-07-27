"""Point & Click Adventure Engine — Game Application Entry Point

Initializes the Arcade window and launches the initial GameplayView.
"""

import arcade

from game.views.gameplay_view import GameplayView
from pacframework.scene.scene_manager import SceneManager
from pacframework.ui.dialog_ui import DialogUI

# Game constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
SCREEN_TITLE = "Point & Click Adventure"
STARTING_SCENE = "room_street"


class GameWindow(arcade.Window):
    """Main game window launching the initial Arcade View."""

    def __init__(self) -> None:
        """Initialize the main window."""
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
        arcade.set_background_color(arcade.color.BLACK)
        self.scene_manager: SceneManager = SceneManager()
        self.dialog_ui: DialogUI = DialogUI()
        self.gameplay_view: GameplayView = GameplayView(self.scene_manager, self.dialog_ui)

    def setup(self) -> None:
        """Initialize starting view."""
        self.gameplay_view.setup(STARTING_SCENE)
        self.show_view(self.gameplay_view)


def main() -> None:
    """Launch the game."""
    window = GameWindow()
    window.setup()
    arcade.run()


if __name__ == "__main__":
    main()
