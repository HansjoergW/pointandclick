"""PACGameplayView — Core gameplay orchestration view in the PAC Framework."""

import contextlib
import logging
from typing import override

import arcade

from pacframework.core.context import GameContext
from pacframework.core.engine import PACGameConfig
from pacframework.core.events import (
    CameraResetRequestedEvent,
    CameraZoomRequestedEvent,
    GameLoadedEvent,
    SceneChangeRequestedEvent,
)
from pacframework.core.navigation.geometry import Point
from pacframework.presentation.commands.base import CommandContext
from pacframework.presentation.commands.dispatcher import CommandDispatcher
from pacframework.presentation.context import PresentationContext
from pacframework.presentation.coordinators.audio_coordinator import GameplayAudioCoordinator
from pacframework.presentation.coordinators.interaction_coordinator import InteractionCoordinator
from pacframework.presentation.coordinators.narrative_coordinator import NarrativeCoordinator
from pacframework.presentation.coordinators.save_load_coordinator import SaveLoadCoordinator
from pacframework.presentation.coordinators.scene_coordinator import SceneTransitionCoordinator
from pacframework.presentation.coordinators.viewport_coordinator import GameplayViewportCoordinator
from pacframework.presentation.coordinators.window_coordinator import WindowLifecycleCoordinator
from pacframework.presentation.interactions.scene_interaction_handler import resolve_primary_verb
from pacframework.presentation.ui.protocols import (
    CursorState,
    CursorUIProtocol,
    DialogUIProtocol,
    HoverContext,
)
from pacframework.presentation.ui.save_load_dialog import SaveLoadModalUI
from pacframework.presentation.ui.scene_section import SceneSection

logger = logging.getLogger(__name__)

MAX_UPDATE_DELTA_TIME: float = 0.1


class PACGameplayView(arcade.View):
    """Generic, configurable Arcade View orchestrating Point & Click adventure gameplay."""

    def __init__(
        self,
        *,
        context: GameContext,
        presentation: PresentationContext,
    ) -> None:
        """Initialize the PACGameplayView with a GameContext and PresentationContext.

        Args:
            context: Pre-constructed GameContext holding all core engine subsystems.
            presentation: Pre-constructed PresentationContext holding presentation-layer dependencies.
        """
        try:
            super().__init__()
        except RuntimeError:
            self.window = None  # type: ignore[assignment]
        self.background_color = arcade.color.BLACK

        self.context: GameContext = context
        self.presentation: PresentationContext = presentation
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
        self.cutscene_runner = self.context.cutscene_runner

        self.ui_manager = presentation.ui_manager
        self.hud_controller = presentation.hud_controller
        self.camera_controller = presentation.camera_controller
        self.cursor_ui: CursorUIProtocol | None = self.ui_manager.get_element_by_type(element_type=CursorUIProtocol)
        self.playtime_seconds: float = 0.0

        # Initialize rendering, viewport and window coordinators
        self.viewport_coordinator = GameplayViewportCoordinator(
            window=self.window,
            config=self.config,
            camera_controller=self.camera_controller,
            virtual_width=self.config.virtual_width,
            virtual_height=self.config.virtual_height,
        )

        # Initialize focused presentation coordinators wired to EventBus
        self.scene_coordinator = SceneTransitionCoordinator(
            scene_manager=self.scene_manager,
            player=self.player,
            camera_controller=self.camera_controller,
            viewport_coordinator=self.viewport_coordinator,
            cutscene_runner=self.cutscene_runner,
            config=self.config,
            event_bus=self.event_bus,
        )
        self.audio_coordinator = GameplayAudioCoordinator(
            context=self.context,
            event_bus=self.event_bus,
            camera_controller=self.camera_controller,
            drawing_position_provider=lambda: self.scene_section.get_drawing_positions() if self.scene_section else {},
        )
        self.save_load_coordinator = SaveLoadCoordinator(
            context=self.context,
            event_bus=self.event_bus,
            save_load_dialog=self.ui_manager.require_element_by_type(element_type=SaveLoadModalUI),
            ui_manager=self.ui_manager,
            playtime_provider=lambda: self.playtime_seconds,
            render_callback=self.on_draw,
            window=self.window,
        )
        self.interaction_coordinator = InteractionCoordinator(
            context=self.context,
            event_bus=self.event_bus,
        )
        self.narrative_coordinator = NarrativeCoordinator(
            context=self.context,
            event_bus=self.event_bus,
            dialog_ui=self.ui_manager.require_element_by_type(element_type=DialogUIProtocol),
        )

        # Initialize presentation command infrastructure
        self.command_context = CommandContext(
            scene_coordinator=self.scene_coordinator,
            audio_coordinator=self.audio_coordinator,
            save_load_coordinator=self.save_load_coordinator,
            interaction_coordinator=self.interaction_coordinator,
            narrative_coordinator=self.narrative_coordinator,
            event_bus=self.event_bus,
        )
        self.command_dispatcher = CommandDispatcher(context=self.command_context)

        self.window_coordinator = WindowLifecycleCoordinator(
            ui_manager=self.ui_manager,
            input_action_registry=self.input_action_registry,
            event_bus=self.event_bus,
            viewport_coordinator=self.viewport_coordinator,
            window=self.window,
        )

        self._init_scene_section()
        self._subscribe_event_bus()

    def _init_scene_section(self) -> None:
        self.scene_section = SceneSection(
            scene_manager=self.scene_manager,
            player=self.player,
            width=self.viewport_coordinator.virtual_width,
            height=self.viewport_coordinator.virtual_height,
            camera_controller=self.camera_controller,
            event_bus=self.event_bus,
            interaction_mode=self.config.gameplay.interaction_mode,
            walk_to_on_look=self.config.gameplay.walk_to_on_look,
        )
        self._register_sections_headless_safe()

    def _register_sections_headless_safe(self) -> None:
        try:
            self.section_manager = arcade.SectionManager(self)
            self.section_manager.add_section(self.scene_section)
        except RuntimeError:
            pass

    def _subscribe_event_bus(self) -> None:
        """Register view-lifecycle event handlers on the central EventBus."""
        self.event_bus.subscribe(event_type=CameraZoomRequestedEvent, handler=self._handle_camera_zoom)
        self.event_bus.subscribe(event_type=CameraResetRequestedEvent, handler=self._handle_camera_reset)
        self.event_bus.subscribe(event_type=GameLoadedEvent, handler=self._handle_game_loaded)

    def _handle_game_loaded(self, *, event: GameLoadedEvent) -> None:
        """Restore gameplay view state (inventory, player facing, playtime) upon game load."""
        self.inventory.set_items(item_ids=event.state.inventory)
        self.player.current_direction = str(event.state.player_facing)
        self.playtime_seconds = event.state.metadata.playtime_seconds

    def _handle_camera_zoom(self, event: CameraZoomRequestedEvent) -> None:  # ruff: ignore[too-many-positional-arguments]
        if event.target_entity_id:
            ent = self.scene_manager.get_entity(entity_id=event.target_entity_id)
            if ent:
                self.camera_controller.set_target(target=ent)
        self.camera_controller.zoom_to(target_zoom=event.target_zoom, duration=event.duration)

    def _handle_camera_reset(self, event: CameraResetRequestedEvent) -> None:  # ruff: ignore[too-many-positional-arguments]
        if self.player:
            self.camera_controller.set_target(target=self.player)
        self.camera_controller.reset_zoom(duration=event.duration)

    def setup(self, *, starting_scene: str | None = None) -> None:
        """Initialize starting scene state, initial inventory items, preload audio, and load Ink story.

        Args:
            starting_scene: Optional scene ID to load (defaults to config.starting_scene).
        """
        if self.window is not None and (
            self.viewport_coordinator.window is not self.window or self.viewport_coordinator.world_camera is None
        ):
            self.viewport_coordinator.window = self.window
            self.viewport_coordinator.setup_cameras()

        self.audio_coordinator.preload_audio()

        scene_to_load = starting_scene or self.config.starting_scene
        self.event_bus.publish(event=SceneChangeRequestedEvent(target_scene=scene_to_load))

        if self.config.ink_story_file and self.config.ink_story_file.exists() and not self.ink_runner.story:
            try:
                self.ink_runner.load_story(file_path=self.config.ink_story_file)
            except Exception as e:
                logger.warning("Could not load Ink story: %s", e)

        # Synchronize initial inventory from Ink story variables (DR-006)
        if self.inventory.item_db:
            from pacframework.core.inventory.naming import item_id_to_var_name

            for item_id in self.inventory.item_db:
                var_name = item_id_to_var_name(item_id=item_id)
                with contextlib.suppress(Exception):
                    if self.ink_runner.story and bool(self.ink_runner.get_variable(var_name=var_name)):
                        self.inventory.add_item(item_id=item_id)

        # Fallback for initial_items configured directly on game_config
        for item_id in self.config.initial_items:
            self.inventory.add_item(item_id=item_id)

    def on_update(self, delta_time: float) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Update game state, player movement, scenery animations and cutscenes.

        Args:
            delta_time: Elapsed frame time in seconds.
        """
        sim_dt = min(delta_time, MAX_UPDATE_DELTA_TIME)

        # Always update UI manager
        self.ui_manager.update(delta_time=sim_dt)

        # Update audio state before modal pausing early return to ensure mute/unmute is applied
        if self.audio is not None:
            self.audio.update(dt=sim_dt)

        # If a modal UI overlay pauses gameplay (Save/Load dialog, pause dialog, etc.), pause world updates
        if self.ui_manager.has_gameplay_pausing_modal():
            return

        self.playtime_seconds += delta_time
        self.player.update(delta_time=sim_dt)
        self.cutscene_runner.update(delta_time=sim_dt)

        self.viewport_coordinator.update_cameras(delta_time=sim_dt)

        if self.scene_section is not None:
            self.scene_section.update(delta_time=sim_dt)

        self.audio_coordinator.update_positional_emitters()

    def screen_to_world(self, *, screen_x: float, screen_y: float) -> tuple[float, float]:
        """Convert physical screen/window pixel coordinates to virtual world space coordinates.

        Args:
            screen_x: Physical X pixel coordinate.
            screen_y: Physical Y pixel coordinate.

        Returns:
            Tuple of (world_x, world_y) in design coordinates.
        """
        return self.viewport_coordinator.screen_to_world(screen_x=screen_x, screen_y=screen_y)

    def screen_to_gui(self, *, screen_x: float, screen_y: float) -> tuple[float, float]:
        """Convert physical screen/window pixel coordinates to virtual GUI space coordinates.

        Args:
            screen_x: Physical X pixel coordinate.
            screen_y: Physical Y pixel coordinate.

        Returns:
            Tuple of (gui_x, gui_y) in design coordinates.
        """
        return self.viewport_coordinator.screen_to_gui(screen_x=screen_x, screen_y=screen_y)

    def _sync_os_cursor_visibility(self, *, pointer_in_window: bool) -> None:
        """Hide OS cursor when custom cursor overlay is active, otherwise restore it."""
        if self.window is None:
            return
        custom_active = self.cursor_ui is not None and self.config.cursor.enabled and pointer_in_window
        self.window.set_mouse_visible(not custom_active)

    def _resolve_hover_cursor(self, *, world_x: float, world_y: float) -> tuple[CursorState, HoverContext | None]:
        """Derive active CursorState and HoverContext from current world pointer position."""
        if (
            self.ui_manager.has_active_modal()
            or self.narrative_coordinator.dialog_ui.is_visible
            or self.cutscene_runner.is_active()
        ):
            return ("default", None)

        world_pos = Point(x=world_x, y=world_y)
        hotspot = self.scene_manager.get_hotspot_at(position=world_pos)
        hotspot_name: str | None = None
        if hotspot is not None:
            raw_key = hotspot.name_key or hotspot.name or hotspot.id
            hotspot_name = self.loc.t(key=raw_key, default=hotspot.name) if self.loc is not None else hotspot.name

        selected_item_id = self.scene_section.selected_item_id if self.scene_section is not None else None
        if selected_item_id is not None:
            info = self.inventory.get_item_info(item_id=selected_item_id)
            item_name = str(info["name"]) if info and info.get("name") else selected_item_id
            item_icon = str(info["icon"]) if info and info.get("icon") else None
            return (
                "item",
                HoverContext(
                    hotspot_name=hotspot_name,
                    primary_verb=None,
                    has_look=False,
                    selected_item_name=item_name,
                    selected_item_icon=item_icon,
                ),
            )

        if hotspot is not None:
            primary_verb = resolve_primary_verb(hotspot=hotspot)
            primary_payload = (
                str(hotspot.actions[primary_verb])
                if primary_verb is not None and primary_verb in hotspot.actions
                else None
            )
            state: CursorState
            if primary_payload is not None and primary_payload.startswith("change_scene:"):
                state = "exit"
            elif primary_verb in ("talk", "use", "walk", "look"):
                state = primary_verb  # type: ignore[assignment]
            elif primary_verb is not None:
                state = "use"
            else:
                state = "default"
            has_look = "look" in hotspot.actions or self.config.fallback_look_payload is not None
            return (
                state,
                HoverContext(
                    hotspot_name=hotspot_name,
                    primary_verb=primary_verb,
                    has_look=has_look,
                ),
            )

        if self.scene_manager.is_walkable(position=world_pos):
            return ("walk", None)
        return ("default", None)

    def on_mouse_motion(self, x: float, y: float, dx: float, dy: float) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Handle mouse motion by updating HUD visibility, hover cursor state, and GUI motion events.

        Args:
            x: Physical X mouse position.
            y: Physical Y mouse position.
            dx: Movement Delta in X.
            dy: Movement Delta in Y.
        """
        virt_x, virt_y = self.screen_to_gui(screen_x=x, screen_y=y)
        self.hud_controller.on_mouse_motion(virt_x=virt_x, virt_y=virt_y, dx=dx, dy=dy)
        self.ui_manager.dispatch_mouse_motion(x=virt_x, y=virt_y, dx=dx, dy=dy)

        if self.cursor_ui is not None:
            world_x, world_y = self.screen_to_world(screen_x=x, screen_y=y)
            self.cursor_ui.set_pointer_position(position=Point(x=virt_x, y=virt_y))
            self.cursor_ui.set_pointer_in_window(in_window=True)
            state, hover = self._resolve_hover_cursor(world_x=world_x, world_y=world_y)
            self.cursor_ui.set_cursor_state(state=state, hover=hover)
            self._sync_os_cursor_visibility(pointer_in_window=True)

    def on_mouse_leave(self, x: float, y: float) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Handle pointer leaving the window by hiding custom cursor and restoring OS cursor.

        Args:
            x: Physical X mouse position on exit.
            y: Physical Y mouse position on exit.
        """
        del x, y
        if self.cursor_ui is not None:
            self.cursor_ui.set_pointer_in_window(in_window=False)
        self._sync_os_cursor_visibility(pointer_in_window=False)

    def on_hide_view(self) -> None:
        """Restore OS cursor visibility when leaving gameplay view."""
        self._sync_os_cursor_visibility(pointer_in_window=False)

    @override
    def clear(
        self,
        color: arcade.types.RGBOrA255 | None = None,
        color_normalized: arcade.types.RGBANormalized | None = None,
        viewport: tuple[int, int, int, int] | None = None,
    ) -> None:
        """Clear the window if window is attached, otherwise safe-noop for headless tests.

        Args:
            color: Optional background color override.
            color_normalized: Optional normalized color override tuple.
            viewport: Optional viewport rectangle bounds.
        """
        if self.window is not None:
            super().clear(color=color, color_normalized=color_normalized, viewport=viewport)

    def on_draw(self) -> None:
        """Render the scene and UI overlays (screen clear, world camera pass, and GUI camera pass)."""
        self.clear()

        # 1. Render World with World Camera
        world_camera = self.viewport_coordinator.world_camera
        if world_camera is not None:
            world_camera.use()
        self.scene_section.on_draw()

        # 2. Render GUI with GUI Camera via PriorityUIManager
        gui_camera = self.viewport_coordinator.gui_camera
        if gui_camera is not None:
            gui_camera.use()
        self.ui_manager.draw()

    def on_mouse_press(self, x: float, y: float, button: int, modifiers: int) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Delegate unprojected mouse press events with modal/priority routing.

        Args:
            x: Physical X mouse position.
            y: Physical Y mouse position.
            button: Mouse button pressed.
            modifiers: Active key modifier bitmask.
        """
        gui_x, gui_y = self.screen_to_gui(screen_x=x, screen_y=y)
        world_x, world_y = self.screen_to_world(screen_x=x, screen_y=y)

        # 1. Dispatch to PriorityUIManager (Dialogs, Menus, Inventories capture events first)
        if self.ui_manager.dispatch_mouse_press(x=gui_x, y=gui_y, button=button, modifiers=modifiers):
            return

        # 2. If a modal UI overlay pauses gameplay, block scene clicks completely
        if self.ui_manager.has_gameplay_pausing_modal():
            return

        # 2b. If a cutscene ActionList is active, block scene clicks completely
        if self.cutscene_runner.is_active():
            return

        # 3. Dispatch to Scene Section
        self.scene_section.on_mouse_press(world_x, world_y, button, modifiers)

    def on_mouse_release(self, x: float, y: float, button: int, modifiers: int) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Delegate unprojected mouse release events.

        Args:
            x: Physical X mouse position.
            y: Physical Y mouse position.
            button: Mouse button released.
            modifiers: Active key modifier bitmask.
        """
        gui_x, gui_y = self.screen_to_gui(screen_x=x, screen_y=y)
        world_x, world_y = self.screen_to_world(screen_x=x, screen_y=y)

        if self.ui_manager.dispatch_mouse_release(x=gui_x, y=gui_y, button=button, modifiers=modifiers):
            return

        self.scene_section.on_mouse_release(round(world_x), round(world_y), button, modifiers)

    def on_resize(self, width: int, height: int) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Handle window resize events by recomputing letterbox viewports and camera properties.

        Args:
            width: New physical window width.
            height: New physical window height.
        """
        self.viewport_coordinator.setup_cameras()

    def on_key_press(self, symbol: int, modifiers: int) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Delegate keyboard events (modal dialogue advance, save/load shortcuts, debug toggles).

        Args:
            symbol: Virtual key symbol constant.
            modifiers: Active keyboard modifier bitmask.
        """
        # 1. Dispatch to PriorityUIManager (Modal overlays capture and consume key events)
        if self.ui_manager.dispatch_key_press(symbol=symbol, modifiers=modifiers):
            return

        # 2. Dispatch to Input Action Registry (Shortcuts: quicksave, quickload, toggle_debug, fullscreen)
        if self.input_action_registry.handle_key_press(symbol=symbol, modifiers=modifiers, context=self):
            return

        # 3. Dispatch to Scene Section
        self.scene_section.on_key_press(symbol, modifiers)
