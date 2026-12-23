"""End-to-End test for direct manipulation of walkbox and hotspots in EditorPane (UC-DSN-004)."""

import pytest
from PySide6.QtCore import Qt
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacdesigner.canvaspane.elements.hotspot_element import HotspotElement
from pacframework.core.navigation.geometry import Point


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-004")
def test_editor_pane_direct_manipulation_e2e(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-004: Hotspot and Walkbox Direct Manipulation in EditorPane via live UI events."""
    driver = designer_driver
    driver.window.canvas_view.resize(800, 600)

    driver.step("Step 1: Select walkbox via tree and verify EditorPane activation")
    driver.select_tree_item(item_id="walkbox:main")
    assert driver.scene_model is not None
    walkbox_elem = driver.scene_model.get_element(entity_id="walkbox:main")
    assert walkbox_elem is not None
    assert driver.scene_model.selected_id == "walkbox:main"

    driver.step("Step 2: Click walkbox vertex 0, nudge via keyboard, and verify coordinate delta & selection")
    coords_before = driver.get_walkbox_coordinates()
    driver.select_vertices(indices=[0])
    driver.nudge_canvas(key=Qt.Key.Key_Right, shift=True)
    assert driver.scene_model.selected_id == "walkbox:main"
    assert driver.get_walkbox_coordinates()[0][0] == pytest.approx(coords_before[0][0] + 5.0, abs=0.5)
    driver.undo()
    assert driver.get_walkbox_coordinates()[0][0] == pytest.approx(coords_before[0][0], abs=0.5)

    driver.step("Step 3: Select hotspot entity via tree and verify EditorPane focus")
    hs = driver.context.scene.hotspots[0]
    assert hs.id is not None
    assert hs.polygon is not None
    chosen_hotspot_id = f"hotspot:{hs.id}"
    driver.select_tree_item(item_id=chosen_hotspot_id)
    assert driver.scene_model.selected_id == chosen_hotspot_id

    driver.step("Step 4: Click empty tree space to deselect without destroying passive hotspot element")
    driver.click_empty_tree_space()
    assert driver.scene_model.selected_id is None
    assert driver.scene_model.get_element(entity_id=chosen_hotspot_id) is not None

    driver.step("Step 5: Re-select hotspot, drag vertex 0, and verify Undo restores coordinates & selection")
    driver.select_tree_item(item_id=chosen_hotspot_id)
    hs_elem = driver.scene_model.get_element(entity_id=chosen_hotspot_id)
    assert isinstance(hs_elem, HotspotElement)
    v0_before = (hs.polygon.vertices[0].x, hs.polygon.vertices[0].y)
    hs_pt = hs_elem.polygon.at(0)
    driver.drag_canvas_scene(
        start=Point(x=float(hs_pt.x()), y=float(hs_pt.y())),
        end=Point(x=float(hs_pt.x()) + 10.0, y=float(hs_pt.y()) - 5.0),
    )
    assert abs(hs.polygon.vertices[0].x - (v0_before[0] + 10)) <= 1
    assert abs(hs.polygon.vertices[0].y - (v0_before[1] + 5)) <= 1

    driver.undo()
    assert hs.polygon.vertices[0].x == v0_before[0]
    assert hs.polygon.vertices[0].y == v0_before[1]
    assert driver.scene_model.selected_id == chosen_hotspot_id
