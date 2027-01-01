"""Unit tests for pacframework.testing story and knot validation utilities."""

import json
import os
from pathlib import Path

import pytest

from pacframework.testing.validators_story import (
    collect_ink_source_files,
    extract_ink_dialogue_keys,
    validate_ink_knots,
    validate_ink_story_freshness,
    validate_scene_visible_if_variables,
)


def test_validate_ink_knots_missing_paths(tmp_path: Path) -> None:
    """Test FileNotFoundError when story or scenes directory is missing."""
    story_path = tmp_path / "story.json"
    scenes_dir = tmp_path / "scenes"

    with pytest.raises(FileNotFoundError, match="Compiled story JSON not found"):
        validate_ink_knots(story_json_path=story_path, scenes_dir=scenes_dir)

    story_path.write_text("{}", encoding="utf-8")
    with pytest.raises(FileNotFoundError, match="Scenes directory not found"):
        validate_ink_knots(story_json_path=story_path, scenes_dir=scenes_dir)


@pytest.mark.constraint("F-FW-TESTING-002-C-004", hash="39889")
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
    (scenes_dir / "room_1").mkdir(parents=True)
    (scenes_dir / "invalid").mkdir(parents=True)

    # Add scene with valid knot
    scene_valid = {
        "id": "room_1",
        "hotspots": [
            {"id": "npc", "actions": {"talk": "ink_knot:intro_knot"}},
        ],
    }
    (scenes_dir / "room_1" / "scene.json").write_text(json.dumps(scene_valid), encoding="utf-8")
    (scenes_dir / "invalid" / "scene.json").write_text("invalid json", encoding="utf-8")

    validate_ink_knots(story_json_path=story_path, scenes_dir=scenes_dir)

    # Add scene with missing knot
    scene_invalid = {
        "id": "room_2",
        "hotspots": [
            {"id": "door", "actions": {"open": "ink_knot:missing_knot"}},
        ],
    }
    (scenes_dir / "room_2").mkdir(parents=True)
    (scenes_dir / "room_2" / "scene.json").write_text(json.dumps(scene_invalid), encoding="utf-8")

    with pytest.raises(AssertionError, match="does not exist in story"):
        validate_ink_knots(story_json_path=story_path, scenes_dir=scenes_dir)


def test_validate_scene_visible_if_variables_success_and_failure(tmp_path: Path) -> None:
    """Test validating visible_if variable references in scenes against compiled Ink global decl."""
    story_data = {
        "inkVersion": 21,
        "root": [
            [["done", {"#n": "g-0"}], None],
            "done",
            {"global decl": ["ev", False, {"VAR=": "has_item_gem_ring"}, "/ev", "end", None]},
        ],
        "listDefs": {},
    }
    story_path = tmp_path / "main_story.json"
    story_path.write_text(json.dumps(story_data), encoding="utf-8")

    scenes_dir = tmp_path / "scenes"
    scenes_dir.mkdir()

    # Valid scene referencing declared Ink variable
    valid_scene = {
        "id": "room_street",
        "scenery": {
            "drawings": [
                {
                    "id": "gem_ring",
                    "visible_if": "!has_item_gem_ring",
                    "hotspot": {"name": "Ring", "visible_if": "!has_item_gem_ring"},
                }
            ]
        },
        "hotspots": [{"id": "door", "visible_if": "not has_item_gem_ring"}],
    }
    (scenes_dir / "room_street").mkdir(parents=True)
    (scenes_dir / "room_street" / "scene.json").write_text(json.dumps(valid_scene), encoding="utf-8")

    validate_scene_visible_if_variables(story_json_path=story_path, scenes_dir=scenes_dir)

    # Invalid scene referencing undeclared variable (e.g. typo !has_gem_ring)
    invalid_scene = {
        "id": "room_broken",
        "scenery": {"drawings": [{"id": "gem_ring", "visible_if": "!has_gem_ring"}]},
    }
    (scenes_dir / "room_broken").mkdir(parents=True)
    (scenes_dir / "room_broken" / "scene.json").write_text(json.dumps(invalid_scene), encoding="utf-8")

    with pytest.raises(AssertionError, match="has_gem_ring"):
        validate_scene_visible_if_variables(story_json_path=story_path, scenes_dir=scenes_dir)


def test_collect_ink_source_files_recursive_and_cycle_safe(tmp_path: Path) -> None:
    """Test recursive INCLUDE resolution and cycle protection."""
    scenes_dir = tmp_path / "scenes"
    scenes_dir.mkdir()
    root_ink = tmp_path / "main_story.ink"
    street_ink = scenes_dir / "street.ink"

    root_ink.write_text("INCLUDE scenes/street.ink // comment\n", encoding="utf-8")
    street_ink.write_text(
        "INCLUDE ../main_story.ink\n=== street_knot ===\ndialogue.street.hi\n-> END\n", encoding="utf-8"
    )

    files = collect_ink_source_files(root_ink_path=root_ink)
    assert files == [root_ink.resolve(), street_ink.resolve()]

    # Missing include raises FileNotFoundError
    root_ink.write_text("INCLUDE scenes/missing.ink\n", encoding="utf-8")
    with pytest.raises(FileNotFoundError, match="Included Ink source file not found"):
        collect_ink_source_files(root_ink_path=root_ink)


def test_validate_ink_story_freshness(tmp_path: Path) -> None:
    """Test freshness check detects when root or INCLUDEd .ink files are newer than main_story.json."""
    scenes_dir = tmp_path / "scenes"
    scenes_dir.mkdir()
    root_ink = tmp_path / "main_story.ink"
    sub_ink = scenes_dir / "alley.ink"
    story_json = tmp_path / "main_story.json"

    root_ink.write_text("INCLUDE scenes/alley.ink\n", encoding="utf-8")
    sub_ink.write_text("=== alley_knot ===\ndialogue.alley.hi\n-> END\n", encoding="utf-8")
    story_json.write_text("{}", encoding="utf-8")

    # Set JSON mtime newer than all .ink files
    os.utime(root_ink, (1000.0, 1000.0))
    os.utime(sub_ink, (1000.0, 1000.0))
    os.utime(story_json, (2000.0, 2000.0))
    validate_ink_story_freshness(story_json_path=story_json)

    # Make included .ink file newer than JSON
    os.utime(sub_ink, (3000.0, 3000.0))
    with pytest.raises(AssertionError, match=r"alley\.ink"):
        validate_ink_story_freshness(story_json_path=story_json)


def test_validate_ink_story_freshness_tolerates_git_mtime_tie(tmp_path: Path) -> None:
    """Test freshness check tolerates sub-second git checkout/merge mtime ties within grace window."""
    root_ink = tmp_path / "main_story.ink"
    story_json = tmp_path / "main_story.json"
    root_ink.write_text("=== start ===\ndialogue.common.hi\n-> END\n", encoding="utf-8")
    story_json.write_text("{}", encoding="utf-8")

    # Within default 2.0s grace window -> passes
    os.utime(story_json, (2000.0, 2000.0))
    os.utime(root_ink, (2001.5, 2001.5))
    validate_ink_story_freshness(story_json_path=story_json)

    # Zero tolerance flags the same tie
    with pytest.raises(AssertionError, match=r"main_story\.ink"):
        validate_ink_story_freshness(story_json_path=story_json, mtime_tolerance_seconds=0.0)

    # Beyond default 2.0s grace window -> fails
    os.utime(root_ink, (2002.5, 2002.5))
    with pytest.raises(AssertionError, match=r"main_story\.ink"):
        validate_ink_story_freshness(story_json_path=story_json)


def test_extract_ink_dialogue_keys_from_ink_and_json(tmp_path: Path) -> None:
    """Test extracting dialogue keys from both .ink source graph and compiled JSON fallback."""
    root_ink = tmp_path / "main_story.ink"
    root_ink.write_text(
        "// comment\nVAR x = false\n=== greet ===\n    dialogue.street.hello\n"
        "    # EVENT: ADD_ITEM(item.key)\n-> END\n",
        encoding="utf-8",
    )
    assert extract_ink_dialogue_keys(story_ink_path=root_ink) == {"dialogue.street.hello"}

    story_json = tmp_path / "main_story.json"
    story_json.write_text(
        json.dumps({"root": [["^dialogue.alley.found", "\n", "^Not a dotted key", "done"]]}),
        encoding="utf-8",
    )
    assert extract_ink_dialogue_keys(story_json_path=story_json) == {"dialogue.alley.found"}


@pytest.mark.constraint("F-FW-TESTING-002-C-005", hash="912b0")
def test_validate_ink_knots_includes_item_combinations(tmp_path: Path) -> None:
    """Verify validate_ink_knots validates ink:/ink_knot: targets from items.yaml combinations."""
    story_data = {
        "inkVersion": 21,
        "root": [
            [["done", {"#n": "g-0"}], None],
            "done",
            {"combine_fire": ["^Spark!", "\n", "end", None]},
        ],
        "listDefs": {},
    }
    story_json = tmp_path / "main_story.json"
    story_json.write_text(json.dumps(story_data), encoding="utf-8")

    scenes_dir = tmp_path / "scenes"
    scenes_dir.mkdir()

    items_file = tmp_path / "items.json"
    items_file.write_text(
        json.dumps(
            {
                "items": [{"id": "item.flint", "name": "Flint"}, {"id": "item.tinder", "name": "Tinder"}],
                "combinations": [{"items": ["item.flint", "item.tinder"], "action": "ink:combine_fire"}],
            }
        ),
        encoding="utf-8",
    )
    validate_ink_knots(story_json_path=story_json, scenes_dir=scenes_dir, items_file=items_file)

    items_file.write_text(
        json.dumps(
            {
                "items": [{"id": "item.flint", "name": "Flint"}, {"id": "item.tinder", "name": "Tinder"}],
                "combinations": [{"items": ["item.flint", "item.tinder"], "action": "ink:missing_combo_knot"}],
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(AssertionError, match="missing_combo_knot"):
        validate_ink_knots(story_json_path=story_json, scenes_dir=scenes_dir, items_file=items_file)


@pytest.mark.constraint("F-FW-TESTING-002-C-009", hash="28bba")
def test_validate_ink_knots_includes_item_look_action_and_fallback_look_payload(tmp_path: Path) -> None:
    """Verify validate_ink_knots checks ItemModel.look_action and fallback_look_payload knots."""
    story_data = {
        "inkVersion": 21,
        "root": [
            [["done", {"#n": "g-0"}], None],
            "done",
            {
                "inspect_key": ["^Shiny brass key.", "\n", "end", None],
                "fallback_look": ["^Nothing special.", "\n", "end", None],
            },
        ],
        "listDefs": {},
    }
    story_json = tmp_path / "main_story.json"
    story_json.write_text(json.dumps(story_data), encoding="utf-8")

    scenes_dir = tmp_path / "scenes"
    scenes_dir.mkdir()

    items_file = tmp_path / "items.json"
    items_file.write_text(
        json.dumps({"items": [{"id": "item.key", "name": "Key", "look_action": "ink:inspect_key"}]}),
        encoding="utf-8",
    )
    validate_ink_knots(
        story_json_path=story_json,
        scenes_dir=scenes_dir,
        items_file=items_file,
        extra_payloads=("ink:fallback_look",),
    )

    items_file.write_text(
        json.dumps({"items": [{"id": "item.key", "name": "Key", "look_action": "ink:missing_look_knot"}]}),
        encoding="utf-8",
    )
    with pytest.raises(AssertionError, match="missing_look_knot"):
        validate_ink_knots(story_json_path=story_json, scenes_dir=scenes_dir, items_file=items_file)

    items_file.write_text(json.dumps({"items": []}), encoding="utf-8")
    with pytest.raises(AssertionError, match="missing_fallback_look"):
        validate_ink_knots(
            story_json_path=story_json,
            scenes_dir=scenes_dir,
            items_file=items_file,
            extra_payloads=("ink:missing_fallback_look",),
        )
