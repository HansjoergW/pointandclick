"""Compliance tests for demo game narrative story knots."""

from pathlib import Path

import pytest

from pacframework.testing import validate_ink_knots

GAME_ROOT = Path(__file__).resolve().parent.parent.parent


@pytest.mark.compliance("CDE-INK-003-C-01")
def test_demo_game_referenced_knots_exist() -> None:
    """Verifies that all Ink knots referenced across demo game scenes exist in main story."""
    scenes_dir = GAME_ROOT / "assets" / "data" / "scenes"
    story_path = GAME_ROOT / "assets" / "story" / "main_story.json"

    validate_ink_knots(story_json_path=story_path, scenes_dir=scenes_dir)
