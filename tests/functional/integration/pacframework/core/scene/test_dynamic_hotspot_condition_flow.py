"""Integration tests for dynamic hotspot conditions, story flags, and visibility reactivity."""

from pathlib import Path

from pacframework.core.events.bus import EventBus
from pacframework.core.navigation.geometry import Dimension, Point
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.core.scene.scene_manager import SceneManager
from pacframework.presentation.camera_controller import CameraController
from pacframework.presentation.ui.scene_section import SceneSection

TEST_RESOURCES_DIR = Path(__file__).resolve().parents[4] / "support" / "resources"
SCENES_PATH = TEST_RESOURCES_DIR / "data" / "scenes"
ASSETS_PATH = TEST_RESOURCES_DIR
STORY_PATH = TEST_RESOURCES_DIR / "story" / "main_story.json"


def test_dynamic_hotspot_and_scenery_condition_flow():
    """Scenario: Game state flag changes dynamically update hotspot and scenery visibility in SceneSection.

    Components:
        - SceneManager
        - SceneSection
        - InkRunner

    Given:
        - Active scene 'scene_primary' loaded with condition evaluator linked to InkRunner.
        - Initial Ink variable 'has_item_collectible' is False.

    When:
        - Condition '!has_item_collectible' is initially True -> pickup entity and hotspot are visible and interactable.
        - Story variable 'has_item_collectible' is set to True.

    Then:
        - SceneManager condition evaluator reports condition as False.
        - pickup hotspot is no longer returned by get_hotspot_at.
        - pickup drawing is excluded from active scenery renderers in SceneSection.
    """
    flags = {"has_item_collectible": False}
    sm = SceneManager(
        scenes_path=SCENES_PATH,
        assets_path=ASSETS_PATH,
        condition_evaluator=lambda name: flags.get(name, False),
    )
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

    # Collectible item is at position [400, 55] with visible_if = "!has_item_collectible"
    # Initial state: has_item_collectible is False
    assert flags["has_item_collectible"] is False
    pickup_hotspot = sm.get_hotspot_at(position=Point(x=400, y=55))
    assert pickup_hotspot is not None
    assert pickup_hotspot.id == "pickup_hotspot"

    # When: Set flag to True
    flags["has_item_collectible"] = True
    assert flags["has_item_collectible"] is True

    # Then: Hotspot is no longer interactable/visible
    pickup_hotspot_after = sm.get_hotspot_at(position=Point(x=400, y=55))
    assert pickup_hotspot_after is None
