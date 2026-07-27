"""Point & Click Adventure Engine — Game Application Entry Point

Initializes the Arcade window, loads the starting scene,
and runs the game loop using the Point & Click Framework.
"""

import arcade

from pacframework.scene.scene_manager import SceneManager
from pacframework.ui.dialog_ui import DialogUI

# Game constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
SCREEN_TITLE = "Point & Click Adventure"
STARTING_SCENE = "room_street"


class GameWindow(arcade.Window):
    """Main game window."""

    def __init__(self) -> None:
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
        arcade.set_background_color(arcade.color.BLACK)
        self.scene_manager: SceneManager = SceneManager()
        self.dialog_ui: DialogUI = DialogUI()

    def setup(self) -> None:
        """Initialize the game state."""
        self.scene_manager.load_scene(STARTING_SCENE)
        # TODO: Initialize Inventory from pacframework.scene.inventory
        # TODO: Initialize InkRunner from pacframework.narrative.ink_runner

    def on_draw(self) -> None:
        """Render the screen."""
        self.clear()
        self.scene_manager.draw_background(SCREEN_WIDTH, SCREEN_HEIGHT)
        # TODO: Draw player character
        self.scene_manager.draw_foreground(SCREEN_WIDTH, SCREEN_HEIGHT)
        self.scene_manager.draw_debug()
        self.dialog_ui.draw(SCREEN_WIDTH, SCREEN_HEIGHT)

    def on_mouse_press(self, x: int, y: int, button: int, modifiers: int) -> None:
        """Handle mouse click — walk to position or interact with hotspot."""
        if self.dialog_ui.active:
            self.dialog_ui.handle_click(float(x), float(y), SCREEN_WIDTH)
            return

        # TODO: Check hotspot hit -> trigger action
        # TODO: Otherwise -> pathfind and walk player to (x, y)

    def on_update(self, delta_time: float) -> None:
        """Update game state each frame."""
        # TODO: Update player movement
        # TODO: Update animations

    def on_key_press(self, symbol: int, modifiers: int) -> None:
        """Handle keyboard input."""
        if symbol == arcade.key.ESCAPE:
            self.close()
        elif symbol in (arcade.key.SPACE, arcade.key.ENTER):
            if self.dialog_ui.active:
                self.dialog_ui.advance()
        elif symbol in (arcade.key.F3, arcade.key.D):
            self.scene_manager.debug_mode = not self.scene_manager.debug_mode


def main() -> None:
    """Launch the game."""
    window = GameWindow()
    window.setup()
    arcade.run()


if __name__ == "__main__":
    main()
