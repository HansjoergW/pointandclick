"""Preview bootstrap helper configuring and launching Arcade window for preview mode."""

import logging
from pathlib import Path

import arcade

from pacframework.builder.environment_builder import GameEnvironmentBuilder
from pacframework.core.engine.game_config import PACGameConfig
from pacframework.core.events.scene import SceneChangeRequestedEvent
from pacframework.core.events.system import GameLoadedEvent
from pacframework.core.savegame.models import SaveGameDataModel
from pacframework.presentation.views.gameplay_view import PACGameplayView

logger = logging.getLogger(__name__)


def create_preview_environment(
    *,
    project_root: Path,
    scene_id: str,
    state_payload: SaveGameDataModel | None = None,
    isolate_scene: bool = True,
    disable_menu: bool = True,
) -> tuple[PACGameConfig, PACGameplayView]:
    """Assemble PACGameConfig and PACGameplayView customized for scene preview.

    Args:
        project_root: Project root containing assets/config.
        scene_id: Scene ID to load.
        state_payload: Optional serialized state payload to restore.
        isolate_scene: Whether to suppress scene exit transitions.
        disable_menu: Whether to disable in-game menu chrome.

    Returns:
        Tuple of (PACGameConfig, PACGameplayView).
    """
    config_yaml = project_root / "assets" / "config" / "game_config.yaml"
    config_file = config_yaml if config_yaml.is_file() else (project_root / "assets" / "config" / "game_config.json")
    config = PACGameConfig.from_file(path=config_file, base_dir=project_root)

    # Override starting scene with preview scene
    config.gameplay.starting_scene = scene_id

    # Build gameplay view
    gameplay_view = GameEnvironmentBuilder.build_default(config=config)

    # Configure isolation if requested
    if isolate_scene:

        def _suppress_scene_change(*, event: SceneChangeRequestedEvent) -> None:
            # Only suppress if a scene is already active and the event wants to navigate to another scene
            current_scene = gameplay_view.context.scene_manager.current_scene
            if current_scene is not None and event.target_scene != current_scene.id:
                object.__setattr__(event, "suppressed", True)
                logger.info(
                    "Scene transition from '%s' to '%s' suppressed in preview mode.",
                    current_scene.id,
                    event.target_scene,
                )

        gameplay_view.event_bus.subscribe(
            event_type=SceneChangeRequestedEvent,
            handler=_suppress_scene_change,
            priority=100,
        )

    # Apply injected state payload if provided
    if state_payload is not None:

        def _restore_on_setup() -> None:
            # Publish GameLoadedEvent to restore inventory and facing
            gameplay_view.event_bus.publish(event=GameLoadedEvent(slot_id="preview", state=state_payload))
            # Override player coordinates directly if specified
            spawn_x, spawn_y = state_payload.player_position
            gameplay_view.player.x = float(spawn_x)
            gameplay_view.player.y = float(spawn_y)

        original_setup = gameplay_view.setup

        def _wrapped_setup() -> None:
            original_setup()
            _restore_on_setup()

        gameplay_view.setup = _wrapped_setup  # type: ignore[method-assign]

    return config, gameplay_view


def launch_preview_window(
    *,
    project_root: Path,
    scene_id: str,
    state_payload: SaveGameDataModel | None = None,
    isolate_scene: bool = True,
    disable_menu: bool = True,
    visible: bool = True,
) -> None:
    """Initialize Arcade Window and run game loop for preview mode.

    Args:
        project_root: Project root directory.
        scene_id: Scene ID to preview.
        state_payload: Optional SaveGameDataModel payload.
        isolate_scene: Whether to suppress scene exits.
        disable_menu: Whether to disable in-game menus.
        visible: Whether the window is visible.
    """
    config, gameplay_view = create_preview_environment(
        project_root=project_root,
        scene_id=scene_id,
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

        def setup(self) -> None:
            self.show_view(new_view=self.gameplay_view)
            self.gameplay_view.setup()

    window = PreviewWindow()
    window.setup()
    if visible:
        arcade.run()
