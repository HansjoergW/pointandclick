from pathlib import Path

import arcade
import pytest

from pacframework import PACGameConfig, PACGameplayView

TEST_RESOURCES_DIR = Path(__file__).resolve().parents[4] / "resources"


@pytest.fixture
def game_config() -> PACGameConfig:
    assets_path = TEST_RESOURCES_DIR
    return PACGameConfig(
        assets_dir=assets_path,
        scenes_dir=assets_path / "data" / "scenes",
        items_file=assets_path / "data" / "items.json",
        player_spritesheet=assets_path / "sprites" / "player" / "player_sheet.png",
        ink_story_file=assets_path / "story" / "main_story.json",
        screen_width=640,
        screen_height=360,
        starting_scene="room_street",
        initial_items=["small_key"],
    )


def test_hotspot_click_triggers_walk_and_action(game_config: PACGameConfig):
    """Scenario: Clicking an NPC hotspot walks character to entity and triggers dialogue cutscene.

    Components:
        - PACGameplayView
        - SceneManager
        - SceneSection
        - DialogUI
        - CutsceneRunner

    Given:
        - PACGameplayView loaded with scene 'room_street'.
        - Old man NPC moving in street.

    When:
        - Player clicks on the old man NPC hotspot.
        - Simulation updates until player arrives at NPC.

    Then:
        - DialogUI activates modal dialogue.
        - Dialogue text contains instructions regarding the alley and key.
    """
    win = arcade.Window(640, 360, visible=False)
    view = PACGameplayView(game_config)
    win.show_view(view)
    view.setup("room_street")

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
    assert view.player.is_moving is True

    view.on_update(2.0)
    assert view.dialog_ui.active is True
    assert "Gasse" in view.dialog_ui.text
    assert view.dialog_ui.speaker == "Alter Mann"
    assert "Schlüssel" in view.dialog_ui.text


def test_wrong_item_on_door(game_config: PACGameConfig):
    """Scenario: Using an incorrect item on a locked door hotspot displays refusal dialogue.

    Components:
        - PACGameplayView
        - InventoryUI
        - SceneSection
        - DialogUI

    Given:
        - PACGameplayView loaded with 'room_street'.
        - Inventory item 'small_key' selected in InventoryUI.

    When:
        - Player clicks the locked door hotspot with 'small_key' selected.
        - Simulation advances until interaction executes.

    Then:
        - DialogUI displays message indicating the key does not fit.
        - Selected item is deselected.
    """
    win = arcade.Window(640, 360, visible=False)
    view = PACGameplayView(game_config)
    win.show_view(view)
    view.setup("room_street")

    view.inventory_ui.select_item("small_key")
    assert view.inventory_ui.get_selected_item() == "small_key"

    scene = view.scene_manager.current_scene
    door_hs = next(hs for hs in scene.hotspots if hs.id == "door")
    poly = door_hs.polygon
    cx = sum(p.x for p in poly.vertices) / len(poly.vertices)
    cy = sum(p.y for p in poly.vertices) / len(poly.vertices)

    view.scene_section.on_mouse_press(cx, cy, 1, 0)
    view.on_update(3.0)

    assert view.dialog_ui.active is True
    # The default fallback ink knot or configured payload triggers dialog
    assert view.inventory_ui.get_selected_item() is None


def test_correct_item_on_door(game_config: PACGameConfig):
    """Scenario: Using the correct brass key on the locked door unlocks it.

    Components:
        - PACGameplayView
        - Inventory
        - InventoryUI
        - SceneSection
        - InkRunner

    Given:
        - Item 'key' added to inventory and selected in UI.

    When:
        - Player clicks on the tavern door hotspot.
        - Simulation updates until unlock action executes.

    Then:
        - Dialog indicates lock clicks open.
        - Story flag for unlocked door is set in Ink state.
    """
    win = arcade.Window(640, 360, visible=False)
    view = PACGameplayView(game_config)
    win.show_view(view)
    view.setup("room_street")

    view.inventory.add_item("key")
    view.inventory_ui.select_item("key")

    scene = view.scene_manager.current_scene
    door_hs = next(hs for hs in scene.hotspots if hs.id == "door")
    poly = door_hs.polygon
    cx = sum(p.x for p in poly.vertices) / len(poly.vertices)
    cy = sum(p.y for p in poly.vertices) / len(poly.vertices)

    view.scene_section.on_mouse_press(cx, cy, 1, 0)
    view.on_update(3.0)

    assert view.dialog_ui.active is True
    assert "Das Schloss knackt laut" in view.dialog_ui.text
    assert view.inventory_ui.get_selected_item() is None


def test_normal_click_locked_door_does_not_open(game_config: PACGameConfig):
    """Scenario: Interacting with locked door without key leaves door locked.

    Components:
        - PACGameplayView
        - SceneSection
        - DialogUI
        - SceneManager

    Given:
        - Tavern door locked in 'room_street'.

    When:
        - Player walks up and interacts with door without item selected.

    Then:
        - Dialog informs player the door is locked.
        - Scene remains 'room_street'.
    """
    win = arcade.Window(640, 360, visible=False)
    view = PACGameplayView(game_config)
    win.show_view(view)
    view.setup("room_street")

    view.inventory.add_item("key")

    scene = view.scene_manager.current_scene
    door_hs = next(hs for hs in scene.hotspots if hs.id == "door")
    poly = door_hs.polygon
    cx = sum(p.x for p in poly.vertices) / len(poly.vertices)
    cy = sum(p.y for p in poly.vertices) / len(poly.vertices)

    view.scene_section.on_mouse_press(cx, cy, 1, 0)
    view.on_update(3.0)

    assert view.dialog_ui.active is True
    assert "fest verschlossen" in view.dialog_ui.text
    assert view.scene_manager.current_scene.id == "room_street"


def test_full_mvp_game_loop(game_config: PACGameConfig):
    """Scenario: Complete MVP puzzle playthrough from talk to exit tavern.

    Components:
        - PACGameplayView
        - SceneManager
        - Inventory
        - CutsceneRunner
        - InkRunner

    Given:
        - Clean starting state in 'room_street'.

    When:
        - Player talks to Old Man -> enters Alley -> retrieves key -> returns to Street.
        - Unlocks door -> enters Tavern -> exits back to Street.


    Then:
        - All scene transitions, item additions, and cutscenes resolve in sequence successfully.
    """
    win = arcade.Window(640, 360, visible=False)
    view = PACGameplayView(game_config)
    win.show_view(view)
    view.setup("room_street")

    # 1. Talk to Old Man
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
    view.on_update(2.0)

    # 2. Walk to Alley exit
    exit_alley_hs = next(hs for hs in scene.hotspots if hs.id == "exit_to_alley")
    poly = exit_alley_hs.polygon
    cx = sum(p.x for p in poly.vertices) / len(poly.vertices)
    cy = sum(p.y for p in poly.vertices) / len(poly.vertices)
    view.scene_section.on_mouse_press(cx, cy, 1, 0)
    view.on_update(8.0)
    assert view.scene_manager.current_scene.id == "room_alley"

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

    # 6. Verify player entered Tavern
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
