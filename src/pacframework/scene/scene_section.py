"""Scene Section — Manages scene rendering and interaction within an Arcade View."""

import logging
from collections.abc import Callable

import arcade

from pacframework.navigation.character import PlayerCharacter
from pacframework.navigation.geometry import Drawable, Point, Polygon
from pacframework.scene.models import HotspotModel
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
        self.on_hotspot_action: Callable[[HotspotModel, str | None], None] | None = None
        self.get_selected_item: Callable[[], str | None] | None = None

    def on_draw(self) -> None:
        """Render background, player character, scenery drawings, foreground, and debug layers."""
        width_int = int(self.width)
        height_int = int(self.height)

        # 1. Background layer
        self.scene_manager.draw_background(width_int, height_int)

        # 2. Gather drawables (player + scene scenery drawings)
        drawables: list[Drawable] = []
        if self.player:
            drawables.append(self.player)

        if self.scene_manager.current_scene:
            drawables.extend(self.scene_manager.current_scene.scenery.drawings)

        # 3. Sort drawables by ground pivot (highest Y value = background first, drawn first)
        drawables.sort(key=lambda d: d.get_ground_pivot(), reverse=True)

        # 4. Draw all objects in order
        for drawable in drawables:
            drawable.draw()

        # 3. Foreground layer
        self.scene_manager.draw_foreground(width_int, height_int)

        # 4. Debug outlines (F3/D mode)
        self.scene_manager.draw_debug()

    def _get_walkbox_data(self) -> Polygon | None:
        """Extract walkbox polygon from current scene definition."""
        if self.scene_manager.current_scene:
            return self.scene_manager.current_scene.player.walkbox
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
            logger.info("Clicked hotspot: %s (%s)", hotspot.id, hotspot.name)

            walk_to = hotspot.walk_to
            walkbox = self._get_walkbox_data()
            selected_item = self.get_selected_item() if self.get_selected_item else None

            def execute_action() -> None:
                if self.on_hotspot_action:
                    self.on_hotspot_action(hotspot, selected_item)

            if walk_to:
                self.player.set_destination(
                    walk_to, walkbox, on_arrival=execute_action
                ) if self.player else execute_action()
            else:
                execute_action()

        elif self.scene_manager.is_walkable(x, y):
            logger.info("Clicked walkable area at (%s, %s)", x, y)
            if self.player:
                walkbox = self._get_walkbox_data()
                self.player.set_destination(Point(x=int(x), y=int(y)), walkbox)

    def on_key_press(self, symbol: int, modifiers: int) -> None:
        """Handle key press in scene section.

        Args:
            symbol: Key symbol.
            modifiers: Key modifiers.
        """
        if symbol in (arcade.key.F3, arcade.key.D):
            self.scene_manager.debug_mode = not self.scene_manager.debug_mode
