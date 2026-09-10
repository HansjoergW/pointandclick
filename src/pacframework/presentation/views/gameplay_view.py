"""PACGameplayView — Core gameplay orchestration view in the PAC Framework."""

import contextlib
import logging
from pathlib import Path
from typing import Any

import arcade

from pacframework.core.context import GameContext
from pacframework.core.engine import PACGameConfig
from pacframework.core.narrative.cutscene_runner import CutsceneRunner
from pacframework.core.navigation.geometry import Dimension, Updatable
from pacframework.core.registries.ink_event import (
    ink_event_registry as ink_event_registry_singleton,
)
from pacframework.presentation.camera_controller import CameraController
from pacframework.presentation.commands.base import CommandContext
from pacframework.presentation.commands.dispatcher import CommandDispatcher
from pacframework.presentation.coordinators.audio_coordinator import GameplayAudioCoordinator
from pacframework.presentation.coordinators.interaction_coordinator import InteractionCoordinator
from pacframework.presentation.coordinators.save_load_coordinator import SaveLoadCoordinator
from pacframework.presentation.coordinators.scene_coordinator import SceneTransitionCoordinator
from pacframework.presentation.events import (
    DialogType,
    LoadGameRequestedEvent,
    OpenDialogRequestedEvent,
    PauseStateChangedEvent,
    QuitGameRequestedEvent,
    SaveGameRequestedEvent,
    SceneChangeRequestedEvent,
    ToggleFullscreenRequestedEvent,
    TogglePauseRequestedEvent,
)
from pacframework.presentation.ui.container import UIContainer
from pacframework.presentation.ui.manager import PriorityUIManager
from pacframework.presentation.ui.pause_dialog import PauseModalUI
from pacframework.presentation.ui.save_load_dialog import SaveLoadModalUI
from pacframework.presentation.ui.scene_section import SceneSection
from pacframework.presentation.viewport import ViewportManager

logger = logging.getLogger(__name__)


class PACGameplayView(arcade.View):
    """Generic, configurable Arcade View orchestrating Point & Click adventure gameplay."""

    def __init__(
        self,
        *,
        context: GameContext,
        ui_manager: PriorityUIManager,
        ui_container: UIContainer,
        save_load_dialog: SaveLoadModalUI,
        pause_dialog: PauseModalUI,
        cutscene_runner: CutsceneRunner | None = None,
    ) -> None:
        """Initialize the PACGameplayView with a GameContext and pre-assembled UI components.

        Args:
            context: Pre-constructed GameContext holding all core engine subsystems.
            ui_manager: PriorityUIManager for modal and bar input dispatching.
            ui_container: Pre-assembled UIContainer holding dialog, inventory, and menu bars.
            save_load_dialog: SaveLoadModalUI modal dialog instance.
            pause_dialog: PauseModalUI modal dialog instance.
            cutscene_runner: Optional CutsceneRunner instance.
        """
        try:
            super().__init__()
        except RuntimeError:
            self.window = None  # type: ignore[assignment]

        self.context: GameContext = context
        self.config: PACGameConfig = context.config

        # Subsystem references exposed for presentation/gameplay layer
        self.event_bus = self.context.event_bus
        self.scene_manager = self.context.scene_manager
        self.inventory = self.context.inventory
        self.player = self.context.player
        self.audio = self.context.audio
        self.save_manager = self.context.save_manager
        self.ink_runner = self.context.ink_runner
        self.loc = self.context.loc
        self.ink_event_registry = self.context.ink_event_registry
        self.hotspot_action_registry = self.context.hotspot_action_registry
        self.input_action_registry = self.context.input_action_registry

        self.ui_manager = ui_manager
        self.save_load_dialog = save_load_dialog
        self.pause_dialog = pause_dialog
        self.dialog_ui = ui_container.dialog_ui
        self.inventory_ui = ui_container.inventory_ui
        self.menu_ui = ui_container.menu_ui

        self.playtime_seconds: float = 0.0

        # Initialize focused presentation coordinators wired to EventBus
        self.scene_coordinator = SceneTransitionCoordinator(view=self, event_bus=self.event_bus)
        self.audio_coordinator = GameplayAudioCoordinator(view=self, event_bus=self.event_bus)
        self.save_load_coordinator = SaveLoadCoordinator(view=self, event_bus=self.event_bus)
        self.interaction_coordinator = InteractionCoordinator(view=self, event_bus=self.event_bus)

        # Initialize presentation command infrastructure
        self.command_context = CommandContext(
            view=self,
            scene_coordinator=self.scene_coordinator,
            audio_coordinator=self.audio_coordinator,
            save_load_coordinator=self.save_load_coordinator,
            interaction_coordinator=self.interaction_coordinator,
            event_bus=self.event_bus,
        )
        self.command_dispatcher = CommandDispatcher(context=self.command_context)

        self._init_viewports_and_cameras(config=self.config, cutscene_runner=cutscene_runner)
        self._subscribe_event_bus()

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
        self.scene_section.on_hotspot_action = lambda hotspot, item=None: (
            self.interaction_coordinator.handle_hotspot_action(hotspot=hotspot, selected_item=item)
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

    def _subscribe_event_bus(self) -> None:
        """Register view-lifecycle event handlers on the central EventBus."""
        self.event_bus.subscribe(
            event_type=TogglePauseRequestedEvent,
            handler=self._handle_toggle_pause,
        )
        self.event_bus.subscribe(
            event_type=ToggleFullscreenRequestedEvent,
            handler=self._handle_toggle_fullscreen,
        )
        self.event_bus.subscribe(
            event_type=QuitGameRequestedEvent,
            handler=self._handle_quit_game,
        )
        self.event_bus.subscribe(
            event_type=OpenDialogRequestedEvent,
            handler=self._handle_open_dialog,
        )

        # Wire input action shortcuts to publish events via EventBus
        self.input_action_registry.register(
            action_name="toggle_pause",
            handler=lambda *, action_name, context: self.event_bus.publish(event=TogglePauseRequestedEvent()),
            default_binding="P",
        )
        self.input_action_registry.register(
            action_name="toggle_fullscreen",
            handler=lambda *, action_name, context: self.event_bus.publish(event=ToggleFullscreenRequestedEvent()),
            default_binding="F11",
        )
        self.input_action_registry.register(
            action_name="quick_save",
            handler=lambda *, action_name, context: self.event_bus.publish(
                event=SaveGameRequestedEvent(slot_id="quicksave")
            ),
            default_binding="F5",
        )
        self.input_action_registry.register(
            action_name="quick_load",
            handler=lambda *, action_name, context: self.event_bus.publish(
                event=LoadGameRequestedEvent(slot_id="quicksave")
            ),
            default_binding="F9",
        )

    def _handle_toggle_pause(self, event: TogglePauseRequestedEvent) -> None:
        if hasattr(self, "pause_dialog"):
            if self.pause_dialog.is_open:
                self.pause_dialog.close()
                self.event_bus.publish(event=PauseStateChangedEvent(is_paused=False))
            else:
                self.pause_dialog.open()
                self.ui_manager.push_modal(modal=self.pause_dialog)
                self.event_bus.publish(event=PauseStateChangedEvent(is_paused=True))

    def _handle_toggle_fullscreen(self, event: ToggleFullscreenRequestedEvent) -> None:
        if self.window is not None:
            self.window.set_fullscreen(not self.window.fullscreen)
            self._setup_cameras()

    def _handle_quit_game(self, event: QuitGameRequestedEvent) -> None:
        if self.window is not None:
            self.window.close()

    def _handle_open_dialog(self, event: OpenDialogRequestedEvent) -> None:
        if event.dialog_type == DialogType.PAUSE:
            self._handle_toggle_pause(event=TogglePauseRequestedEvent())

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

    def _resolve_hotspot_action_payload(self, *, hotspot: Any, selected_item: str | None = None) -> str | None:
        """Resolve hotspot action payload via InteractionCoordinator."""
        return self.interaction_coordinator.resolve_hotspot_action_payload(hotspot=hotspot, selected_item=selected_item)

    def _execute_hotspot_action(self, *, action_payload: str, speaker_name: str | None = None) -> None:
        """Execute resolved hotspot action via InteractionCoordinator."""
        self.interaction_coordinator.execute_hotspot_action(action_payload=action_payload, speaker_name=speaker_name)

    def setup(self, *, starting_scene: str | None = None) -> None:
        """Initialize starting scene state, initial inventory items, preload audio, and load Ink story.

        Args:
            starting_scene: Optional scene ID to load (defaults to config.starting_scene).
        """
        self.audio_coordinator.preload_audio()

        scene_to_load = starting_scene or self.config.starting_scene
        self.event_bus.publish(event=SceneChangeRequestedEvent(target_scene=scene_to_load))

        # Populate initial inventory items from configuration
        for item_id in self.config.initial_items:
            self.inventory.add_item(item_id=item_id)

        # Load main Ink story from config if specified and not already loaded
        if self.config.ink_story_file and self.config.ink_story_file.exists() and not self.ink_runner.story:
            try:
                self.ink_runner.load_story(file_path=self.config.ink_story_file)
            except Exception as e:
                logger.warning("Could not load Ink story: %s", e)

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
