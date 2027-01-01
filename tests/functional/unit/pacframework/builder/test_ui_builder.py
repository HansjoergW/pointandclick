"""Unit tests for GameUIBuilder."""

from unittest.mock import MagicMock

import pytest
from tests.support.paths import SUPPORT_RESOURCES_DIR

from pacframework.builder.context_builder import GameContextBuilder
from pacframework.builder.ui_builder import GameUIBuilder
from pacframework.core.engine import GameplayConfig, ResolutionConfig, WindowConfig
from pacframework.core.engine.asset_config import AssetConfig
from pacframework.core.engine.game_config import PACGameConfig
from pacframework.presentation.ui.container import UIContainer
from pacframework.presentation.ui.manager import PriorityUIManager


@pytest.fixture
def test_config() -> PACGameConfig:
    assets_path = SUPPORT_RESOURCES_DIR
    return PACGameConfig(
        assets=AssetConfig(
            assets_dir=assets_path,
            scenes_dir=assets_path / "data" / "scenes",
            items_file=assets_path / "data" / "items.json",
            player_sprite=assets_path / "sprites" / "player" / "player.yaml",
            ink_story_file=assets_path / "story" / "main_story.json",
        ),
        window=WindowConfig(width=640, height=360, title="Test Adventure"),
        resolution=ResolutionConfig(virtual_width=640, virtual_height=360),
        gameplay=GameplayConfig(starting_scene="scene_primary", initial_items=["key_secondary"]),
    )


@pytest.mark.constraint("F-FW-ENGINE-BOOTSTRAP-004-C-003", hash="01d50")
def test_game_ui_builder(test_config: PACGameConfig) -> None:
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


def test_game_ui_builder_with_preassembled_ui(test_config: PACGameConfig) -> None:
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


def test_game_ui_builder_disables_menu_when_allow_menu_false(test_config: PACGameConfig) -> None:
    """Reproduce TASK-269: allow_menu=False omits DefaultMenuUI and menu modal registrations."""
    from pacframework.presentation.ui.menu_ui import DefaultMenuUI
    from pacframework.presentation.ui.pause_dialog import PauseModalUI
    from pacframework.presentation.ui.save_load_dialog import SaveLoadModalUI

    test_config.gameplay.allow_menu = False
    ctx = GameContextBuilder.build_context(config=test_config)
    ui_mgr = PriorityUIManager()

    _, _, ui_container = GameUIBuilder.build_ui(
        config=test_config,
        context=ctx,
        ui_manager=ui_mgr,
    )

    assert ui_container.menu_ui is None
    assert ui_mgr.get_element_by_type(element_type=DefaultMenuUI) is None
    assert ui_mgr.get_element_by_type(element_type=PauseModalUI) is None
    assert ui_mgr.get_element_by_type(element_type=SaveLoadModalUI) is not None
    # Cursor UI remains active in Scene Debug View (allow_menu=False)
    assert ui_container.cursor_ui is not None


@pytest.mark.feature("F-FW-UI-HUD-008", hash="bb29e")
@pytest.mark.constraint("F-FW-UI-HUD-008-C-004", hash="f97bd")
def test_game_ui_builder_custom_cursor_ui_substitution(test_config: PACGameConfig) -> None:
    """Verify GameUIBuilder accepts custom CursorUIProtocol via cursor_ui arg or UIContainer."""
    from pacframework.presentation.ui.protocols import CursorUIProtocol

    ctx = GameContextBuilder.build_context(config=test_config)
    ui_mgr = PriorityUIManager()
    custom_cursor = MagicMock(spec=CursorUIProtocol)
    custom_cursor.priority = 1000

    _, _, ui_container = GameUIBuilder.build_ui(
        config=test_config,
        context=ctx,
        ui_manager=ui_mgr,
        cursor_ui=custom_cursor,
    )
    assert ui_container.cursor_ui is custom_cursor
    assert ui_mgr.get_element_by_type(element_type=CursorUIProtocol) is custom_cursor
