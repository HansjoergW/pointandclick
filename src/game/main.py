"""Point & Click Adventure Engine — Game Application Entry Point

Initializes the Arcade window, loads the starting scene,
and runs the game loop using the Point & Click Framework.
"""

import arcade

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

    def setup(self) -> None:
        """Initialize the game state."""
        # TODO: Initialize SceneManager from pacframework.scene.scene_manager
        # TODO: Initialize Inventory from pacframework.scene.inventory
        # TODO: Initialize InkRunner from pacframework.narrative.ink_runner

    def on_draw(self) -> None:
        """Render the screen."""
        self.clear()
        # TODO: Draw current scene (background, hotspots, player, foreground)

    def on_mouse_press(self, x: int, y: int, button: int, modifiers: int) -> None:
        """Handle mouse click — walk to position or interact with hotspot."""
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


def main() -> None:
    """Launch the game."""
    window = GameWindow()
    window.setup()
    arcade.run()


if __name__ == "__main__":
    main()
