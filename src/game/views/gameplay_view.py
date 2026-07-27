"""Gameplay View — Main gameplay state view in Arcade."""

import logging

import arcade

from pacframework.scene.scene_manager import SceneManager
from pacframework.scene.scene_section import SceneSection
from pacframework.ui.dialog_ui import DialogUI

logger = logging.getLogger(__name__)


class GameplayView(arcade.View):
    """Main Arcade View for the active Point & Click gameplay state."""

    def __init__(self, scene_manager: SceneManager | None = None, dialog_ui: DialogUI | None = None) -> None:
        """Initialize the GameplayView and register its modular sections.

        Args:
            scene_manager: SceneManager instance.
            dialog_ui: DialogUI instance.
        """
        super().__init__()
        self.scene_manager: SceneManager = scene_manager or SceneManager()
        self.dialog_ui: DialogUI = dialog_ui or DialogUI()

        # Create SceneSection
        self.scene_section: SceneSection = SceneSection(self.scene_manager, 800, 600)

        # Register sections with Arcade SectionManager if window context is present
        try:
            self.section_manager: arcade.SectionManager = arcade.SectionManager(self)
            self.section_manager.add_section(self.scene_section)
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

    def on_key_press(self, symbol: int, modifiers: int) -> None:
        """Global key handling for the GameplayView.

        Args:
            symbol: Key symbol.
            modifiers: Key modifiers.
        """
        if symbol == arcade.key.ESCAPE and self.window:
            self.window.close()
