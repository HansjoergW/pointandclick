import pytest
from tests.support.paths import SUPPORT_RESOURCES_DIR

from pacframework.core.events.bus import EventBus
from pacframework.core.navigation.geometry import Dimension, Point
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.core.scene.scene_manager import SceneManager
from pacframework.presentation.camera_controller import CameraController
from pacframework.presentation.ui.scene_section import SceneSection

SCENES_PATH = SUPPORT_RESOURCES_DIR / "data" / "scenes"
ASSETS_PATH = SUPPORT_RESOURCES_DIR


@pytest.mark.constraint("F-FW-SCENE-RENDERING-001-C-002", hash="08a31")
def test_scene_transition_flow():
    """Scenario: Transitioning between scenes via entrance definitions and entity lifecycle cleanup.

    Components:
        - SceneManager
        - SceneSection
        - PlayerCharacterEntity

    Given:
        - SceneManager initialized with valid scenes path and assets path.
        - Scene 'scene_primary' loaded with active player and entities.

    When:
        - Player enters 'scene_secondary' via entrance 'scene_primary'.
        - SceneSection updates its asset and entity cache.

    Then:
        - Current scene ID is 'scene_secondary'.
        - Player spawn position matches the configured entrance 'scene_primary' in 'scene_secondary'.
        - Scene entities are cleaned and re-registered for the new scene.
    """
    sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
    player = PlayerCharacterEntity(position=Point(x=100.0, y=50.0))
    cam = CameraController(
        viewport_size=Dimension(width=800, height=600),
        world_size=Dimension(width=800, height=600),
    )
    bus = EventBus()
    section = SceneSection(
        scene_manager=sm,
        player=player,
        camera_controller=cam,
        event_bus=bus,
    )

    # 1. Initial scene: scene_primary
    scene_primary = sm.load_scene(scene_id="scene_primary")
    section._update_scene_assets()

    assert sm.current_scene is not None
    assert sm.current_scene.id == "scene_primary"
    assert sm.get_entity(entity_id="npc_character") is not None

    # 2. Transition to scene_secondary with entrance "scene_primary"
    scene_secondary = sm.load_scene(scene_id="scene_secondary")
    assert scene_secondary.player.entrances is not None
    entrance = scene_secondary.player.entrances["scene_primary"]
    player.x = float(entrance.position.x)
    player.y = float(entrance.position.y)
    section._update_scene_assets()

    assert sm.current_scene is not None
    assert sm.current_scene.id == "scene_secondary"
    assert player.x == 520.0
    assert player.y == 75.0
    # npc_character from primary scene is no longer registered in secondary scene
    assert sm.get_entity(entity_id="npc_character") is None

    # 3. Transition back to scene_primary via entrance "scene_secondary"
    scene_primary = sm.load_scene(scene_id="scene_primary")
    assert scene_primary.player.entrances is not None
    entrance_primary = scene_primary.player.entrances["scene_secondary"]
    player.x = float(entrance_primary.position.x)
    player.y = float(entrance_primary.position.y)
    section._update_scene_assets()

    assert sm.current_scene is not None
    assert sm.current_scene.id == "scene_primary"
    assert player.x == 64.0
    assert player.y == 75.0
    assert sm.get_entity(entity_id="npc_character") is not None
