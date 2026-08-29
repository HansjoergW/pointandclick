"""Unit tests for PACGameConfig."""

from pathlib import Path

import pytest

from pacframework.core.engine.game_config import PACGameConfig


def test_pac_game_config_initialization(tmp_path: Path) -> None:
    """Test standard dataclass instantiation."""
    assets = tmp_path / "assets"
    scenes = assets / "data" / "scenes"
    items = assets / "data" / "items.json"
    spritesheet = assets / "sprites" / "player.png"
    story = assets / "story" / "main.json"

    config = PACGameConfig(
        assets_dir=assets,
        scenes_dir=scenes,
        items_file=items,
        player_spritesheet=spritesheet,
        ink_story_file=story,
        screen_width=800,
        screen_height=450,
        screen_title="Custom Game",
        starting_scene="intro_room",
        player_start_position=(100.0, 50.0),
        initial_items=["item1", "item2"],
        fallback_use_item_payload="ink:custom_fallback",
    )

    assert config.assets_dir == assets
    assert config.scenes_dir == scenes
    assert config.items_file == items
    assert config.player_spritesheet == spritesheet
    assert config.ink_story_file == story
    assert config.screen_width == 800
    assert config.screen_height == 450
    assert config.screen_title == "Custom Game"
    assert config.starting_scene == "intro_room"
    assert config.player_start_position == (100.0, 50.0)
    assert config.initial_items == ["item1", "item2"]
    assert config.fallback_use_item_payload == "ink:custom_fallback"


def test_pac_game_config_from_dict_relative(tmp_path: Path) -> None:
    """Test from_dict with relative path resolution."""
    raw_data = {
        "assets_dir": "assets",
        "scenes_dir": "assets/data/scenes",
        "items_file": "assets/data/items.json",
        "player_spritesheet": "assets/sprites/player.png",
        "ink_story_file": "assets/story/main.json",
        "screen_width": 640,
        "screen_height": 360,
        "starting_scene": "room_street",
        "player_start_position": [200, 100],
        "initial_items": ["key"],
    }

    config = PACGameConfig.from_dict(raw_data, base_dir=tmp_path)

    assert config.assets_dir == (tmp_path / "assets").resolve()
    assert config.scenes_dir == (tmp_path / "assets" / "data" / "scenes").resolve()
    assert config.items_file == (tmp_path / "assets" / "data" / "items.json").resolve()
    assert config.player_spritesheet == (tmp_path / "assets" / "sprites" / "player.png").resolve()
    assert config.ink_story_file == (tmp_path / "assets" / "story" / "main.json").resolve()
    assert config.player_start_position == (200.0, 100.0)
    assert config.initial_items == ["key"]
    assert config.fallback_use_item_payload == "ink:fallback_use_item"


def test_pac_game_config_from_dict_missing_required() -> None:
    """Test that missing required paths raise ValueError."""
    with pytest.raises(KeyError):
        PACGameConfig.from_dict({"assets_dir": "assets"})


def test_pac_game_config_virtual_and_window_resolution(tmp_path: Path) -> None:
    """Test virtual_width, virtual_height, window_width, window_height, fullscreen, pixel_perfect_filter."""
    raw_data = {
        "assets_dir": "assets",
        "scenes_dir": "assets/data/scenes",
        "items_file": "assets/data/items.json",
        "player_spritesheet": "assets/sprites/player.png",
        "virtual_width": 1920,
        "virtual_height": 1080,
        "window_width": 1280,
        "window_height": 720,
        "fullscreen": True,
        "pixel_perfect_filter": False,
    }

    config = PACGameConfig.from_dict(raw_data, base_dir=tmp_path)
    assert config.virtual_width == 1920
    assert config.virtual_height == 1080
    assert config.window_width == 1280
    assert config.window_height == 720
    assert config.fullscreen is True
    assert config.pixel_perfect_filter is False
