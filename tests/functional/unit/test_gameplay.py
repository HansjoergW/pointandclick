"""Headless tests for the Point & Click Adventure gameplay logic.

Tests game mechanics without requiring a display/GPU:
- Scene loading and hotspot detection
- Inventory management
- Ink event parsing
- Pathfinding
- UI Layout and hover events (640x360 resolution)
"""

from pathlib import Path

import pytest

from pacframework.core.narrative.ink_runner import InkRunner, parse_ink_events
from pacframework.core.navigation import clamp_point_to_walkbox, find_path
from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.core.scene.inventory import Inventory
from pacframework.core.scene.scene_manager import SceneManager
from pacframework.core.scene.scene_section import SceneSection
from pacframework.exceptions import InkEvaluationError
from pacframework.presentation.ui.dialog_ui import DialogUI
from pacframework.presentation.ui.inventory_ui import InventoryUI
from pacframework.presentation.ui.menu_ui import MenuUI
from pacframework.rendering.animation.lpc import LPCSpriteSheet
from pacframework.rendering.animation.provider import AnimationDirection

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
SCENES_PATH = PROJECT_ROOT / "assets" / "data" / "scenes"
ITEMS_FILE = PROJECT_ROOT / "assets" / "data" / "items.json"
SHEET_PATH = PROJECT_ROOT / "assets" / "sprites" / "player" / "player_sheet.png"
STORY_FILE = PROJECT_ROOT / "assets" / "story" / "main_story.json"
ASSETS_PATH = PROJECT_ROOT / "assets"


class TestSceneManager:
    """Tests for the SceneManager."""

    def test_load_scene(self):
        sm = SceneManager(SCENES_PATH, ASSETS_PATH)
        scene = sm.load_scene("room_street")
        assert scene.id == "room_street"
        assert len(scene.hotspots) == 4

        # Verify drawings are loaded (lantern1, lantern2, old_man, bat, rat, chimney_smoke_1, chimney_smoke_2, gem_ring)
        assert len(scene.scenery.drawings) == 8
        drawing = scene.scenery.drawings[0]
        assert drawing.draw_type == "static_img_object"
        assert drawing.image == "assets/objects/lantern.png"
        assert drawing.drawbox.bottom_left.x == 250
        assert drawing.drawbox.bottom_left.y == 65
        assert drawing.drawbox.top_right.x == 270
        assert drawing.drawbox.top_right.y == 213
        assert drawing.ground_offset == 0

        # Verify StaticImageSceneryRenderer follows Drawable Protocol
        from pacframework.core.navigation.geometry import Drawable
        from pacframework.rendering.drawables.static_image import (
            StaticImageSceneryRenderer,
        )

        renderer = StaticImageSceneryRenderer(drawing)
        assert isinstance(renderer, Drawable)
        assert renderer.get_ground_pivot() == 65

        # Test character ground pivot and protocol compliance
        from pacframework.rendering.drawables.player import PlayerDrawable

        player = PlayerCharacterEntity(x=100, y=150)
        drawable = PlayerDrawable(player)
        assert isinstance(drawable, Drawable)
        assert drawable.get_ground_pivot() == 140

    def test_z_order_sorting(self):
        # Create a mock SceneSection with drawings and player
        from pacframework.core.json.models import PlayerSceneModel, SceneModel, SceneryModel
        from pacframework.core.navigation.geometry import BoundingBox, Point, Polygon
        from pacframework.core.scene.scene_section import SceneSection
        from pacframework.rendering.drawables.static_image import StaticImageDrawingModel

        sm = SceneManager(SCENES_PATH, ASSETS_PATH)
        player = PlayerCharacterEntity(x=100, y=100)  # ground_pivot = 100 - 10 = 90

        # SceneSection instantiation
        section = SceneSection(sm, player)

        # Load scene with a drawing at ground_pivot = 65 (und zweite Laterne bei 55)
        scene = SceneModel(
            id="mock_street",
            player=PlayerSceneModel(
                start_point=Point(x=100, y=50),
                walkbox=Polygon(vertices=[Point(x=0, y=0), Point(x=500, y=0), Point(x=500, y=200), Point(x=0, y=200)]),
                initial_action="wait",
            ),
            scenery=SceneryModel(
                background_image="assets/backgrounds/test.png",
                drawings=[
                    StaticImageDrawingModel(
                        type="static_img_object",
                        image="assets/objects/lantern.png",
                        drawbox=BoundingBox(bottom_left=[250, 65], top_right=[270, 213]),
                        ground_offset=0,
                    ),
                    StaticImageDrawingModel(
                        type="static_img_object",
                        image="assets/objects/lantern.png",
                        drawbox=BoundingBox(bottom_left=[580, 55], top_right=[600, 203]),
                        ground_offset=0,
                    ),
                ],
            ),
            hotspots=[],
        )
        sm.current_scene = scene

        # Add another custom drawing to verify ordering
        custom_drawing = StaticImageDrawingModel(
            type="static_img_object",
            image="assets/objects/lantern.png",
            drawbox=BoundingBox(bottom_left=[200, 120], top_right=[230, 270]),  # ground_pivot = 120
            ground_offset=5,
        )  # ground_pivot = 120 + 5 = 125
        scene.scenery.drawings.append(custom_drawing)

        # Drawables should be sorted: highest Y-pivot (custom_drawing: 125) -> player (90) -> lanterns (65/55)
        # Verify ordering logic inside a simulated on_draw structure

        from pacframework.rendering.drawables.player import PlayerDrawable
        from pacframework.rendering.drawables.static_image import (
            StaticImageSceneryRenderer,
        )

        orig_drawing_draw = StaticImageSceneryRenderer.draw
        orig_player_draw = PlayerDrawable.draw

        calls = []
        try:

            def spy_drawing_draw(self):
                if self.model == custom_drawing:
                    calls.append("custom")
                else:
                    calls.append("lantern")

            def spy_player_draw(self):
                calls.append("player")

            # Override
            StaticImageSceneryRenderer.draw = spy_drawing_draw
            PlayerDrawable.draw = spy_player_draw

            section.on_draw()
        finally:
            # Restore
            StaticImageSceneryRenderer.draw = orig_drawing_draw
            PlayerDrawable.draw = orig_player_draw

        # Expected order: custom (125) first, then player (90), then two scenery items (65, 55)
        assert calls == ["custom", "player", "lantern", "lantern"]

    def test_point_in_walkbox(self):
        sm = SceneManager(SCENES_PATH, ASSETS_PATH)
        scene = sm.load_scene("room_street")
        # Dynamically get a point from the walkbox
        walkbox = scene.player.walkbox
        # Calculate center of walkbox
        cx = sum(p.x for p in walkbox.vertices) / len(walkbox.vertices)
        cy = sum(p.y for p in walkbox.vertices) / len(walkbox.vertices)
        assert sm.is_walkable(cx, cy) is True
        # Point way outside
        assert sm.is_walkable(cx, cy + 300) is False

    def test_hotspot_detection(self):
        sm = SceneManager(SCENES_PATH, ASSETS_PATH)
        scene = sm.load_scene("room_street")

        # Mock registration of old_man entity since we test SceneManager in isolation here
        from unittest.mock import Mock

        mock_old_man = Mock()
        mock_old_man.x = 390.0
        mock_old_man.y = 80.0
        mock_old_man.radius = 16.0
        sm.register_entity("old_man", mock_old_man)

        # Find the old man hotspot dynamically
        old_man_hs = next(hs for hs in scene.hotspots if hs.id == "old_man")
        if old_man_hs.polygon:
            poly = old_man_hs.polygon
            cx = sum(p.x for p in poly.vertices) / len(poly.vertices) + mock_old_man.x
            cy = sum(p.y for p in poly.vertices) / len(poly.vertices) + mock_old_man.y
        else:
            cx = mock_old_man.x
            cy = mock_old_man.y + mock_old_man.radius * 2.0

        hotspot = sm.get_hotspot_at(cx, cy)
        assert hotspot is not None
        assert hotspot.id == "old_man"

        # Click on empty area (walkbox center should not overlap old_man)
        walkbox = scene.player.walkbox
        w_cx = sum(p.x for p in walkbox.vertices) / len(walkbox.vertices)
        w_cy = sum(p.y for p in walkbox.vertices) / len(walkbox.vertices)
        assert sm.get_hotspot_at(w_cx, w_cy) is None

    def test_load_scene_textures(self):
        sm = SceneManager(SCENES_PATH, ASSETS_PATH)
        player = PlayerCharacterEntity(x=100, y=100)
        section = SceneSection(sm, player)

        # Trigger texture loading on load
        sm.load_scene("room_street")
        section._update_scene_assets()

        assert section._background_texture is not None
        assert section._foreground_texture is not None

    def test_draw_scene_layers(self):
        sm = SceneManager(SCENES_PATH, ASSETS_PATH)
        player = PlayerCharacterEntity(x=100, y=100)
        section = SceneSection(sm, player)
        sm.load_scene("room_street")
        section.draw_background(640, 360)
        section.draw_foreground(640, 360)

    def test_debug_mode_toggle(self):
        sm = SceneManager(SCENES_PATH, ASSETS_PATH)
        player = PlayerCharacterEntity(x=100, y=100)
        section = SceneSection(sm, player)
        assert section.debug_mode is False
        section.debug_mode = True
        assert section.debug_mode is True

    def test_draw_debug(self):
        sm = SceneManager(SCENES_PATH, ASSETS_PATH)
        player = PlayerCharacterEntity(x=100, y=100)
        section = SceneSection(sm, player)
        sm.load_scene("room_street")
        # Draw with debug_mode disabled
        section.draw_debug()
        # Draw with debug_mode enabled
        section.debug_mode = True
        section.draw_debug()


class TestInventory:
    """Tests for the Inventory system."""

    def test_add_and_has_item(self):
        inv = Inventory(ITEMS_FILE)
        assert inv.has_item("key") is False
        assert inv.add_item("key") is True
        assert inv.has_item("key") is True

    def test_add_duplicate_item(self):
        inv = Inventory(ITEMS_FILE)
        inv.add_item("key")
        assert inv.add_item("key") is False

    def test_remove_item(self):
        inv = Inventory(ITEMS_FILE)
        inv.add_item("key")
        assert inv.remove_item("key") is True
        assert inv.has_item("key") is False

    def test_item_info(self):
        inv = Inventory(ITEMS_FILE)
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

    def test_load_story(self):
        runner = InkRunner(STORY_FILE)
        assert runner.story is not None

    def test_load_story_not_found(self):
        with pytest.raises(InkEvaluationError):
            InkRunner(PROJECT_ROOT / "assets" / "story" / "non_existent.json")

    def test_evaluate_knot(self):
        runner = InkRunner(STORY_FILE)
        text, _events = runner.evaluate_knot("npc_talk")
        assert "Alter Mann" in text
        assert runner.get_variable("knows_key_location") is True

    def test_get_and_set_variable(self):
        runner = InkRunner(STORY_FILE)
        assert runner.get_variable("has_key") is False
        runner.set_variable("has_key", True)
        assert runner.get_variable("has_key") is True

    def test_evaluate_knot_with_event(self):
        runner = InkRunner(STORY_FILE)
        runner.set_variable("knows_key_location", True)
        _text, events = runner.evaluate_knot("search_alley")
        assert len(events) == 1
        assert events[0] == ("ADD_ITEM", "key")
        assert runner.get_variable("has_key") is True


class TestDialogUI:
    """Tests for the DialogUI overlay."""

    def test_show_and_hide_dialog(self):
        ui = DialogUI()
        assert ui.active is False
        ui.show_dialog("Hallo Welt!", speaker="Alter Mann")
        assert ui.active is True
        assert ui.text == "Hallo Welt!"
        assert ui.speaker == "Alter Mann"
        ui.hide()
        assert ui.active is False

    def test_advance_callback(self):
        ui = DialogUI()
        called = False

        def on_advance():
            nonlocal called
            called = True

        ui.show_dialog("Text", on_advance=on_advance)
        assert ui.advance() is True
        assert called is True
        assert ui.active is False
        assert ui.advance() is False

    def test_handle_click(self):
        ui = DialogUI()
        ui.show_dialog("Text")
        assert ui.handle_click(100, 50, 640) is True
        assert ui.active is False

    def test_draw_headless(self):
        ui = DialogUI()
        ui.draw(640, 360)
        ui.show_dialog("Text", speaker="Test")
        ui.draw(640, 360)


class TestMenuUI:
    """Tests for top MenuUI hover bar."""

    def test_menu_ui_buttons(self):
        menu = MenuUI()
        assert menu.enabled is False
        menu.enabled = True
        menu.draw(640, 360)
        assert len(menu.buttons) == 4


class TestInventoryUI:
    """Tests for the InventoryUI bar overlay."""

    def test_item_selection(self):
        inv = Inventory(ITEMS_FILE)
        inv.add_item("key")
        inv_ui = InventoryUI(inv)

        assert inv_ui.get_selected_item() is None
        inv_ui.select_item("key")
        assert inv_ui.get_selected_item() == "key"

        inv_ui.select_item(None)
        assert inv_ui.get_selected_item() is None

    def test_click_selection_and_toggle(self):
        inv = Inventory(ITEMS_FILE)
        inv.add_item("key")
        inv_ui = InventoryUI(inv)
        inv_ui.enabled = True

        # Click inside slot 1 (start_x=90, width=110 -> x=130, y=20)
        inv_ui.on_mouse_press(130, 20, 1, 0)
        assert inv_ui.get_selected_item() == "key"

        # Toggle deselect on clicking same slot
        inv_ui.on_mouse_press(130, 20, 1, 0)
        assert inv_ui.get_selected_item() is None

    def test_right_click_deselect(self):
        import arcade

        inv = Inventory(ITEMS_FILE)
        inv.add_item("key")
        inv_ui = InventoryUI(inv)
        inv_ui.enabled = True
        inv_ui.select_item("key")

        # Right click anywhere deselects
        inv_ui.on_mouse_press(130, 20, arcade.MOUSE_BUTTON_RIGHT, 0)
        assert inv_ui.get_selected_item() is None

    def test_draw_headless(self):
        inv = Inventory(ITEMS_FILE)
        inv.add_item("key")
        inv_ui = InventoryUI(inv)
        inv_ui.enabled = True
        inv_ui.draw(640, 360)
        inv_ui.select_item("key")
        inv_ui.draw(640, 360)

    def test_hover_and_tooltip(self):
        inv = Inventory(ITEMS_FILE)
        inv.add_item("key")
        inv_ui = InventoryUI(inv)
        inv_ui.enabled = True

        assert inv_ui.hovered_item_id is None

        # Hover over the first slot (x=130, y=20)
        inv_ui.on_mouse_motion(130, 20, 0, 0)
        assert inv_ui.hovered_item_id == "key"
        assert inv_ui.mouse_x == 130
        assert inv_ui.mouse_y == 20

        # Hover outside slots (x=20, y=20)
        inv_ui.on_mouse_motion(20, 20, 0, 0)
        assert inv_ui.hovered_item_id is None

        # Hover over slot again
        inv_ui.on_mouse_motion(130, 20, 0, 0)
        assert inv_ui.hovered_item_id == "key"

        # Move mouse high (y=50) -> tooltip should clear when drawing
        inv_ui.on_mouse_motion(130, 50, 0, 0)
        inv_ui.draw(640, 360)
        assert inv_ui.hovered_item_id is None


class TestPlayerCharacterEntity:
    """Tests for PlayerCharacterEntity movement and pathfinding integration."""

    def test_initial_position_and_state(self):
        player = PlayerCharacterEntity(x=100.0, y=200.0, speed=100.0)
        assert player.position == (100.0, 200.0)
        assert player.is_moving is False

    def test_movement_and_on_arrival_callback(self):
        player = PlayerCharacterEntity(x=0.0, y=0.0, speed=100.0)
        arrived = False

        def callback():
            nonlocal arrived
            arrived = True

        player.set_destination(Point(x=50, y=0), on_arrival=callback)
        assert arrived is False
        player.update(0.6)
        assert player.x == 50.0
        assert arrived is True

    def test_get_current_direction(self):
        import math

        from pacframework.rendering.entity_sprite_renderer import EntitySpriteRenderer

        player = PlayerCharacterEntity()

        # Test East (approx 0 degrees)
        player.facing_angle = 0.0
        assert EntitySpriteRenderer.get_current_direction(player) == AnimationDirection.EAST
        player.facing_angle = math.radians(30.0)
        assert EntitySpriteRenderer.get_current_direction(player) == AnimationDirection.EAST
        player.facing_angle = math.radians(340.0)
        assert EntitySpriteRenderer.get_current_direction(player) == AnimationDirection.EAST

        # Test North (approx 90 degrees)
        player.facing_angle = math.radians(90.0)
        assert EntitySpriteRenderer.get_current_direction(player) == AnimationDirection.NORTH
        player.facing_angle = math.radians(50.0)
        assert EntitySpriteRenderer.get_current_direction(player) == AnimationDirection.NORTH
        player.facing_angle = math.radians(130.0)
        assert EntitySpriteRenderer.get_current_direction(player) == AnimationDirection.NORTH

        # Test West (approx 180 degrees)
        player.facing_angle = math.radians(180.0)
        assert EntitySpriteRenderer.get_current_direction(player) == AnimationDirection.WEST
        player.facing_angle = math.radians(140.0)
        assert EntitySpriteRenderer.get_current_direction(player) == AnimationDirection.WEST
        player.facing_angle = math.radians(220.0)
        assert EntitySpriteRenderer.get_current_direction(player) == AnimationDirection.WEST

        # Test South (approx 270 degrees)
        player.facing_angle = math.radians(270.0)
        assert EntitySpriteRenderer.get_current_direction(player) == AnimationDirection.SOUTH
        player.facing_angle = math.radians(230.0)
        assert EntitySpriteRenderer.get_current_direction(player) == AnimationDirection.SOUTH
        player.facing_angle = math.radians(310.0)
        assert EntitySpriteRenderer.get_current_direction(player) == AnimationDirection.SOUTH

    def test_draw_headless(self):
        from pacframework.rendering.drawables.player import PlayerDrawable

        animator = LPCSpriteSheet(SHEET_PATH)
        player = PlayerCharacterEntity(x=150.0, y=150.0, animator=animator)
        drawable = PlayerDrawable(player)
        drawable.draw()


class TestPathfinding:
    """Tests for pathfinding and walkbox clamping."""

    def test_clamp_point_inside(self):
        box = Polygon(vertices=[Point(x=0, y=0), Point(x=200, y=0), Point(x=200, y=200), Point(x=0, y=200)])
        pt = Point(x=100, y=100)
        clamped = clamp_point_to_walkbox(pt, box)
        assert clamped.x == pt.x
        assert clamped.y == pt.y

    def test_clamp_point_outside(self):
        box = Polygon(vertices=[Point(x=0, y=0), Point(x=200, y=0), Point(x=200, y=200), Point(x=0, y=200)])
        pt = Point(x=250, y=100)
        clamped = clamp_point_to_walkbox(pt, box)
        assert clamped.x == 200
        assert clamped.y == 100

    def test_find_path(self):
        box = Polygon(vertices=[Point(x=0, y=0), Point(x=200, y=0), Point(x=200, y=200), Point(x=0, y=200)])
        path = find_path(Point(x=10, y=10), Point(x=300, y=50), box)
        assert len(path) == 2
        assert path[0].x == 10
        assert path[0].y == 10
        assert path[1].x == 200
        assert path[1].y == 50


class TestHotspotActions:
    """Tests for hotspot clicks, walk_to movement queueing, and action evaluation."""

    def test_mouse_motion_hover_bars(self):
        import arcade

        from game.views.gameplay_view import GameplayView

        win = arcade.Window(640, 360, visible=False)
        view = GameplayView()
        win.show_view(view)
        view.setup("room_street")

        # Hover top -> MenuUI shows
        view.on_mouse_motion(320, 350, 0, 0)
        assert view.menu_ui.enabled is True

        # Move mouse down -> MenuUI hides
        view.on_mouse_motion(320, 200, 0, 0)
        assert view.menu_ui.enabled is False

        # Hover bottom -> InventoryUI shows
        view.on_mouse_motion(130, 10, 0, 0)
        assert view.inventory_ui.enabled is True
        assert view.inventory_ui.hovered_item_id == "small_key"

        # Move mouse up -> InventoryUI hides
        view.on_mouse_motion(320, 100, 0, 0)
        assert view.inventory_ui.enabled is False

    def test_hotspot_click_triggers_walk_and_action(self):
        import arcade

        from game.views.gameplay_view import GameplayView

        win = arcade.Window(640, 360, visible=False)
        view = GameplayView()
        win.show_view(view)
        view.setup("room_street")

        # Dynamically get center and walk_to of Old Man hotspot
        scene = view.scene_manager.current_scene
        old_man_hs = next(hs for hs in scene.hotspots if hs.id == "old_man")
        entity = view.scene_manager.get_entity("old_man")
        if old_man_hs.polygon:
            poly = old_man_hs.polygon
            cx = sum(p.x for p in poly.vertices) / len(poly.vertices) + (entity.x if entity else 0.0)
            cy = sum(p.y for p in poly.vertices) / len(poly.vertices) + (entity.y if entity else 0.0)
        else:
            cx = entity.x if entity else 0.0
            cy = (entity.y + entity.radius * 2.0) if entity else 0.0

        # Click Old Man hotspot dynamically (triggers cutscene:talk_to_old_man)
        view.scene_section.on_mouse_press(cx, cy, 1, 0)

        # Cutscene starts: old_man is paused, player walks towards relative target
        assert view.player.is_moving is True

        # Fast-forward player movement and cutscene steps
        view.on_update(2.0)

        # Dialogue UI should now be active displaying Old Man's knot text
        assert view.dialog_ui.active is True
        assert "Gasse" in view.dialog_ui.text
        assert view.dialog_ui.active is True
        assert view.dialog_ui.speaker == "Alter Mann"
        assert "Schlüssel" in view.dialog_ui.text

    def test_wrong_item_on_door(self):
        import arcade

        from game.views.gameplay_view import GameplayView

        win = arcade.Window(640, 360, visible=False)
        view = GameplayView()
        win.show_view(view)
        view.setup("room_street")

        # Select small_key
        view.inventory_ui.select_item("small_key")
        assert view.inventory_ui.get_selected_item() == "small_key"

        # Dynamically get center of door hotspot
        scene = view.scene_manager.current_scene
        door_hs = next(hs for hs in scene.hotspots if hs.id == "door")
        poly = door_hs.polygon
        cx = sum(p.x for p in poly.vertices) / len(poly.vertices)
        cy = sum(p.y for p in poly.vertices) / len(poly.vertices)

        # Click door
        view.scene_section.on_mouse_press(cx, cy, 1, 0)
        view.on_update(3.0)

        # Fallback response displayed & selection cleared
        assert view.dialog_ui.active is True
        assert "passt hier nicht" in view.dialog_ui.text
        assert view.inventory_ui.get_selected_item() is None

    def test_correct_item_on_door(self):
        import arcade

        from game.views.gameplay_view import GameplayView

        win = arcade.Window(640, 360, visible=False)
        view = GameplayView()
        win.show_view(view)
        view.setup("room_street")

        # Add and select correct key
        view.inventory.add_item("key")
        view.inventory_ui.select_item("key")

        # Dynamically get center of door hotspot
        scene = view.scene_manager.current_scene
        door_hs = next(hs for hs in scene.hotspots if hs.id == "door")
        poly = door_hs.polygon
        cx = sum(p.x for p in poly.vertices) / len(poly.vertices)
        cy = sum(p.y for p in poly.vertices) / len(poly.vertices)

        # Click door
        view.scene_section.on_mouse_press(cx, cy, 1, 0)
        view.on_update(3.0)

        # Success dialogue displayed & item selection cleared
        assert view.dialog_ui.active is True
        assert "Das Schloss knackt laut" in view.dialog_ui.text
        assert view.inventory_ui.get_selected_item() is None

    def test_normal_click_locked_door_does_not_open(self):
        import arcade

        from game.views.gameplay_view import GameplayView

        win = arcade.Window(640, 360, visible=False)
        view = GameplayView()
        win.show_view(view)
        view.setup("room_street")

        # Player has key in inventory, BUT does NOT select it
        view.inventory.add_item("key")

        # Dynamically get center of door hotspot
        scene = view.scene_manager.current_scene
        door_hs = next(hs for hs in scene.hotspots if hs.id == "door")
        poly = door_hs.polygon
        cx = sum(p.x for p in poly.vertices) / len(poly.vertices)
        cy = sum(p.y for p in poly.vertices) / len(poly.vertices)

        # Click door with no item selected
        view.scene_section.on_mouse_press(cx, cy, 1, 0)
        view.on_update(3.0)

        # Should NOT open door automatically
        assert view.dialog_ui.active is True
        assert "fest verschlossen" in view.dialog_ui.text
        assert view.scene_manager.current_scene.id == "room_street"

    def test_full_mvp_game_loop(self):
        import arcade

        from game.views.gameplay_view import GameplayView

        win = arcade.Window(640, 360, visible=False)
        view = GameplayView()
        win.show_view(view)
        view.setup("room_street")

        # 1. Talk to Old Man to learn key location
        scene = view.scene_manager.current_scene
        old_man_hs = next(hs for hs in scene.hotspots if hs.id == "old_man")
        entity = view.scene_manager.get_entity("old_man")
        if old_man_hs.polygon:
            poly = old_man_hs.polygon
            cx = sum(p.x for p in poly.vertices) / len(poly.vertices) + (entity.x if entity else 0.0)
            cy = sum(p.y for p in poly.vertices) / len(poly.vertices) + (entity.y if entity else 0.0)
        else:
            cx = entity.x if entity else 0.0
            cy = (entity.y + entity.radius * 2.0) if entity else 0.0
        view.scene_section.on_mouse_press(cx, cy, 1, 0)
        view.on_update(2.0)
        assert view.dialog_ui.active is True
        assert "Gasse" in view.dialog_ui.text
        view.dialog_ui.hide()
        view.on_update(2.0)  # Complete cutscene return movement and resume old_man

        # 2. Walk to Alley exit
        exit_alley_hs = next(hs for hs in scene.hotspots if hs.id == "exit_to_alley")
        poly = exit_alley_hs.polygon
        cx = sum(p.x for p in poly.vertices) / len(poly.vertices)
        cy = sum(p.y for p in poly.vertices) / len(poly.vertices)
        view.scene_section.on_mouse_press(cx, cy, 1, 0)
        view.on_update(8.0)
        assert view.scene_manager.current_scene.id == "room_alley"

        # Update scene reference
        scene = view.scene_manager.current_scene

        # 3. Search trash can for key
        trash_hs = next(hs for hs in scene.hotspots if hs.id == "trash_can")
        poly = trash_hs.polygon
        cx = sum(p.x for p in poly.vertices) / len(poly.vertices)
        cy = sum(p.y for p in poly.vertices) / len(poly.vertices)
        view.scene_section.on_mouse_press(cx, cy, 1, 0)
        view.on_update(3.0)
        assert view.inventory.has_item("key") is True
        assert "Gefunden" in view.dialog_ui.text
        view.dialog_ui.hide()

        # 4. Return to Street
        exit_street_hs = next(hs for hs in scene.hotspots if hs.id == "exit_to_street")
        poly = exit_street_hs.polygon
        cx = sum(p.x for p in poly.vertices) / len(poly.vertices)
        cy = sum(p.y for p in poly.vertices) / len(poly.vertices)
        view.scene_section.on_mouse_press(cx, cy, 1, 0)
        view.on_update(4.0)
        assert view.scene_manager.current_scene.id == "room_street"

        # 5. Select key in inventory & click tavern door
        view.inventory_ui.select_item("key")
        scene = view.scene_manager.current_scene
        door_hs = next(hs for hs in scene.hotspots if hs.id == "door")
        poly = door_hs.polygon
        cx = sum(p.x for p in poly.vertices) / len(poly.vertices)
        cy = sum(p.y for p in poly.vertices) / len(poly.vertices)
        view.scene_section.on_mouse_press(cx, cy, 1, 0)
        view.on_update(4.0)

        # 6. Verify player entered Tavern (room_inside)
        assert view.scene_manager.current_scene.id == "room_inside"

        # 7. Exit Tavern back to Street
        view.dialog_ui.hide()
        scene = view.scene_manager.current_scene
        exit_street_hs = next(hs for hs in scene.hotspots if hs.id == "exit_to_street")
        poly = exit_street_hs.polygon
        cx = sum(p.x for p in poly.vertices) / len(poly.vertices)
        cy = sum(p.y for p in poly.vertices) / len(poly.vertices)
        view.scene_section.on_mouse_press(cx, cy, 1, 0)
        view.on_update(3.0)
        assert view.scene_manager.current_scene.id == "room_street"
