"""Unit tests for GameContext."""

from unittest.mock import MagicMock

import pytest

from pacframework.core.context import GameContext
from pacframework.core.engine.asset_config import AssetConfig
from pacframework.core.engine.game_config import PACGameConfig
from pacframework.core.engine.gameplay_config import GameplayConfig
from pacframework.core.engine.resolution import ResolutionConfig
from pacframework.core.engine.window import WindowConfig
from pacframework.core.events.bus import EventBus
from pacframework.core.navigation.geometry import Point
from pacframework.core.registries.hotspot_action import HotspotActionRegistry
from pacframework.core.scene.entities import PlayerCharacterEntity


@pytest.fixture
def dummy_config(tmp_path) -> PACGameConfig:
    assets_dir = tmp_path / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    return PACGameConfig(
        assets=AssetConfig(
            assets_dir=assets_dir,
            scenes_dir=assets_dir / "scenes",
            items_file=assets_dir / "items.json",
            player_spritesheet=assets_dir / "player.png",
            ink_story_file=assets_dir / "story.json",
        ),
        window=WindowConfig(width=640, height=360, title="Test Window"),
        resolution=ResolutionConfig(virtual_width=640, virtual_height=360),
        gameplay=GameplayConfig(starting_scene="start_scene", initial_items=["key_1"]),
    )


def test_game_context_initialization(dummy_config: PACGameConfig):
    """Verify that GameContext holds all required core subsystems."""
    mock_scene_mgr = MagicMock()
    mock_inventory = MagicMock()
    mock_audio = MagicMock()
    mock_save = MagicMock()
    mock_player = PlayerCharacterEntity(position=Point(x=10, y=20), animator=MagicMock())
    mock_ink = MagicMock()
    mock_loc = MagicMock()
    mock_ink_events = MagicMock()
    mock_hotspots = HotspotActionRegistry()
    mock_cutscene = MagicMock()
    mock_inputs = MagicMock()
    mock_bus = EventBus()

    context = GameContext(
        config=dummy_config,
        event_bus=mock_bus,
        scene_manager=mock_scene_mgr,
        inventory=mock_inventory,
        audio=mock_audio,
        save_manager=mock_save,
        player=mock_player,
        ink_runner=mock_ink,
        loc=mock_loc,
        cutscene_runner=mock_cutscene,
        ink_event_registry=mock_ink_events,
        hotspot_action_registry=mock_hotspots,
        input_action_registry=mock_inputs,
    )

    assert context.config == dummy_config
    assert context.event_bus == mock_bus
    assert context.scene_manager == mock_scene_mgr
    assert context.inventory == mock_inventory
    assert context.audio == mock_audio
    assert context.save_manager == mock_save
    assert context.player == mock_player
    assert context.ink_runner == mock_ink
    assert context.loc == mock_loc
    assert context.cutscene_runner == mock_cutscene
    assert context.ink_event_registry == mock_ink_events
    assert context.hotspot_action_registry == mock_hotspots
    assert context.input_action_registry == mock_inputs
