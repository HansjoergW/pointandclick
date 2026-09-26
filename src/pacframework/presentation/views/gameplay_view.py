"""PACGameplayView — Core gameplay orchestration view in the PAC Framework."""

import logging

import arcade

from pacframework.core.context import GameContext
from pacframework.core.engine import PACGameConfig
from pacframework.core.events import (
    CameraResetRequestedEvent,
    CameraZoomRequestedEvent,
    GameLoadedEvent,
    SceneChangeRequestedEvent,
)
from pacframework.presentation.commands.base import CommandContext
from pacframework.presentation.commands.dispatcher import CommandDispatcher
from pacframework.presentation.context import PresentationContext
from pacframework.presentation.coordinators.audio_coordinator import GameplayAudioCoordinator
from pacframework.presentation.coordinators.interaction_coordinator import InteractionCoordinator
from pacframework.presentation.coordinators.narrative_coordinator import NarrativeCoordinator
from pacframework.presentation.coordinators.render_pipeline import GameplayRenderPipeline
from pacframework.presentation.coordinators.save_load_coordinator import SaveLoadCoordinator
from pacframework.presentation.coordinators.scene_coordinator import SceneTransitionCoordinator
from pacframework.presentation.coordinators.viewport_coordinator import GameplayViewportCoordinator
from pacframework.presentation.coordinators.window_coordinator import WindowLifecycleCoordinator
from pacframework.presentation.ui.protocols import DialogUIProtocol
from pacframework.presentation.ui.save_load_dialog import SaveLoadModalUI
from pacframework.presentation.ui.scene_section import SceneSection
from pacframework.presentation.viewport import ViewportRect

logger = logging.getLogger(__name__)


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
        self.playtime_seconds: float = 0.0

        # Initialize focused presentation coordinators wired to EventBus
        self.scene_coordinator = SceneTransitionCoordinator(view=self, event_bus=self.event_bus)
        self.audio_coordinator = GameplayAudioCoordinator(
            context=self.context,
            event_bus=self.event_bus,
            camera_controller=self.camera_controller,
            drawing_position_provider=lambda: self.scene_section.get_drawing_positions() if self.scene_section else {},
        )
        self.save_load_coordinator = SaveLoadCoordinator(
            view=self,
            event_bus=self.event_bus,
            save_load_dialog=self.ui_manager.require_element_by_type(element_type=SaveLoadModalUI),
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
            view=self,
            scene_coordinator=self.scene_coordinator,
            audio_coordinator=self.audio_coordinator,
            save_load_coordinator=self.save_load_coordinator,
            interaction_coordinator=self.interaction_coordinator,
            narrative_coordinator=self.narrative_coordinator,
            event_bus=self.event_bus,
        )
        self.command_dispatcher = CommandDispatcher(context=self.command_context)

        # Initialize rendering, viewport and window coordinators
        self.viewport_coordinator = GameplayViewportCoordinator(
            view=self,
            virtual_width=self.config.virtual_width,
            virtual_height=self.config.virtual_height,
        )
        self.render_pipeline = GameplayRenderPipeline(view=self)
        self.window_coordinator = WindowLifecycleCoordinator(
            ui_manager=self.ui_manager,
            input_action_registry=self.input_action_registry,
            event_bus=self.event_bus,
            viewport_coordinator=self.viewport_coordinator,
            window=self.window,
        )

        self._init_scene_section()
        self._subscribe_event_bus()

    @property
    def virtual_width(self) -> int:
        """Base design width in virtual coordinates."""
        return self.viewport_coordinator.virtual_width

    @property
    def virtual_height(self) -> int:
        """Base design height in virtual coordinates."""
        return self.viewport_coordinator.virtual_height

    @property
    def viewport_rect(self) -> ViewportRect:
        """Calculated letterbox/pillarbox viewport rectangle in physical window coordinates."""
        return self.viewport_coordinator.viewport_rect

    @property
    def world_camera(self) -> arcade.camera.Camera2D | None:
        """Arcade 2D camera used for rendering world elements."""
        return self.viewport_coordinator.world_camera

    @world_camera.setter
    def world_camera(self, value: arcade.camera.Camera2D | None) -> None:  # ruff: ignore[too-many-positional-arguments]
        self.viewport_coordinator.world_camera = value

    @property
    def gui_camera(self) -> arcade.camera.Camera2D | None:
        """Arcade 2D camera used for rendering GUI elements."""
        return self.viewport_coordinator.gui_camera

    @gui_camera.setter
    def gui_camera(self, value: arcade.camera.Camera2D | None) -> None:  # ruff: ignore[too-many-positional-arguments]
        self.viewport_coordinator.gui_camera = value

    def _setup_cameras(self) -> None:
        """Initialize or update world_camera and gui_camera viewports."""
        self.viewport_coordinator.setup_cameras()

    def _init_scene_section(self) -> None:
        self.scene_section = SceneSection(
            scene_manager=self.scene_manager,
            player=self.player,
            width=self.virtual_width,
            height=self.virtual_height,
            camera_controller=self.camera_controller,
            event_bus=self.event_bus,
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
        self.audio_coordinator.preload_audio()

        scene_to_load = starting_scene or self.config.starting_scene
        self.event_bus.publish(event=SceneChangeRequestedEvent(target_scene=scene_to_load))

        for item_id in self.config.initial_items:
            self.inventory.add_item(item_id=item_id)

        if self.config.ink_story_file and self.config.ink_story_file.exists() and not self.ink_runner.story:
            try:
                self.ink_runner.load_story(file_path=self.config.ink_story_file)
            except Exception as e:
                logger.warning("Could not load Ink story: %s", e)

    def on_update(self, delta_time: float) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Update game state, player movement, scenery animations and cutscenes.

        Args:
            delta_time: Elapsed frame time in seconds.
        """
        # Always update UI manager
        self.ui_manager.update(delta_time=delta_time)

        # Update audio state before modal pausing early return to ensure mute/unmute is applied
        if self.audio is not None:
            self.audio.update(dt=delta_time)

        # If a modal UI overlay pauses gameplay (Save/Load dialog, pause dialog, etc.), pause world updates
        if self.ui_manager.has_gameplay_pausing_modal():
            return

        self.playtime_seconds += delta_time
        self.player.update(delta_time=delta_time)
        self.cutscene_runner.update(delta_time=delta_time)

        self.viewport_coordinator.update_cameras(delta_time=delta_time)

        if self.scene_section is not None:
            self.scene_section.update(delta_time=delta_time)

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

    def on_mouse_motion(self, x: float, y: float, dx: float, dy: float) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Handle mouse motion by updating HUD visibility and dispatching GUI motion events.

        Args:
            x: Physical X mouse position.
            y: Physical Y mouse position.
            dx: Movement Delta in X.
            dy: Movement Delta in Y.
        """
        virt_x, virt_y = self.screen_to_gui(screen_x=x, screen_y=y)
        self.hud_controller.on_mouse_motion(virt_x=virt_x, virt_y=virt_y, dx=dx, dy=dy)
        self.ui_manager.dispatch_mouse_motion(x=virt_x, y=virt_y, dx=dx, dy=dy)

    def on_draw(self) -> None:
        """Render the scene and UI overlays using dedicated render pipeline."""
        self.render_pipeline.render()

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
