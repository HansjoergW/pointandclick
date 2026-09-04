"""Compliance test to ensure all configured paths in demo game config exist on disk (DOC-CFG-001)."""

from pathlib import Path

import pytest

from pacframework import PACGameConfig

GAME_ROOT = Path(__file__).resolve().parent.parent.parent
YAML_CONFIG = GAME_ROOT / "assets" / "config" / "game_config.yaml"
CONFIG_PATH = YAML_CONFIG if YAML_CONFIG.is_file() else (GAME_ROOT / "assets" / "config" / "game_config.json")


@pytest.mark.compliance("DOC-CFG-001")
def test_demo_game_config_paths_exist() -> None:
    """Verifies that all paths declared in game_config exist on disk."""
    assert CONFIG_PATH.is_file(), f"Game config not found at: {CONFIG_PATH}"

    config = PACGameConfig.from_file(path=CONFIG_PATH, base_dir=GAME_ROOT)

    # Assets root
    assert config.assets_dir.is_dir(), f"Configured assets_dir does not exist: {config.assets_dir}"

    # Scenes directory
    assert config.scenes_dir.is_dir(), f"Configured scenes_dir does not exist: {config.scenes_dir}"

    # Items file
    assert config.items_file.is_file(), f"Configured items_file does not exist: {config.items_file}"

    # Player spritesheet
    assert config.player_spritesheet.is_file(), (
        f"Configured player_spritesheet does not exist: {config.player_spritesheet}"
    )

    # Ink story file (if present)
    if config.ink_story_file is not None:
        assert config.ink_story_file.is_file(), f"Configured ink_story_file does not exist: {config.ink_story_file}"

    # Internationalization directory
    assert config.i18n_dir is not None, "i18n_dir must be configured in demo game game_config.json"
    assert config.i18n_dir.is_dir(), f"Configured i18n_dir does not exist: {config.i18n_dir}"
