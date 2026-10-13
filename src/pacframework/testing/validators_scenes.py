"""Validation helpers for scene definitions and unique drawing identifiers (ARC-GAM-005)."""

from collections import Counter
from pathlib import Path
from typing import Any

from pacframework.core.json.loader import load_data_file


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

    counts = Counter(found_ids)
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

    if not isinstance(scene_data, dict):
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

    scene_files: list[Path] = sorted(
        [
            p
            for p in scenes_dir.rglob("*")
            if p.is_file() and p.suffix.lower() in {".yaml", ".yml", ".json"} and not p.name.startswith(".")
        ]
    )

    if not scene_files:
        msg = f"No scene configuration files found under: {scenes_dir}"
        raise AssertionError(msg)

    errors: list[str] = []
    for scene_file in scene_files:
        _validate_single_scene_file(scene_file=scene_file, errors=errors)

    if errors:
        msg = "Scene drawing identifier validation failed (ARC-GAM-005):\n  - " + "\n  - ".join(errors)
        raise AssertionError(msg)
