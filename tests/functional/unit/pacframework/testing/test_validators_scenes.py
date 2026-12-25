"""Unit tests for scene drawing validation helpers (ARC-GAM-005)."""

from pathlib import Path

import pytest

from pacframework.testing.validators_scenes import validate_scene_drawing_ids


def test_validate_scene_drawing_ids_raises_when_directory_missing(tmp_path: Path) -> None:
    """Ensure FileNotFoundError is raised when the scenes directory does not exist."""
    missing_dir = tmp_path / "non_existent_scenes"
    with pytest.raises(FileNotFoundError, match="Scenes directory not found"):
        validate_scene_drawing_ids(scenes_dir=missing_dir)


def test_validate_scene_drawing_ids_tolerates_empty_scenes_dir(tmp_path: Path) -> None:
    """Ensure validation returns cleanly when scenes_dir exists but contains no scene files."""
    scenes_dir = tmp_path / "scenes"
    scenes_dir.mkdir()
    # Should not raise
    validate_scene_drawing_ids(scenes_dir=scenes_dir)


@pytest.mark.constraint("F-FW-TESTING-002-C-002", hash="c52ea")
def test_validate_scene_drawing_ids_passes_when_all_ids_valid_and_unique(tmp_path: Path) -> None:
    """Ensure validation passes when all drawings have unique non-empty identifiers."""
    scenes_dir = tmp_path / "scenes"
    (scenes_dir / "room1").mkdir(parents=True)
    scene_file = scenes_dir / "room1" / "scene.yaml"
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
    (scenes_dir / "room_missing_id").mkdir(parents=True)
    scene_file = scenes_dir / "room_missing_id" / "scene.yaml"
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
    (scenes_dir / "room_duplicates").mkdir(parents=True)
    scene_file = scenes_dir / "room_duplicates" / "scene.json"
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
    (scenes_dir / "empty_scene").mkdir(parents=True)
    scene_file = scenes_dir / "empty_scene" / "scene.yaml"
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


def test_validate_scene_drawing_ids_handles_invalid_yaml(tmp_path: Path) -> None:
    """Ensure unparseable files are caught in error collection."""
    scenes_dir = tmp_path / "scenes"
    (scenes_dir / "bad").mkdir(parents=True)
    bad_yaml = scenes_dir / "bad" / "scene.yaml"
    bad_yaml.write_text(":\n  - invalid: [", encoding="utf-8")

    with pytest.raises(AssertionError, match="Failed to parse scene file"):
        validate_scene_drawing_ids(scenes_dir=scenes_dir)


def test_validate_scene_drawing_ids_handles_non_dict_root_yaml(tmp_path: Path) -> None:
    """Ensure YAML file containing a list instead of a dict produces a parse error."""
    scenes_dir = tmp_path / "scenes"
    (scenes_dir / "list").mkdir(parents=True)
    list_yaml = scenes_dir / "list" / "scene.yaml"
    list_yaml.write_text("- item1\n- item2", encoding="utf-8")

    with pytest.raises(AssertionError, match="must contain a root dictionary"):
        validate_scene_drawing_ids(scenes_dir=scenes_dir)


def test_validate_scene_drawing_ids_handles_non_dict_and_numeric_drawings(tmp_path: Path) -> None:
    """Ensure non-dict elements in drawings list and numeric IDs are handled without error."""
    scenes_dir = tmp_path / "scenes"
    (scenes_dir / "numeric_scene").mkdir(parents=True)
    scene_file = scenes_dir / "numeric_scene" / "scene.json"
    scene_file.write_text(
        """{
  "id": "numeric_scene",
  "scenery": {
    "drawings": [
      "not_a_dict",
      {"id": 101, "type": "static_img_object"}
    ]
  }
}""",
        encoding="utf-8",
    )

    (scenes_dir / "no_scenery").mkdir(parents=True)
    no_scenery_file = scenes_dir / "no_scenery" / "scene.json"
    no_scenery_file.write_text('{"id": "no_scenery"}', encoding="utf-8")

    (scenes_dir / "invalid_scenery").mkdir(parents=True)
    invalid_scenery_file = scenes_dir / "invalid_scenery" / "scene.json"
    invalid_scenery_file.write_text('{"id": "invalid_scenery", "scenery": "not_a_dict"}', encoding="utf-8")

    validate_scene_drawing_ids(scenes_dir=scenes_dir)
