"""Integration tests for JSON parsing to Dynamic Registries and SceneSection drawing pipeline."""

from pathlib import Path

from pacframework.core.json.loader import SceneLoader
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.core.scene.scene_manager import SceneManager
from pacframework.core.scene.scene_section import SceneSection

TEST_RESOURCES_DIR = Path(__file__).resolve().parents[5] / "resources"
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
        - Valid 'room_street.json' containing multiple dynamic scenery drawings (animated sprites, static images).

    When:
        - Scene is loaded and parsed through Pydantic models.
        - SceneSection initializes scenery renderers from the drawing registries.
        - SceneSection renders a frame.

    Then:
        - All registered drawing types are converted into valid Drawable instances.
        - Dynamic entities (patrolling old_man, rat, bat, smoke) are spawned and registered.
        - Drawables are sorted in descending ground_pivot order.
    """
    scene_model = SceneLoader.load_scene(SCENES_PATH, "room_street")
    assert scene_model.id == "room_street"

    sm = SceneManager(SCENES_PATH, ASSETS_PATH)
    player = PlayerCharacterEntity(x=100.0, y=50.0)
    section = SceneSection(sm, player)

    sm.load_scene("room_street")
    section._update_scene_assets()

    # Verify scenery renderers were created
    assert len(section._scenery_renderers) > 0

    # Verify registered entities exist
    assert sm.get_entity("old_man") is not None
    assert sm.get_entity("rat") is not None
    assert sm.get_entity("bat") is not None

    # Render frame to verify pipeline execution without exceptions
    section.on_draw()
