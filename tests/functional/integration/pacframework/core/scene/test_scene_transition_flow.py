"""Integration tests for Scene transition lifecycles, entrances, and entity unloads."""

from pathlib import Path

from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.core.scene.scene_manager import SceneManager
from pacframework.core.scene.scene_section import SceneSection

TEST_RESOURCES_DIR = Path(__file__).resolve().parents[5] / "resources"
SCENES_PATH = TEST_RESOURCES_DIR / "data" / "scenes"
ASSETS_PATH = TEST_RESOURCES_DIR


def test_scene_transition_flow():
    """Scenario: Transitioning between scenes via entrance definitions and entity lifecycle cleanup.

    Components:
        - SceneManager
        - SceneSection
        - PlayerCharacterEntity

    Given:
        - SceneManager initialized with valid scenes path and assets path.
        - Scene 'room_street' loaded with active player and entities.

    When:
        - Player enters 'room_alley' via entrance 'room_street'.
        - SceneSection updates its asset and entity cache.

    Then:
        - Current scene ID is 'room_alley'.
        - Player spawn position matches the configured entrance 'room_street' in 'room_alley'.
        - Scene entities are cleaned and re-registered for the new scene.
    """
    sm = SceneManager(SCENES_PATH, ASSETS_PATH)
    player = PlayerCharacterEntity(x=100.0, y=50.0)
    section = SceneSection(sm, player)

    # 1. Initial scene: room_street
    scene_street = sm.load_scene("room_street")
    section._update_scene_assets()

    assert sm.current_scene is not None
    assert sm.current_scene.id == "room_street"
    assert sm.get_entity("old_man") is not None

    # 2. Transition to room_alley with entrance "room_street"
    scene_alley = sm.load_scene("room_alley")
    entrance = scene_alley.player.entrances["room_street"]
    player.x = float(entrance.position.x)
    player.y = float(entrance.position.y)
    section._update_scene_assets()

    assert sm.current_scene.id == "room_alley"
    assert player.x == 520.0
    assert player.y == 75.0
    # old_man from street is no longer registered in alley
    assert sm.get_entity("old_man") is None

    # 3. Transition back to room_street via entrance "room_alley"
    scene_street = sm.load_scene("room_street")
    entrance_street = scene_street.player.entrances["room_alley"]
    player.x = float(entrance_street.position.x)
    player.y = float(entrance_street.position.y)
    section._update_scene_assets()

    assert sm.current_scene.id == "room_street"
    assert player.x == 64.0
    assert player.y == 75.0
    assert sm.get_entity("old_man") is not None
