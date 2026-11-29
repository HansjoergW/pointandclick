"""Integration tests for camera controller behavior during gameplay and transitions."""

from pathlib import Path

import arcade
import pytest

from pacframework.builder.environment_builder import GameEnvironmentBuilder
from pacframework.core.engine import GameplayConfig, ResolutionConfig, WindowConfig
from pacframework.core.engine.asset_config import AssetConfig
from pacframework.core.engine.game_config import PACGameConfig
from pacframework.core.events import SceneChangeRequestedEvent
from pacframework.presentation.ui.dialog_ui import DefaultDialogUI
from pacframework.presentation.views.gameplay_view import PACGameplayView

TEST_RESOURCES_DIR = Path(__file__).resolve().parents[4] / "tests" / "functional" / "support" / "resources"


@pytest.fixture
def game_config() -> PACGameConfig:
    assets_path = TEST_RESOURCES_DIR
    return PACGameConfig(
        assets=AssetConfig(
            assets_dir=assets_path,
            scenes_dir=assets_path / "data" / "scenes",
            items_file=assets_path / "data" / "items.json",
            player_sprite=assets_path / "sprites" / "player" / "player.yaml",
            ink_story_file=assets_path / "story" / "main_story.json",
        ),
        window=WindowConfig(width=640, height=360),
        resolution=ResolutionConfig(virtual_width=640, virtual_height=360),
        gameplay=GameplayConfig(starting_scene="scene_primary", initial_items=["key_secondary"]),
    )


def _get_dialog_ui(view: PACGameplayView) -> DefaultDialogUI:
    ui = view.ui_manager.get_element_by_type(element_type=DefaultDialogUI)
    assert ui is not None
    return ui


@pytest.mark.constraint("F-GAME-WORLD-SHOWCASE-003-C-003", hash="9aed4")
@pytest.mark.constraint("F-GAME-PLAYFLOW-SHOWCASE-004-C-002", hash="0d5ad")
def test_camera_zoom_interpolates_during_dialogue(game_config: PACGameConfig):
    """Scenario: Camera zoom smoothly interpolates during an active dialogue without pausing.

    Components:
        - PACGameplayView
        - CameraController
        - DialogUI
        - PriorityUIManager

    Given:
        - PACGameplayView initialized with scene_primary.
        - Camera controller target zoom set to 1.5 with 1.0s duration.

    When:
        - Narrative dialogue is displayed (DefaultDialogUI active).
        - Game update ticks over 1.1 seconds.

    Then:
        - Camera zoom factor increases progressively and completes at 1.5.
    """
    win = arcade.Window(width=640, height=360, visible=False)
    view = GameEnvironmentBuilder.build_default(config=game_config)
    win.show_view(new_view=view)
    view.setup(starting_scene="scene_primary")
    dialog_ui = _get_dialog_ui(view=view)

    # Start camera zoom
    view.camera_controller.zoom_to(target_zoom=1.5, duration=1.0)
    assert view.camera_controller.get_zoom() == 1.0

    # Trigger dialogue
    dialog_ui.show_dialog(text="Sprechender Charakter", speaker="Erzähler")
    assert dialog_ui.active is True
    assert view.ui_manager.has_active_modal() is True
    assert view.ui_manager.has_gameplay_pausing_modal() is False

    # Simulate 0.5s of update
    view.on_update(delta_time=0.5)

    # Zoom should have smoothly interpolated despite dialog being open
    assert view.camera_controller.get_zoom() > 1.0
    assert view.camera_controller.get_zoom() < 1.5

    # Finish remaining 0.6s
    view.on_update(delta_time=0.6)
    assert view.camera_controller.get_zoom() == 1.5


@pytest.mark.feature("F-GAME-WORLD-SHOWCASE-002", hash="e1a6f")
@pytest.mark.constraint("F-GAME-WORLD-SHOWCASE-002-C-001", hash="a6a9e")
@pytest.mark.constraint("F-GAME-WORLD-SHOWCASE-002-C-002", hash="9c9fd")
def test_scene_transition_rebinds_camera_target_to_player(game_config: PACGameConfig):
    """Scenario: Transitioning to a new scene rebinds camera target to player character.

    Components:
        - PACGameplayView
        - CameraController
        - SceneManager

    Given:
        - PACGameplayView initialized with scene_primary.
        - CameraController tracking target artificially diverted to an NPC or static object.

    When:
        - change_scene is executed to load scene_secondary.

    Then:
        - CameraController tracking target is reset to view.player.
    """
    win = arcade.Window(width=640, height=360, visible=False)
    view = GameEnvironmentBuilder.build_default(config=game_config)
    win.show_view(new_view=view)
    view.setup(starting_scene="scene_primary")

    # Artificially divert camera target to another entity (e.g. NPC)
    view.camera_controller.set_target(target=view.scene_manager.get_entity(entity_id="npc_friend"))
    assert view.camera_controller._target != view.player

    # Change scene
    view.event_bus.publish(event=SceneChangeRequestedEvent(target_scene="scene_secondary"))

    # Camera target must be rebound to the player
    assert view.camera_controller._target == view.player
