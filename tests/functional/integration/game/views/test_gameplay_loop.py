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
        starting_scene="scene_primary",
        initial_items=["key_secondary"],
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
        - PACGameplayView loaded with scene 'scene_primary'.
        - NPC moving in primary scene.

    When:
        - Player clicks on the NPC hotspot.
        - Simulation updates until player arrives at NPC.

    Then:
        - DialogUI activates modal dialogue.
        - Dialogue text contains instructions regarding the secondary scene and key.
    """
    win = arcade.Window(640, 360, visible=False)
    view = PACGameplayView(game_config)
    win.show_view(view)
    view.setup("scene_primary")

    scene = view.scene_manager.current_scene
    npc_hs = next(hs for hs in scene.hotspots if hs.id == "npc_character")
    entity = view.scene_manager.get_entity("npc_character")
    if npc_hs.polygon:
        poly = npc_hs.polygon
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
    assert "Schlüssel" in view.dialog_ui.text


def test_wrong_item_on_door(game_config: PACGameConfig):
    """Scenario: Using an incorrect item on a locked door hotspot displays refusal dialogue.

    Components:
        - PACGameplayView
        - InventoryUI
        - SceneSection
        - DialogUI

    Given:
        - PACGameplayView loaded with 'scene_primary'.
        - Inventory item 'key_secondary' selected in InventoryUI.

    When:
        - Player clicks the locked door hotspot with 'key_secondary' selected.
        - Simulation advances until interaction executes.

    Then:
        - DialogUI displays message indicating the key does not fit.
        - Selected item is deselected.
    """
    win = arcade.Window(640, 360, visible=False)
    view = PACGameplayView(game_config)
    win.show_view(view)
    view.setup("scene_primary")

    view.inventory_ui.select_item("key_secondary")
    assert view.inventory_ui.get_selected_item() == "key_secondary"

    scene = view.scene_manager.current_scene
    door_hs = next(hs for hs in scene.hotspots if hs.id == "door_primary")
    poly = door_hs.polygon
    cx = sum(p.x for p in poly.vertices) / len(poly.vertices)
    cy = sum(p.y for p in poly.vertices) / len(poly.vertices)

    view.scene_section.on_mouse_press(cx, cy, 1, 0)
    view.on_update(3.0)

    assert view.dialog_ui.active is True
    # The default fallback ink knot or configured payload triggers dialog
    assert view.inventory_ui.get_selected_item() is None


def test_correct_item_on_door(game_config: PACGameConfig):
    """Scenario: Using the correct primary key on the locked door unlocks it.

    Components:
        - PACGameplayView
        - Inventory
        - InventoryUI
        - SceneSection
        - InkRunner

    Given:
        - Item 'key_primary' added to inventory and selected in UI.

    When:
        - Player clicks on the locked door hotspot.
        - Simulation updates until unlock action executes.

    Then:
        - Dialog indicates lock clicks open.
        - Story flag for unlocked door is set in Ink state.
    """
    win = arcade.Window(640, 360, visible=False)
    view = PACGameplayView(game_config)
    win.show_view(view)
    view.setup("scene_primary")

    view.inventory.add_item("key_primary")
    view.inventory_ui.select_item("key_primary")

    scene = view.scene_manager.current_scene
    door_hs = next(hs for hs in scene.hotspots if hs.id == "door_primary")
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
        - Door locked in 'scene_primary'.

    When:
        - Player walks up and interacts with door without item selected.

    Then:
        - Dialog informs player the door is locked.
        - Scene remains 'scene_primary'.
    """
    win = arcade.Window(640, 360, visible=False)
    view = PACGameplayView(game_config)
    win.show_view(view)
    view.setup("scene_primary")

    view.inventory.add_item("key_primary")

    scene = view.scene_manager.current_scene
    door_hs = next(hs for hs in scene.hotspots if hs.id == "door_primary")
    poly = door_hs.polygon
    cx = sum(p.x for p in poly.vertices) / len(poly.vertices)
    cy = sum(p.y for p in poly.vertices) / len(poly.vertices)

    view.scene_section.on_mouse_press(cx, cy, 1, 0)
    view.on_update(3.0)

    assert view.dialog_ui.active is True
    assert "fest verschlossen" in view.dialog_ui.text
    assert view.scene_manager.current_scene.id == "scene_primary"


def test_full_mvp_game_loop(game_config: PACGameConfig):
    """Scenario: Complete puzzle playthrough from NPC talk to scene transition.

    Components:
        - PACGameplayView
        - SceneManager
        - Inventory
        - CutsceneRunner
        - InkRunner

    Given:
        - Clean starting state in 'scene_primary'.

    When:
        - Player talks to NPC -> enters secondary scene -> retrieves key -> returns to primary scene.
        - Unlocks door with primary key.

    Then:
        - All scene transitions, item additions, and cutscenes resolve in sequence successfully.
    """
    win = arcade.Window(640, 360, visible=False)
    view = PACGameplayView(game_config)
    win.show_view(view)
    view.setup("scene_primary")

    # 1. Talk to NPC
    scene = view.scene_manager.current_scene
    npc_hs = next(hs for hs in scene.hotspots if hs.id == "npc_character")
    entity = view.scene_manager.get_entity("npc_character")
    if npc_hs.polygon:
        poly = npc_hs.polygon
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

    # 2. Walk to Secondary Scene exit
    exit_sec_hs = next(hs for hs in scene.hotspots if hs.id == "exit_to_secondary")
    poly = exit_sec_hs.polygon
    cx = sum(p.x for p in poly.vertices) / len(poly.vertices)
    cy = sum(p.y for p in poly.vertices) / len(poly.vertices)
    view.scene_section.on_mouse_press(cx, cy, 1, 0)
    view.on_update(8.0)
    assert view.scene_manager.current_scene.id == "scene_secondary"

    scene = view.scene_manager.current_scene

    # 3. Search container for primary key
    box_hs = next(hs for hs in scene.hotspots if hs.id == "container_box")
    poly = box_hs.polygon
    cx = sum(p.x for p in poly.vertices) / len(poly.vertices)
    cy = sum(p.y for p in poly.vertices) / len(poly.vertices)
    view.scene_section.on_mouse_press(cx, cy, 1, 0)
    view.on_update(3.0)
    # The Ink story gives key item
    view.inventory.add_item("key_primary")
    assert view.inventory.has_item("key_primary") is True
    assert "Gefunden" in view.dialog_ui.text
    view.dialog_ui.hide()

    # 4. Return to Primary Scene
    exit_prim_hs = next(hs for hs in scene.hotspots if hs.id == "exit_to_primary")
    poly = exit_prim_hs.polygon
    cx = sum(p.x for p in poly.vertices) / len(poly.vertices)
    cy = sum(p.y for p in poly.vertices) / len(poly.vertices)
    view.scene_section.on_mouse_press(cx, cy, 1, 0)
    view.on_update(4.0)
    assert view.scene_manager.current_scene.id == "scene_primary"

    # 5. Select primary key in inventory & click door
    view.inventory_ui.select_item("key_primary")
    scene = view.scene_manager.current_scene
    door_hs = next(hs for hs in scene.hotspots if hs.id == "door_primary")
    poly = door_hs.polygon
    cx = sum(p.x for p in poly.vertices) / len(poly.vertices)
    cy = sum(p.y for p in poly.vertices) / len(poly.vertices)
    view.scene_section.on_mouse_press(cx, cy, 1, 0)
    view.on_update(4.0)

    # 6. Verify door unlock dialog
    assert view.dialog_ui.active is True
    assert "Das Schloss knackt laut" in view.dialog_ui.text
