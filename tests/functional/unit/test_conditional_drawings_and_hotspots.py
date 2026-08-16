"""Unit and functional tests for conditional drawings, visible_if hotspot checks, and ring pickup."""

from pathlib import Path

from pacframework.core.narrative.ink_runner import InkRunner
from pacframework.core.scene.inventory import Inventory
from pacframework.core.scene.scene_manager import SceneManager, evaluate_condition
from pacframework.core.scene.scene_section import SceneSection

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
SCENES_PATH = PROJECT_ROOT / "assets" / "data" / "scenes"
ASSETS_PATH = PROJECT_ROOT / "assets"
ITEMS_FILE = PROJECT_ROOT / "assets" / "data" / "items.json"
STORY_FILE = PROJECT_ROOT / "assets" / "story" / "main_story.json"


def test_evaluate_condition_logic():
    """Test standalone evaluate_condition helper function."""
    # None or empty
    assert evaluate_condition(None, None) is True
    assert evaluate_condition("", None) is True
    assert evaluate_condition("   ", None) is True

    # With evaluator
    flags = {"has_ring": False, "has_key": True}

    def evaluator(name: str) -> bool:
        return flags.get(name, False)

    assert evaluate_condition("has_key", evaluator) is True
    assert evaluate_condition("has_ring", evaluator) is False
    assert evaluate_condition("!has_ring", evaluator) is True
    assert evaluate_condition("!has_key", evaluator) is False
    assert evaluate_condition("not has_ring", evaluator) is True
    assert evaluate_condition("not has_key", evaluator) is False


def test_scene_manager_conditional_hotspot():
    """Test that SceneManager filters out hotspots when visible_if condition is False."""
    flags = {"has_gem_ring": False}
    sm = SceneManager(SCENES_PATH, ASSETS_PATH, condition_evaluator=lambda name: flags.get(name, False))
    sm.load_scene("room_street")
    section = SceneSection(sm, None, 640, 360)
    section._update_scene_assets()

    # When ring is not collected, ring hotspot is active
    ring_hotspot = sm.get_hotspot_at(400, 55)
    assert ring_hotspot is not None
    assert ring_hotspot.id == "gem_ring_hotspot"

    # Now flag has_gem_ring = True
    flags["has_gem_ring"] = True
    # The hotspot should no longer be found
    assert sm.get_hotspot_at(400, 55) is None


def test_scene_section_conditional_drawables_filter():
    """Test that SceneSection ignores drawables whose visible_if condition is False."""
    flags = {"has_gem_ring": False}
    sm = SceneManager(SCENES_PATH, ASSETS_PATH, condition_evaluator=lambda name: flags.get(name, False))
    sm.load_scene("room_street")

    section = SceneSection(sm, None, 640, 360)
    section._update_scene_assets()

    # With has_gem_ring = False, all 8 drawings should be stored
    assert len(section._scenery_renderers) == 8

    # When evaluate_condition is called on drawings for drawing list:
    visible_renderers = [
        r for m, r in section._scenery_renderers if evaluate_condition(m.visible_if, sm.condition_evaluator)
    ]
    assert len(visible_renderers) == 8

    # When has_gem_ring = True, gem_ring drawing is excluded
    flags["has_gem_ring"] = True
    visible_renderers_after = [
        r for m, r in section._scenery_renderers if evaluate_condition(m.visible_if, sm.condition_evaluator)
    ]
    assert len(visible_renderers_after) == 7


def test_gem_ring_item_database_and_ink_pickup():
    """Test ring pickup knot in Ink story and item database addition."""
    inv = Inventory(ITEMS_FILE)
    assert "gem_ring" in inv.item_db
    item_info = inv.get_item_info("gem_ring")
    assert item_info is not None
    assert item_info["icon"] == "assets/data/inventory/gem.png"

    # Test Ink story pickup_ring knot
    ink = InkRunner(STORY_FILE)
    assert ink.get_variable("has_gem_ring") is False

    text, events = ink.evaluate_knot("pickup_ring")
    assert "Smaragd-Ring" in text
    assert ink.get_variable("has_gem_ring") is True
    assert ("ADD_ITEM", "gem_ring") in events

    # Add item to inventory based on event
    for event_name, event_arg in events:
        if event_name == "ADD_ITEM":
            inv.add_item(event_arg)

    assert inv.has_item("gem_ring") is True
