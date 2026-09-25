"""Unit tests for AssetConfig path resolution, defaults, and overrides."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from pacframework.core.engine.asset_config import AssetConfig


def test_asset_config_defaults(tmp_path: Path) -> None:
    """Verifies default path conventions in AssetConfig."""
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
    """Verifies overriding default relative paths in AssetConfig."""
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


def test_asset_config_missing_assets_dir() -> None:
    """Verifies validation error when assets_dir is missing."""
    with pytest.raises(ValidationError):
        AssetConfig.model_validate({})
