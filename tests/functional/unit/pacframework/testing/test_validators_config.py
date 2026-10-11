"""Unit tests for pacframework.testing config and asset catalog validation utilities."""

import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from pacframework.testing.validators_config import (
    validate_asset_catalog,
    validate_game_config_paths,
)


def test_validate_asset_catalog(tmp_path: Path) -> None:
    """Test validating asset database against Pydantic model and file presence checks."""
    # 1. Missing files
    with pytest.raises(FileNotFoundError, match="Asset schema not found"):
        validate_asset_catalog(assets_json_path=tmp_path / "assets.json", schema_path=tmp_path / "schema.json")

    schema_path = tmp_path / "asset.schema.json"
    schema_path.write_text("{}", encoding="utf-8")

    with pytest.raises(FileNotFoundError, match="Asset database not found"):
        validate_asset_catalog(assets_json_path=tmp_path / "assets.json", schema_path=schema_path)

    # Valid asset database
    assets = {
        "assets": [
            {
                "asset_id": "bg1",
                "source_provider": "local",
                "file_path": "assets/bg.png",
                "type": "background",
                "license": "CC0",
            }
        ]
    }
    assets_path = tmp_path / "assets.json"
    assets_path.write_text(json.dumps(assets), encoding="utf-8")

    validate_asset_catalog(assets_json_path=assets_path, schema_path=schema_path)
    validate_asset_catalog(assets_json_path=assets_path)

    # Invalid payload (missing required field)
    invalid_assets = {"assets": [{"asset_id": "bg1"}]}
    invalid_path = tmp_path / "invalid_assets.json"
    invalid_path.write_text(json.dumps(invalid_assets), encoding="utf-8")

    with pytest.raises(ValidationError):
        validate_asset_catalog(assets_json_path=invalid_path)


def test_validate_game_config_paths(tmp_path: Path) -> None:
    """Test validating game config paths and missing path errors."""
    config_file = tmp_path / "game_config.json"

    with pytest.raises(FileNotFoundError, match="Game config not found"):
        validate_game_config_paths(config_path=config_file)

    # Setup directories and files
    assets_dir = tmp_path / "assets"
    assets_dir.mkdir()
    scenes_dir = assets_dir / "data" / "scenes"
    scenes_dir.mkdir(parents=True)
    items_file = assets_dir / "data" / "items.yaml"
    items_file.write_text("items: []", encoding="utf-8")
    player_sheet = assets_dir / "sprites" / "player.png"
    player_sheet.parent.mkdir(parents=True)
    player_sheet.write_text("fake-png", encoding="utf-8")
    story_file = assets_dir / "story" / "main_story.json"
    story_file.parent.mkdir(parents=True)
    story_file.write_text("{}", encoding="utf-8")
    i18n_dir = assets_dir / "i18n"
    i18n_dir.mkdir()

    raw_config = {
        "assets": {
            "assets_dir": "assets",
            "scenes_dir": "data/scenes",
            "items_file": "data/items.yaml",
            "player_spritesheet": "sprites/player.png",
            "ink_story_file": "story/main_story.json",
        },
        "i18n": {
            "i18n_dir": "i18n",
            "default_language": "en",
        },
        "window": {
            "title": "Test Game",
        },
    }
    config_file.write_text(json.dumps(raw_config), encoding="utf-8")

    # Success case
    cfg = validate_game_config_paths(config_path=config_file, base_dir=tmp_path)
    assert cfg.screen_title == "Test Game"

    # Missing assets_dir
    bad_config = dict(raw_config)
    bad_config["assets"] = dict(raw_config["assets"])
    bad_config["assets"]["assets_dir"] = "nonexistent_assets"
    config_file.write_text(json.dumps(bad_config), encoding="utf-8")
    with pytest.raises(FileNotFoundError, match="Configured assets_dir does not exist"):
        validate_game_config_paths(config_path=config_file, base_dir=tmp_path)
