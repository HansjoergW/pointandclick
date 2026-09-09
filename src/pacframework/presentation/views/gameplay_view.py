"""PACGameplayView — Core gameplay orchestration view in the PAC Framework."""

import contextlib
import logging
from pathlib import Path
from typing import Any

import arcade

from pacframework.core.audio import AudioManager
from pacframework.core.audio.models import AudioBus
from pacframework.core.engine import PACGameConfig
from pacframework.core.i18n.localization_manager import LocalizationManager
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.inventory import InventoryManager
from pacframework.core.narrative.cutscene_runner import CutsceneRunner
from pacframework.core.narrative.ink_runner import InkRunner
from pacframework.core.navigation.geometry import Dimension, Point, Updatable
from pacframework.core.registries.hotspot_action import (
    HotspotActionRegistry,
)
from pacframework.core.registries.hotspot_action import (
    hotspot_action_registry as hotspot_action_registry_singleton,
)
from pacframework.core.registries.ink_event import (
    InkEventRegistry,
)
from pacframework.core.registries.ink_event import (
    ink_event_registry as ink_event_registry_singleton,
)
from pacframework.core.registries.input import (
    InputActionRegistry,
)
from pacframework.core.registries.input import (
    input_action_registry as input_action_registry_singleton,
)
from pacframework.core.savegame import SaveGameManager
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.core.scene.scene_manager import SceneManager
from pacframework.presentation.camera_controller import CameraController
from pacframework.presentation.commands.base import CommandContext
from pacframework.presentation.commands.dispatcher import CommandDispatcher
from pacframework.presentation.commands.gameplay_control_commands import (
    TogglePauseCommand,
)
from pacframework.presentation.commands.save_load_commands import (
    OpenLoadDialogCommand,
    OpenSaveDialogCommand,
)
from pacframework.presentation.coordinators.audio_coordinator import GameplayAudioCoordinator
from pacframework.presentation.coordinators.interaction_coordinator import InteractionCoordinator
from pacframework.presentation.coordinators.save_load_coordinator import SaveLoadCoordinator
from pacframework.presentation.coordinators.scene_coordinator import SceneTransitionCoordinator
from pacframework.presentation.ui.container import UIContainer
from pacframework.presentation.ui.dialog_ui import DefaultDialogUI
from pacframework.presentation.ui.inventory_ui import DefaultInventoryUI
from pacframework.presentation.ui.manager import PriorityUIManager
from pacframework.presentation.ui.menu_ui import DefaultMenuUI
from pacframework.presentation.ui.pause_dialog import PauseModalUI
from pacframework.presentation.ui.protocols import (
    DialogUIProtocol,
    InventoryUIProtocol,
    MenuUIProtocol,
)
from pacframework.presentation.ui.save_load_dialog import SaveLoadModalUI
from pacframework.presentation.ui.scene_section import SceneSection
from pacframework.presentation.viewport import ViewportManager
from pacframework.rendering.animation.lpc import LPCSpriteSheet

logger = logging.getLogger(__name__)


class PACGameplayView(arcade.View):
    """Generic, configurable Arcade View orchestrating Point & Click adventure gameplay."""

    def __init__(
        self,
        *,
        config: PACGameConfig,
        scene_manager: SceneManager | None = None,
        inventory: InventoryManager | None = None,
        player: PlayerCharacterEntity | None = None,
        ink_runner: InkRunner | None = None,
        cutscene_runner: CutsceneRunner | None = None,
        loc: LocalizationManager | None = None,
        save_manager: SaveGameManager | None = None,
        audio_manager: AudioManager | None = None,
        ui: UIContainer | None = None,
        ui_manager: PriorityUIManager | None = None,
        dialog_ui: DialogUIProtocol | None = None,
        inventory_ui: InventoryUIProtocol | None = None,
        menu_ui: MenuUIProtocol | None = None,
        ink_event_registry: InkEventRegistry | None = None,
        hotspot_action_registry: HotspotActionRegistry | None = None,
        input_action_registry: InputActionRegistry | None = None,
    ) -> None:
        """Initialize the PACGameplayView with configuration and injected or defaulted subsystems."""
        try:
            super().__init__()
        except RuntimeError:
            self.window = None  # type: ignore[assignment]
        self.config: PACGameConfig = config

        self.ui_manager = ui_manager or PriorityUIManager()

        self.loc = self._init_localization(config=config, loc=loc)
        self.ink_runner = ink_runner or InkRunner()
        self.scene_manager = self._init_scene_manager(config=config, scene_manager=scene_manager)
        self.inventory = self._init_inventory(config=config, inventory=inventory)
        self.player = self._init_player(config=config, player=player)
        self.save_manager = save_manager or SaveGameManager(save_dir=config.save_directory, max_slots=config.max_slots)
        self.ink_event_registry = ink_event_registry or ink_event_registry_singleton
        self.hotspot_action_registry = hotspot_action_registry or hotspot_action_registry_singleton
        self.input_action_registry = input_action_registry or input_action_registry_singleton
        if hasattr(config, "controls") and config.controls and config.controls.keybindings:
            self.input_action_registry.apply_config(keybindings=config.controls.keybindings)
        self.audio = audio_manager or AudioManager(
            master_volume=config.audio.master_volume,
            music_volume=config.audio.music_volume,
            ambience_volume=config.audio.ambience_volume,
            sfx_volume=config.audio.sfx_volume,
            ui_volume=config.audio.ui_volume,
            voice_volume=config.audio.voice_volume,
            muted=config.audio.mute,
        )
        self.playtime_seconds: float = 0.0

        # Initialize focused presentation coordinators
        self.scene_coordinator = SceneTransitionCoordinator(view=self)
        self.audio_coordinator = GameplayAudioCoordinator(view=self)
        self.save_load_coordinator = SaveLoadCoordinator(view=self)
        self.interaction_coordinator = InteractionCoordinator(view=self)

        # Initialize presentation command infrastructure
        self.command_context = CommandContext(
            view=self,
            scene_coordinator=self.scene_coordinator,
            audio_coordinator=self.audio_coordinator,
            save_load_coordinator=self.save_load_coordinator,
            interaction_coordinator=self.interaction_coordinator,
        )
        self.command_dispatcher = CommandDispatcher(context=self.command_context)

        self._init_ui_subsystems(config=config, ui=ui, dialog_ui=dialog_ui, inventory_ui=inventory_ui, menu_ui=menu_ui)
        self._init_viewports_and_cameras(config=config, cutscene_runner=cutscene_runner)

    def _init_localization(
        self,
        *,
        config: PACGameConfig,
        loc: LocalizationManager | None,
    ) -> LocalizationManager | None:
        if loc is not None:
            return loc
        if config.i18n_dir is not None:
            return LocalizationManager(i18n_dir=config.i18n_dir, default_language=config.default_language)
        return None

    def _init_scene_manager(
        self,
        *,
        config: PACGameConfig,
        scene_manager: SceneManager | None,
    ) -> SceneManager:
        mgr = scene_manager or SceneManager(
            scenes_path=config.scenes_dir,
            assets_path=config.assets_dir,
            condition_evaluator=lambda var_name: self.evaluate_condition_variable(var_name=var_name),
        )
        if mgr.condition_evaluator is None:
            mgr.condition_evaluator = lambda var_name: self.evaluate_condition_variable(var_name=var_name)
        return mgr

    def _init_inventory(
        self,
        *,
        config: PACGameConfig,
        inventory: InventoryManager | None,
    ) -> InventoryManager:
        inv = inventory or InventoryManager(items_file=config.items_file, loc=self.loc)
        if inv.loc is None and self.loc is not None:
            inv.loc = self.loc
        return inv

    def _init_player(
        self,
        *,
        config: PACGameConfig,
        player: PlayerCharacterEntity | None,
    ) -> PlayerCharacterEntity:
        if player is not None:
            return player
        animator = LPCSpriteSheet(sheet_path=config.player_spritesheet)
        start_x, start_y = config.player_start_position
        return PlayerCharacterEntity(position=Point(x=start_x, y=start_y), animator=animator)

    def _init_ui_subsystems(
        self,
        *,
        config: PACGameConfig,
        ui: UIContainer | None,
        dialog_ui: DialogUIProtocol | None,
        inventory_ui: InventoryUIProtocol | None,
        menu_ui: MenuUIProtocol | None,
    ) -> None:
        def _handle_dialog_save(slot_id: str) -> None:
            self.save_game(slot_id=slot_id)

        def _handle_dialog_close() -> None:
            if self.ui_manager.has_active_modal():
                self.ui_manager.pop_modal()

        self.save_load_dialog = SaveLoadModalUI(
            save_manager=self.save_manager,
            screen_width=config.virtual_width,
            screen_height=config.virtual_height,
            loc=self.loc,
            on_save_slot=_handle_dialog_save,
            on_load_slot=lambda slot_id: self.load_game(slot_id=slot_id),
            on_close=_handle_dialog_close,
        )

        def _handle_pause_close() -> None:
            if hasattr(self, "audio") and self.audio:
                self.audio.set_channel_muted(bus=AudioBus.MASTER, muted=False)
            _handle_dialog_close()

        self.pause_dialog = PauseModalUI(
            screen_width=config.virtual_width,
            screen_height=config.virtual_height,
            loc=self.loc,
            on_close=_handle_pause_close,
        )

        if ui is not None:
            self.dialog_ui = ui.dialog_ui
            self.inventory_ui = ui.inventory_ui
            self.menu_ui = ui.menu_ui
        else:
            self.dialog_ui = dialog_ui or DefaultDialogUI(
                box_height=90, margin=10, screen_width=config.virtual_width, loc=self.loc
            )
            self.inventory_ui = inventory_ui or DefaultInventoryUI(
                inventory=self.inventory,
                bar_height=45,
                slot_width=110,
                screen_size=(config.virtual_width, config.virtual_height),
                loc=self.loc,
            )
            self.menu_ui = menu_ui or DefaultMenuUI(
                bar_height=35,
                screen_width=config.virtual_width,
                screen_height=config.virtual_height,
                loc=self.loc,
                on_save=lambda: self.command_dispatcher.dispatch(command=OpenSaveDialogCommand()),
                on_load=lambda: self.command_dispatcher.dispatch(command=OpenLoadDialogCommand()),
                on_pause=lambda: self.command_dispatcher.dispatch(command=TogglePauseCommand()),
                on_action_sound=lambda: (
                    self.audio.play_ui(file_path=self._resolve_audio_path(path_str=self.config.audio.ui_click_sound))
                    if hasattr(self, "audio") and self.audio and self.config.audio.ui_click_sound
                    else None
                ),
            )

        # Register UI elements with PriorityUIManager
        self.ui_manager.register_element(element=self.inventory_ui)
        self.ui_manager.register_element(element=self.menu_ui)
        self.ui_manager.register_element(element=self.dialog_ui)
        self.ui_manager.register_element(element=self.save_load_dialog)
        self.ui_manager.register_element(element=self.pause_dialog)

    def _init_viewports_and_cameras(
        self,
        *,
        config: PACGameConfig,
        cutscene_runner: CutsceneRunner | None,
    ) -> None:
        self.virtual_width = config.virtual_width
        self.virtual_height = config.virtual_height
        self.viewport_rect = ViewportManager.compute_letterbox_viewport(
            window_width=config.window_width,
            window_height=config.window_height,
            virtual_width=self.virtual_width,
            virtual_height=self.virtual_height,
        )

        self.camera_controller = CameraController(
            viewport_size=Dimension(width=self.virtual_width, height=self.virtual_height),
            world_size=Dimension(width=self.virtual_width, height=self.virtual_height),
            lerp_speed=5.0,
            deadzone=Dimension(width=160.0, height=80.0),
            pixel_snap=True,
        )
        self.camera_controller.set_target(target=self.player)

        self.world_camera = None
        self.gui_camera = None
        self._setup_cameras()

        self.scene_section = SceneSection(
            scene_manager=self.scene_manager,
            player=self.player,
            width=self.virtual_width,
            height=self.virtual_height,
            camera_controller=self.camera_controller,
        )
        self.scene_section.on_hotspot_action = lambda hotspot, item=None: self.handle_hotspot_action(
            hotspot=hotspot, selected_item=item
        )
        self.scene_section.get_selected_item = self.inventory_ui.get_selected_item

        self.cutscene_runner = cutscene_runner or CutsceneRunner(
            entity_resolver=self.scene_manager,
            camera_resolver=self.camera_controller,
            dialog_trigger_fn=lambda *, dialog_payload, speaker_name=None: self.trigger_dialog_or_knot(
                dialog_payload=dialog_payload, speaker_name=speaker_name
            ),
            is_dialog_active_fn=lambda: getattr(self.dialog_ui, "active", getattr(self.dialog_ui, "is_active", False)),
        )
        self._register_sections_headless_safe()

    def _register_sections_headless_safe(self) -> None:
        try:
            self.section_manager = arcade.SectionManager(self)
            self.section_manager.add_section(self.scene_section)
            if isinstance(self.inventory_ui, arcade.Section):
                self.section_manager.add_section(self.inventory_ui)
            if isinstance(self.menu_ui, arcade.Section):
                self.section_manager.add_section(self.menu_ui)
            if isinstance(self.dialog_ui, arcade.Section):
                self.section_manager.add_section(self.dialog_ui)
            if isinstance(self.save_load_dialog, arcade.Section):
                self.section_manager.add_section(self.save_load_dialog)
        except RuntimeError:
            pass

    def _setup_cameras(self) -> None:
        """Initialize or update world_camera and gui_camera viewports."""
        try:
            if self.window is not None:
                win_w, win_h = self.window.width, self.window.height
                self.viewport_rect = ViewportManager.compute_letterbox_viewport(
                    window_width=win_w,
                    window_height=win_h,
                    virtual_width=self.virtual_width,
                    virtual_height=self.virtual_height,
                )
                left = self.viewport_rect.x
                right = self.viewport_rect.x + self.viewport_rect.width
                bottom = self.viewport_rect.y
                top = self.viewport_rect.y + self.viewport_rect.height
                vp_lrbt = arcade.types.LRBT(left, right, bottom, top)

                self.world_camera = arcade.camera.Camera2D(
                    viewport=vp_lrbt,
                    position=(self.virtual_width / 2.0, self.virtual_height / 2.0),
                    zoom=self.viewport_rect.scale,
                )
                self.gui_camera = arcade.camera.Camera2D(
                    viewport=vp_lrbt,
                    position=(self.virtual_width / 2.0, self.virtual_height / 2.0),
                    zoom=self.viewport_rect.scale,
                )
        except Exception:
            self.world_camera = None
            self.gui_camera = None

    def evaluate_condition_variable(self, *, var_name: str) -> bool:
        """Resolve condition variable against Ink story state or inventory fallback.

        Args:
            var_name: Name of the variable (e.g. 'has_ring', 'door_unlocked').

        Returns:
            Boolean state of the variable.
        """
        if self.ink_runner and self.ink_runner.story:
            with contextlib.suppress(Exception):
                return bool(self.ink_runner.get_variable(var_name=var_name))

        if var_name.startswith("has_") and hasattr(self, "inventory"):
            item_id = var_name[4:]
            return self.inventory.has_item(item_id=item_id)

        return False

    def _resolve_audio_path(self, *, path_str: str) -> Path:
        p = Path(path_str)
        if p.is_absolute():
            return p
        root_name = self.config.assets_dir.name
        if p.parts and p.parts[0] == root_name:
            candidate = self.config.assets_dir.parent / p
            if candidate.exists():
                return candidate
        return self.config.assets_dir / p

    def _handle_ink_event(self, *, event_name: str, event_arg: str) -> None:
        """Dispatch Ink event to registered event handlers."""
        registry = getattr(self, "ink_event_registry", None) or ink_event_registry_singleton
        registry.dispatch(event_name=event_name, event_arg=event_arg, context=self)

    def _evaluate_ink_dialog(self, *, knot_name: str, speaker_name: str | None) -> None:
        try:
            text_output, events = self.ink_runner.evaluate_knot(knot_name=knot_name)
            immediate_events: list[tuple[str, str]] = []
            deferred_events: list[tuple[str, str]] = []

            for event_name, event_arg in events:
                if event_name == "CHANGE_SCENE":
                    deferred_events.append((event_name, event_arg))
                else:
                    immediate_events.append((event_name, event_arg))

            # Process immediate events (audio, item additions, etc.)
            for event_name, event_arg in immediate_events:
                self._handle_ink_event(event_name=event_name, event_arg=event_arg)

            if text_output and text_output.strip():
                raw_text = text_output.strip()
                resolved_text = self.loc.t(key=raw_text, default=raw_text) if self.loc else raw_text

                def _on_dialog_advance() -> None:
                    for d_event_name, d_event_arg in deferred_events:
                        self._handle_ink_event(event_name=d_event_name, event_arg=d_event_arg)

                self.dialog_ui.show_dialog(text=resolved_text, speaker=speaker_name, on_advance=_on_dialog_advance)
            else:
                for d_event_name, d_event_arg in deferred_events:
                    self._handle_ink_event(event_name=d_event_name, event_arg=d_event_arg)

        except Exception:
            logger.exception("Failed to evaluate knot '%s'", knot_name)

    def trigger_dialog_or_knot(self, *, dialog_payload: str, speaker_name: str | None = None) -> None:
        """Trigger dialogue box or Ink knot evaluation.

        Args:
            dialog_payload: Text or 'ink:<knot_name>' identifier.
            speaker_name: Optional name of the speaker.
        """
        resolved_speaker = (
            self.loc.t(key=speaker_name, default=speaker_name) if self.loc and speaker_name else speaker_name
        )
        if dialog_payload.startswith("ink:"):
            self._evaluate_ink_dialog(knot_name=dialog_payload[4:], speaker_name=resolved_speaker)
        else:
            resolved_text = self.loc.t(key=dialog_payload, default=dialog_payload) if self.loc else dialog_payload
            self.dialog_ui.show_dialog(text=resolved_text, speaker=resolved_speaker)

    def change_scene(self, *, target_scene: str, player_pos: Point | None = None) -> None:
        """Switch active scene and set player spawn position based on exit/entrance point.

        Args:
            target_scene: Target scene ID to load.
            player_pos: Optional explicit player spawn position override.
        """
        self.scene_coordinator.change_scene(target_scene=target_scene, player_pos=player_pos)

    def _apply_scene_audio(self, *, scene: Any) -> None:
        """Start or crossfade music and ambience configured for the active scene."""
        self.audio_coordinator.apply_scene_audio(scene=scene)

    def setup(self, *, starting_scene: str | None = None) -> None:
        """Initialize starting scene state, initial inventory items, preload audio, and load Ink story.

        Args:
            starting_scene: Optional scene ID to load (defaults to config.starting_scene).
        """
        self.audio_coordinator.preload_audio()

        scene_to_load = starting_scene or self.config.starting_scene
        self.change_scene(target_scene=scene_to_load)

        # Populate initial inventory items from configuration
        for item_id in self.config.initial_items:
            self.inventory.add_item(item_id=item_id)

        # Load main Ink story from config if specified and not already loaded
        if self.config.ink_story_file and self.config.ink_story_file.exists() and not self.ink_runner.story:
            try:
                self.ink_runner.load_story(file_path=self.config.ink_story_file)
            except Exception as e:
                logger.warning("Could not load Ink story: %s", e)

    def _resolve_hotspot_action_payload(
        self,
        *,
        hotspot: HotspotModel,
        selected_item: str | None,
    ) -> str | None:
        return self.interaction_coordinator.resolve_hotspot_action_payload(hotspot=hotspot, selected_item=selected_item)

    def _execute_hotspot_action(self, *, action_payload: str, speaker_name: str | None) -> None:
        self.interaction_coordinator.execute_hotspot_action(action_payload=action_payload, speaker_name=speaker_name)

    def handle_hotspot_action(self, *, hotspot: HotspotModel, selected_item: str | None = None) -> None:
        """Process and execute actions triggered by clicking a scene hotspot.

        Args:
            hotspot: HotspotModel payload.
            selected_item: Currently selected item ID, or None.
        """
        self.interaction_coordinator.handle_hotspot_action(hotspot=hotspot, selected_item=selected_item)

    def on_update(self, delta_time: float) -> None:
        """Update game state, player movement, scenery animations and cutscenes.

        Args:
            delta_time: Elapsed frame time in seconds.
        """
        # Always update UI manager
        self.ui_manager.update(delta_time=delta_time)

        # Update audio state before modal pausing early return to ensure mute/unmute is applied
        if hasattr(self, "audio") and self.audio:
            self.audio.update(dt=delta_time)

        # If a modal UI overlay pauses gameplay (Save/Load dialog, pause dialog, etc.), pause world updates
        if self.ui_manager.has_gameplay_pausing_modal():
            return

        self.playtime_seconds += delta_time
        self.player.update(delta_time=delta_time)
        if hasattr(self, "cutscene_runner"):
            self.cutscene_runner.update(delta_time=delta_time)

        if hasattr(self, "camera_controller") and self.camera_controller:
            self.camera_controller.update(dt=delta_time)
            cam_pos = self.camera_controller.get_position()
            if self.world_camera is not None:
                self.world_camera.position = (cam_pos.x, cam_pos.y)
                self.world_camera.zoom = self.viewport_rect.scale * self.camera_controller.get_zoom()

        if hasattr(self, "scene_section") and self.scene_section:
            for _model, renderer in self.scene_section._scenery_renderers:
                if isinstance(renderer, Updatable):
                    renderer.update(delta_time=delta_time)
        self._update_positional_emitters()

    def _resolve_entity_positions(self) -> dict[str, Point]:
        """Collect current real-time world positions of active scenery drawings and registered entities."""
        return self.audio_coordinator.resolve_entity_positions()

    def _update_positional_emitters(self) -> None:
        """Update spatial audio emitters based on listener and camera center."""
        self.audio_coordinator.update_positional_emitters()

    def screen_to_world(self, *, screen_x: float, screen_y: float) -> tuple[float, float]:
        """Convert physical screen/window pixel coordinates to virtual world space coordinates.

        Args:
            screen_x: Physical mouse/pointer X coordinate in window space.
            screen_y: Physical mouse/pointer Y coordinate in window space.

        Returns:
            Tuple of (world_x, world_y) in virtual world coordinates.
        """
        virt_x, virt_y = ViewportManager.screen_to_virtual(
            screen_pos=(screen_x, screen_y),
            viewport=self.viewport_rect,
            virtual_width=self.virtual_width,
            virtual_height=self.virtual_height,
            clamp=True,
        )
        if hasattr(self, "camera_controller") and self.camera_controller:
            cam_pos = self.camera_controller.get_position()
            zoom = max(0.1, self.camera_controller.get_zoom())
            # World coordinate unprojection accounting for zoom centered on camera
            world_x = cam_pos.x + (virt_x - (self.virtual_width / 2.0)) / zoom
            world_y = cam_pos.y + (virt_y - (self.virtual_height / 2.0)) / zoom
            return (world_x, world_y)
        return (virt_x, virt_y)

    def screen_to_gui(self, *, screen_x: float, screen_y: float) -> tuple[float, float]:
        """Convert physical screen/window pixel coordinates to virtual GUI space coordinates.

        Args:
            screen_x: Physical mouse/pointer X coordinate in window space.
            screen_y: Physical mouse/pointer Y coordinate in window space.

        Returns:
            Tuple of (gui_x, gui_y) in virtual GUI coordinates.
        """
        return ViewportManager.screen_to_virtual(
            screen_pos=(screen_x, screen_y),
            viewport=self.viewport_rect,
            virtual_width=self.virtual_width,
            virtual_height=self.virtual_height,
            clamp=True,
        )

    def on_mouse_motion(self, x: float, y: float, dx: float, dy: float) -> None:
        """Toggle top menu bar and bottom inventory bar visibility based on unprojected mouse coordinates.

        Args:
            x: Physical mouse X coordinate.
            y: Physical mouse Y coordinate.
            dx: Mouse movement delta X.
            dy: Mouse movement delta Y.
        """
        virt_x, virt_y = self.screen_to_gui(screen_x=x, screen_y=y)

        menu_height = getattr(self.menu_ui, "bar_height", 35)
        top_trigger_y = self.virtual_height - (menu_height // 2)
        top_hide_y = self.virtual_height - menu_height - 5

        inv_height = getattr(self.inventory_ui, "bar_height", 45)
        bot_trigger_y = inv_height // 3
        bot_hide_y = inv_height

        if virt_y >= top_trigger_y:
            self.menu_ui.enabled = True
        elif virt_y < top_hide_y:
            self.menu_ui.enabled = False

        if not self.dialog_ui.active:
            if virt_y <= bot_trigger_y:
                self.inventory_ui.enabled = True
            elif virt_y > bot_hide_y:
                self.inventory_ui.enabled = False
        else:
            self.inventory_ui.enabled = False

        if self.inventory_ui.enabled:
            self.inventory_ui.on_mouse_motion(x=virt_x, y=virt_y, dx=dx, dy=dy)

    def on_draw(self) -> None:
        """Render the scene and UI overlays using dedicated world and GUI cameras."""
        self.clear()

        # 1. Render World with World Camera
        if self.world_camera is not None:
            self.world_camera.use()
        self.scene_section.on_draw()

        # 2. Render GUI with GUI Camera via PriorityUIManager
        if self.gui_camera is not None:
            self.gui_camera.use()
        self.ui_manager.draw()

    def on_mouse_press(self, x: float, y: float, button: int, modifiers: int) -> None:
        """Delegate unprojected mouse press events with modal/priority routing.

        Args:
            x: Physical click X coordinate.
            y: Physical click Y coordinate.
            button: Mouse button identifier.
            modifiers: Active modifier keys.
        """
        gui_x, gui_y = self.screen_to_gui(screen_x=x, screen_y=y)
        world_x, world_y = self.screen_to_world(screen_x=x, screen_y=y)

        # 1. Dispatch to PriorityUIManager (Dialogs, Menus, Inventories capture events first)
        if self.ui_manager.dispatch_mouse_press(x=gui_x, y=gui_y, button=button, modifiers=modifiers):
            return

        # 2. If a modal UI overlay pauses gameplay, block scene clicks completely
        if self.ui_manager.has_gameplay_pausing_modal():
            return

        # 3. Dispatch to Scene Section
        self.scene_section.on_mouse_press(world_x, world_y, button, modifiers)

    def on_mouse_release(self, x: float, y: float, button: int, modifiers: int) -> None:
        """Delegate unprojected mouse release events.

        Args:
            x: Physical click X coordinate.
            y: Physical click Y coordinate.
            button: Mouse button identifier.
            modifiers: Active modifier keys.
        """
        gui_x, gui_y = self.screen_to_gui(screen_x=x, screen_y=y)
        world_x, world_y = self.screen_to_world(screen_x=x, screen_y=y)

        if self.ui_manager.dispatch_mouse_release(x=gui_x, y=gui_y, button=button, modifiers=modifiers):
            return

        if hasattr(self.scene_section, "on_mouse_release"):
            self.scene_section.on_mouse_release(round(world_x), round(world_y), button, modifiers)

    def on_resize(self, width: int, height: int) -> None:
        """Handle window resize events by recomputing letterbox viewports and camera properties.

        Args:
            width: New physical window width in pixels.
            height: New physical window height in pixels.
        """
        self._setup_cameras()

    def toggle_fullscreen(self) -> None:
        """Toggle fullscreen mode on the active game window."""
        if self.window is not None:
            self.set_fullscreen(fullscreen=not self.window.fullscreen)

    def set_fullscreen(self, *, fullscreen: bool) -> None:
        """Explicitly set fullscreen mode.

        Args:
            fullscreen: True to enable fullscreen mode, False to disable.
        """
        if self.window is not None:
            self.window.set_fullscreen(fullscreen)
            self._setup_cameras()

    def open_save_dialog(self) -> None:
        """Open the modal save dialog overlay."""
        self.save_load_coordinator.open_save_dialog()

    def open_load_dialog(self) -> None:
        """Open the modal load dialog overlay."""
        self.save_load_coordinator.open_load_dialog()

    def open_pause_dialog(self) -> None:
        """Open the modal pause dialog overlay."""
        if hasattr(self, "audio") and self.audio:
            self.audio.set_channel_muted(bus=AudioBus.MASTER, muted=True)
        if hasattr(self, "pause_dialog"):
            self.pause_dialog.open()
            self.ui_manager.push_modal(modal=self.pause_dialog)

    def toggle_pause(self) -> None:
        """Toggle gameplay pause modal overlay on or off."""
        if hasattr(self, "pause_dialog"):
            if self.pause_dialog.is_open:
                self.pause_dialog.close()
            else:
                self.open_pause_dialog()

    def capture_thumbnail_bytes(self) -> bytes | None:
        """Capture and downscale current screen buffer to PNG bytes for save thumbnails.

        Returns:
            PNG byte string or None if headless/unavailable.
        """
        return self.save_load_coordinator.capture_thumbnail_bytes()

    def save_game(self, *, slot_id: str = "quicksave") -> Path:
        """Serialize and persist current gameplay state to a slot.

        Args:
            slot_id: Unique slot ID.

        Returns:
            Path of the written savegame file.
        """
        return self.save_load_coordinator.save_game(slot_id=slot_id)

    def load_game(self, *, slot_id: str = "quicksave") -> None:
        """Load and restore gameplay state from a slot.

        Args:
            slot_id: Unique slot ID.
        """
        self.save_load_coordinator.load_game(slot_id=slot_id)

    def on_key_press(self, symbol: int, modifiers: int) -> None:
        """Delegate keyboard events (modal dialogue advance, save/load shortcuts, debug toggles).

        Args:
            symbol: Key symbol pressed.
            modifiers: Active modifier keys.
        """
        # 1. Dispatch to PriorityUIManager (Modal overlays capture and consume key events)
        if self.ui_manager.dispatch_key_press(symbol=symbol, modifiers=modifiers):
            return

        # 2. Dispatch to Input Action Registry (Shortcuts: quicksave, quickload, toggle_debug, fullscreen)
        if self.input_action_registry.handle_key_press(symbol=symbol, modifiers=modifiers, context=self):
            return

        # 3. Dispatch to Scene Section
        self.scene_section.on_key_press(symbol, modifiers)
