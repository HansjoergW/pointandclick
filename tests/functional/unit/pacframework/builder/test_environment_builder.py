"""Unit tests for GameEnvironmentBuilder."""

from unittest.mock import MagicMock

import pytest
from tests.support.paths import SUPPORT_RESOURCES_DIR

from pacframework.builder.environment_builder import GameEnvironmentBuilder
from pacframework.core.context import GameContext
from pacframework.core.engine import GameplayConfig, ResolutionConfig, WindowConfig
from pacframework.core.engine.asset_config import AssetConfig
from pacframework.core.engine.game_config import PACGameConfig
from pacframework.core.navigation.geometry import Point
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.presentation.views.gameplay_view import PACGameplayView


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


@pytest.mark.feature("F-FW-ENGINE-BOOTSTRAP-004", hash="d4156")
@pytest.mark.constraint("F-FW-ENGINE-BOOTSTRAP-004-C-001", hash="13e65")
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
        GameEnvironmentBuilder.create(config=test_config).with_player(player=mock_player).with_audio(audio=mock_audio)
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


@pytest.mark.feature("F-FW-ENGINE-BOOTSTRAP-004", hash="d4156")
@pytest.mark.constraint("F-FW-ENGINE-BOOTSTRAP-004-C-004", hash="ffc8f")
def test_build_start_view_and_main_menu_transitions(test_config: PACGameConfig) -> None:
    """Verify build_start_view respects main_menu.enabled and shares GameContext into gameplay."""
    import arcade

    from pacframework.core.engine import MainMenuConfig
    from pacframework.core.events import LoadGameRequestedEvent
    from pacframework.presentation.views import PACMainMenuView

    # 1. Default enabled=True returns PACMainMenuView
    builder = GameEnvironmentBuilder.create(config=test_config)
    start_view = builder.build_start_view()
    assert isinstance(start_view, PACMainMenuView)

    # 2. enabled=False returns PACGameplayView directly
    disabled_config = test_config.model_copy(update={"main_menu": MainMenuConfig(enabled=False)})
    direct_view = GameEnvironmentBuilder.create(config=disabled_config).build_start_view()
    assert isinstance(direct_view, PACGameplayView)

    # 3. Default on_play and on_load_slot share GameContext and transition window
    ctx = GameEnvironmentBuilder.build_context_default(config=test_config)
    mock_window = MagicMock()
    menu_view = GameEnvironmentBuilder.create(config=test_config).build_main_menu(context=ctx)
    assert isinstance(menu_view, PACMainMenuView)
    menu_view.window = mock_window
    menu_view.setup()

    px, py = menu_view.get_button_center(action_id="play")
    menu_view.on_mouse_press(int(px), int(py), arcade.MOUSE_BUTTON_LEFT, 0)
    mock_window.show_view.assert_called_once()
    shown_view = mock_window.show_view.call_args.kwargs["new_view"]
    assert isinstance(shown_view, PACGameplayView)
    assert shown_view.context is ctx

    # 4. on_load_slot transitions to gameplay and publishes LoadGameRequestedEvent
    received_slots: list[str] = []
    ctx.event_bus.subscribe(
        event_type=LoadGameRequestedEvent,
        handler=lambda event: received_slots.append(event.slot_id),
    )
    menu_view._handle_load_slot(slot_id="slot_2")
    assert received_slots == ["slot_2"]

    # 5. Quit closes active window
    qx, qy = menu_view.get_button_center(action_id="quit")
    menu_view.on_mouse_press(int(qx), int(qy), arcade.MOUSE_BUTTON_LEFT, 0)
    mock_window.close.assert_called_once()


@pytest.mark.feature("F-FW-UI-HUD-007", hash="bcc5d")
@pytest.mark.constraint("F-FW-UI-HUD-007-C-004", hash="1cc93")
@pytest.mark.constraint("F-FW-ENGINE-BOOTSTRAP-004-C-004", hash="ffc8f")
def test_with_main_menu_view_custom_factory_replacement(test_config: PACGameConfig) -> None:
    """Verify GameEnvironmentBuilder.with_main_menu_view substitutes a custom Arcade View."""
    import arcade

    class CustomTitleView(arcade.View):
        def __init__(self, *, context: GameContext, on_play, on_load_slot, on_quit) -> None:
            try:
                super().__init__()
            except RuntimeError:
                self.window = None  # type: ignore[assignment]
            self.context = context
            self.on_play = on_play
            self.on_load_slot = on_load_slot
            self.on_quit = on_quit

    custom_view = (
        GameEnvironmentBuilder.create(config=test_config)
        .with_main_menu_view(
            main_menu_factory=lambda *, context, on_play, on_load_slot, on_quit: CustomTitleView(
                context=context,
                on_play=on_play,
                on_load_slot=on_load_slot,
                on_quit=on_quit,
            )
        )
        .build_start_view()
    )
    assert isinstance(custom_view, CustomTitleView)
    assert custom_view.context.config == test_config


@pytest.mark.feature("F-FW-UI-HUD-008", hash="bb29e")
@pytest.mark.constraint("F-FW-UI-HUD-008-C-004", hash="f97bd")
def test_with_cursor_ui_custom_substitution(test_config: PACGameConfig) -> None:
    """Verify GameEnvironmentBuilder.with_cursor_ui substitutes a custom CursorUIProtocol."""
    from unittest.mock import MagicMock

    from pacframework.presentation.ui.protocols import CursorUIProtocol

    custom_cursor = MagicMock(spec=CursorUIProtocol)
    custom_cursor.priority = 1000

    view = GameEnvironmentBuilder.create(config=test_config).with_cursor_ui(cursor_ui=custom_cursor).build()
    assert view.cursor_ui is custom_cursor
    assert view.ui_manager.get_element_by_type(element_type=CursorUIProtocol) is custom_cursor
