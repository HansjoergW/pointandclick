"""Unit tests for top-level PACGameConfig parsing, file loading, and sub-config extraction."""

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

    config = PACGameConfig.from_dict(data=raw_dict, base_dir=tmp_path)

    assert config.assets_dir == (tmp_path / "assets").resolve()
    assert config.window_width == 1920
    assert config.window_height == 1080
    assert config.screen_title == "Custom Adventure"
    assert config.fullscreen is True
    assert config.virtual_width == 640
    assert config.virtual_height == 360
    assert config.pixel_perfect_filter is False
    assert config.i18n_dir == (tmp_path / "assets" / "data" / "i18n").resolve()
    assert config.default_language == "de"
    assert config.starting_scene == "intro"
    assert config.player_start_position == (200.0, 100.0)
    assert config.initial_items == ["map", "coin"]
    assert config.fallback_use_item_payload == "ink:fallback"


def test_pac_game_config_from_file_json(tmp_path: Path) -> None:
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

    config = PACGameConfig.from_file(path=config_file)
    assert config.assets_dir == (tmp_path / "game_assets").resolve()
    assert config.window_width == 800
    assert config.window_height == 450
    assert config.screen_title == "JSON Adventure"
    assert config.starting_scene == "lobby"


def test_pac_game_config_from_file_missing_file() -> None:
    """Test FileNotFoundError when config file does not exist."""
    with pytest.raises(FileNotFoundError):
        PACGameConfig.from_file(path="non_existent_config.json")


def test_pac_game_config_rejects_flat_dict(tmp_path: Path) -> None:
    """Test that unstructured flat dictionary is rejected and raises ValidationError."""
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

    with pytest.raises(ValidationError):
        PACGameConfig.from_dict(data=raw_flat, base_dir=tmp_path)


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


def test_pac_game_config_resolve_asset_path(tmp_path: Path) -> None:
    """Test asset path resolution for absolute, relative, and root-prefixed paths."""
    assets_dir = tmp_path / "game_assets"
    assets_dir.mkdir()
    sample_file = assets_dir / "sounds" / "click.wav"
    sample_file.parent.mkdir()
    sample_file.touch()

    config = PACGameConfig(
        assets=AssetConfig(assets_dir=assets_dir),
        gameplay=GameplayConfig(starting_scene="intro"),
    )

    # 1. Absolute path
    abs_path = Path("C:/arbitrary/absolute/path.ogg") if Path("C:/").exists() else Path("/tmp/path.ogg")
    assert config.resolve_asset_path(path_str=str(abs_path)) == abs_path

    # 2. Relative path
    rel_path = config.resolve_asset_path(path_str="sounds/click.wav")
    assert rel_path == sample_file

    # 3. Path prefixed with root directory name
    prefixed_path = config.resolve_asset_path(path_str="game_assets/sounds/click.wav")
    assert prefixed_path == sample_file
