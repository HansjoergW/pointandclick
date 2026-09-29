"""Unit tests for GameEnvironmentBuilder."""

from pathlib import Path
from unittest.mock import MagicMock

import pytest

from pacframework.builder.environment_builder import GameEnvironmentBuilder
from pacframework.core.context import GameContext
from pacframework.core.engine.asset_config import AssetConfig
from pacframework.core.engine.game_config import PACGameConfig
from pacframework.core.engine.gameplay_config import GameplayConfig
from pacframework.core.engine.resolution import ResolutionConfig
from pacframework.core.engine.window import WindowConfig
from pacframework.core.navigation.geometry import Point
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.presentation.views.gameplay_view import PACGameplayView

TEST_RESOURCES_DIR = Path(__file__).resolve().parents[4] / "resources"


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


def test_build_context_defaults(test_config: PACGameConfig):
    """Verify building a GameContext from config without overrides using fluent builder."""
    context = GameEnvironmentBuilder(config=test_config).build_context()
    assert isinstance(context, GameContext)
    assert context.config == test_config
    assert context.scene_manager is not None
    assert context.inventory is not None
    assert context.player is not None
    assert context.audio is not None
    assert context.save_manager is not None
    assert context.ink_runner is not None
    assert context.event_bus is not None


def test_build_context_fluent_chaining(test_config: PACGameConfig):
    """Verify building a GameContext with fluent chained overrides."""
    mock_player = PlayerCharacterEntity(position=Point(x=100, y=200), animator=MagicMock())
    mock_audio = MagicMock()
    builder = (
        GameEnvironmentBuilder.create(config=test_config)
        .with_player(player=mock_player)
        .with_audio(audio=mock_audio)
    )
    context = builder.build_context()
    assert context.player == mock_player
    assert context.audio == mock_audio


def test_build_gameplay_view_default(test_config: PACGameConfig):
    """Verify GameEnvironmentBuilder produces a wired PACGameplayView via static build_default shortcut."""
    view = GameEnvironmentBuilder.build_default(config=test_config)
    assert isinstance(view, PACGameplayView)
    assert view.context.config == test_config
    assert view.scene_manager == view.context.scene_manager
    assert view.inventory == view.context.inventory
    assert view.player == view.context.player
    assert view.audio == view.context.audio
    assert view.presentation is not None
    assert view.ui_manager is view.presentation.ui_manager
    assert view.hud_controller is view.presentation.hud_controller
    assert view.camera_controller is view.presentation.camera_controller


def test_build_gameplay_view_fluent_chaining(test_config: PACGameConfig):
    """Verify GameEnvironmentBuilder produces a wired PACGameplayView via fluent builder chaining."""
    mock_player = PlayerCharacterEntity(position=Point(x=150, y=250), animator=MagicMock())
    view = GameEnvironmentBuilder.create(config=test_config).with_player(player=mock_player).build()
    assert isinstance(view, PACGameplayView)
    assert view.player == mock_player
    assert view.context.player == mock_player
