"""Subcommand 'pac preview' to run a scene preview with state injection."""

import json
import logging
from pathlib import Path

import click

from pacframework.core.savegame.models import SaveGameDataModel

logger = logging.getLogger(__name__)


@click.command(
    name="preview",
    help="Launch an isolated scene preview in the game engine with optional state injection.",
)
@click.option(
    "--project",
    "-p",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=".",
    help="Game project root directory.",
)
@click.option(
    "--scene",
    "-s",
    type=str,
    required=False,
    help="Target scene ID to preview.",
)
@click.option(
    "--state-file",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=None,
    help="Optional path to a SaveGameDataModel JSON state file.",
)
@click.option(
    "--scene-file",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=None,
    help="Optional path to a specific scene YAML/JSON file (e.g. staged scene).",
)
@click.option(
    "--scene-bundle-dir",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=None,
    help="Optional Scene Bundle directory for resolving scene-local assets when --scene-file is staged.",
)
@click.option(
    "--isolate-scene/--no-isolate-scene",
    default=True,
    help="Suppress scene change transitions to stay inside the previewed scene.",
)
@click.option(
    "--disable-menu/--no-disable-menu",
    default=True,
    help="Disable in-game menu modals and ESC hotkey during preview.",
)
def preview_cmd(
    *,
    project: Path,
    scene: str | None,
    state_file: Path | None,
    scene_file: Path | None = None,
    scene_bundle_dir: Path | None = None,
    isolate_scene: bool,
    disable_menu: bool,
) -> None:
    """Run scene preview with simulation context injection.

    Args:
        project: Project root directory.
        scene: Target scene ID to preview.
        state_file: Optional path to SaveGameDataModel JSON.
        scene_file: Optional explicit scene definition file path (e.g. staged scene).
        isolate_scene: Suppress scene exit transitions.
        disable_menu: Disable in-game menu modals and ESC hotkey.
    """
    from pacframework.presentation.preview_bootstrap import launch_preview_window

    state_payload: SaveGameDataModel | None = None
    if state_file is not None:
        raw_text = state_file.read_text(encoding="utf-8")
        data = json.loads(raw_text)
        state_payload = SaveGameDataModel.model_validate(data)

    target_scene = scene
    if target_scene is None and state_payload is not None:
        target_scene = state_payload.scene_id

    if not target_scene and scene_file is not None:
        from pacframework.core.json.loader import SceneLoader

        target_scene = SceneLoader.load_scene_from_file(path=scene_file).id

    if not target_scene:
        raise click.UsageError(
            "Must specify either --scene, --scene-file, or provide a --state-file containing a scene_id."
        )

    launch_preview_window(
        project_root=project,
        scene_id=target_scene,
        scene_file=scene_file,
        scene_bundle_dir=scene_bundle_dir,
        state_payload=state_payload,
        isolate_scene=isolate_scene,
        disable_menu=disable_menu,
    )
