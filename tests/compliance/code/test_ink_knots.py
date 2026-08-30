"""Compliance tests for narrative integration and Ink knot validation."""

import json
from pathlib import Path

import pytest
from bink.story import Story

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent


@pytest.mark.compliance("CDE-INK-003-C-01")
def test_all_referenced_knots_exist() -> None:
    """Verifies that all Ink knots referenced in scene JSON files actually exist in the story."""
    referenced_knots: set[str] = set()
    scenes_dir = PROJECT_ROOT / "demo_game" / "assets" / "data" / "scenes"

    # 1. Parse all scene JSON files to collect referenced knots
    for json_file in scenes_dir.glob("room_*.json"):
        with open(json_file, encoding="utf-8") as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                continue

            for hotspot in data.get("hotspots", []):
                for action_val in hotspot.get("actions", {}).values():
                    if isinstance(action_val, str) and action_val.startswith("ink_knot:"):
                        referenced_knots.add(action_val.split(":", 1)[1])

    # 2. Load the Ink story and verify path resolution for each knot
    story_path = PROJECT_ROOT / "demo_game" / "assets" / "story" / "main_story.json"
    assert story_path.exists(), f"Compiled story JSON not found at {story_path}"

    with open(story_path, encoding="utf-8") as f:
        story_content = f.read()

    story = Story(story_content)

    for knot in referenced_knots:
        try:
            story.choose_path_string(knot)
        except Exception as e:
            pytest.fail(f"Referenced Ink knot '{knot}' does not exist in the story: {e}")
