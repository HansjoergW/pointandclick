"""PACGameplayView — Core gameplay orchestration view in the PAC Framework."""

import contextlib
import logging

import arcade

from pacframework.core.config import PACGameConfig
from pacframework.core.i18n.localization_manager import LocalizationManager
from pacframework.core.json.models import HotspotModel
from pacframework.core.narrative.cutscene_runner import CutsceneRunner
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


class PACGameplayView(arcade.View):
    """Generic, configurable Arcade View orchestrating Point & Click adventure gameplay."""

    def __init__(
        self,
        config: PACGameConfig,
        scene_manager: SceneManager | None = None,
        inventory: Inventory | None = None,
        player: PlayerCharacterEntity | None = None,
        ink_runner: InkRunner | None = None,
        cutscene_runner: CutsceneRunner | None = None,
        loc: LocalizationManager | None = None,
        ui: UIContainer | None = None,
        dialog_ui: DialogUIProtocol | None = None,
        inventory_ui: InventoryUIProtocol | None = None,
        menu_ui: MenuUIProtocol | None = None,
    ) -> None:
        """Initialize the PACGameplayView with configuration and injected or defaulted subsystems.

        Args:
            config: PACGameConfig holding paths, resolutions, and defaults.
            scene_manager: Optional SceneManager instance.
            inventory: Optional Inventory instance.
            player: Optional PlayerCharacterEntity instance.
            ink_runner: Optional InkRunner instance.
            cutscene_runner: Optional CutsceneRunner instance.
            loc: Optional LocalizationManager instance.
            ui: Optional UIContainer bundling UI subsystems.
            dialog_ui: Optional DialogUIProtocol instance.
            inventory_ui: Optional InventoryUIProtocol instance.
            menu_ui: Optional MenuUIProtocol instance.
        """
        try:
            super().__init__()
        except RuntimeError:
            self.window = None  # type: ignore[assignment]
        self.config: PACGameConfig = config

        # Initialize or assign LocalizationManager
        if loc is not None:
            self.loc: LocalizationManager | None = loc
        elif config.i18n_dir is not None:
            self.loc = LocalizationManager(config.i18n_dir, default_language=config.default_language)
        else:
            self.loc = None

        self.ink_runner: InkRunner = ink_runner or InkRunner()
        self.scene_manager: SceneManager = scene_manager or SceneManager(
            config.scenes_dir, config.assets_dir, condition_evaluator=self.evaluate_condition_variable
        )
        if self.scene_manager.condition_evaluator is None:
            self.scene_manager.condition_evaluator = self.evaluate_condition_variable

        self.inventory: Inventory = inventory or Inventory(config.items_file, loc=self.loc)
        if self.inventory.loc is None and self.loc is not None:
            self.inventory.loc = self.loc

        if player is not None:
            self.player = player
        else:
            animator = LPCSpriteSheet(config.player_spritesheet)
            start_x, start_y = config.player_start_position
            self.player = PlayerCharacterEntity(x=start_x, y=start_y, animator=animator)

        # Resolve UI subsystems
        if ui is not None:
            self.dialog_ui = ui.dialog_ui
            self.inventory_ui = ui.inventory_ui
            self.menu_ui = ui.menu_ui
        else:
            self.dialog_ui = dialog_ui or DefaultDialogUI(
                box_height=90, margin=10, screen_width=config.screen_width, loc=self.loc
            )
            self.inventory_ui = inventory_ui or DefaultInventoryUI(
                self.inventory, 45, 110, config.screen_width, config.screen_height, loc=self.loc
            )
            self.menu_ui = menu_ui or DefaultMenuUI(
                bar_height=35, screen_width=config.screen_width, screen_height=config.screen_height, loc=self.loc
            )

        # Create SceneSection with configured resolution
        self.scene_section: SceneSection = SceneSection(
            self.scene_manager, self.player, config.screen_width, config.screen_height
        )
        self.scene_section.on_hotspot_action = self.handle_hotspot_action
        self.scene_section.get_selected_item = self.inventory_ui.get_selected_item

        # Initialize CutsceneRunner
        self.cutscene_runner: CutsceneRunner = cutscene_runner or CutsceneRunner(
            entity_resolver=self.scene_manager,
            dialog_trigger_fn=self.trigger_dialog_or_knot,
            is_dialog_active_fn=lambda: getattr(self.dialog_ui, "active", getattr(self.dialog_ui, "is_active", False)),
        )

        # Register sections with Arcade SectionManager if window context is present (headless safety)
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
            pass

    def evaluate_condition_variable(self, var_name: str) -> bool:
        """Resolve condition variable against Ink story state or inventory fallback.

        Args:
            var_name: Name of the variable (e.g. 'has_ring', 'door_unlocked').

        Returns:
            Boolean state of the variable.
        """
        if self.ink_runner and self.ink_runner.story:
            with contextlib.suppress(Exception):
                return bool(self.ink_runner.get_variable(var_name))

        if var_name.startswith("has_") and hasattr(self, "inventory"):
            item_id = var_name[4:]
            return self.inventory.has_item(item_id)

        return False

    def trigger_dialog_or_knot(self, dialog_payload: str, speaker_name: str | None = None) -> None:
        """Trigger dialogue box or Ink knot evaluation.

        Args:
            dialog_payload: Text or 'ink:<knot_name>' identifier.
            speaker_name: Optional name of the speaker.
        """
        resolved_speaker = self.loc.t(speaker_name, speaker_name) if self.loc and speaker_name else speaker_name
        if dialog_payload.startswith("ink:"):
            knot_name = dialog_payload[4:]
            try:
                text_output, events = self.ink_runner.evaluate_knot(knot_name)
                if text_output and text_output.strip():
                    raw_text = text_output.strip()
                    resolved_text = self.loc.t(raw_text, raw_text) if self.loc else raw_text
                    self.dialog_ui.show_dialog(resolved_text, speaker=resolved_speaker)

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
            resolved_text = self.loc.t(dialog_payload, dialog_payload) if self.loc else dialog_payload
            self.dialog_ui.show_dialog(resolved_text, speaker=resolved_speaker)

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
                default_x, default_y = self.config.player_start_position
                self.player.set_position(default_x, default_y)

        # Check for initial cutscene
        if scene and scene.initial_cutscene and scene.initial_cutscene in scene.cutscenes:
            self.cutscene_runner.start_cutscene(scene.initial_cutscene, scene.cutscenes[scene.initial_cutscene])

        logger.info(
            "Changed scene from '%s' to '%s'. Player at: %s",
            previous_scene,
            target_scene,
            self.player.position,
        )

    def setup(self, starting_scene: str | None = None) -> None:
        """Initialize starting scene state, initial inventory items, and load Ink story.

        Args:
            starting_scene: Optional scene ID to load (defaults to config.starting_scene).
        """
        scene_to_load = starting_scene or self.config.starting_scene
        self.change_scene(scene_to_load)

        # Populate initial inventory items from configuration
        for item_id in self.config.initial_items:
            self.inventory.add_item(item_id)

        # Load main Ink story from config if specified and not already loaded
        if self.config.ink_story_file and self.config.ink_story_file.exists() and not self.ink_runner.story:
            try:
                self.ink_runner.load_story(self.config.ink_story_file)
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
                # Unmatched item usage: trigger configured fallback payload
                self.inventory_ui.clear_selection()
                self.trigger_dialog_or_knot(self.config.fallback_use_item_payload, speaker_name)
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
            self.dialog_ui.show_dialog(action_payload, speaker=speaker_name)

    def on_update(self, delta_time: float) -> None:
        """Update game state, player movement, scenery animations and cutscenes.

        Args:
            delta_time: Elapsed frame time in seconds.
        """
        self.player.update(delta_time)
        if hasattr(self, "cutscene_runner"):
            self.cutscene_runner.update(delta_time)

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
        menu_height = getattr(self.menu_ui, "bar_height", 35)
        top_trigger_y = self.config.screen_height - (menu_height // 2)
        top_hide_y = self.config.screen_height - menu_height - 5

        inv_height = getattr(self.inventory_ui, "bar_height", 45)
        bot_trigger_y = inv_height // 3
        bot_hide_y = inv_height

        if y >= top_trigger_y:
            self.menu_ui.enabled = True
        elif y < top_hide_y:
            self.menu_ui.enabled = False

        if not self.dialog_ui.active:
            if y <= bot_trigger_y:
                self.inventory_ui.enabled = True
            elif y > bot_hide_y:
                self.inventory_ui.enabled = False
        else:
            self.inventory_ui.enabled = False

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
        if hasattr(self, "cutscene_runner") and self.cutscene_runner.is_active():
            if self.dialog_ui.active:
                self.dialog_ui.on_mouse_press(x, y, button, modifiers)
            return

        menu_bar_height = getattr(self.menu_ui, "bar_height", 35)
        inv_bar_height = getattr(self.inventory_ui, "bar_height", 45)

        if self.dialog_ui.active:
            self.dialog_ui.on_mouse_press(x, y, button, modifiers)
        elif self.menu_ui.enabled and y >= (self.config.screen_height - menu_bar_height):
            self.menu_ui.on_mouse_press(x, y, button, modifiers)
        elif self.inventory_ui.enabled and y <= inv_bar_height:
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
