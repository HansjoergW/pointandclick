"""Gameplay View — Main gameplay state view in Arcade."""

import contextlib
import logging
from pathlib import Path

import arcade

from pacframework.core.json.models import HotspotModel
from pacframework.core.narrative.ink_runner import InkRunner
from pacframework.core.navigation.geometry import Updatable
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.core.scene.inventory import Inventory
from pacframework.core.scene.scene_manager import SceneManager
from pacframework.core.scene.scene_section import SceneSection
from pacframework.presentation.ui.container import UIContainer
from pacframework.presentation.ui.dialog_ui import DefaultDialogUI
from pacframework.presentation.ui.inventory_ui import DefaultInventoryUI
from pacframework.presentation.ui.menu_ui import DefaultMenuUI
from pacframework.presentation.ui.protocols import (
    DialogUIProtocol,
    InventoryUIProtocol,
    MenuUIProtocol,
)
from pacframework.rendering.animation.lpc import LPCSpriteSheet

logger = logging.getLogger(__name__)

# Determine assets path via SceneManager after it is created
# assets_path will be derived from the SceneManager instance

# Path to the project root (three levels up from src/game/views/)
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent


class GameplayView(arcade.View):
    """Main Arcade View for the active Point & Click gameplay state."""

    def __init__(
        self,
        scene_manager: SceneManager | None = None,
        dialog_ui: DialogUIProtocol | None = None,
        inventory: Inventory | None = None,
        player: PlayerCharacterEntity | None = None,
        ink_runner: InkRunner | None = None,
        menu_ui: MenuUIProtocol | None = None,
        inventory_ui: InventoryUIProtocol | None = None,
        ui: UIContainer | None = None,
    ) -> None:
        """Initialize the GameplayView and register its modular sections.

        Args:
            scene_manager: SceneManager instance.
            dialog_ui: DialogUIProtocol instance.
            inventory: Inventory instance.
            player: PlayerCharacterEntity instance.
            ink_runner: InkRunner instance.
            menu_ui: MenuUIProtocol instance.
            inventory_ui: InventoryUIProtocol instance.
            ui: Optional UIContainer bundling all UI subsystems.
        """
        super().__init__()
        # Determine asset directories
        assets_path = PROJECT_ROOT / "assets"
        scenes_path = assets_path / "data" / "scenes"
        items_file = assets_path / "data" / "items.json"
        sheet_path = assets_path / "sprites" / "player" / "player_sheet.png"

        self.ink_runner: InkRunner = ink_runner or InkRunner()
        self.scene_manager: SceneManager = scene_manager or SceneManager(
            scenes_path, assets_path, condition_evaluator=self.evaluate_condition_variable
        )
        if self.scene_manager.condition_evaluator is None:
            self.scene_manager.condition_evaluator = self.evaluate_condition_variable
        animator = LPCSpriteSheet(sheet_path)
        self.inventory: Inventory = inventory or Inventory(items_file)
        self.player: PlayerCharacterEntity = player or PlayerCharacterEntity(x=160.0, y=90.0, animator=animator)

        # Resolve UI subsystems from UIContainer or individual parameters/defaults
        if ui is not None:
            self.dialog_ui = ui.dialog_ui
            self.inventory_ui = ui.inventory_ui
            self.menu_ui = ui.menu_ui
        else:
            self.dialog_ui = dialog_ui or DefaultDialogUI(box_height=90, margin=10, screen_width=640)
            self.inventory_ui = inventory_ui or DefaultInventoryUI(self.inventory, 45, 110, 640, 360)
            self.menu_ui = menu_ui or DefaultMenuUI(bar_height=35, screen_width=640, screen_height=360)

        # Create SceneSection for 640x360 resolution
        self.scene_section: SceneSection = SceneSection(self.scene_manager, self.player, 640, 360)
        self.scene_section.on_hotspot_action = self.handle_hotspot_action
        self.scene_section.get_selected_item = self.inventory_ui.get_selected_item

        # Initialize CutsceneRunner
        from pacframework.core.narrative.cutscene_runner import CutsceneRunner

        self.cutscene_runner: CutsceneRunner = CutsceneRunner(
            entity_resolver=self.scene_manager,
            dialog_trigger_fn=self.trigger_dialog_or_knot,
            is_dialog_active_fn=lambda: getattr(self.dialog_ui, "active", getattr(self.dialog_ui, "is_active", False)),
        )

        # Register sections with Arcade SectionManager if window context is present
        try:
            self.section_manager: arcade.SectionManager = arcade.SectionManager(self)
            self.section_manager.add_section(self.scene_section)
            if isinstance(self.inventory_ui, arcade.Section):
                self.section_manager.add_section(self.inventory_ui)
            if isinstance(self.menu_ui, arcade.Section):
                self.section_manager.add_section(self.menu_ui)
            if isinstance(self.dialog_ui, arcade.Section):
                self.section_manager.add_section(self.dialog_ui)
        except RuntimeError:
            # Headless test mode fallback (no window context active)
            pass

    def evaluate_condition_variable(self, var_name: str) -> bool:
        """Resolve condition variable against Ink story state or inventory fallback.

        Args:
            var_name: Name of the variable (e.g. 'has_ring', 'door_unlocked').

        Returns:
            Boolean state of the variable.
        """
        # Check ink story variable if available
        if self.ink_runner and self.ink_runner.story:
            with contextlib.suppress(Exception):
                return bool(self.ink_runner.get_variable(var_name))

        # Fallback check against inventory if variable name follows 'has_<item_id>'
        if var_name.startswith("has_") and hasattr(self, "inventory"):
            item_id = var_name[4:]
            return self.inventory.has_item(item_id)

        return False

    def trigger_dialog_or_knot(self, dialog_payload: str, speaker_name: str | None = None) -> None:
        """Helper to trigger dialogue box or Ink knot evaluation."""
        if dialog_payload.startswith("ink:"):
            knot_name = dialog_payload[4:]
            try:
                text_output, events = self.ink_runner.evaluate_knot(knot_name)
                if text_output and text_output.strip():
                    self.dialog_ui.show_dialog(text_output.strip(), speaker=speaker_name)

                for event_name, event_arg in events:
                    logger.info("Processing Ink event: %s(%s)", event_name, event_arg)
                    if event_name == "ADD_ITEM":
                        self.inventory.add_item(event_arg)
                        with contextlib.suppress(Exception):
                            self.ink_runner.set_variable(f"has_{event_arg}", True)
                    elif event_name == "CHANGE_SCENE":
                        self.change_scene(event_arg)
            except Exception as e:
                logger.error("Failed to evaluate knot '%s': %s", knot_name, e)
        else:
            self.dialog_ui.show_dialog(dialog_payload, speaker=speaker_name)

    def change_scene(self, target_scene: str) -> None:
        """Switch active scene and set player spawn position based on exit/entrance point.

        Args:
            target_scene: Target scene ID to load.
        """
        previous_scene = self.scene_manager.current_scene.id if self.scene_manager.current_scene else None

        scene = self.scene_manager.load_scene(target_scene)
        self.player.perspective_scaling = scene.player.perspective_scaling
        self.scene_manager.register_entity("player", self.player)
        self.scene_section._update_scene_assets()

        # Set player spawn position dynamically based on entrances mapping
        spawned = False
        if previous_scene and scene.player.entrances and previous_scene in scene.player.entrances:
            entrance = scene.player.entrances[previous_scene]
            self.player.set_position(float(entrance.position.x), float(entrance.position.y))
            if entrance.direction:
                self.player.current_direction = entrance.direction
            spawned = True

        if not spawned:
            if scene.player.start_point:
                self.player.set_position(float(scene.player.start_point.x), float(scene.player.start_point.y))
            else:
                self.player.set_position(320.0, 90.0)

        # Check for initial cutscene
        if scene and scene.initial_cutscene and scene.initial_cutscene in scene.cutscenes:
            self.cutscene_runner.start_cutscene(scene.initial_cutscene, scene.cutscenes[scene.initial_cutscene])

        logger.info(
            "Changed scene from '%s' to '%s'. Player at: %s",
            previous_scene,
            target_scene,
            self.player.position,
        )

    def setup(self, starting_scene: str = "room_street") -> None:
        """Initialize starting scene state, inventory items, and load Ink story.

        Args:
            starting_scene: Scene ID to load.
        """
        self.change_scene(starting_scene)

        # Add starter small key to inventory for wrong-item test case
        self.inventory.add_item("small_key")

        # Load main Ink story
        story_file = PROJECT_ROOT / "assets" / "story" / "main_story.json"
        if story_file.exists() and not self.ink_runner.story:
            try:
                self.ink_runner.load_story(story_file)
            except Exception as e:
                logger.warning("Could not load Ink story: %s", e)

    def handle_hotspot_action(self, hotspot: HotspotModel, selected_item: str | None = None) -> None:
        """Process and execute actions triggered by clicking a scene hotspot.

        Args:
            hotspot: HotspotModel payload.
            selected_item: Currently selected item ID, or None.
        """
        actions: dict[str, str] = hotspot.actions
        speaker_name: str | None = hotspot.name
        action_payload: str | None = None

        if selected_item:
            use_key = f"use_item_{selected_item}"
            if use_key in actions:
                action_payload = str(actions[use_key])
            else:
                # Fallback response for wrong item usage on hotspot
                self.inventory_ui.clear_selection()
                fallback_msg = (
                    "Dieser Schlüssel passt hier nicht." if "key" in selected_item else "Das bringt hier nichts."
                )
                self.dialog_ui.show_dialog(fallback_msg, speaker=speaker_name)
                return

            self.inventory_ui.clear_selection()

        else:
            # Determine default action priority when no item is selected
            for key in ("talk", "use", "look", "walk"):
                if key in actions:
                    action_payload = str(actions[key])
                    break

            if not action_payload and actions:
                action_payload = str(next(iter(actions.values())))

        if not action_payload:
            return

        logger.info("Executing hotspot action payload: %s", action_payload)

        if action_payload.startswith("cutscene:"):
            cutscene_id = action_payload[9:]
            scene = self.scene_manager.current_scene
            if scene and cutscene_id in scene.cutscenes:
                self.cutscene_runner.start_cutscene(cutscene_id, scene.cutscenes[cutscene_id])
            else:
                logger.warning("Cutscene '%s' referenced by hotspot not found.", cutscene_id)

        elif action_payload.startswith("ink:"):
            self.trigger_dialog_or_knot(action_payload, speaker_name)

        elif action_payload.startswith("change_scene:"):
            target_scene = action_payload[13:]
            self.change_scene(target_scene)
        else:
            # Plain dialogue description
            self.dialog_ui.show_dialog(action_payload, speaker=speaker_name)

    def on_update(self, delta_time: float) -> None:
        """Update game state, player movement, scenery animations and cutscenes.

        Args:
            delta_time: Elapsed frame time in seconds.
        """
        self.player.update(delta_time)
        if hasattr(self, "cutscene_runner"):
            self.cutscene_runner.update(delta_time)

        # Update scenery renderers that have an update method (like MovingCharacterRenderer)
        if hasattr(self, "scene_section") and self.scene_section:
            for _model, renderer in self.scene_section._scenery_renderers:
                if isinstance(renderer, Updatable):
                    renderer.update(delta_time)

    def on_mouse_motion(self, x: float, y: float, dx: float, dy: float) -> None:
        """Toggle top menu bar and bottom inventory bar visibility based on mouse hover coordinates.

        Args:
            x: Current mouse X coordinate.
            y: Current mouse Y coordinate.
            dx: Mouse movement delta X.
            dy: Mouse movement delta Y.
        """
        # Top menu bar hover: show when Y >= 345, hide when Y < 320
        if y >= 345:
            self.menu_ui.enabled = True
        elif y < 320:
            self.menu_ui.enabled = False

        # Bottom inventory bar hover: show when Y <= 15, hide when Y > 45
        # Suppress inventory hover if dialogue box is active
        if not self.dialog_ui.active:
            if y <= 15:
                self.inventory_ui.enabled = True
            elif y > 45:
                self.inventory_ui.enabled = False
        else:
            self.inventory_ui.enabled = False

        # Dispatch event to inventory UI
        if self.inventory_ui.enabled:
            self.inventory_ui.on_mouse_motion(x, y, dx, dy)

    def on_draw(self) -> None:
        """Render the scene and UI overlays."""
        self.clear()
        self.scene_section.on_draw()
        if self.inventory_ui.enabled:
            self.inventory_ui.on_draw()
        if self.menu_ui.enabled:
            self.menu_ui.on_draw()
        if self.dialog_ui.active:
            self.dialog_ui.on_draw()

    def on_mouse_press(self, x: float, y: float, button: int, modifiers: int) -> None:
        """Delegate mouse clicks to active section (modal dialogue, menu, inventory, or scene).

        Args:
            x: Click X coordinate.
            y: Click Y coordinate.
            button: Mouse button identifier.
            modifiers: Active modifier keys.
        """
        # Block inputs during active cutscenes (dialog UI handles its own advances)
        if hasattr(self, "cutscene_runner") and self.cutscene_runner.is_active():
            if self.dialog_ui.active:
                self.dialog_ui.on_mouse_press(x, y, button, modifiers)
            return

        if self.dialog_ui.active:
            self.dialog_ui.on_mouse_press(x, y, button, modifiers)
        elif self.menu_ui.enabled and y >= (360 - self.menu_ui.bar_height):
            self.menu_ui.on_mouse_press(x, y, button, modifiers)
        elif self.inventory_ui.enabled and y <= self.inventory_ui.bar_height:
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
