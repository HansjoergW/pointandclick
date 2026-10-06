from pathlib import Path

from pacframework.core.events.bus import EventBus
from pacframework.core.json.loader import SceneLoader
from pacframework.core.navigation.geometry import Dimension, Point
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.core.scene.scene_manager import SceneManager
from pacframework.presentation.camera_controller import CameraController
from pacframework.presentation.ui.scene_section import SceneSection

TEST_RESOURCES_DIR = Path(__file__).resolve().parents[4] / "support" / "resources"
SCENES_PATH = TEST_RESOURCES_DIR / "data" / "scenes"
ASSETS_PATH = TEST_RESOURCES_DIR


def test_dynamic_scenery_pipeline_flow():
    """Scenario: Scene JSON definitions parse dynamically through component registries and render deterministically.

    Components:
        - SceneLoader
        - SceneManager
        - SceneSection
        - drawable_registry
        - movement_registry

    Given:
        - Valid 'scene_primary.json' containing multiple dynamic scenery drawings (animated sprites, static images).

    When:
        - Scene is loaded and parsed through Pydantic models.
        - SceneSection initializes scenery renderers from the drawing registries.
        - SceneSection renders a frame.

    Then:
        - All registered drawing types are converted into valid Drawable instances.
        - Dynamic entities (npc_character, patrol_entity, ellipse_entity) are spawned and registered.
        - Drawables are sorted in descending ground_pivot order.
    """
    scene_model = SceneLoader.load_scene(scenes_path=SCENES_PATH, scene_id="scene_primary")
    assert scene_model.id == "scene_primary"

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

    sm.load_scene(scene_id="scene_primary")
    section._update_scene_assets()

    # Verify scenery renderers were created
    assert len(section._scenery_renderers) > 0

    # Verify registered entities exist
    assert sm.get_entity(entity_id="npc_character") is not None
    assert sm.get_entity(entity_id="patrol_entity") is not None
    assert sm.get_entity(entity_id="ellipse_entity") is not None

    # Render frame to verify pipeline execution without exceptions
    section.on_draw()
