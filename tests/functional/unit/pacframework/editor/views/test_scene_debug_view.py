"""Unit tests for SceneDebugView."""

from pathlib import Path
from unittest.mock import MagicMock

import arcade
import pytest

from pacframework.builder.environment_builder import GameEnvironmentBuilder
from pacframework.core.engine.asset_config import AssetConfig
from pacframework.core.engine.game_config import PACGameConfig
from pacframework.core.engine.gameplay_config import GameplayConfig
from pacframework.core.engine.resolution import ResolutionConfig
from pacframework.core.engine.window import WindowConfig
from pacframework.editor.state.debug_config import DebugLaunchConfig
from pacframework.editor.views.scene_debug_view import SceneDebugView

TEST_RESOURCES_DIR = Path(__file__).resolve().parents[4] / "support" / "resources"


@pytest.fixture
def test_game_config() -> PACGameConfig:
    assets_path = TEST_RESOURCES_DIR
    return PACGameConfig(
        assets=AssetConfig(
            assets_dir=assets_path,
            scenes_dir=assets_path / "data" / "scenes",
            items_file=assets_path / "data" / "items.json",
            player_spritesheet=assets_path / "sprites" / "player" / "player_sheet.png",
            ink_story_file=assets_path / "story" / "main_story.json",
        ),
        window=WindowConfig(width=640, height=360, title="Debug Simulation Test"),
        resolution=ResolutionConfig(virtual_width=640, virtual_height=360),
        gameplay=GameplayConfig(starting_scene="scene_primary", initial_items=[]),
    )


def test_scene_debug_view_setup_and_injection(test_game_config: PACGameConfig) -> None:
    """Verifies that SceneDebugView correctly injects inventory, spawn point, and story flags."""
    gameplay_base = GameEnvironmentBuilder.build_default(config=test_game_config)
    mock_parent_view = MagicMock()

    debug_cfg = DebugLaunchConfig(
        spawn_point=(120.0, 80.0),
        initial_items=["key_secondary"],
        story_flags={"door_unlocked": True},
    )

    debug_view = SceneDebugView(
        context=gameplay_base.context,
        presentation=gameplay_base.presentation,
        parent_editor_view=mock_parent_view,
        debug_config=debug_cfg,
    )

    debug_view.setup(starting_scene="scene_primary")

    # Inventory item injected
    assert debug_view.inventory.has_item(item_id="key_secondary")

    # Teleport to spawn point
    if debug_view.player is not None:
        assert debug_view.player.x == 120.0
        assert debug_view.player.y == 80.0

    # Injected story flags
    if debug_view.ink_runner and debug_view.ink_runner.story:
        assert debug_view.ink_runner.get_variable(var_name="door_unlocked") is True


def test_scene_debug_view_return_to_editor(test_game_config: PACGameConfig) -> None:
    """Verifies that Escape and F5 trigger return_to_editor to the parent editor view."""
    gameplay_base = GameEnvironmentBuilder.build_default(config=test_game_config)
    mock_parent_view = MagicMock()
    mock_window = MagicMock()

    debug_view = SceneDebugView(
        context=gameplay_base.context,
        presentation=gameplay_base.presentation,
        parent_editor_view=mock_parent_view,
    )
    debug_view.window = mock_window

    # Trigger via Escape key
    debug_view.on_key_press(symbol=arcade.key.ESCAPE, modifiers=0)
    mock_window.default_camera.use.assert_called_once()
    mock_window.show_view.assert_called_with(new_view=mock_parent_view)

    mock_window.reset_mock()
    # Trigger via F5 key
    debug_view.on_key_press(symbol=arcade.key.F5, modifiers=0)
    mock_window.default_camera.use.assert_called_once()
    mock_window.show_view.assert_called_with(new_view=mock_parent_view)


def test_scene_debug_view_draw_banner(test_game_config: PACGameConfig) -> None:
    """Verifies that on_draw executes render pipeline and draws debug banner."""
    from unittest.mock import patch

    gameplay_base = GameEnvironmentBuilder.build_default(config=test_game_config)
    mock_parent_view = MagicMock()
    mock_window = MagicMock()
    mock_window.width = 1280
    mock_window.height = 720

    debug_view = SceneDebugView(
        context=gameplay_base.context,
        presentation=gameplay_base.presentation,
        parent_editor_view=mock_parent_view,
    )
    debug_view.window = mock_window

    with (
        patch.object(debug_view.render_pipeline, "render") as mock_render,
        patch("arcade.draw_rect_filled") as mock_rect,
        patch("arcade.draw_rect_outline") as mock_outline,
        patch("arcade.draw_text") as mock_text,
    ):
        debug_view.on_draw()
        mock_render.assert_called_once()
        mock_rect.assert_called_once()
        mock_outline.assert_called_once()
        mock_text.assert_called_once()


def test_scene_debug_view_delegates_other_keys(test_game_config: PACGameConfig) -> None:
    """Verifies keys other than Esc/F5 delegate to superclass on_key_press."""
    from unittest.mock import patch

    gameplay_base = GameEnvironmentBuilder.build_default(config=test_game_config)
    mock_parent_view = MagicMock()
    debug_view = SceneDebugView(
        context=gameplay_base.context,
        presentation=gameplay_base.presentation,
        parent_editor_view=mock_parent_view,
    )
    with patch("pacframework.presentation.views.gameplay_view.PACGameplayView.on_key_press") as mock_super_key:
        debug_view.on_key_press(symbol=arcade.key.SPACE, modifiers=0)
        mock_super_key.assert_called_once_with(symbol=arcade.key.SPACE, modifiers=0)
