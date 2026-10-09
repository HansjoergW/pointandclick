"""Unit tests for story variable and item catalog extraction."""

import json
from pathlib import Path

from pacdesigner.preview.variable_extractor import discover_item_catalog, extract_story_variables
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.geometry import Point


def test_discover_item_catalog(tmp_path: Path) -> None:
    """Verify items.json discovery and dictionary mapping."""
    items_dir = tmp_path / "assets" / "data"
    items_dir.mkdir(parents=True, exist_ok=True)
    items_file = items_dir / "items.json"
    items_file.write_text(
        json.dumps(
            {
                "items": {
                    "key_brass": {"name": "Brass Key"},
                    "coin_gold": {"name": "Gold Coin"},
                }
            }
        ),
        encoding="utf-8",
    )

    catalog = discover_item_catalog(project_root=tmp_path)
    assert catalog == {"key_brass": "Brass Key", "coin_gold": "Gold Coin"}


def test_extract_story_variables_from_json(tmp_path: Path) -> None:
    """Verify global decl extraction from compiled Ink story JSON."""
    story_dir = tmp_path / "assets" / "story"
    story_dir.mkdir(parents=True, exist_ok=True)
    story_file = story_dir / "main_story.json"
    story_file.write_text(
        json.dumps(
            {
                "inkVersion": 21,
                "root": [
                    [{"#n": "g-0"}],
                    "done",
                    {
                        "global decl": [
                            "ev",
                            False,
                            {"VAR=": "door_unlocked"},
                            True,
                            {"VAR=": "talked_to_guard"},
                            42,
                            {"VAR=": "coins_count"},
                            "/ev",
                            "end",
                        ]
                    },
                ],
            }
        ),
        encoding="utf-8",
    )

    vars_found = extract_story_variables(story_file=story_file)
    assert vars_found["door_unlocked"] is False
    assert vars_found["talked_to_guard"] is True
    assert vars_found["coins_count"] == 42


def test_extract_story_variables_from_scene_hotspots(tmp_path: Path) -> None:
    """Verify extraction of knots/flags referenced in scene hotspot actions."""
    from pacdesigner.state.scene_io import SceneIO

    scene = SceneIO.create_empty_scene(scene_id="test_room")
    scene.hotspots.append(
        HotspotModel(
            id="hs_safe",
            name="Safe",
            walk_to=Point(x=10, y=10),
            actions={"use": "ink:open_safe_knot", "look": "ink:examine_safe"},
        )
    )

    vars_found = extract_story_variables(story_file=None, scene_model=scene)
    assert "open_safe_knot" in vars_found
    assert "examine_safe" in vars_found
    assert vars_found["open_safe_knot"] is False
