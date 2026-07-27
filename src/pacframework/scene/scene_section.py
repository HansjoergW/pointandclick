"""Scene Section — Manages scene rendering and interaction within an Arcade View."""

import logging
from typing import Any

import arcade

from pacframework.navigation.character import PlayerCharacter
from pacframework.scene.scene_manager import SceneManager

logger = logging.getLogger(__name__)


class SceneSection(arcade.Section):
    """Arcade Section handling scene layer rendering, player updates, walkbox debug, and hotspot clicks."""

    def __init__(
        self,
        scene_manager: SceneManager,
        player: PlayerCharacter | None = None,
        width: int = 800,
        height: int = 600,
    ) -> None:
        """Initialize SceneSection.

        Args:
            scene_manager: SceneManager instance.
            player: PlayerCharacter instance.
            width: Viewport width.
            height: Viewport height.
        """
        try:
            super().__init__(left=0, bottom=0, width=width, height=height)
        except RuntimeError:
            self._left = 0
            self._bottom = 0
            self._width = width
            self._height = height
            self._modal = False
            self._enabled = True

        self.scene_manager: SceneManager = scene_manager
        self.player: PlayerCharacter | None = player

    def on_draw(self) -> None:
        """Render background, player character, foreground, and debug layers."""
        width_int = int(self.width)
        height_int = int(self.height)

        # 1. Background layer
        self.scene_manager.draw_background(width_int, height_int)

        # 2. Player character (Z-ordered between background and foreground)
        if self.player:
            self.player.draw()

        # 3. Foreground layer
        self.scene_manager.draw_foreground(width_int, height_int)

        # 4. Debug outlines (F3/D mode)
        self.scene_manager.draw_debug()

    def on_mouse_press(self, x: float, y: float, button: int, modifiers: int) -> None:
        """Handle mouse click in scene section.

        Args:
            x: Click X coordinate.
            y: Click Y coordinate.
            button: Mouse button identifier.
            modifiers: Active modifier keys.
        """
        hotspot = self.scene_manager.get_hotspot_at(x, y)
        if hotspot:
            logger.info("Clicked hotspot: %s", hotspot.get("id"))
            # TODO: Dispatch hotspot action
        elif self.scene_manager.is_walkable(x, y):
            logger.info("Clicked walkable area at (%s, %s)", x, y)
            if self.player:
                walkbox: list[list[float]] | None = None
                if self.scene_manager.current_scene:
                    walkbox_data: Any = self.scene_manager.current_scene.get("walkbox")
                    if isinstance(walkbox_data, list):
                        walkbox = walkbox_data
                self.player.set_destination((x, y), walkbox)

    def on_key_press(self, symbol: int, modifiers: int) -> None:
        """Handle key press in scene section.

        Args:
            symbol: Key symbol.
            modifiers: Key modifiers.
        """
        if symbol in (arcade.key.F3, arcade.key.D):
            self.scene_manager.debug_mode = not self.scene_manager.debug_mode
