"""Unit tests for pacframework.testing config and asset catalog validation utilities."""

import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from pacframework.testing.validators_config import (
    validate_asset_catalog,
    validate_game_config_paths,
)


@pytest.mark.feature("F-FW-TESTING-002", hash="3918f")
@pytest.mark.constraint("F-FW-TESTING-002-C-001", hash="e74f4")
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


def _create_sample_game_config(base_path: Path) -> tuple[Path, dict]:
    """Helper to create sample directories, files, and config dictionary."""
    assets_dir = base_path / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    scenes_dir = assets_dir / "data" / "scenes"
    scenes_dir.mkdir(parents=True, exist_ok=True)
    items_file = assets_dir / "data" / "items.yaml"
    items_file.write_text("items: []", encoding="utf-8")
    player_sheet = assets_dir / "sprites" / "player.png"
    player_sheet.parent.mkdir(parents=True, exist_ok=True)
    player_sheet.write_text("fake-png", encoding="utf-8")
    story_file = assets_dir / "story" / "main_story.json"
    story_file.parent.mkdir(parents=True, exist_ok=True)
    story_file.write_text("{}", encoding="utf-8")
    i18n_dir = assets_dir / "i18n"
    i18n_dir.mkdir(parents=True, exist_ok=True)

    raw_config = {
        "assets": {
            "assets_dir": "assets",
            "scenes_dir": "data/scenes",
            "items_file": "data/items.yaml",
            "player_sprite": "sprites/player.png",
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
    config_file = base_path / "game_config.json"
    config_file.write_text(json.dumps(raw_config), encoding="utf-8")
    return config_file, raw_config


def test_validate_game_config_paths_success(tmp_path: Path) -> None:
    """Test validating game config paths under normal successful conditions."""
    config_file, _ = _create_sample_game_config(base_path=tmp_path)
    cfg = validate_game_config_paths(config_path=config_file, base_dir=tmp_path)
    assert cfg.screen_title == "Test Game"


def test_validate_game_config_paths_missing_config_file(tmp_path: Path) -> None:
    """Test error when game config file itself does not exist."""
    missing_file = tmp_path / "nonexistent_config.json"
    with pytest.raises(FileNotFoundError, match="Game config not found"):
        validate_game_config_paths(config_path=missing_file)


@pytest.mark.parametrize(
    ("key_section", "field", "invalid_val", "expected_err"),
    [
        ("assets", "assets_dir", "nonexistent_assets", "Configured assets_dir does not exist"),
        ("assets", "scenes_dir", "data/nonexistent_scenes", "Configured scenes_dir does not exist"),
        ("assets", "items_file", "data/nonexistent_items.yaml", "Configured items_file does not exist"),
        (
            "assets",
            "player_sprite",
            "sprites/nonexistent_player.png",
            "Configured player_sprite does not exist",
        ),
        ("assets", "ink_story_file", "story/nonexistent_story.json", "Configured ink_story_file does not exist"),
        ("i18n", "i18n_dir", "nonexistent_i18n", "Configured i18n_dir does not exist"),
    ],
)
def test_validate_game_config_paths_missing_targets(
    tmp_path: Path, key_section: str, field: str, invalid_val: str, expected_err: str
) -> None:
    """Test FileNotFoundError for each missing configured path target."""
    config_file, raw_config = _create_sample_game_config(base_path=tmp_path)
    bad_config = dict(raw_config)
    bad_config[key_section] = dict(raw_config[key_section])
    bad_config[key_section][field] = invalid_val
    config_file.write_text(json.dumps(bad_config), encoding="utf-8")

    with pytest.raises(FileNotFoundError, match=expected_err):
        validate_game_config_paths(config_path=config_file, base_dir=tmp_path)


def test_validate_game_config_paths_default_base_dir(tmp_path: Path) -> None:
    """Test validate_game_config_paths when base_dir is None (auto-derived)."""
    game_sub_dir = tmp_path / "game_sub"
    assets_dir = game_sub_dir / "assets"
    assets_dir.mkdir(parents=True)
    game_cfg_file = game_sub_dir / "config" / "game_config.json"
    game_cfg_file.parent.mkdir(parents=True)

    scenes_dir = assets_dir / "scenes"
    scenes_dir.mkdir()
    items_file = assets_dir / "items.yaml"
    items_file.write_text("items: []", encoding="utf-8")
    player_file = assets_dir / "player.png"
    player_file.write_text("fake", encoding="utf-8")

    cfg_dict = {
        "assets": {
            "assets_dir": "assets",
            "scenes_dir": "scenes",
            "items_file": "items.yaml",
            "player_sprite": "player.png",
            "ink_story_file": None,
        },
        "i18n": {
            "i18n_dir": None,
            "default_language": "en",
        },
        "window": {"title": "Sub Game"},
    }
    game_cfg_file.write_text(json.dumps(cfg_dict), encoding="utf-8")
    cfg = validate_game_config_paths(config_path=game_cfg_file, base_dir=None)
    assert cfg.screen_title == "Sub Game"
