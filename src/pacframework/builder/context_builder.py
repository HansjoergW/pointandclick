"""Context Builder assembling core engine subsystems into a strongly-typed GameContext."""

from pacframework.core.audio import AudioManager
from pacframework.core.context import GameContext
from pacframework.core.engine import PACGameConfig
from pacframework.core.events.bus import EventBus
from pacframework.core.i18n.localization_manager import LocalizationManager
from pacframework.core.inventory import InventoryManager
from pacframework.core.narrative.cutscene_runner import CutsceneRunner
from pacframework.core.narrative.ink_runner import InkRunner
from pacframework.core.navigation.geometry import Point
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
from pacframework.rendering.animation.manifest import ManifestSpriteSheet


class GameContextBuilder:
    """Builder assembling GameContext with default or overridden engine subsystems."""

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

        def eval_fn(var_name: str) -> bool:  # ruff: ignore[too-many-positional-arguments]
            return condition_evaluator(var_name=var_name)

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

        resolved_audio = audio or AudioManager(
            master_volume=config.audio.master_volume,
            music_volume=config.audio.music_volume,
            ambience_volume=config.audio.ambience_volume,
            sfx_volume=config.audio.sfx_volume,
            ui_volume=config.audio.ui_volume,
            voice_volume=config.audio.voice_volume,
            muted=config.audio.mute,
        )

        resolved_cutscene = cutscene_runner or CutsceneRunner(entity_resolver=resolved_scene_mgr, event_bus=bus)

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
    def _init_localization(
        cls,
        *,
        config: PACGameConfig,
        loc: LocalizationManager | None,
    ) -> LocalizationManager | None:
        if loc is not None:
            return loc
        if config.i18n_dir is not None:
            return LocalizationManager(
                i18n_dir=config.i18n_dir,
                default_language=config.default_language,
                scenes_dir=config.scenes_dir,
            )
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
        animator = ManifestSpriteSheet(manifest_path=config.player_sprite)
        start_x, start_y = config.player_start_position
        return PlayerCharacterEntity(position=Point(x=start_x, y=start_y), animator=animator)
