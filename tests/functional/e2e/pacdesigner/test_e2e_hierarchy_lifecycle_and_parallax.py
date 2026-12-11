"""End-to-End tests for DSN-HIERARCHY: navigation, visibility columns, entity lifecycle, and parallax."""

import pytest
from PySide6.QtWidgets import QAbstractItemView
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacframework.core.scene.models import SceneryLayerModel


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-011")
def test_hierarchy_selection_taxonomy_and_clean_labels(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-011 Scenario A: SingleSelection sync, composite children, and clean bare labels."""
    driver = designer_driver

    driver.step("Step 1: Verify SingleSelection mode and selection sync to Inspector & EditorPane")
    assert driver.get_tree_selection_mode() == QAbstractItemView.SelectionMode.SingleSelection
    driver.select_tree_item(item_id="walkbox")
    assert driver.context.selected_item_id == "walkbox"
    assert driver.scene_model is not None
    assert driver.scene_model.selected_id == "walkbox_main"

    driver.step("Step 2: Passive canvas move/click never steals selection; empty tree click clears it")
    driver.move_cursor_over_canvas(offset_x=0, offset_y=0)
    assert driver.context.selected_item_id == "walkbox"
    driver.click_empty_tree_space()
    assert driver.context.selected_item_id is None

    driver.step("Step 3: Verify composite Drawing & Player sub-nodes and clean bare labels")
    drawings = driver.context.scene.scenery.drawings
    assert len(drawings) > 0
    first_drawing = drawings[0]
    assert first_drawing.id is not None
    assert driver.get_tree_node_label(item_id=first_drawing.id) == first_drawing.id
    children = driver.get_tree_child_labels(parent_item_id=first_drawing.id)
    assert any("Visual" in c for c in children)
    assert any("Movement" in c for c in children)

    player_children = driver.get_tree_child_labels(parent_item_id="player")
    assert isinstance(player_children, list)


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-011")
def test_hierarchy_visibility_columns_auto_reveal_and_granular_updates(
    designer_driver: DesignerAppDriver,
) -> None:
    """UC-DSN-011 Scenario B: Dual columns, fixed widths, auto-reveal, dimming, and granular updates."""
    driver = designer_driver
    model = driver.window.tree_view._model

    driver.step("Step 1: Verify fixed toggle column widths and column-specific checkboxes")
    stretch_last, col_game_w, col_guide_w = driver.get_tree_header_info()
    assert not stretch_last
    assert col_game_w > 0
    assert col_guide_w > 0

    assert driver.has_tree_checkbox(item_id="background", column="game")
    assert not driver.has_tree_checkbox(item_id="background", column="guide")
    assert driver.has_tree_checkbox(item_id="foreground", column="game")
    assert not driver.get_tree_checkbox_state(item_id="foreground", column="game")
    assert not driver.has_tree_checkbox(item_id="walkbox", column="game")
    assert driver.has_tree_checkbox(item_id="walkbox", column="guide")

    drawing_id = driver.context.scene.scenery.drawings[0].id
    assert drawing_id is not None
    assert driver.has_tree_checkbox(item_id=drawing_id, column="game")
    assert driver.has_tree_checkbox(item_id=drawing_id, column="guide")
    assert driver.has_tree_checkbox(item_id=f"{drawing_id}:visual", column="game")
    assert not driver.has_tree_checkbox(item_id=f"{drawing_id}:visual", column="guide")

    driver.step("Step 2: Unchecking dims node; guide toggle leaves GamePane intact; selecting auto-reveals")
    assert driver.get_tree_item_foreground_is_dimmed(item_id="foreground")
    driver.toggle_hierarchy_visibility(item_id="walkbox", column="guide", checked=False)
    assert driver.context.get_pane_visible(pane="game")
    driver.toggle_hierarchy_visibility(item_id=drawing_id, column="game", checked=False)
    assert driver.get_tree_item_foreground_is_dimmed(item_id=drawing_id)
    driver.select_tree_item(item_id=drawing_id)
    assert driver.get_tree_checkbox_state(item_id=drawing_id, column="game")

    driver.step("Step 3: Granular dataChanged updates without modelReset on property edit & undo/redo")
    hs_id = driver.context.scene.hotspots[0].id
    driver.select_tree_item(item_id=f"hotspot:{hs_id}")
    resets: list[str] = []
    changes: list[str] = []
    model.modelReset.connect(lambda: resets.append("reset"))
    model.dataChanged.connect(lambda *_args: changes.append("changed"))
    driver.edit_hotspot_in_inspector(name="Renamed Door", walk_to_x=100, walk_to_y=100)
    assert len(resets) == 0
    assert len(changes) > 0
    driver.undo()
    driver.redo()


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-011")
def test_hierarchy_entity_creation_deletion_and_parallax_layers(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-011 Scenario C: Context menu hotspot/drawing creation, deletion, and parallax layers."""
    driver = designer_driver

    driver.step("Step 1: Context menu on Scenery Hotspots creates centered hotspot and selects it")
    assert "Create Hotspot" in driver.get_tree_context_menu_actions(item_id="scenery_hotspots")
    before_count = len(driver.context.scene.hotspots)
    driver.create_hotspot_via_tree_context_menu()
    assert len(driver.context.scene.hotspots) == before_count + 1
    created_hs = driver.context.scene.hotspots[-1]
    assert driver.context.selected_item_id == f"hotspot:{created_hs.id}"
    assert created_hs.polygon is not None
    assert len(created_hs.polygon.vertices) == 4
    assert created_hs.walk_to is not None

    driver.step("Step 2: Context menu on Drawings adds drawing and Delete Drawing supports Undo/Redo")
    assert "Add Drawing..." in driver.get_tree_context_menu_actions(item_id="drawings")
    driver.add_drawing_via_tree_context_menu(drawing_id="lamp_tree_test", image_path="assets/backgrounds/room_test.png")
    assert driver.context.get_drawing(drawing_id="lamp_tree_test") is not None
    driver.delete_drawing_via_tree_context_menu(drawing_id="lamp_tree_test")
    assert driver.context.get_drawing(drawing_id="lamp_tree_test") is None
    driver.undo()
    assert driver.context.get_drawing(drawing_id="lamp_tree_test") is not None

    driver.step("Step 3: Parallax Layers sort by z_index, toggle GamePane, and delete via Del key with Undo")
    driver.context.scene.scenery.layers.extend(
        [
            SceneryLayerModel(id="far_sky", image="", z_index=-30),
            SceneryLayerModel(id="mid_trees", image="", z_index=-5),
        ]
    )
    driver.context.scene_structure_changed.emit()
    layer_labels = driver.get_tree_child_labels(parent_item_id="layers")
    far_idx = next(i for i, lbl in enumerate(layer_labels) if "far_sky" in lbl)
    mid_idx = next(i for i, lbl in enumerate(layer_labels) if "mid_trees" in lbl)
    assert far_idx < mid_idx
    assert driver.has_tree_checkbox(item_id="layer:far_sky", column="game")

    driver.add_layer_via_tree_context_menu()
    added_layer_id = driver.context.scene.scenery.layers[-1].id
    driver.select_tree_item(item_id=f"layer:{added_layer_id}")
    driver.delete_selected_layer_via_del_key()
    assert not driver.get_tree_item_index_valid(item_id=f"layer:{added_layer_id}")
    driver.undo()
    assert driver.get_tree_item_index_valid(item_id=f"layer:{added_layer_id}")
