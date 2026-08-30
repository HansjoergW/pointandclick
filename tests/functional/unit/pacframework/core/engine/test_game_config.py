"""Unit tests for modular PACGameConfig, AssetConfig, I18nConfig, GameplayConfig."""

import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from pacframework.core.engine.asset_config import AssetConfig
from pacframework.core.engine.game_config import PACGameConfig
from pacframework.core.engine.gameplay_config import GameplayConfig
from pacframework.core.engine.i18n_config import I18nConfig
from pacframework.core.engine.resolution import ResolutionConfig
from pacframework.core.engine.window import WindowConfig


def test_asset_config_defaults(tmp_path: Path) -> None:
    """Test default path conventions in AssetConfig."""
    assets = tmp_path / "assets"
    assets.mkdir()
    (assets / "data" / "scenes").mkdir(parents=True)
    (assets / "data" / "items.json").write_text("{}", encoding="utf-8")
    (assets / "sprites" / "player").mkdir(parents=True)
    (assets / "sprites" / "player" / "player_sheet.png").write_text("", encoding="utf-8")
    (assets / "story").mkdir(parents=True)
    (assets / "story" / "main_story.json").write_text("{}", encoding="utf-8")

    asset_cfg = AssetConfig(assets_dir=assets)

    assert asset_cfg.assets_dir == assets.resolve()
    assert asset_cfg.scenes_dir == (assets / "data" / "scenes").resolve()
    assert asset_cfg.items_file == (assets / "data" / "items.json").resolve()
    assert asset_cfg.player_spritesheet == (assets / "sprites" / "player" / "player_sheet.png").resolve()
    assert asset_cfg.ink_story_file == (assets / "story" / "main_story.json").resolve()


def test_asset_config_explicit_overrides(tmp_path: Path) -> None:
    """Test overriding default relative paths in AssetConfig."""
    assets = tmp_path / "custom_assets"
    asset_cfg = AssetConfig.model_validate(
        {
            "assets_dir": str(assets),
            "scenes_dir": "my_scenes",
            "items_file": "custom_items.json",
            "player_spritesheet": "hero.png",
            "ink_story_file": "my_story.json",
        }
    )

    assert asset_cfg.scenes_dir == (assets / "my_scenes").resolve()
    assert asset_cfg.items_file == (assets / "custom_items.json").resolve()
    assert asset_cfg.player_spritesheet == (assets / "hero.png").resolve()
    assert asset_cfg.ink_story_file == (assets / "my_story.json").resolve()


def test_pac_game_config_from_dict_structured(tmp_path: Path) -> None:
    """Test structured nested dictionary parsing in PACGameConfig."""
    raw_dict = {
        "assets": {
            "assets_dir": "assets",
        },
        "window": {
            "width": 1920,
            "height": 1080,
            "title": "Custom Adventure",
            "fullscreen": True,
        },
        "resolution": {
            "virtual_width": 640,
            "virtual_height": 360,
            "pixel_perfect_filter": False,
        },
        "i18n": {
            "i18n_dir": "data/i18n",
            "default_language": "de",
        },
        "gameplay": {
            "starting_scene": "intro",
            "player_start_position": [200.0, 100.0],
            "initial_items": ["map", "coin"],
            "fallback_use_item_payload": "ink:fallback",
        },
    }

    config = PACGameConfig.from_dict(raw_dict, base_dir=tmp_path)

    assert config.assets_dir == (tmp_path / "assets").resolve()
    assert config.window_width == 1920
    assert config.window_height == 1080
    assert config.screen_title == "Custom Adventure"
    assert config.fullscreen is True
    assert config.virtual_width == 640
    assert config.virtual_height == 360
    assert config.i18n_dir == (tmp_path / "assets" / "data" / "i18n").resolve()
    assert config.default_language == "de"
    assert config.starting_scene == "intro"
    assert config.player_start_position == (200.0, 100.0)
    assert config.initial_items == ["map", "coin"]
    assert config.fallback_use_item_payload == "ink:fallback"


def test_pac_game_config_i18n_dir_conventions(tmp_path: Path) -> None:
    """Test convention-based automatic resolution of i18n_dir when omitted or specified."""
    assets = tmp_path / "assets"
    i18n_folder = assets / "data" / "i18n"
    i18n_folder.mkdir(parents=True)

    # 1. Omitted i18n_dir discovers assets/data/i18n
    config = PACGameConfig.model_validate({"assets": {"assets_dir": str(assets)}})
    assert config.i18n_dir == i18n_folder.resolve()

    # 2. Explicit relative i18n_dir resolves against assets_dir
    config_explicit = PACGameConfig.model_validate(
        {"assets": {"assets_dir": str(assets)}, "i18n": {"i18n_dir": "custom_i18n"}}
    )
    assert config_explicit.i18n_dir == (assets / "custom_i18n").resolve()

    # 3. None returned if convention folder does not exist and i18n_dir is None
    empty_assets = tmp_path / "empty_assets"
    empty_assets.mkdir()
    config_none = PACGameConfig.model_validate({"assets": {"assets_dir": str(empty_assets)}})
    assert config_none.i18n_dir is None


def test_pac_game_config_from_json_file(tmp_path: Path) -> None:
    """Test loading configuration from a JSON file."""
    config_file = tmp_path / "game_config.json"
    json_content = {
        "assets": {
            "assets_dir": "game_assets",
        },
        "window": {
            "width": 800,
            "height": 450,
            "title": "JSON Adventure",
        },
        "gameplay": {
            "starting_scene": "lobby",
        },
    }
    config_file.write_text(json.dumps(json_content), encoding="utf-8")

    config = PACGameConfig.from_json(config_file)
    assert config.assets_dir == (tmp_path / "game_assets").resolve()
    assert config.window_width == 800
    assert config.window_height == 450
    assert config.screen_title == "JSON Adventure"
    assert config.starting_scene == "lobby"


def test_pac_game_config_from_json_missing_file() -> None:
    """Test FileNotFoundError when JSON config does not exist."""
    with pytest.raises(FileNotFoundError):
        PACGameConfig.from_json("non_existent_config.json")


def test_pac_game_config_flat_dict_compatibility(tmp_path: Path) -> None:
    """Test backwards-compatibility / convenience flat dict parsing."""
    raw_flat = {
        "assets_dir": "assets",
        "scenes_dir": "assets/data/scenes",
        "items_file": "assets/data/items.json",
        "player_spritesheet": "assets/sprites/player.png",
        "virtual_width": 1280,
        "virtual_height": 720,
        "screen_title": "Flat Title",
        "starting_scene": "room_street",
    }

    config = PACGameConfig.from_dict(raw_flat, base_dir=tmp_path)
    assert config.assets_dir == (tmp_path / "assets").resolve()
    assert config.virtual_width == 1280
    assert config.screen_title == "Flat Title"
    assert config.starting_scene == "room_street"


def test_pac_game_config_missing_assets_dir() -> None:
    """Test validation error when assets_dir is omitted."""
    with pytest.raises(ValidationError):
        PACGameConfig.model_validate({"assets": {}})


def test_pac_game_config_get_sub_configs(tmp_path: Path) -> None:
    """Test get_window_config and get_resolution_config extractors."""
    config = PACGameConfig(
        assets=AssetConfig(assets_dir=tmp_path / "assets"),
        window=WindowConfig(width=640, height=360, title="SubConfig Test", fullscreen=True),
        resolution=ResolutionConfig(virtual_width=640, virtual_height=360, pixel_perfect_filter=False),
        i18n=I18nConfig(default_language="en"),
        gameplay=GameplayConfig(starting_scene="room_street"),
    )

    win_cfg = config.get_window_config()
    assert win_cfg.width == 640
    assert win_cfg.height == 360
    assert win_cfg.title == "SubConfig Test"
    assert win_cfg.fullscreen is True

    res_cfg = config.get_resolution_config()
    assert res_cfg.virtual_width == 640
    assert res_cfg.virtual_height == 360
    assert res_cfg.pixel_perfect_filter is False
