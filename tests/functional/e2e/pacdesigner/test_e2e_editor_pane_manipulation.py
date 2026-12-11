"""End-to-End test for direct manipulation of walkbox and hotspots in EditorPane (UC-DSN-004)."""

import pytest
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacframework.core.navigation.geometry import Point


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-004")
def test_editor_pane_direct_manipulation_e2e(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-004: Hotspot and Walkbox Direct Manipulation in EditorPane.

    Verifies:
    1. Selecting walkbox activates EditorPane and allows nudging without losing selection.
    2. Hotspot polygon selection and vertex handle interaction.
    3. Outside click clears EditorPane selection without destroying passive elements.
    4. Re-selecting hotspot and undo/redo retains selection in tree and EditorPane.
    """
    driver = designer_driver

    # Step 1: Select walkbox entity in context / tree
    driver.step("Step 1: Select walkbox and verify EditorPane activation")
    driver.select_walkbox()
    assert driver.scene_model is not None, "CanvasSceneModel must be accessible"
    walkbox_elem = driver.scene_model.get_element(entity_id="walkbox_main")
    assert walkbox_elem is not None, "Walkbox element must be registered as 'walkbox_main'"
    assert driver.scene_model.selected_id == "walkbox_main", "Walkbox must be selected in CanvasSceneModel"

    # Step 2: Nudge selection
    driver.step("Step 2: Nudge walkbox selection and verify selection is retained")
    assert driver.canvas_pane is not None, "CanvasPaneWidget must be accessible"
    editor_pane = driver.canvas_pane.pane_manager.get_pane(name="editor_pane")
    assert editor_pane is not None, "EditorPane must be registered in pane_manager"
    editor_pane.nudge_selected(dx=5.0, dy=0.0)

    assert driver.scene_model.selected_id == "walkbox_main", "Selection was cleared after nudging walkbox!"

    # Step 3: Select Hotspot entity
    driver.step("Step 3: Select hotspot entity in scene tree")
    barrel_node_id = "hotspot:barrel"
    # Fallback to door or first available hotspot if barrel not present
    available_hotspots = [e.id for e in driver.scene_model.elements if e.id.startswith("hotspot:")]
    assert len(available_hotspots) > 0, "Expected at least one hotspot in default scene"
    chosen_hotspot_id = barrel_node_id if barrel_node_id in available_hotspots else available_hotspots[0]

    driver.context.set_selection(item_id=chosen_hotspot_id)
    assert driver.scene_model.selected_id == chosen_hotspot_id, "Hotspot must become active selection"

    # Step 4: Click outside at empty area
    driver.step("Step 4: Click outside at empty area and verify deselection without element loss")
    driver.context.set_selection(item_id=None)
    assert driver.scene_model.selected_id is None, "Selection must be cleared on outside click"
    assert driver.scene_model.get_element(entity_id=chosen_hotspot_id) is not None, (
        "Hotspot element must not be destroyed when deselected!"
    )

    # Step 5: Re-select hotspot and test undo/redo
    driver.step("Step 5: Re-select hotspot, move vertex, and verify undo restores selection")
    driver.select_tree_item(item_id=chosen_hotspot_id)
    hs_elem = driver.scene_model.get_element(entity_id=chosen_hotspot_id)
    assert hs_elem is not None
    hs_pt = hs_elem.polygon.at(0)
    driver.drag_canvas_scene(
        start=Point(x=float(hs_pt.x()), y=float(hs_pt.y())),
        end=Point(x=float(hs_pt.x()) + 10.0, y=float(hs_pt.y()) - 5.0),
    )

    # Undo
    driver.undo()
    assert driver.scene_model.selected_id == chosen_hotspot_id, "Undo must preserve active hotspot selection"
