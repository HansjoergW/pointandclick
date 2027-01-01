"""Environment Builder assembling GameContext, UI components, and PACGameplayView."""

import logging
from collections.abc import Callable
from typing import Self

import arcade

from pacframework.builder.context_builder import GameContextBuilder
from pacframework.builder.ui_builder import GameUIBuilder
from pacframework.core.audio import AudioManager
from pacframework.core.context import GameContext
from pacframework.core.engine import PACGameConfig
from pacframework.core.events import LoadGameRequestedEvent, TriggerDialogRequestedEvent
from pacframework.core.events.bus import EventBus
from pacframework.core.i18n.localization_manager import LocalizationManager
from pacframework.core.inventory import InventoryManager
from pacframework.core.narrative.cutscene_runner import CutsceneRunner
from pacframework.core.narrative.ink_runner import InkRunner
from pacframework.core.navigation.geometry import Dimension
from pacframework.core.registries.hotspot_action import HotspotActionRegistry
from pacframework.core.registries.ink_event import InkEventRegistry
from pacframework.core.registries.input import InputActionRegistry
from pacframework.core.savegame import SaveGameManager
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.core.scene.scene_manager import SceneManager
from pacframework.presentation.camera_controller import CameraController
from pacframework.presentation.context import PresentationContext
from pacframework.presentation.ui.container import UIContainer
from pacframework.presentation.ui.hud_visibility_controller import HUDVisibilityController
from pacframework.presentation.ui.manager import PriorityUIManager
from pacframework.presentation.ui.protocols import (
    CursorUIProtocol,
    DialogUIProtocol,
    InventoryUIProtocol,
    MenuUIProtocol,
)
from pacframework.presentation.views.gameplay_view import PACGameplayView
from pacframework.presentation.views.main_menu_view import PACMainMenuView
from pacframework.presentation.views.protocols import LoadSlotCallback, MainMenuViewFactory

logger = logging.getLogger(__name__)


class GameEnvironmentBuilder:
    """Builder for assembling GameContext, UI components, and PACGameplayView from configuration."""

    def __init__(self, *, config: PACGameConfig) -> None:
        """Initialize builder with target game configuration.

        Args:
            config: Complete game configuration profile.
        """
        self._config = config
        self._event_bus: EventBus | None = None
        self._scene_manager: SceneManager | None = None
        self._inventory: InventoryManager | None = None
        self._player: PlayerCharacterEntity | None = None
        self._audio: AudioManager | None = None
        self._save_manager: SaveGameManager | None = None
        self._ink_runner: InkRunner | None = None
        self._loc: LocalizationManager | None = None
        self._cutscene_runner: CutsceneRunner | None = None
        self._ink_event_registry: InkEventRegistry | None = None
        self._hotspot_action_registry: HotspotActionRegistry | None = None
        self._input_action_registry: InputActionRegistry | None = None
        self._ui: UIContainer | None = None
        self._ui_manager: PriorityUIManager | None = None
        self._dialog_ui: DialogUIProtocol | None = None
        self._inventory_ui: InventoryUIProtocol | None = None
        self._menu_ui: MenuUIProtocol | None = None
        self._cursor_ui: CursorUIProtocol | None = None
        self._main_menu_factory: MainMenuViewFactory | None = None

    @classmethod
    def create(cls, *, config: PACGameConfig) -> Self:
        """Create a new builder instance for fluent chaining.

        Args:
            config: Complete game configuration profile.

        Returns:
            New GameEnvironmentBuilder instance.
        """
        return cls(config=config)

    def with_event_bus(self, *, event_bus: EventBus) -> Self:
        """Configure custom EventBus instance.

        Args:
            event_bus: The EventBus instance to use.

        Returns:
            Self instance for method chaining.
        """
        self._event_bus = event_bus
        return self

    def with_scene_manager(self, *, scene_manager: SceneManager) -> Self:
        """Configure custom SceneManager instance.

        Args:
            scene_manager: The SceneManager instance to use.

        Returns:
            Self instance for method chaining.
        """
        self._scene_manager = scene_manager
        return self

    def with_inventory(self, *, inventory: InventoryManager) -> Self:
        """Configure custom InventoryManager instance.

        Args:
            inventory: The InventoryManager instance to use.

        Returns:
            Self instance for method chaining.
        """
        self._inventory = inventory
        return self

    def with_player(self, *, player: PlayerCharacterEntity) -> Self:
        """Configure custom PlayerCharacterEntity instance.

        Args:
            player: The PlayerCharacterEntity instance to use.

        Returns:
            Self instance for method chaining.
        """
        self._player = player
        return self

    def with_audio(self, *, audio: AudioManager) -> Self:
        """Configure custom AudioManager instance.

        Args:
            audio: The AudioManager instance to use.

        Returns:
            Self instance for method chaining.
        """
        self._audio = audio
        return self

    def with_save_manager(self, *, save_manager: SaveGameManager) -> Self:
        """Configure custom SaveGameManager instance.

        Args:
            save_manager: The SaveGameManager instance to use.

        Returns:
            Self instance for method chaining.
        """
        self._save_manager = save_manager
        return self

    def with_ink_runner(self, *, ink_runner: InkRunner) -> Self:
        """Configure custom InkRunner instance.

        Args:
            ink_runner: The InkRunner instance to use.

        Returns:
            Self instance for method chaining.
        """
        self._ink_runner = ink_runner
        return self

    def with_localization(self, *, loc: LocalizationManager) -> Self:
        """Configure custom LocalizationManager instance.

        Args:
            loc: The LocalizationManager instance to use.

        Returns:
            Self instance for method chaining.
        """
        self._loc = loc
        return self

    def with_cutscene_runner(self, *, cutscene_runner: CutsceneRunner) -> Self:
        """Configure custom CutsceneRunner instance.

        Args:
            cutscene_runner: The CutsceneRunner instance to use.

        Returns:
            Self instance for method chaining.
        """
        self._cutscene_runner = cutscene_runner
        return self

    def with_ink_event_registry(self, *, registry: InkEventRegistry) -> Self:
        """Configure custom InkEventRegistry instance.

        Args:
            registry: The InkEventRegistry instance to use.

        Returns:
            Self instance for method chaining.
        """
        self._ink_event_registry = registry
        return self

    def with_hotspot_action_registry(self, *, registry: HotspotActionRegistry) -> Self:
        """Configure custom HotspotActionRegistry instance.

        Args:
            registry: The HotspotActionRegistry instance to use.

        Returns:
            Self instance for method chaining.
        """
        self._hotspot_action_registry = registry
        return self

    def with_input_action_registry(self, *, registry: InputActionRegistry) -> Self:
        """Configure custom InputActionRegistry instance.

        Args:
            registry: The InputActionRegistry instance to use.

        Returns:
            Self instance for method chaining.
        """
        self._input_action_registry = registry
        return self

    def with_ui(self, *, ui: UIContainer) -> Self:
        """Configure custom pre-assembled UIContainer instance.

        Args:
            ui: The pre-assembled UIContainer instance.

        Returns:
            Self instance for method chaining.
        """
        self._ui = ui
        return self

    def with_ui_manager(self, *, ui_manager: PriorityUIManager) -> Self:
        """Configure custom PriorityUIManager instance.

        Args:
            ui_manager: The PriorityUIManager instance to use.

        Returns:
            Self instance for method chaining.
        """
        self._ui_manager = ui_manager
        return self

    def with_dialog_ui(self, *, dialog_ui: DialogUIProtocol) -> Self:
        """Configure custom DialogUIProtocol instance.

        Args:
            dialog_ui: The DialogUIProtocol instance to use.

        Returns:
            Self instance for method chaining.
        """
        self._dialog_ui = dialog_ui
        return self

    def with_inventory_ui(self, *, inventory_ui: InventoryUIProtocol) -> Self:
        """Configure custom InventoryUIProtocol instance.

        Args:
            inventory_ui: The InventoryUIProtocol instance to use.

        Returns:
            Self instance for method chaining.
        """
        self._inventory_ui = inventory_ui
        return self

    def with_menu_ui(self, *, menu_ui: MenuUIProtocol) -> Self:
        """Configure custom MenuUIProtocol instance.

        Args:
            menu_ui: The MenuUIProtocol instance to use.

        Returns:
            Self instance for method chaining.
        """
        self._menu_ui = menu_ui
        return self

    def build_context(self) -> GameContext:
        """Construct a strongly-typed GameContext with all core engine subsystems.

        Returns:
            Fully initialized and typed GameContext instance.
        """
        return GameContextBuilder.build_context(
            config=self._config,
            event_bus=self._event_bus,
            scene_manager=self._scene_manager,
            inventory=self._inventory,
            player=self._player,
            audio=self._audio,
            save_manager=self._save_manager,
            ink_runner=self._ink_runner,
            loc=self._loc,
            cutscene_runner=self._cutscene_runner,
            ink_event_registry=self._ink_event_registry,
            hotspot_action_registry=self._hotspot_action_registry,
            input_action_registry=self._input_action_registry,
        )

    def build(self, *, context: GameContext | None = None) -> PACGameplayView:
        """Assemble GameContext, UI components, and return a fully wired PACGameplayView.

        Args:
            context: Optional pre-constructed GameContext.

        Returns:
            Fully assembled and wired PACGameplayView ready to run.
        """
        config = self._config
        ctx = context or self.build_context()
        resolved_ui_manager = self._ui_manager or PriorityUIManager()

        # Build modals and bars
        save_load_dialog, pause_dialog, resolved_ui = GameUIBuilder.build_ui(
            config=config,
            context=ctx,
            ui_manager=resolved_ui_manager,
            ui=self._ui,
            dialog_ui=self._dialog_ui,
            inventory_ui=self._inventory_ui,
            menu_ui=self._menu_ui,
            cursor_ui=self._cursor_ui,
        )

        hud_controller = HUDVisibilityController(
            menu_ui=resolved_ui.menu_ui,
            inventory_ui=resolved_ui.inventory_ui,
            is_dialog_active_fn=lambda: bool(resolved_ui.dialog_ui.is_visible if resolved_ui.dialog_ui else False),
            virtual_height=config.virtual_height,
        )

        camera_controller = CameraController(
            viewport_size=Dimension(width=config.virtual_width, height=config.virtual_height),
            world_size=Dimension(width=config.virtual_width, height=config.virtual_height),
            lerp_speed=5.0,
            deadzone=Dimension(width=160.0, height=80.0),
            pixel_snap=True,
        )
        camera_controller.set_target(target=ctx.player)

        resolved_cutscene_runner = ctx.cutscene_runner
        if resolved_cutscene_runner.camera_resolver is None:
            resolved_cutscene_runner.camera_resolver = camera_controller
        if resolved_cutscene_runner.dialog_trigger_fn is None:
            resolved_cutscene_runner.dialog_trigger_fn = lambda *, dialog_payload, speaker_name=None: (
                ctx.event_bus.publish(
                    event=TriggerDialogRequestedEvent(dialog_payload=dialog_payload, speaker_name=speaker_name)
                )
            )
        if resolved_cutscene_runner.is_dialog_active_fn is None:
            resolved_cutscene_runner.is_dialog_active_fn = lambda: (
                bool(resolved_ui.dialog_ui.is_visible if resolved_ui.dialog_ui else False)
                or resolved_ui_manager.has_active_modal()
            )

        presentation_ctx = PresentationContext(
            ui_manager=resolved_ui_manager,
            hud_controller=hud_controller,
            camera_controller=camera_controller,
        )

        return PACGameplayView(
            context=ctx,
            presentation=presentation_ctx,
        )

    def with_cursor_ui(self, *, cursor_ui: CursorUIProtocol) -> Self:
        """Configure a custom CursorUIProtocol implementation.

        Args:
            cursor_ui: Custom cursor overlay conforming to CursorUIProtocol.

        Returns:
            Self instance for method chaining.
        """
        self._cursor_ui = cursor_ui
        return self

    def with_main_menu_view(self, *, main_menu_factory: MainMenuViewFactory) -> Self:
        """Configure a custom startup main menu view factory.

        Args:
            main_menu_factory: Callable constructing an Arcade View conforming to MainMenuViewProtocol.

        Returns:
            Self instance for method chaining.
        """
        self._main_menu_factory = main_menu_factory
        return self

    def build_main_menu(
        self,
        *,
        context: GameContext | None = None,
        on_play: Callable[[], None] | None = None,
        on_load_slot: LoadSlotCallback | None = None,
        on_quit: Callable[[], None] | None = None,
    ) -> arcade.View:
        """Assemble the startup main menu view wired to gameplay transition callbacks.

        Args:
            context: Optional pre-constructed GameContext shared across menu and gameplay views.
            on_play: Optional custom callback invoked when starting a new game.
            on_load_slot: Optional custom callback invoked when loading a saved slot.
            on_quit: Optional custom callback invoked when quitting the game.

        Returns:
            Configured startup main menu Arcade View (default PACMainMenuView or custom factory output).
        """
        ctx = context or self.build_context()
        view_holder: list[arcade.View] = []

        def _transition_to_gameplay() -> PACGameplayView:
            gameplay_view = self.build(context=ctx)
            active_window = view_holder[0].window if view_holder else None
            if active_window is not None:
                active_window.show_view(new_view=gameplay_view)
            gameplay_view.setup()
            return gameplay_view

        def _default_on_play() -> None:
            _transition_to_gameplay()

        def _default_on_load_slot(*, slot_id: str) -> None:
            _transition_to_gameplay()
            ctx.event_bus.publish(event=LoadGameRequestedEvent(slot_id=slot_id))

        def _default_on_quit() -> None:
            active_window = view_holder[0].window if view_holder else None
            if active_window is not None:
                active_window.close()

        resolved_on_play = on_play if on_play is not None else _default_on_play
        resolved_on_load = on_load_slot if on_load_slot is not None else _default_on_load_slot
        resolved_on_quit = on_quit if on_quit is not None else _default_on_quit

        if self._main_menu_factory is not None:
            menu_view = self._main_menu_factory(
                context=ctx,
                on_play=resolved_on_play,
                on_load_slot=resolved_on_load,
                on_quit=resolved_on_quit,
            )
        else:
            menu_view = PACMainMenuView(
                context=ctx,
                on_play=resolved_on_play,
                on_load_slot=resolved_on_load,
                on_quit=resolved_on_quit,
            )

        view_holder.append(menu_view)
        return menu_view

    def build_start_view(self, *, context: GameContext | None = None) -> arcade.View:
        """Build the initial application view respecting config.main_menu.enabled.

        Args:
            context: Optional pre-constructed GameContext.

        Returns:
            Startup main menu view when main_menu.enabled is True, otherwise PACGameplayView.
        """
        if self._config.main_menu.enabled:
            return self.build_main_menu(context=context)
        return self.build(context=context)

    @classmethod
    def build_default(cls, *, config: PACGameConfig, context: GameContext | None = None) -> PACGameplayView:
        """Convenience factory helper to build a PACGameplayView using default settings.

        Args:
            config: Complete game configuration profile.
            context: Optional pre-constructed GameContext.

        Returns:
            Fully assembled PACGameplayView.
        """
        return cls.create(config=config).build(context=context)

    @classmethod
    def build_context_default(cls, *, config: PACGameConfig) -> GameContext:
        """Convenience factory helper to build a default GameContext.

        Args:
            config: Complete game configuration profile.

        Returns:
            Fully initialized GameContext.
        """
        return cls.create(config=config).build_context()
