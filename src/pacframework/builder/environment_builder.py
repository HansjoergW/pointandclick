"""Environment Builder assembling GameContext, UI components, and PACGameplayView."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import TYPE_CHECKING, Any

from pacframework.core.audio import AudioManager
from pacframework.core.context import GameContext
from pacframework.core.engine import PACGameConfig
from pacframework.core.events import (
    DialogType,
    LoadGameRequestedEvent,
    OpenDialogRequestedEvent,
    PauseStateChangedEvent,
    SaveGameRequestedEvent,
    TogglePauseRequestedEvent,
    TriggerDialogRequestedEvent,
)
from pacframework.core.events.bus import EventBus
from pacframework.core.i18n.localization_manager import LocalizationManager
from pacframework.core.inventory import InventoryManager
from pacframework.core.narrative.cutscene_runner import CutsceneRunner
from pacframework.core.narrative.ink_runner import InkRunner
from pacframework.core.navigation.geometry import Dimension, Point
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
from pacframework.presentation.context import PresentationContext
from pacframework.presentation.ui.container import UIContainer
from pacframework.presentation.ui.dialog_ui import DefaultDialogUI
from pacframework.presentation.ui.hud_visibility_controller import HUDVisibilityController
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
from pacframework.rendering.animation.lpc import LPCSpriteSheet

if TYPE_CHECKING:
    from pacframework.presentation.views.gameplay_view import PACGameplayView

logger = logging.getLogger(__name__)


class GameEnvironmentBuilder:
    """Builder for assembling GameContext, UI components, and PACGameplayView from configuration."""

    @classmethod
    def build_context(
        cls,
        *,
        config: PACGameConfig,
        event_bus: EventBus | None = None,
        scene_manager: SceneManager | None = None,
        inventory: InventoryManager | None = None,
        player: PlayerCharacterEntity | None = None,
        audio: AudioManager | None = None,
        audio_manager: AudioManager | None = None,
        save_manager: SaveGameManager | None = None,
        ink_runner: InkRunner | None = None,
        loc: LocalizationManager | None = None,
        cutscene_runner: CutsceneRunner | None = None,
        ink_event_registry: InkEventRegistry | None = None,
        hotspot_action_registry: HotspotActionRegistry | None = None,
        input_action_registry: InputActionRegistry | None = None,
    ) -> GameContext:
        """Construct a strongly-typed GameContext with all core engine subsystems.

        Args:
            config: Complete game configuration profile.
            event_bus: Optional custom EventBus instance.
            scene_manager: Optional custom SceneManager instance.
            inventory: Optional custom InventoryManager instance.
            player: Optional custom PlayerCharacterEntity instance.
            audio: Optional custom AudioManager instance.
            audio_manager: Alias for audio parameter.
            save_manager: Optional custom SaveGameManager instance.
            ink_runner: Optional custom InkRunner instance.
            loc: Optional custom LocalizationManager instance.
            cutscene_runner: Optional custom CutsceneRunner instance.
            ink_event_registry: Optional custom InkEventRegistry instance.
            hotspot_action_registry: Optional custom HotspotActionRegistry instance.
            input_action_registry: Optional custom InputActionRegistry instance.

        Returns:
            Fully initialized and typed GameContext instance.
        """
        bus = event_bus or EventBus()
        resolved_loc = cls._init_localization(config=config, loc=loc)
        resolved_ink = ink_runner or InkRunner()

        context_holder: list[GameContext | None] = [None]

        def condition_evaluator(*, var_name: str) -> bool:
            ctx = context_holder[0]
            if ctx is not None:
                return ctx.evaluate_condition_variable(var_name=var_name)
            return False

        eval_fn = lambda var_name: condition_evaluator(var_name=var_name)  # ruff: ignore[lambda-assignment]

        resolved_scene_mgr = scene_manager or SceneManager(
            scenes_path=config.scenes_dir,
            assets_path=config.assets_dir,
            condition_evaluator=eval_fn,
        )
        if resolved_scene_mgr.condition_evaluator is None:
            resolved_scene_mgr.condition_evaluator = eval_fn

        resolved_inventory = inventory or InventoryManager(items_file=config.items_file, loc=resolved_loc)
        if resolved_inventory.loc is None and resolved_loc is not None:
            resolved_inventory.loc = resolved_loc

        resolved_player = cls._init_player(config=config, player=player)
        resolved_save = save_manager or SaveGameManager(save_dir=config.save_directory, max_slots=config.max_slots)

        resolved_ink_events = ink_event_registry or ink_event_registry_singleton
        resolved_hotspots = hotspot_action_registry or hotspot_action_registry_singleton
        resolved_inputs = (
            input_action_registry if input_action_registry is not None else input_action_registry_singleton.copy()
        )
        if config.controls.keybindings:
            resolved_inputs.apply_config(keybindings=config.controls.keybindings)

        resolved_audio = (
            audio
            or audio_manager
            or AudioManager(
                master_volume=config.audio.master_volume,
                music_volume=config.audio.music_volume,
                ambience_volume=config.audio.ambience_volume,
                sfx_volume=config.audio.sfx_volume,
                ui_volume=config.audio.ui_volume,
                voice_volume=config.audio.voice_volume,
                muted=config.audio.mute,
            )
        )

        resolved_cutscene = cutscene_runner or CutsceneRunner(entity_resolver=resolved_scene_mgr)

        ctx = GameContext(
            config=config,
            event_bus=bus,
            scene_manager=resolved_scene_mgr,
            inventory=resolved_inventory,
            player=resolved_player,
            audio=resolved_audio,
            save_manager=resolved_save,
            ink_runner=resolved_ink,
            loc=resolved_loc,
            cutscene_runner=resolved_cutscene,
            ink_event_registry=resolved_ink_events,
            hotspot_action_registry=resolved_hotspots,
            input_action_registry=resolved_inputs,
        )
        context_holder[0] = ctx
        return ctx

    @classmethod
    def build(
        cls,
        *,
        config: PACGameConfig,
        context: GameContext | None = None,
        ui: UIContainer | None = None,
        ui_manager: PriorityUIManager | None = None,
        dialog_ui: DialogUIProtocol | None = None,
        inventory_ui: InventoryUIProtocol | None = None,
        menu_ui: MenuUIProtocol | None = None,
        **context_overrides: Any,
    ) -> PACGameplayView:
        """Assemble GameContext, UI components, and return a fully wired PACGameplayView.

        Args:
            config: Complete game configuration profile.
            context: Optional pre-constructed GameContext.
            ui: Optional pre-assembled UIContainer holding presentation bars.
            ui_manager: Optional custom PriorityUIManager instance.
            dialog_ui: Optional custom DialogUIProtocol instance.
            inventory_ui: Optional custom InventoryUIProtocol instance.
            menu_ui: Optional custom MenuUIProtocol instance.
            **context_overrides: Optional overrides passed to build_context if context is not provided.

        Returns:
            Fully assembled and wired PACGameplayView ready to run.
        """
        from pacframework.presentation.views.gameplay_view import PACGameplayView

        ctx = context or cls.build_context(config=config, **context_overrides)
        resolved_ui_manager = ui_manager or PriorityUIManager()

        # Build modals and bars
        save_load_dialog, pause_dialog, resolved_ui = cls._build_ui(
            config=config,
            context=ctx,
            ui_manager=resolved_ui_manager,
            ui=ui,
            dialog_ui=dialog_ui,
            inventory_ui=inventory_ui,
            menu_ui=menu_ui,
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

        view = PACGameplayView(
            context=ctx,
            presentation=presentation_ctx,
        )
        return view

    @classmethod
    def _init_localization(
        cls,
        *,
        config: PACGameConfig,
        loc: LocalizationManager | None,
    ) -> LocalizationManager | None:
        if loc is not None:
            return loc
        if config.i18n_dir is not None:
            return LocalizationManager(i18n_dir=config.i18n_dir, default_language=config.default_language)
        return None

    @classmethod
    def _init_player(
        cls,
        *,
        config: PACGameConfig,
        player: PlayerCharacterEntity | None,
    ) -> PlayerCharacterEntity:
        if player is not None:
            return player
        animator = LPCSpriteSheet(sheet_path=config.player_spritesheet)
        start_x, start_y = config.player_start_position
        return PlayerCharacterEntity(position=Point(x=start_x, y=start_y), animator=animator)

    @classmethod
    def _resolve_audio_path(cls, *, config: PACGameConfig, path_str: str) -> Path:
        p = Path(path_str)
        if p.is_absolute():
            return p
        root_name = config.assets_dir.name
        if p.parts and p.parts[0] == root_name:
            candidate = config.assets_dir.parent / p
            if candidate.exists():
                return candidate
        return config.assets_dir / p

    @classmethod
    def _build_ui(
        cls,
        *,
        config: PACGameConfig,
        context: GameContext,
        ui_manager: PriorityUIManager,
        ui: UIContainer | None,
        dialog_ui: DialogUIProtocol | None,
        inventory_ui: InventoryUIProtocol | None,
        menu_ui: MenuUIProtocol | None,
    ) -> tuple[SaveLoadModalUI, PauseModalUI, UIContainer]:
        def _handle_dialog_close() -> None:
            if ui_manager.has_active_modal():
                ui_manager.pop_modal()

        save_load_dialog = SaveLoadModalUI(
            save_manager=context.save_manager,
            screen_width=config.virtual_width,
            screen_height=config.virtual_height,
            loc=context.loc,
            on_save_slot=lambda slot_id: context.event_bus.publish(event=SaveGameRequestedEvent(slot_id=slot_id)),
            on_load_slot=lambda slot_id: context.event_bus.publish(event=LoadGameRequestedEvent(slot_id=slot_id)),
            on_close=_handle_dialog_close,
        )

        def _handle_pause_close() -> None:
            context.event_bus.publish(event=PauseStateChangedEvent(is_paused=False))
            _handle_dialog_close()

        pause_dialog = PauseModalUI(
            screen_width=config.virtual_width,
            screen_height=config.virtual_height,
            loc=context.loc,
            on_close=_handle_pause_close,
        )

        if ui is not None:
            resolved_dialog_ui = ui.dialog_ui
            resolved_inventory_ui = ui.inventory_ui
            resolved_menu_ui = ui.menu_ui
        else:
            resolved_dialog_ui = dialog_ui or DefaultDialogUI(
                box_height=90, margin=10, screen_width=config.virtual_width, loc=context.loc
            )
            resolved_inventory_ui = inventory_ui or DefaultInventoryUI(
                inventory=context.inventory,
                bar_height=45,
                slot_width=110,
                screen_size=(config.virtual_width, config.virtual_height),
                loc=context.loc,
                event_bus=context.event_bus,
            )
            resolved_menu_ui = menu_ui or DefaultMenuUI(
                bar_height=35,
                screen_width=config.virtual_width,
                screen_height=config.virtual_height,
                loc=context.loc,
                on_save=lambda: context.event_bus.publish(event=OpenDialogRequestedEvent(dialog_type=DialogType.SAVE)),
                on_load=lambda: context.event_bus.publish(event=OpenDialogRequestedEvent(dialog_type=DialogType.LOAD)),
                on_pause=lambda: context.event_bus.publish(event=TogglePauseRequestedEvent()),
                on_action_sound=lambda: (
                    context.audio.play_ui(
                        file_path=cls._resolve_audio_path(config=config, path_str=config.audio.ui_click_sound)
                    )
                    if context.audio and config.audio.ui_click_sound
                    else None
                ),
            )

        ui_manager.register_element(element=resolved_inventory_ui)
        ui_manager.register_element(element=resolved_menu_ui)
        ui_manager.register_element(element=resolved_dialog_ui)
        ui_manager.register_element(element=save_load_dialog)
        ui_manager.register_element(element=pause_dialog)

        ui_container = UIContainer(
            inventory_ui=resolved_inventory_ui,
            dialog_ui=resolved_dialog_ui,
            menu_ui=resolved_menu_ui,
        )
        return save_load_dialog, pause_dialog, ui_container
