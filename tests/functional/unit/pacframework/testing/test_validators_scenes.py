"""Unit tests for scene drawing validation helpers (ARC-GAM-005)."""

from pathlib import Path

import pytest

from pacframework.testing.validators_scenes import validate_scene_drawing_ids


def test_validate_scene_drawing_ids_raises_when_directory_missing(tmp_path: Path) -> None:
    """Ensure FileNotFoundError is raised when the scenes directory does not exist."""
    missing_dir = tmp_path / "non_existent_scenes"
    with pytest.raises(FileNotFoundError, match="Scenes directory not found"):
        validate_scene_drawing_ids(scenes_dir=missing_dir)


def test_validate_scene_drawing_ids_raises_when_no_scene_files_found(tmp_path: Path) -> None:
    """Ensure AssertionError is raised when no scene configuration files exist in scenes_dir."""
    scenes_dir = tmp_path / "scenes"
    scenes_dir.mkdir()
    with pytest.raises(AssertionError, match="No scene configuration files found"):
        validate_scene_drawing_ids(scenes_dir=scenes_dir)


def test_validate_scene_drawing_ids_passes_when_all_ids_valid_and_unique(tmp_path: Path) -> None:
    """Ensure validation passes when all drawings have unique non-empty identifiers."""
    scenes_dir = tmp_path / "scenes"
    scenes_dir.mkdir()
    scene_file = scenes_dir / "room1.yaml"
    scene_file.write_text(
        """
id: room1
scenery:
  drawings:
  - id: lantern_1
    type: static_img_object
    image: assets/lantern.png
  - id: chimney_smoke_1
    type: animated_sprite
    image: assets/smoke.yaml
""",
        encoding="utf-8",
    )

    # Should not raise
    validate_scene_drawing_ids(scenes_dir=scenes_dir)


def test_validate_scene_drawing_ids_fails_on_missing_or_empty_id(tmp_path: Path) -> None:
    """Ensure validation fails when a drawing lacks an id or has an empty string id."""
    scenes_dir = tmp_path / "scenes"
    scenes_dir.mkdir()
    scene_file = scenes_dir / "room_missing_id.yaml"
    scene_file.write_text(
        """
id: room_missing_id
scenery:
  drawings:
  - type: static_img_object
    image: assets/lantern.png
  - id: "   "
    type: static_img_object
    image: assets/lantern2.png
""",
        encoding="utf-8",
    )

    with pytest.raises(AssertionError, match="missing an 'id'"):
        validate_scene_drawing_ids(scenes_dir=scenes_dir)


def test_validate_scene_drawing_ids_fails_on_duplicate_ids(tmp_path: Path) -> None:
    """Ensure validation fails when multiple drawings within the same scene share the same id."""
    scenes_dir = tmp_path / "scenes"
    scenes_dir.mkdir()
    scene_file = scenes_dir / "room_duplicates.json"
    scene_file.write_text(
        """{
  "id": "room_duplicates",
  "scenery": {
    "drawings": [
      {"id": "smoke", "type": "animated_sprite"},
      {"id": "smoke", "type": "animated_sprite"}
    ]
  }
}""",
        encoding="utf-8",
    )

    with pytest.raises(AssertionError, match="Duplicate drawing ID 'smoke' found 2 times"):
        validate_scene_drawing_ids(scenes_dir=scenes_dir)


def test_validate_scene_drawing_ids_handles_scenes_without_drawings(tmp_path: Path) -> None:
    """Ensure scenes with empty or omitted drawings list do not cause false positives."""
    scenes_dir = tmp_path / "scenes"
    scenes_dir.mkdir()
    scene_file = scenes_dir / "empty_scene.yaml"
    scene_file.write_text(
        """
id: empty_scene
scenery:
  background_image: assets/bg.png
""",
        encoding="utf-8",
    )

    # Should not raise
    validate_scene_drawing_ids(scenes_dir=scenes_dir)
