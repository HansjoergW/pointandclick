"""Preview bootstrap helper configuring and launching Arcade window for preview mode."""

import json
import logging
from pathlib import Path
from typing import Any

import arcade

from pacframework.builder.environment_builder import GameEnvironmentBuilder
from pacframework.core.engine.game_config import PACGameConfig
from pacframework.core.events.cutscene import CutsceneStartRequestedEvent
from pacframework.core.events.system import GameLoadedEvent
from pacframework.core.navigation.geometry import Point
from pacframework.core.savegame.models import SaveGameDataModel
from pacframework.presentation.views.gameplay_view import PACGameplayView

logger = logging.getLogger(__name__)


def _apply_preview_player_position(*, gameplay_view: PACGameplayView, state_payload: SaveGameDataModel) -> None:
    """Apply preview player coordinates and facing direction when spawn override is active."""
    use_spawn_position = True
    if state_payload.custom_data and "use_spawn_position" in state_payload.custom_data:
        use_spawn_position = bool(state_payload.custom_data["use_spawn_position"])

    if use_spawn_position:
        spawn_x, spawn_y = state_payload.player_position
        gameplay_view.player.set_position(position=Point(x=float(spawn_x), y=float(spawn_y)))
    gameplay_view.player.current_direction = str(state_payload.player_facing)


def _inject_preview_narrative_variables(*, gameplay_view: PACGameplayView, state_payload: SaveGameDataModel) -> None:
    """Inject preview Ink narrative variables from state_payload into the Ink runner."""
    if not gameplay_view.ink_runner.story:
        return

    narrative_vars: dict[str, Any] = {}
    if state_payload.custom_data and "narrative_variables" in state_payload.custom_data:
        raw_vars = state_payload.custom_data["narrative_variables"]
        if isinstance(raw_vars, dict):
            narrative_vars = raw_vars
    elif state_payload.ink_state and isinstance(state_payload.ink_state, str):
        try:
            parsed = json.loads(state_payload.ink_state)
            if isinstance(parsed, dict):
                narrative_vars = parsed
        except (json.JSONDecodeError, ValueError) as parse_err:
            logger.debug("Could not parse ink_state as JSON dictionary: %s", parse_err)

    for var_name, var_val in narrative_vars.items():
        try:
            gameplay_view.ink_runner.set_variable(var_name=var_name, value=var_val)
            logger.info("Injected preview Ink variable '%s' = %s", var_name, var_val)
        except Exception as err:
            logger.warning("Could not set preview Ink variable '%s': %s", var_name, err)


def _inject_preview_state(*, gameplay_view: PACGameplayView, state_payload: SaveGameDataModel) -> None:
    """Restore coordinates, facing, inventory, and narrative variables for preview simulation."""
    # Publish GameLoadedEvent to restore inventory and facing
    gameplay_view.event_bus.publish(event=GameLoadedEvent(slot_id="preview", state=state_payload))

    _apply_preview_player_position(gameplay_view=gameplay_view, state_payload=state_payload)
    _inject_preview_narrative_variables(gameplay_view=gameplay_view, state_payload=state_payload)

    # Trigger optional initial cutscene override from preview configuration
    if state_payload.custom_data and "initial_cutscene_override" in state_payload.custom_data:
        override_id = state_payload.custom_data["initial_cutscene_override"]
        scene = gameplay_view.scene_manager.current_scene
        if isinstance(override_id, str) and scene is not None and override_id in scene.cutscenes:
            gameplay_view.event_bus.publish(
                event=CutsceneStartRequestedEvent(
                    cutscene_id=override_id,
                    steps=scene.cutscenes[override_id],
                )
            )


def create_preview_environment(
    *,
    project_root: Path,
    scene_id: str,
    scene_file: Path | None = None,
    scene_bundle_dir: Path | None = None,
    state_payload: SaveGameDataModel | None = None,
    isolate_scene: bool = True,
    disable_menu: bool = True,
) -> tuple[PACGameConfig, PACGameplayView]:
    """Assemble PACGameConfig and PACGameplayView customized for scene preview.

    Args:
        project_root: Project root containing assets/config.
        scene_id: Scene ID to load.
        scene_file: Optional explicit file path to scene definition (e.g. staged scene).
        scene_bundle_dir: Optional explicit Scene Bundle directory for staged scene asset resolution.
        state_payload: Optional serialized state payload to restore.
        isolate_scene: Whether to suppress scene exit transitions.
        disable_menu: Whether to disable in-game menu chrome.

    Returns:
        Tuple of (PACGameConfig, PACGameplayView).
    """
    config_file = PACGameConfig.find_config_in_project(project_root=project_root)
    config = PACGameConfig.from_file(path=config_file, base_dir=project_root)

    # Override starting scene and configure preview flags declaratively via GameplayConfig
    config.gameplay.starting_scene = scene_id
    config.gameplay.scene_file_override = scene_file
    config.gameplay.scene_bundle_dir = scene_bundle_dir
    config.gameplay.allow_scene_transitions = not isolate_scene
    config.gameplay.allow_menu = not disable_menu

    # Build gameplay view
    gameplay_view = GameEnvironmentBuilder.build_default(config=config)

    if state_payload is not None:
        original_setup = gameplay_view.setup

        def _wrapped_setup() -> None:
            original_setup()
            _inject_preview_state(gameplay_view=gameplay_view, state_payload=state_payload)

        gameplay_view.setup = _wrapped_setup  # type: ignore[method-assign]

    return config, gameplay_view


def launch_preview_window(
    *,
    project_root: Path,
    scene_id: str,
    scene_file: Path | None = None,
    scene_bundle_dir: Path | None = None,
    state_payload: SaveGameDataModel | None = None,
    isolate_scene: bool = True,
    disable_menu: bool = True,
    visible: bool = True,
) -> None:
    """Initialize Arcade Window and run game loop for preview mode.

    Args:
        project_root: Project root directory.
        scene_id: Scene ID to preview.
        scene_file: Optional explicit file path to scene definition (e.g. staged scene).
        scene_bundle_dir: Optional explicit Scene Bundle directory for staged scene asset resolution.
        state_payload: Optional SaveGameDataModel payload.
        isolate_scene: Whether to suppress scene exits.
        disable_menu: Whether to disable in-game menus.
        visible: Whether the window is visible.
    """
    config, gameplay_view = create_preview_environment(
        project_root=project_root,
        scene_id=scene_id,
        scene_file=scene_file,
        scene_bundle_dir=scene_bundle_dir,
        state_payload=state_payload,
        isolate_scene=isolate_scene,
        disable_menu=disable_menu,
    )

    class PreviewWindow(arcade.Window):
        def __init__(self) -> None:
            super().__init__(
                width=config.window_width,
                height=config.window_height,
                title=f"{config.screen_title} — [Preview: {scene_id}]",
                fullscreen=config.fullscreen,
                visible=visible,
            )
            arcade.set_background_color(color=arcade.color.BLACK)
            self.gameplay_view = gameplay_view
            self.gameplay_view.background_color = arcade.color.BLACK

        def setup(self) -> None:
            self.show_view(new_view=self.gameplay_view)
            self.gameplay_view.setup()

    window = PreviewWindow()
    window.setup()
    if visible:
        arcade.run()
