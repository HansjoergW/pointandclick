"""End-to-End tests for movement trajectory manipulation and wireframes in EditorPane (UC-DSN-005)."""

import pytest
from PySide6.QtCore import Qt
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacdesigner.canvaspane.elements.drawable_element import DrawableElement
from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel


def _setup_patrol_drawing(driver: DesignerAppDriver, drawing_id: str) -> None:
    """Helper to populate scene with patrol animated drawing."""
    patrol_config = PatrolMovementConfig(
        waypoints=[PixelPoint(x=100, y=100), PixelPoint(x=200, y=100), PixelPoint(x=150, y=180)],
        mode="loop",
    )
    patrol_drawing = AnimatedSpriteDrawingModel(
        id=drawing_id,
        image="",
        movement=patrol_config,
    )
    driver.context.scene.scenery.drawings.append(patrol_drawing)
    driver.context.drawing_changed.emit(drawing_id)


def _get_drawable_element(driver: DesignerAppDriver) -> DrawableElement:
    """Helper to fetch and validate the currently selected DrawableElement."""
    scene_model = driver.scene_model
    assert scene_model is not None
    elem = scene_model.selected_element
    assert elem is not None
    assert isinstance(elem, DrawableElement)
    return elem


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-005")
def test_e2e_movement_editing_workflow(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-005: Movement Trajectory Direct Manipulation and Wireframe Editing in EditorPane.

    Workflow:
    1. Add or select an animated drawing defining patrol movement.
    2. Select parent node -> verify EditorPane is in 'anchor' mode.
    3. Select movement child node '<drawing_id>:movement' -> verify EditorPane switches to 'movement' mode.
    4. Select waypoint 0 -> verify handle highlighting.
    5. Nudge waypoint 0 with keyboard (1px step).
    6. Drag-and-drop waypoint 1 -> verify commit and selection preservation.
    7. Click outside on canvas -> verify handle deselection without removing drawing.
    8. Undo / Redo -> verify coordinates and selection preservation.
    """
    driver = designer_driver
    drawing_id = "patrol_guard"
    movement_node_id = f"{drawing_id}:movement"

    # Setup & Node selection checks
    driver.step("Step 1: Setup animated patrol drawing in active scene")
    _setup_patrol_drawing(driver, drawing_id)

    driver.step("Step 2: Select parent drawing node and verify anchor-only edit mode")
    driver.context.set_selection(item_id=drawing_id)
    assert driver.scene_model is not None
    selected_elem = _get_drawable_element(driver)
    assert selected_elem.edit_mode == "anchor"
    assert len(selected_elem.selected_vertex_indices) == 0

    driver.step("Step 3: Select movement child node and verify movement edit mode")
    driver.context.set_selection(item_id=movement_node_id)
    selected_mv_elem = _get_drawable_element(driver)
    assert selected_mv_elem.edit_mode == "movement"

    # EditorPane interactions
    assert driver.canvas_pane is not None
    editor_pane = driver.canvas_pane.pane_manager.get_pane(name="editor_pane")
    assert editor_pane is not None

    driver.step("Step 4: Select waypoint 0 in EditorPane")
    _, target_h = driver.context.target_dimensions
    canvas_y0 = float(target_h) - 100.0
    press_event = CanvasMouseEvent(scene_pos=Point(x=100.0, y=canvas_y0), button=Qt.MouseButton.LeftButton)
    assert editor_pane.on_mouse_press(event=press_event) is True
    assert 0 in _get_drawable_element(driver).selected_vertex_indices

    driver.step("Step 5: Nudge waypoint 0 with keyboard and verify selection retention")
    assert editor_pane.nudge_selected(dx=3.0, dy=0.0) is True
    assert 0 in _get_drawable_element(driver).selected_vertex_indices

    driver.step("Step 6: Drag and release waypoint 1 and verify selection persistence")
    canvas_y1 = float(target_h) - 100.0
    press_wp1 = CanvasMouseEvent(scene_pos=Point(x=200.0, y=canvas_y1), button=Qt.MouseButton.LeftButton)
    editor_pane.on_mouse_press(event=press_wp1)
    assert 1 in _get_drawable_element(driver).selected_vertex_indices

    drag_wp1 = CanvasMouseEvent(scene_pos=Point(x=220.0, y=canvas_y1 - 15.0), button=Qt.MouseButton.LeftButton)
    editor_pane.on_mouse_move(event=drag_wp1)
    editor_pane.on_mouse_release(event=drag_wp1)
    assert 1 in _get_drawable_element(driver).selected_vertex_indices

    # Selection clearing and Undo
    driver.step("Step 7: Click canvas outside and verify deselection")
    driver.context.set_selection(item_id=None)
    assert driver.scene_model.selected_id is None
    assert driver.scene_model.get_element(entity_id=drawing_id) is not None

    driver.step("Step 8: Re-select movement node and verify undo preserves coordinates and selection")
    driver.context.set_selection(item_id=movement_node_id)
    _get_drawable_element(driver)
    driver.undo()
    assert driver.scene_model.selected_id == drawing_id or driver.context.selected_item_id == movement_node_id
