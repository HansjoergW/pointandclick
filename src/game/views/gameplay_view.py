"""Gameplay View — Main gameplay state view in Arcade."""

import logging

import arcade

from pacframework.navigation.character import PlayerCharacter
from pacframework.scene.inventory import Inventory
from pacframework.scene.scene_manager import SceneManager
from pacframework.scene.scene_section import SceneSection
from pacframework.ui.dialog_ui import DialogUI
from pacframework.ui.inventory_ui import InventoryUI

logger = logging.getLogger(__name__)


class GameplayView(arcade.View):
    """Main Arcade View for the active Point & Click gameplay state."""

    def __init__(
        self,
        scene_manager: SceneManager | None = None,
        dialog_ui: DialogUI | None = None,
        inventory: Inventory | None = None,
        player: PlayerCharacter | None = None,
    ) -> None:
        """Initialize the GameplayView and register its modular sections.

        Args:
            scene_manager: SceneManager instance.
            dialog_ui: DialogUI instance.
            inventory: Inventory instance.
            player: PlayerCharacter instance.
        """
        super().__init__()
        self.scene_manager: SceneManager = scene_manager or SceneManager()
        self.dialog_ui: DialogUI = dialog_ui or DialogUI()
        self.inventory: Inventory = inventory or Inventory()
        self.player: PlayerCharacter = player or PlayerCharacter(x=200.0, y=150.0)

        # Create InventoryUI & SceneSection
        self.inventory_ui: InventoryUI = InventoryUI(self.inventory, 55, 140, 800, 600)
        self.scene_section: SceneSection = SceneSection(self.scene_manager, self.player, 800, 600)

        # Register sections with Arcade SectionManager if window context is present
        try:
            self.section_manager: arcade.SectionManager = arcade.SectionManager(self)
            self.section_manager.add_section(self.scene_section)
            self.section_manager.add_section(self.inventory_ui)
            self.section_manager.add_section(self.dialog_ui)
        except RuntimeError:
            # Headless test mode fallback (no window context active)
            pass

    def setup(self, starting_scene: str = "room_street") -> None:
        """Initialize starting scene state.

        Args:
            starting_scene: Scene ID to load.
        """
        self.scene_manager.load_scene(starting_scene)
        # Add starter key item to inventory for testing/demonstration
        self.inventory.add_item("key")

    def on_update(self, delta_time: float) -> None:
        """Update game state and player movement.

        Args:
            delta_time: Elapsed frame time in seconds.
        """
        self.player.update(delta_time)

    def on_draw(self) -> None:
        """Render the scene and UI overlays."""
        self.clear()
        self.scene_section.on_draw()
        self.inventory_ui.on_draw()
        if self.dialog_ui.active:
            self.dialog_ui.on_draw()

    def on_mouse_press(self, x: float, y: float, button: int, modifiers: int) -> None:
        """Delegate mouse clicks to active section (modal dialogue, inventory, or scene).

        Args:
            x: Click X coordinate.
            y: Click Y coordinate.
            button: Mouse button identifier.
            modifiers: Active modifier keys.
        """
        if self.dialog_ui.active:
            self.dialog_ui.on_mouse_press(x, y, button, modifiers)
        elif y >= (600 - self.inventory_ui.bar_height):
            self.inventory_ui.on_mouse_press(x, y, button, modifiers)
        else:
            self.scene_section.on_mouse_press(x, y, button, modifiers)

    def on_key_press(self, symbol: int, modifiers: int) -> None:
        """Global key handling and section event delegation.

        Args:
            symbol: Key symbol.
            modifiers: Key modifiers.
        """
        if symbol == arcade.key.ESCAPE and self.window:
            self.window.close()
        elif self.dialog_ui.active:
            self.dialog_ui.on_key_press(symbol, modifiers)
        else:
            self.scene_section.on_key_press(symbol, modifiers)
