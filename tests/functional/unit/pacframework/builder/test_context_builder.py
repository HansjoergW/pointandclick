"""Unit tests for GameContextBuilder."""

from pathlib import Path

import pytest

from pacframework.builder.context_builder import GameContextBuilder
from pacframework.core.context import GameContext
from pacframework.core.engine.asset_config import AssetConfig
from pacframework.core.engine.game_config import PACGameConfig
from pacframework.core.engine.gameplay_config import GameplayConfig
from pacframework.core.engine.resolution import ResolutionConfig
from pacframework.core.engine.window import WindowConfig

TEST_RESOURCES_DIR = Path(__file__).resolve().parents[3] / "support" / "resources"


@pytest.fixture
def test_config() -> PACGameConfig:
    assets_path = TEST_RESOURCES_DIR
    return PACGameConfig(
        assets=AssetConfig(
            assets_dir=assets_path,
            scenes_dir=assets_path / "data" / "scenes",
            items_file=assets_path / "data" / "items.json",
            player_spritesheet=assets_path / "sprites" / "player" / "player_sheet.png",
            ink_story_file=assets_path / "story" / "main_story.json",
        ),
        window=WindowConfig(width=640, height=360, title="Test Adventure"),
        resolution=ResolutionConfig(virtual_width=640, virtual_height=360),
        gameplay=GameplayConfig(starting_scene="scene_primary", initial_items=["key_secondary"]),
    )


def test_game_context_builder(test_config: PACGameConfig) -> None:
    """Verify GameContextBuilder constructs a populated GameContext."""
    ctx = GameContextBuilder.build_context(config=test_config)
    assert isinstance(ctx, GameContext)
    assert ctx.config == test_config
