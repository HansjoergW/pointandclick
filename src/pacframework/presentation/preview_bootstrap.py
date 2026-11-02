"""Preview bootstrap helper configuring and launching Arcade window for preview mode."""

import json
import logging
from pathlib import Path
from typing import Any

import arcade

from pacframework.builder.environment_builder import GameEnvironmentBuilder
from pacframework.core.engine.game_config import PACGameConfig
from pacframework.core.events.system import GameLoadedEvent
from pacframework.core.navigation.geometry import Point
from pacframework.core.savegame.models import SaveGameDataModel
from pacframework.presentation.views.gameplay_view import PACGameplayView

logger = logging.getLogger(__name__)


def _inject_preview_state(*, gameplay_view: PACGameplayView, state_payload: SaveGameDataModel) -> None:
    """Restore coordinates, facing, inventory, and narrative variables for preview simulation."""
    # Publish GameLoadedEvent to restore inventory and facing
    gameplay_view.event_bus.publish(event=GameLoadedEvent(slot_id="preview", state=state_payload))

    # Override player coordinates and facing directly if specified
    spawn_x, spawn_y = state_payload.player_position
    gameplay_view.player.set_position(position=Point(x=float(spawn_x), y=float(spawn_y)))
    gameplay_view.player.current_direction = str(state_payload.player_facing)

    # Explicitly inject narrative variables into Ink story runner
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


def create_preview_environment(
    *,
    project_root: Path,
    scene_id: str,
    scene_file: Path | None = None,
    state_payload: SaveGameDataModel | None = None,
    isolate_scene: bool = True,
    disable_menu: bool = True,
) -> tuple[PACGameConfig, PACGameplayView]:
    """Assemble PACGameConfig and PACGameplayView customized for scene preview.

    Args:
        project_root: Project root containing assets/config.
        scene_id: Scene ID to load.
        scene_file: Optional explicit file path to scene definition (e.g. staged scene).
        state_payload: Optional serialized state payload to restore.
        isolate_scene: Whether to suppress scene exit transitions.
        disable_menu: Whether to disable in-game menu chrome.

    Returns:
        Tuple of (PACGameConfig, PACGameplayView).
    """
    config_file = PACGameConfig.find_config_in_project(project_root=project_root)
    config = PACGameConfig.from_file(path=config_file, base_dir=project_root)

    # Override starting scene and configure scene isolation via config
    config.gameplay.starting_scene = scene_id
    if isolate_scene:
        config.gameplay.allow_scene_transitions = False

    # Build gameplay view
    gameplay_view = GameEnvironmentBuilder.build_default(config=config)

    # If an explicit scene file (such as a staged scene) is provided, override initial scene loading
    if scene_file is not None:
        original_setup = gameplay_view.setup

        def _staged_scene_setup() -> None:
            # Load scene directly from explicit file path (e.g. staged scene)
            staged_scene = gameplay_view.scene_manager.load_scene_from_file(path=scene_file)
            # Re-register player on loaded scene
            gameplay_view.player.perspective_scaling = staged_scene.player.perspective_scaling
            gameplay_view.player.waypoints.clear()
            gameplay_view.player.on_arrival = None
            gameplay_view.scene_manager.register_entity(entity_id="player", entity=gameplay_view.player)

            # Notify UI and subsystems (populates scene_section scenery renderers & animators)
            from pacframework.core.events.scene import SceneChangedEvent

            gameplay_view.event_bus.publish(
                event=SceneChangedEvent(
                    old_scene_id=None,
                    new_scene_id=scene_id,
                    scene=staged_scene,
                )
            )

            # Position player at scene entrance or default start point
            spawn_pos = staged_scene.player.start_point
            if spawn_pos is not None:
                gameplay_view.player.set_position(position=spawn_pos)

            if state_payload is not None:
                _inject_preview_state(gameplay_view=gameplay_view, state_payload=state_payload)

        gameplay_view.setup = _staged_scene_setup  # type: ignore[method-assign]
    elif state_payload is not None:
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
        state_payload: Optional SaveGameDataModel payload.
        isolate_scene: Whether to suppress scene exits.
        disable_menu: Whether to disable in-game menus.
        visible: Whether the window is visible.
    """
    config, gameplay_view = create_preview_environment(
        project_root=project_root,
        scene_id=scene_id,
        scene_file=scene_file,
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
