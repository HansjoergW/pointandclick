"""Scene Section — Manages scene rendering and interaction within an Arcade View."""

import logging
from collections.abc import Callable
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
        self.on_hotspot_action: Callable[[dict[str, Any], str | None], None] | None = None
        self.get_selected_item: Callable[[], str | None] | None = None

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

    def _get_walkbox_data(self) -> list[list[float]] | None:
        """Extract walkbox polygon from current scene definition."""
        if self.scene_manager.current_scene:
            walkbox_data: Any = self.scene_manager.current_scene.get("walkbox")
            if isinstance(walkbox_data, list):
                return walkbox_data
        return None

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
            logger.info("Clicked hotspot: %s (%s)", hotspot.get("id"), hotspot.get("name"))

            walk_to = hotspot.get("walk_to")
            walkbox = self._get_walkbox_data()
            selected_item = self.get_selected_item() if self.get_selected_item else None

            def execute_action() -> None:
                if self.on_hotspot_action:
                    self.on_hotspot_action(hotspot, selected_item)

            if walk_to and isinstance(walk_to, list) and len(walk_to) == 2 and self.player:
                target = (float(walk_to[0]), float(walk_to[1]))
                self.player.set_destination(target, walkbox, on_arrival=execute_action)
            else:
                execute_action()

        elif self.scene_manager.is_walkable(x, y):
            logger.info("Clicked walkable area at (%s, %s)", x, y)
            if self.player:
                walkbox = self._get_walkbox_data()
                self.player.set_destination((x, y), walkbox)

    def on_key_press(self, symbol: int, modifiers: int) -> None:
        """Handle key press in scene section.

        Args:
            symbol: Key symbol.
            modifiers: Key modifiers.
        """
        if symbol in (arcade.key.F3, arcade.key.D):
            self.scene_manager.debug_mode = not self.scene_manager.debug_mode
