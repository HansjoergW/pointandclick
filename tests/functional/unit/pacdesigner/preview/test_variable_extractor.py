"""Unit tests for story variable and item catalog extraction."""

import json
from pathlib import Path

from pacdesigner.preview.variable_extractor import discover_item_catalog, extract_story_variables
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.pixel_geometry import PixelPoint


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


def test_discover_item_catalog_yaml(tmp_path: Path) -> None:
    """Verify items.yaml discovery using InventoryDatabaseModel list format."""
    import yaml

    items_dir = tmp_path / "assets" / "data"
    items_dir.mkdir(parents=True, exist_ok=True)
    items_file = items_dir / "items.yaml"

    items_file.write_text(
        yaml.dump(
            {
                "items": [
                    {"id": "item.small_key", "name": "Small Key"},
                    {"id": "item.key", "name": "Key"},
                ]
            }
        ),
        encoding="utf-8",
    )

    catalog = discover_item_catalog(project_root=tmp_path)
    assert catalog == {"item.small_key": "Small Key", "item.key": "Key"}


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
            walk_to=PixelPoint(x=10, y=10),
            actions={"use": "ink:open_safe_knot", "look": "ink:examine_safe"},
        )
    )

    vars_found = extract_story_variables(story_file=None, scene_model=scene)
    assert "open_safe_knot" in vars_found
    assert "examine_safe" in vars_found
    assert vars_found["open_safe_knot"] is False


def test_extract_story_variables_from_ink_source(tmp_path: Path) -> None:
    """Verify VAR declarations extraction from .ink script file."""
    story_dir = tmp_path / "assets" / "story"
    story_dir.mkdir(parents=True, exist_ok=True)
    ink_file = story_dir / "story.ink"
    ink_file.write_text(
        "VAR has_key = false\nVAR counter = 10\nVAR is_open = true\nVAR flag_only\n",
        encoding="utf-8",
    )

    vars_found = extract_story_variables(story_file=ink_file)
    assert vars_found["has_key"] is False
    assert vars_found["counter"] == 10
    assert vars_found["is_open"] is True
    assert vars_found["flag_only"] is False


def test_discover_item_catalog_missing_or_corrupt(tmp_path: Path) -> None:
    """Verify discover_item_catalog gracefully handles corrupt and missing paths."""
    assert discover_item_catalog(project_root=None) == {}

    # Corrupt items.json
    items_dir = tmp_path / "assets" / "data"
    items_dir.mkdir(parents=True, exist_ok=True)
    (items_dir / "items.json").write_text("invalid json", encoding="utf-8")
    assert discover_item_catalog(project_root=tmp_path) == {}
