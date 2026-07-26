"""
Headless tests for the Point & Click Adventure gameplay logic.

Tests game mechanics without requiring a display/GPU:
- Scene loading and hotspot detection
- Inventory management
- Ink event parsing
- Pathfinding
"""

from pacframework.narrative.ink_runner import parse_ink_events
from pacframework.scene.inventory import Inventory
from pacframework.scene.scene_manager import SceneManager


class TestSceneManager:
    """Tests for the SceneManager."""

    def test_load_scene(self):
        sm = SceneManager()
        scene = sm.load_scene("room_street")
        assert scene["id"] == "room_street"
        assert len(scene["hotspots"]) == 3

    def test_point_in_walkbox(self):
        sm = SceneManager()
        sm.load_scene("room_street")
        # Point inside walkbox
        assert sm.is_walkable(400, 125) is True
        # Point outside walkbox
        assert sm.is_walkable(400, 300) is False

    def test_hotspot_detection(self):
        sm = SceneManager()
        sm.load_scene("room_street")
        # Click on old man area
        hotspot = sm.get_hotspot_at(225, 175)
        assert hotspot is not None
        assert hotspot["id"] == "old_man"
        # Click on empty area
        assert sm.get_hotspot_at(400, 125) is None


class TestInventory:
    """Tests for the Inventory system."""

    def test_add_and_has_item(self):
        inv = Inventory()
        assert inv.has_item("key") is False
        assert inv.add_item("key") is True
        assert inv.has_item("key") is True

    def test_add_duplicate_item(self):
        inv = Inventory()
        inv.add_item("key")
        assert inv.add_item("key") is False

    def test_remove_item(self):
        inv = Inventory()
        inv.add_item("key")
        assert inv.remove_item("key") is True
        assert inv.has_item("key") is False

    def test_item_info(self):
        inv = Inventory()
        info = inv.get_item_info("key")
        assert info is not None
        assert info["name"] == "Rostiger Schlüssel"


class TestInkRunner:
    """Tests for Ink event parsing."""

    def test_parse_events(self):
        output = "Du findest einen Schlüssel!\n// EVENT: ADD_ITEM(key)\n"
        events = parse_ink_events(output)
        assert len(events) == 1
        assert events[0] == ("ADD_ITEM", "key")

    def test_parse_multiple_events(self):
        output = "// EVENT: ADD_ITEM(key)\nText\n// EVENT: CHANGE_SCENE(room_inside)\n"
        events = parse_ink_events(output)
        assert len(events) == 2
        assert events[1] == ("CHANGE_SCENE", "room_inside")

    def test_parse_no_events(self):
        output = "Hier ist nichts Interessantes."
        events = parse_ink_events(output)
        assert len(events) == 0
