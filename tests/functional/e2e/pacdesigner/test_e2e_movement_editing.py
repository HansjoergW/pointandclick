"""End-to-End tests for movement trajectory manipulation and wireframes in EditorPane (UC-DSN-005)."""

import pytest
from PySide6.QtCore import Qt
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacdesigner.canvaspane.elements.drawable_element import DrawableElement
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig


def _get_selected_drawable(*, driver: DesignerAppDriver) -> DrawableElement:
    """Fetch and validate the currently selected DrawableElement from CanvasSceneModel."""
    assert driver.scene_model is not None
    elem = driver.scene_model.selected_element
    assert isinstance(elem, DrawableElement)
    return elem


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-005")
def test_e2e_movement_editing_workflow(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-005: Patrol Movement Trajectory Direct Manipulation in EditorPane via live UI events."""
    driver = designer_driver
    driver.window.canvas_view.resize(800, 600)

    drawing = driver.context.scene.scenery.drawings[0]
    assert drawing.id is not None
    assert isinstance(drawing.movement, PatrolMovementConfig)
    drawing_id = drawing.id
    movement_node_id = f"{drawing_id}:movement"

    driver.step("Step 1: Select parent drawing node in tree and verify anchor-only edit mode")
    driver.select_tree_item(item_id=drawing_id)
    selected_elem = _get_selected_drawable(driver=driver)
    assert selected_elem.edit_mode == "anchor"
    assert len(selected_elem.selected_vertex_indices) == 0

    driver.step("Step 2: Select :movement child node in tree and verify movement edit mode")
    driver.select_tree_item(item_id=movement_node_id)
    selected_mv_elem = _get_selected_drawable(driver=driver)
    assert selected_mv_elem.edit_mode == "movement"

    driver.step("Step 3: Click waypoint 0 on canvas and nudge 1px via keyboard")
    wp0_x, wp0_y = drawing.movement.waypoints[0].x, drawing.movement.waypoints[0].y
    driver.click_canvas_at(scene_pos=driver.game_to_canvas_point(game_x=wp0_x, game_y=wp0_y), shift=False)
    assert 0 in _get_selected_drawable(driver=driver).selected_vertex_indices
    driver.nudge_canvas(key=Qt.Key.Key_Right, shift=False)
    assert drawing.movement.waypoints[0].x == wp0_x + 1
    assert 0 in _get_selected_drawable(driver=driver).selected_vertex_indices

    driver.step("Step 4: Drag waypoint 1 on canvas and verify coordinate delta & selection persistence")
    wp1_x, wp1_y = drawing.movement.waypoints[1].x, drawing.movement.waypoints[1].y
    driver.drag_canvas_scene(
        start=driver.game_to_canvas_point(game_x=wp1_x, game_y=wp1_y),
        end=driver.game_to_canvas_point(game_x=wp1_x + 15, game_y=wp1_y + 10),
    )
    assert abs(drawing.movement.waypoints[1].x - (wp1_x + 15)) <= 1
    assert abs(drawing.movement.waypoints[1].y - (wp1_y + 10)) <= 1
    assert 1 in _get_selected_drawable(driver=driver).selected_vertex_indices

    driver.step("Step 5: Clear selection via empty tree click without removing element, then re-select & Undo")
    driver.click_empty_tree_space()
    assert driver.scene_model is not None
    assert driver.scene_model.selected_id is None
    assert driver.scene_model.get_element(entity_id=drawing_id) is not None

    driver.select_tree_item(item_id=movement_node_id)
    driver.undo()
    assert drawing.movement.waypoints[1].x == wp1_x
    assert drawing.movement.waypoints[1].y == wp1_y
    assert driver.scene_model.selected_id == drawing_id
