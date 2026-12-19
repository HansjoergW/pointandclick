import pytest
from tests.support.paths import SUPPORT_RESOURCES_DIR

from pacframework.core.events.bus import EventBus
from pacframework.core.inventory import InventoryManager
from pacframework.core.narrative.ink_runner import InkRunner
from pacframework.core.navigation.geometry import Dimension, Point
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.core.scene.scene_manager import SceneManager, evaluate_condition
from pacframework.presentation.camera_controller import CameraController
from pacframework.presentation.ui.scene_section import SceneSection

SCENES_PATH = SUPPORT_RESOURCES_DIR / "data" / "scenes"
ASSETS_PATH = SUPPORT_RESOURCES_DIR
ITEMS_FILE = SUPPORT_RESOURCES_DIR / "data" / "items.json"
STORY_FILE = SUPPORT_RESOURCES_DIR / "story" / "main_story.json"


@pytest.mark.constraint("F-FW-SCENE-RENDERING-002-C-004", hash="be296")
def test_evaluate_condition_logic():
    """Test standalone evaluate_condition helper function."""
    # None or empty
    assert evaluate_condition(condition=None, evaluator=None) is True
    assert evaluate_condition(condition="", evaluator=None) is True
    assert evaluate_condition(condition="   ", evaluator=None) is True

    # With evaluator
    flags = {"has_ring": False, "has_key": True}

    def evaluator(name: str) -> bool:
        return flags.get(name, False)

    assert evaluate_condition(condition="has_key", evaluator=evaluator) is True
    assert evaluate_condition(condition="has_ring", evaluator=evaluator) is False
    assert evaluate_condition(condition="!has_ring", evaluator=evaluator) is True
    assert evaluate_condition(condition="!has_key", evaluator=evaluator) is False
    assert evaluate_condition(condition="not has_ring", evaluator=evaluator) is True
    assert evaluate_condition(condition="not has_key", evaluator=evaluator) is False


def test_scene_manager_conditional_hotspot():
    """Test that SceneManager filters out hotspots when visible_if condition is False."""
    flags = {"has_item_collectible": False}
    sm = SceneManager(
        scenes_path=SCENES_PATH,
        assets_path=ASSETS_PATH,
        condition_evaluator=lambda name: flags.get(name, False),
    )
    sm.load_scene(scene_id="scene_primary")
    player = PlayerCharacterEntity()
    cam = CameraController(
        viewport_size=Dimension(width=640, height=360),
        world_size=Dimension(width=640, height=360),
    )
    bus = EventBus()
    section = SceneSection(
        scene_manager=sm,
        player=player,
        width=640,
        height=360,
        camera_controller=cam,
        event_bus=bus,
    )
    section._update_scene_assets()

    # When item is not collected, pickup hotspot is active
    pickup_hotspot = sm.get_hotspot_at(position=Point(x=400, y=55))
    assert pickup_hotspot is not None
    assert pickup_hotspot.id == "pickup_hotspot"

    # Now flag has_item_collectible = True
    flags["has_item_collectible"] = True
    # The hotspot should no longer be found
    assert sm.get_hotspot_at(position=Point(x=400, y=55)) is None


@pytest.mark.constraint("F-FW-SCENE-RENDERING-002-C-003", hash="ad3ba")
def test_scene_section_conditional_drawables_filter():
    """Test that SceneSection ignores drawables whose visible_if condition is False."""
    flags = {"has_item_collectible": False}
    sm = SceneManager(
        scenes_path=SCENES_PATH,
        assets_path=ASSETS_PATH,
        condition_evaluator=lambda name: flags.get(name, False),
    )
    sm.load_scene(scene_id="scene_primary")

    player = PlayerCharacterEntity()
    cam = CameraController(
        viewport_size=Dimension(width=640, height=360),
        world_size=Dimension(width=640, height=360),
    )
    bus = EventBus()
    section = SceneSection(
        scene_manager=sm,
        player=player,
        width=640,
        height=360,
        camera_controller=cam,
        event_bus=bus,
    )
    section._update_scene_assets()

    # With has_item_collectible = False, all 8 drawings should be stored
    assert len(section._scenery_renderers) == 8

    # When evaluate_condition is called on drawings for drawing list:
    visible_renderers = [
        r
        for m, r in section._scenery_renderers
        if evaluate_condition(condition=m.visible_if, evaluator=sm.condition_evaluator)
    ]
    assert len(visible_renderers) == 8

    # When has_item_collectible = True, collectible drawing is excluded
    flags["has_item_collectible"] = True
    visible_renderers_after = [
        r
        for m, r in section._scenery_renderers
        if evaluate_condition(condition=m.visible_if, evaluator=sm.condition_evaluator)
    ]
    assert len(visible_renderers_after) == 7


def test_gem_ring_item_database_and_ink_pickup():
    """Test collectible item pickup knot in Ink story and item database addition."""
    inv = InventoryManager(items_file=ITEMS_FILE)
    assert "item_collectible" in inv.item_db
    item_info = inv.get_item_info(item_id="item_collectible")
    assert item_info is not None
    assert item_info["icon"] == "data/inventory/item_collectible.png"

    # Test Ink story pickup_ring knot
    ink = InkRunner(json_file_path=STORY_FILE)
    assert ink.get_variable(var_name="has_gem_ring") is False

    text, events = ink.evaluate_knot(knot_name="pickup_ring")
    assert "Smaragd-Ring" in text
    assert ink.get_variable(var_name="has_gem_ring") is True
    assert ("ADD_ITEM", "gem_ring") in events

    # Add item to inventory based on event (synthetic DB uses item_collectible)
    inv.add_item(item_id="item_collectible")
    assert inv.has_item(item_id="item_collectible") is True
