"""Unit tests for GameUIBuilder and GameContextBuilder."""

from pathlib import Path
from unittest.mock import MagicMock

import pytest

from pacframework.builder.context_builder import GameContextBuilder
from pacframework.builder.ui_builder import GameUIBuilder
from pacframework.core.context import GameContext
from pacframework.core.engine.asset_config import AssetConfig
from pacframework.core.engine.game_config import PACGameConfig
from pacframework.core.engine.gameplay_config import GameplayConfig
from pacframework.core.engine.resolution import ResolutionConfig
from pacframework.core.engine.window import WindowConfig
from pacframework.presentation.ui.container import UIContainer
from pacframework.presentation.ui.manager import PriorityUIManager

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


def test_game_context_builder(test_config: PACGameConfig):
    """Verify GameContextBuilder constructs a populated GameContext."""
    ctx = GameContextBuilder.build_context(config=test_config)
    assert isinstance(ctx, GameContext)
    assert ctx.config == test_config


def test_game_ui_builder(test_config: PACGameConfig):
    """Verify GameUIBuilder builds modals and UIContainer."""
    ctx = GameContextBuilder.build_context(config=test_config)
    ui_mgr = PriorityUIManager()
    save_dialog, pause_dialog, ui_container = GameUIBuilder.build_ui(
        config=test_config,
        context=ctx,
        ui_manager=ui_mgr,
    )
    assert save_dialog is not None
    assert pause_dialog is not None
    assert isinstance(ui_container, UIContainer)
    assert ui_container.dialog_ui is not None
    assert ui_container.inventory_ui is not None
    assert ui_container.menu_ui is not None


def test_game_ui_builder_with_preassembled_ui(test_config: PACGameConfig):
    """Verify GameUIBuilder accepts pre-assembled UIContainer."""
    ctx = GameContextBuilder.build_context(config=test_config)
    ui_mgr = PriorityUIManager()
    inv_mock = MagicMock()
    inv_mock.priority = 10
    diag_mock = MagicMock()
    diag_mock.priority = 20
    menu_mock = MagicMock()
    menu_mock.priority = 30
    mock_container = UIContainer(
        inventory_ui=inv_mock,
        dialog_ui=diag_mock,
        menu_ui=menu_mock,
    )
    _, _, resolved_container = GameUIBuilder.build_ui(
        config=test_config,
        context=ctx,
        ui_manager=ui_mgr,
        ui=mock_container,
    )
    assert resolved_container == mock_container
