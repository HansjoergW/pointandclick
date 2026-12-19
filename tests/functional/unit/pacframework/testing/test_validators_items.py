"""Unit tests for pacframework.testing items validation utilities (DR-006)."""

import json
from pathlib import Path

import pytest
import yaml

from pacframework.testing.validators_items import validate_item_narrative_duality


def test_validate_item_narrative_duality_missing_files(tmp_path: Path) -> None:
    """Test FileNotFoundError when items or story file does not exist."""
    items_path = tmp_path / "items.yaml"
    story_path = tmp_path / "story.json"

    with pytest.raises(FileNotFoundError, match="Items definition file not found"):
        validate_item_narrative_duality(items_path=items_path, story_path=story_path)

    items_path.write_text("items: []", encoding="utf-8")
    with pytest.raises(FileNotFoundError, match="Story file not found"):
        validate_item_narrative_duality(items_path=items_path, story_path=story_path)


def test_validate_item_narrative_duality_empty_items(tmp_path: Path) -> None:
    """Test AssertionError when items file contains no items."""
    items_path = tmp_path / "items.yaml"
    story_path = tmp_path / "story.json"

    items_path.write_text("items: []", encoding="utf-8")
    story_path.write_text(json.dumps({"root": [[], None, {"global decl": []}]}), encoding="utf-8")

    with pytest.raises(AssertionError, match="No items found"):
        validate_item_narrative_duality(items_path=items_path, story_path=story_path)


def test_validate_item_narrative_duality_invalid_story_structure(tmp_path: Path) -> None:
    """Test AssertionError when story JSON has malformed root elements."""
    items_path = tmp_path / "items.yaml"
    story_path = tmp_path / "story.json"

    items_path.write_text(yaml.safe_dump({"items": [{"id": "item.key"}]}), encoding="utf-8")
    story_path.write_text(json.dumps({"root": ["short"]}), encoding="utf-8")

    with pytest.raises(AssertionError, match="Invalid Ink story structure"):
        validate_item_narrative_duality(items_path=items_path, story_path=story_path)


@pytest.mark.constraint("F-FW-TESTING-002-C-003", hash="b3941")
def test_validate_item_narrative_duality_naming_and_missing_var(tmp_path: Path) -> None:
    """Test naming convention violation and missing variable detection."""
    items_path = tmp_path / "items.yaml"
    story_path = tmp_path / "story.json"

    # 1. Invalid item prefix
    items_path.write_text(yaml.safe_dump({"items": [{"id": "bad_item_id"}]}), encoding="utf-8")
    story_path.write_text(
        json.dumps({"root": [[], None, {"global decl": [{"VAR=": "item_bad_item_id"}]}]}),
        encoding="utf-8",
    )

    with pytest.raises(AssertionError, match="violates DR-006"):
        validate_item_narrative_duality(items_path=items_path, story_path=story_path)

    # 2. Missing story variable
    items_path.write_text(yaml.safe_dump({"items": [{"id": "item.brass_key"}]}), encoding="utf-8")
    story_path.write_text(
        json.dumps({"root": [[], None, {"global decl": [{"VAR=": "other_var"}]}]}),
        encoding="utf-8",
    )

    with pytest.raises(AssertionError, match="missing required narrative variable 'has_item_brass_key'"):
        validate_item_narrative_duality(items_path=items_path, story_path=story_path)

    # 3. Successful validation
    story_path.write_text(
        json.dumps({"root": [[], None, {"global decl": [{"VAR=": "has_item_brass_key"}]}]}),
        encoding="utf-8",
    )
    validate_item_narrative_duality(items_path=items_path, story_path=story_path)
