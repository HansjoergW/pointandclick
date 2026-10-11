"""Unit tests for pacframework.testing pytest plugin."""

import json
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from pacframework.testing.pytest_plugin import (
    PACComplianceFile,
    PACComplianceItem,
    _find_pac_game_root,
    _resolve_game_config_file,
    pytest_addoption,
    pytest_collect_file,
)


def test_pytest_addoption() -> None:
    """Test that pytest options are registered cleanly without raising."""
    parser = MagicMock(spec=pytest.Parser)
    group = MagicMock()
    parser.getgroup.return_value = group

    pytest_addoption(parser=parser)
    parser.getgroup.assert_called_once_with("pacframework", "PACFramework testing options")
    assert group.addoption.call_count == 2


def test_find_pac_game_root(tmp_path: Path) -> None:
    """Test game root discovery by upward traversal."""
    game_dir = tmp_path / "my_game"
    config_dir = game_dir / "assets" / "config"
    config_dir.mkdir(parents=True)
    config_file = config_dir / "game_config.yaml"
    config_file.write_text("{}", encoding="utf-8")

    sub_dir = game_dir / "tests" / "compliance"
    sub_dir.mkdir(parents=True)

    discovered = _find_pac_game_root(start_dir=sub_dir)
    assert discovered == game_dir

    # When no config file exists
    assert _find_pac_game_root(start_dir=tmp_path / "other") is None


def test_resolve_game_config_file(tmp_path: Path) -> None:
    """Test resolving config file location in game root."""
    assert _resolve_game_config_file(game_root=tmp_path) is None

    config_in_root = tmp_path / "game_config.json"
    config_in_root.write_text("{}", encoding="utf-8")
    assert _resolve_game_config_file(game_root=tmp_path) == config_in_root

    # When assets/config exists, it takes precedence
    assets_config = tmp_path / "assets" / "config" / "game_config.yaml"
    assets_config.parent.mkdir(parents=True)
    assets_config.write_text("{}", encoding="utf-8")
    assert _resolve_game_config_file(game_root=tmp_path) == assets_config


def test_pytest_collect_file_disabled(tmp_path: Path) -> None:
    """Test that collection returns None when compliance is disabled or path doesn't match."""
    parent = MagicMock(spec=pytest.Collector)
    parent.config.getoption.side_effect = lambda opt, default=None: True if opt == "--disable-pac-compliance" else None

    dummy_file = tmp_path / "test_something.py"
    assert pytest_collect_file(file_path=dummy_file, parent=parent) is None


def test_pac_compliance_file_collection(tmp_path: Path) -> None:
    """Test collecting compliance items from a synthetic PAC game configuration."""
    game_root = tmp_path / "test_game"
    assets_dir = game_root / "assets"
    config_dir = assets_dir / "config"
    scenes_dir = assets_dir / "data" / "scenes"
    i18n_dir = assets_dir / "i18n"
    story_dir = assets_dir / "story"

    scenes_dir.mkdir(parents=True)
    config_dir.mkdir(parents=True)
    i18n_dir.mkdir(parents=True)
    story_dir.mkdir(parents=True)

    # Assets & Items
    items_file = assets_dir / "data" / "items.yaml"
    items_file.write_text("items:\n  - id: item.key\n", encoding="utf-8")

    player_sheet = assets_dir / "sprites" / "player.png"
    player_sheet.parent.mkdir(parents=True)
    player_sheet.write_text("fake", encoding="utf-8")

    story_file = story_dir / "main_story.json"
    story_data = {
        "inkVersion": 21,
        "root": [
            [["done", {"#n": "g-0"}], None],
            "done",
            {"global decl": ["ev", False, {"VAR=": "has_item_key"}, "/ev", "end", None]},
        ],
        "listDefs": {},
    }
    story_file.write_text(json.dumps(story_data), encoding="utf-8")

    en_dir = i18n_dir / "en"
    en_dir.mkdir()
    (en_dir / "strings.json").write_text(json.dumps({"greeting": "Hi"}), encoding="utf-8")

    config_data = {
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
        "window": {"title": "Test Game"},
    }
    config_file = config_dir / "game_config.json"
    config_file.write_text(json.dumps(config_data), encoding="utf-8")

    # Mock pytest collector parent
    parent = MagicMock(spec=pytest.Collector)
    parent.session = MagicMock()
    parent.config.getoption.side_effect = lambda opt, default=None: default

    collector = PACComplianceFile.from_parent(parent, path=config_file)
    items = collector.collect()

    item_names = [it.name for it in items]
    assert "test_game_config_paths" in item_names
    assert "test_i18n_parity" in item_names
    assert "test_item_narrative_compliance" in item_names
    assert "test_ink_knots" in item_names

    # Verify that runtest succeeds on generated items
    for it in items:
        assert isinstance(it, PACComplianceItem)
        it.runtest()
