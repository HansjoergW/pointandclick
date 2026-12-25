"""Unit tests for AssetConfig path resolution, defaults, and overrides."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from pacframework.core.engine.asset_config import AssetConfig


@pytest.mark.feature("F-FW-ENGINE-BOOTSTRAP-002", hash="f3af0")
@pytest.mark.constraint("F-FW-ENGINE-BOOTSTRAP-002-C-001", hash="7a350")
@pytest.mark.feature("F-FW-PROJECT-LAYOUT-002", hash="38313")
@pytest.mark.constraint("F-FW-PROJECT-LAYOUT-002-C-001", hash="6f97a")
@pytest.mark.constraint("F-FW-PROJECT-LAYOUT-002-C-002", hash="7bf0c")
def test_asset_config_defaults(tmp_path: Path) -> None:
    """Verifies canonical Scene-Bundle and Shared-Core default path conventions in AssetConfig."""
    assets = tmp_path / "assets"
    assets.mkdir()
    (assets / "scenes").mkdir(parents=True)
    (assets / "shared" / "inventory").mkdir(parents=True)
    (assets / "shared" / "inventory" / "items.yaml").write_text("{}", encoding="utf-8")
    (assets / "shared" / "sprites" / "player").mkdir(parents=True)
    (assets / "shared" / "sprites" / "player" / "player.yaml").write_text("sprite_id: player", encoding="utf-8")
    (assets / "shared" / "story").mkdir(parents=True)
    (assets / "shared" / "story" / "main_story.json").write_text("{}", encoding="utf-8")

    asset_cfg = AssetConfig(assets_dir=assets)

    assert asset_cfg.assets_dir == assets.resolve()
    assert asset_cfg.shared_dir == (assets / "shared").resolve()
    assert asset_cfg.scenes_dir == (assets / "scenes").resolve()
    assert asset_cfg.items_file == (assets / "shared" / "inventory" / "items.yaml").resolve()
    assert asset_cfg.player_sprite == (assets / "shared" / "sprites" / "player" / "player.yaml").resolve()
    assert asset_cfg.ink_story_file == (assets / "shared" / "story" / "main_story.json").resolve()


@pytest.mark.constraint("F-FW-ENGINE-BOOTSTRAP-002-C-002", hash="6278e")
@pytest.mark.constraint("F-FW-PROJECT-LAYOUT-002-C-003", hash="ae4b6")
def test_asset_config_explicit_overrides(tmp_path: Path) -> None:
    """Verifies overriding default relative paths in AssetConfig without silent fallback."""
    assets = tmp_path / "custom_assets"
    asset_cfg = AssetConfig.model_validate(
        {
            "assets_dir": str(assets),
            "shared_dir": "my_shared",
            "scenes_dir": "my_scenes",
            "items_file": "custom_items.json",
            "player_sprite": "hero.yaml",
            "ink_story_file": "my_story.json",
        }
    )

    assert asset_cfg.shared_dir == (assets / "my_shared").resolve()
    assert asset_cfg.scenes_dir == (assets / "my_scenes").resolve()
    assert asset_cfg.items_file == (assets / "custom_items.json").resolve()
    assert asset_cfg.player_sprite == (assets / "hero.yaml").resolve()
    assert asset_cfg.ink_story_file == (assets / "my_story.json").resolve()


def test_asset_config_optional_ink_story_absent(tmp_path: Path) -> None:
    """Verifies ink_story_file defaults to None when shared/story/main_story.json is absent."""
    assets = tmp_path / "assets"
    assets.mkdir()
    asset_cfg = AssetConfig(assets_dir=assets)
    assert asset_cfg.ink_story_file is None
    assert asset_cfg.items_file == (assets / "shared" / "inventory" / "items.yaml").resolve()


def test_asset_config_missing_assets_dir() -> None:
    """Verifies validation error when assets_dir is missing."""
    with pytest.raises(ValidationError):
        AssetConfig.model_validate({})
