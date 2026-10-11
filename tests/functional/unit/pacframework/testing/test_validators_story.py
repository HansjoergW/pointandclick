"""Unit tests for pacframework.testing story and knot validation utilities."""

import json
from pathlib import Path

import pytest

from pacframework.testing.validators_story import validate_ink_knots


def test_validate_ink_knots_missing_paths(tmp_path: Path) -> None:
    """Test FileNotFoundError when story or scenes directory is missing."""
    story_path = tmp_path / "story.json"
    scenes_dir = tmp_path / "scenes"

    with pytest.raises(FileNotFoundError, match="Compiled story JSON not found"):
        validate_ink_knots(story_json_path=story_path, scenes_dir=scenes_dir)

    story_path.write_text("{}", encoding="utf-8")
    with pytest.raises(FileNotFoundError, match="Scenes directory not found"):
        validate_ink_knots(story_json_path=story_path, scenes_dir=scenes_dir)


def test_validate_ink_knots_success_and_failure(tmp_path: Path) -> None:
    """Test validating knot references in scenes against compiled story."""
    story_data = {
        "inkVersion": 21,
        "root": [
            [["done", {"#n": "g-0"}], None],
            "done",
            {"intro_knot": ["^Hello from Ink", "\n", "end", None]},
        ],
        "listDefs": {},
    }
    story_path = tmp_path / "main_story.json"
    story_path.write_text(json.dumps(story_data), encoding="utf-8")

    scenes_dir = tmp_path / "scenes"
    scenes_dir.mkdir()

    # Add scene with valid knot
    scene_valid = {
        "id": "room_1",
        "hotspots": [
            {"id": "npc", "actions": {"talk": "ink_knot:intro_knot"}},
        ],
    }
    (scenes_dir / "room_1.json").write_text(json.dumps(scene_valid), encoding="utf-8")
    (scenes_dir / "invalid.json").write_text("invalid json", encoding="utf-8")

    validate_ink_knots(story_json_path=story_path, scenes_dir=scenes_dir)

    # Add scene with missing knot
    scene_invalid = {
        "id": "room_2",
        "hotspots": [
            {"id": "door", "actions": {"open": "ink_knot:missing_knot"}},
        ],
    }
    (scenes_dir / "room_2.json").write_text(json.dumps(scene_invalid), encoding="utf-8")

    with pytest.raises(AssertionError, match="does not exist in story"):
        validate_ink_knots(story_json_path=story_path, scenes_dir=scenes_dir)
