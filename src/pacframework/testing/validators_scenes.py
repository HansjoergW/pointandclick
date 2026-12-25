"""Validation helpers for Scene Bundles, scene-local asset paths, and unique drawing identifiers."""

from pathlib import Path
from typing import Any

from pacframework.core.engine.game_config import PACGameConfig
from pacframework.core.json.loader import SceneLoader, load_data_file
from pacframework.core.scene.models import SceneModel


def _iter_scenery_asset_paths(*, scene: SceneModel) -> list[str]:
    """Collect relative visual asset paths from a SceneModel's scenery section."""
    paths: list[str] = []
    if scene.scenery.background_image:
        paths.append(scene.scenery.background_image)
    if scene.scenery.foreground_image:
        paths.append(scene.scenery.foreground_image)
    paths.extend(layer.image for layer in scene.scenery.layers if layer.image)
    for drawing in scene.scenery.drawings:
        image = drawing.model_dump().get("image")
        if isinstance(image, str) and image.strip():
            paths.append(image)
    return paths


def _iter_audio_asset_paths(*, scene: SceneModel) -> list[str]:
    """Collect relative audio asset paths from a SceneModel's bgm and audio sections."""
    paths: list[str] = [scene.bgm] if scene.bgm else []
    if scene.audio is None:
        return paths
    for track in (scene.audio.music, scene.audio.ambience):
        if isinstance(track, str):
            paths.append(track)
        elif track is not None:
            paths.append(track.file)
    paths.extend(emitter.file for emitter in scene.audio.emitters)
    return paths


def _iter_scene_asset_paths(*, scene: SceneModel) -> list[str]:
    """Collect all relative asset paths referenced by a SceneModel."""
    return _iter_scenery_asset_paths(scene=scene) + _iter_audio_asset_paths(scene=scene)


def validate_scene_bundles(*, config: PACGameConfig) -> None:
    """Validate Scene Bundle discovery, IDs, uniqueness, format integrity, and asset resolution.

    Args:
        config: Loaded PACGameConfig instance for the game project.

    Raises:
        FileNotFoundError: If scenes_dir does not exist.
        ValueError: If bundle discovery or path traversal validation fails.
        AssertionError: If any scene-declared asset path cannot be resolved on disk.
    """
    if not config.scenes_dir.is_dir():
        msg = f"Scenes directory not found: {config.scenes_dir}"
        raise FileNotFoundError(msg)

    bundles = SceneLoader.discover_scene_bundles(scenes_path=config.scenes_dir)
    errors: list[str] = []

    for bundle in bundles:
        scene = SceneLoader.load_scene_from_file(path=bundle.scene_file)
        if scene.id != bundle.bundle_dir.name:
            errors.append(
                f"{bundle.scene_file}: scene.id='{scene.id}' does not match bundle dir '{bundle.bundle_dir.name}'"
            )
            continue

        for rel_asset in _iter_scene_asset_paths(scene=scene):
            try:
                resolved = config.resolve_scene_asset_path(
                    asset_path=rel_asset,
                    scene_bundle_dir=bundle.bundle_dir,
                )
            except ValueError as exc:
                errors.append(f"{bundle.scene_id}: {exc}")
                continue
            if not resolved.exists():
                errors.append(f"{bundle.scene_id}: missing scene asset '{rel_asset}' (resolved to '{resolved}')")

    if errors:
        msg = "Scene Bundle validation failed:\n  - " + "\n  - ".join(errors)
        raise AssertionError(msg)


def _validate_scene_drawing_list(*, scene_file: Path, drawings: list[Any], errors: list[str]) -> None:
    """Validate drawing elements in a single scene definition."""
    found_ids: list[str] = []
    for idx, drawing in enumerate(drawings):
        if not isinstance(drawing, dict):
            continue
        drawing_id = drawing.get("id")
        if drawing_id is None or (isinstance(drawing_id, str) and not drawing_id.strip()):
            draw_type = drawing.get("type", "unknown")
            errors.append(f"{scene_file.name}: Drawing at index {idx} ({draw_type}) is missing an 'id' (ARC-GAM-005)")
        elif isinstance(drawing_id, str):
            found_ids.append(drawing_id.strip())
        else:
            found_ids.append(str(drawing_id))

    counts: dict[str, int] = {}
    for draw_id in found_ids:
        counts[draw_id] = counts.get(draw_id, 0) + 1
    for draw_id, count in counts.items():
        if count > 1:
            errors.append(f"{scene_file.name}: Duplicate drawing ID '{draw_id}' found {count} times (ARC-GAM-005)")


def _validate_single_scene_file(*, scene_file: Path, errors: list[str]) -> None:
    """Load and validate drawing uniqueness in a single scene file."""
    try:
        scene_data: Any = load_data_file(path=scene_file)
    except Exception as exc:
        errors.append(f"{scene_file.name}: Failed to parse scene file: {exc}")
        return

    scenery = scene_data.get("scenery")
    if not isinstance(scenery, dict):
        return

    drawings = scenery.get("drawings")
    if isinstance(drawings, list):
        _validate_scene_drawing_list(scene_file=scene_file, drawings=drawings, errors=errors)


def validate_scene_drawing_ids(*, scenes_dir: Path) -> None:
    """Validate that all scene drawings have non-empty unique identifiers within their scene file (ARC-GAM-005).

    Args:
        scenes_dir: Directory containing scene configuration files (.yaml, .yml, .json).

    Raises:
        FileNotFoundError: If scenes_dir does not exist.
        AssertionError: If one or more drawings lack an ID or duplicate IDs exist within any scene.
    """
    if not scenes_dir.is_dir():
        msg = f"Scenes directory not found: {scenes_dir}"
        raise FileNotFoundError(msg)

    bundles = SceneLoader.discover_scene_bundles(scenes_path=scenes_dir)
    scene_files: list[Path] = [bundle.scene_file for bundle in bundles]

    if not scene_files:
        return

    errors: list[str] = []
    for scene_file in scene_files:
        _validate_single_scene_file(scene_file=scene_file, errors=errors)

    if errors:
        msg = "Scene drawing identifier validation failed (ARC-GAM-005):\n  - " + "\n  - ".join(errors)
        raise AssertionError(msg)
