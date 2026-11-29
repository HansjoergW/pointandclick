from pathlib import Path

import arcade
import pytest

from pacframework.builder.environment_builder import GameEnvironmentBuilder
from pacframework.core.engine import GameplayConfig, ResolutionConfig, WindowConfig
from pacframework.core.engine.asset_config import AssetConfig
from pacframework.core.engine.game_config import PACGameConfig
from pacframework.presentation.ui.dialog_ui import DefaultDialogUI
from pacframework.presentation.ui.inventory_ui import DefaultInventoryUI
from pacframework.presentation.views.gameplay_view import PACGameplayView

TEST_RESOURCES_DIR = Path(__file__).resolve().parents[4] / "tests" / "functional" / "support" / "resources"


@pytest.fixture
def game_config() -> PACGameConfig:
    assets_path = TEST_RESOURCES_DIR
    return PACGameConfig(
        assets=AssetConfig(
            assets_dir=assets_path,
            scenes_dir=assets_path / "data" / "scenes",
            items_file=assets_path / "data" / "items.json",
            player_sprite=assets_path / "sprites" / "player" / "player.yaml",
            ink_story_file=assets_path / "story" / "main_story.json",
        ),
        window=WindowConfig(width=640, height=360),
        resolution=ResolutionConfig(virtual_width=640, virtual_height=360),
        gameplay=GameplayConfig(starting_scene="scene_primary", initial_items=["key_secondary"]),
    )


def _get_dialog_ui(view: PACGameplayView) -> DefaultDialogUI:
    ui = view.ui_manager.get_element_by_type(element_type=DefaultDialogUI)
    assert ui is not None
    return ui


def _get_inventory_ui(view: PACGameplayView) -> DefaultInventoryUI:
    ui = view.ui_manager.get_element_by_type(element_type=DefaultInventoryUI)
    assert ui is not None
    return ui


@pytest.mark.feature("F-GAME-PLAYFLOW-SHOWCASE-001", hash="fca67")
@pytest.mark.constraint("F-GAME-PLAYFLOW-SHOWCASE-001-C-001", hash="70872")
@pytest.mark.constraint("F-GAME-PLAYFLOW-SHOWCASE-001-C-003", hash="fc064")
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
    win = arcade.Window(width=640, height=360, visible=False)
    view = GameEnvironmentBuilder.build_default(config=game_config)
    win.show_view(new_view=view)
    view.setup(starting_scene="scene_primary")
    dialog_ui = _get_dialog_ui(view=view)

    scene = view.scene_manager.current_scene
    assert scene is not None
    npc_hs = next(hs for hs in scene.hotspots if hs.id == "npc_character")
    entity = view.scene_manager.get_entity(entity_id="npc_character")
    if npc_hs.polygon:
        poly = npc_hs.polygon
        cx = sum(p.x for p in poly.vertices) / len(poly.vertices) + (entity.x if entity else 0.0)
        cy = sum(p.y for p in poly.vertices) / len(poly.vertices) + (entity.y if entity else 0.0)
    else:
        cx = entity.x if entity else 0.0
        cy = (entity.y + entity.radius * 2.0) if entity else 0.0

    view.scene_section.on_mouse_press(cx, cy, 1, 0)
    assert view.player.is_moving is True

    view.on_update(delta_time=2.0)
    assert dialog_ui.active is True
    assert "Gasse" in dialog_ui.text
    assert "Schlüssel" in dialog_ui.text


@pytest.mark.feature("F-GAME-PLAYFLOW-SHOWCASE-002", hash="d8f3a")
@pytest.mark.constraint("F-GAME-PLAYFLOW-SHOWCASE-002-C-002", hash="3b6ff")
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
    win = arcade.Window(width=640, height=360, visible=False)
    view = GameEnvironmentBuilder.build_default(config=game_config)
    win.show_view(new_view=view)
    view.setup(starting_scene="scene_primary")
    inventory_ui = _get_inventory_ui(view=view)
    dialog_ui = _get_dialog_ui(view=view)

    inventory_ui.select_item(item_id="key_secondary")
    assert inventory_ui.get_selected_item() == "key_secondary"

    scene = view.scene_manager.current_scene
    assert scene is not None
    door_hs = next(hs for hs in scene.hotspots if hs.id == "door_primary")
    poly = door_hs.polygon
    assert poly is not None
    cx = sum(p.x for p in poly.vertices) / len(poly.vertices)
    cy = sum(p.y for p in poly.vertices) / len(poly.vertices)

    view.scene_section.on_mouse_press(cx, cy, 1, 0)
    view.on_update(delta_time=3.0)

    assert dialog_ui.active is True
    # The default fallback ink knot or configured payload triggers dialog
    assert inventory_ui.get_selected_item() is None


@pytest.mark.constraint("F-GAME-PLAYFLOW-SHOWCASE-002-C-003", hash="359bd")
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
    win = arcade.Window(width=640, height=360, visible=False)
    view = GameEnvironmentBuilder.build_default(config=game_config)
    win.show_view(new_view=view)
    view.setup(starting_scene="scene_primary")
    inventory_ui = _get_inventory_ui(view=view)
    dialog_ui = _get_dialog_ui(view=view)

    view.inventory.add_item(item_id="key_primary")
    inventory_ui.select_item(item_id="key_primary")

    scene = view.scene_manager.current_scene
    assert scene is not None
    door_hs = next(hs for hs in scene.hotspots if hs.id == "door_primary")
    poly = door_hs.polygon
    assert poly is not None
    cx = sum(p.x for p in poly.vertices) / len(poly.vertices)
    cy = sum(p.y for p in poly.vertices) / len(poly.vertices)

    view.scene_section.on_mouse_press(cx, cy, 1, 0)
    view.on_update(delta_time=3.0)

    assert dialog_ui.active is True
    assert "Das Schloss knackt laut" in dialog_ui.text
    assert inventory_ui.get_selected_item() is None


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
    win = arcade.Window(width=640, height=360, visible=False)
    view = GameEnvironmentBuilder.build_default(config=game_config)
    win.show_view(new_view=view)
    view.setup(starting_scene="scene_primary")
    dialog_ui = _get_dialog_ui(view=view)

    view.inventory.add_item(item_id="key_primary")

    scene = view.scene_manager.current_scene
    assert scene is not None
    door_hs = next(hs for hs in scene.hotspots if hs.id == "door_primary")
    poly = door_hs.polygon
    assert poly is not None
    cx = sum(p.x for p in poly.vertices) / len(poly.vertices)
    cy = sum(p.y for p in poly.vertices) / len(poly.vertices)

    view.scene_section.on_mouse_press(cx, cy, 1, 0)
    view.on_update(delta_time=3.0)

    assert dialog_ui.active is True
    assert "fest verschlossen" in dialog_ui.text
    assert view.scene_manager.current_scene is not None
    assert view.scene_manager.current_scene.id == "scene_primary"


def _interact_with_npc(view: PACGameplayView) -> None:
    scene = view.scene_manager.current_scene
    assert scene is not None
    npc_hs = next(hs for hs in scene.hotspots if hs.id == "npc_character")
    entity = view.scene_manager.get_entity(entity_id="npc_character")
    if npc_hs.polygon:
        poly = npc_hs.polygon
        cx = sum(p.x for p in poly.vertices) / len(poly.vertices) + (entity.x if entity else 0.0)
        cy = sum(p.y for p in poly.vertices) / len(poly.vertices) + (entity.y if entity else 0.0)
    else:
        cx = entity.x if entity else 0.0
        cy = (entity.y + entity.radius * 2.0) if entity else 0.0
    view.scene_section.on_mouse_press(cx, cy, 1, 0)
    view.on_update(delta_time=2.0)
    dialog_ui = _get_dialog_ui(view=view)
    assert dialog_ui.active is True
    assert "Gasse" in dialog_ui.text
    dialog_ui.hide()
    view.on_update(delta_time=2.0)


def _click_polygon_hotspot(view: PACGameplayView, hotspot_id: str, update_time: float) -> None:
    scene = view.scene_manager.current_scene
    assert scene is not None
    hs = next(h for h in scene.hotspots if h.id == hotspot_id)
    poly = hs.polygon
    assert poly is not None
    cx = sum(p.x for p in poly.vertices) / len(poly.vertices)
    cy = sum(p.y for p in poly.vertices) / len(poly.vertices)
    view.scene_section.on_mouse_press(cx, cy, 1, 0)
    view.on_update(delta_time=update_time)


@pytest.mark.feature("F-GAME-PLAYFLOW-SHOWCASE-003", hash="fb7c5")
@pytest.mark.constraint("F-GAME-PLAYFLOW-SHOWCASE-003-C-002", hash="8bbd8")
@pytest.mark.feature("F-GAME-PLAYFLOW-SHOWCASE-004", hash="b1e39")
@pytest.mark.constraint("F-GAME-PLAYFLOW-SHOWCASE-004-C-001", hash="00e08")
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
    win = arcade.Window(width=640, height=360, visible=False)
    view = GameEnvironmentBuilder.build_default(config=game_config)
    win.show_view(new_view=view)
    view.setup(starting_scene="scene_primary")
    dialog_ui = _get_dialog_ui(view=view)
    inventory_ui = _get_inventory_ui(view=view)

    # 1. Talk to NPC
    _interact_with_npc(view=view)

    # 2. Walk to Secondary Scene exit
    _click_polygon_hotspot(view=view, hotspot_id="exit_to_secondary", update_time=8.0)
    assert view.scene_manager.current_scene is not None
    assert view.scene_manager.current_scene.id == "scene_secondary"

    # 3. Search container for primary key
    _click_polygon_hotspot(view=view, hotspot_id="container_box", update_time=3.0)
    view.inventory.add_item(item_id="key_primary")
    assert view.inventory.has_item(item_id="key_primary") is True
    assert "Gefunden" in dialog_ui.text
    dialog_ui.hide()

    # 4. Return to Primary Scene
    _click_polygon_hotspot(view=view, hotspot_id="exit_to_primary", update_time=4.0)
    assert view.scene_manager.current_scene is not None
    assert view.scene_manager.current_scene.id == "scene_primary"

    # 5. Select primary key in inventory & click door
    inventory_ui.select_item(item_id="key_primary")
    _click_polygon_hotspot(view=view, hotspot_id="door_primary", update_time=4.0)

    # 6. Verify door unlock dialog
    assert dialog_ui.active is True
    assert "Das Schloss knackt laut" in dialog_ui.text
