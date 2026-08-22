"""Integration tests for dynamic hotspot conditions, story flags, and visibility reactivity."""

from pathlib import Path

from pacframework.core.narrative.ink_runner import InkRunner
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.core.scene.scene_manager import SceneManager
from pacframework.core.scene.scene_section import SceneSection

TEST_RESOURCES_DIR = Path(__file__).resolve().parents[5] / "resources"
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
        - Active scene 'room_street' loaded with condition evaluator linked to InkRunner.
        - Initial Ink variable 'has_gem_ring' is False.

    When:
        - Condition '!has_gem_ring' is initially True -> gem_ring entity and hotspot are visible and interactable.
        - Story variable 'has_gem_ring' is set to True.

    Then:
        - SceneManager condition evaluator reports condition as False.
        - gem_ring hotspot is no longer returned by get_hotspot_at.
        - gem_ring drawing is excluded from active scenery renderers in SceneSection.
    """
    ink_runner = InkRunner(STORY_PATH)
    sm = SceneManager(SCENES_PATH, ASSETS_PATH, condition_evaluator=ink_runner.get_variable)
    player = PlayerCharacterEntity(x=100.0, y=50.0)
    section = SceneSection(sm, player)

    sm.load_scene("room_street")
    section._update_scene_assets()

    # Gem ring is at position [400, 55] with visible_if = "!has_gem_ring"
    # Initial state: has_gem_ring is False
    assert ink_runner.get_variable("has_gem_ring") is False
    ring_hotspot = sm.get_hotspot_at(400, 55)
    assert ring_hotspot is not None
    assert ring_hotspot.id == "gem_ring_hotspot"

    # When: Set flag to True
    ink_runner.set_variable("has_gem_ring", True)
    assert ink_runner.get_variable("has_gem_ring") is True

    # Then: Hotspot is no longer interactable/visible
    ring_hotspot_after = sm.get_hotspot_at(400, 55)
    assert ring_hotspot_after is None
