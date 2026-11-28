"""End-to-End tests for DSN-COMMAND-UNDO: hotspot commands, vertex delete/undo, and shortcut forwarding."""

import pytest
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-010")
def test_command_undo_reversible_hotspot_lifecycle(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-010 Scenario A: Adding a hotspot is cleanly reversible via Undo and Redo."""
    driver = designer_driver

    driver.step("Step 1: Add hotspot via AddHotspotCommand and verify model & canvas presence")
    driver.add_hotspot_via_command(hotspot_id="hs_cmd_test", name="Command Hotspot")
    assert driver.context.get_hotspot(hotspot_id="hs_cmd_test") is not None
    assert driver.scene_model is not None
    assert driver.scene_model.get_element(entity_id="hotspot:hs_cmd_test") is not None

    driver.step("Step 2: Undo removes hotspot from DocumentContext and CanvasSceneModel")
    driver.undo()
    assert driver.context.get_hotspot(hotspot_id="hs_cmd_test") is None
    assert driver.scene_model.get_element(entity_id="hotspot:hs_cmd_test") is None

    driver.step("Step 3: Redo restores hotspot geometry, actions, and metadata")
    driver.redo()
    restored = driver.context.get_hotspot(hotspot_id="hs_cmd_test")
    assert restored is not None
    assert restored.name == "Command Hotspot"
    assert restored.actions["look"] == "A test hotspot."
    assert restored.polygon is not None
    assert len(restored.polygon.vertices) == 4
    assert driver.scene_model.get_element(entity_id="hotspot:hs_cmd_test") is not None


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-010")
def test_command_undo_walkbox_vertex_delete_and_min_guard(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-010 Scenario B: Walkbox vertex deletion undo restores exact index and rejects < 3 vertices."""
    driver = designer_driver

    initial_coords = driver.get_walkbox_coordinates()
    assert len(initial_coords) == 4
    removed_coord = initial_coords[1]

    driver.step("Step 1: Delete vertex at index 1 (4 -> 3 vertices)")
    driver.delete_walkbox_vertex(index=1)
    after_delete = driver.get_walkbox_coordinates()
    assert len(after_delete) == 3

    driver.step("Step 2: Undo restores deleted vertex at exact original index and coordinate")
    driver.undo()
    after_undo = driver.get_walkbox_coordinates()
    assert len(after_undo) == 4
    assert after_undo[1] == removed_coord

    driver.step("Step 3: Deleting a vertex when polygon has 3 vertices is rejected")
    driver.redo()
    assert len(driver.get_walkbox_coordinates()) == 3
    driver.delete_walkbox_vertex(index=0)
    assert len(driver.get_walkbox_coordinates()) == 3


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-010")
def test_command_undo_forwarding_from_focused_inspector_editor(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-010 Scenario C: Ctrl+Z and Ctrl+Y/Ctrl+Shift+Z forward from focused inspector fields."""
    driver = designer_driver

    driver.step("Step 1: Select walkbox and move vertex so inspector displays spinboxes")
    driver.select_walkbox()
    initial_coords = driver.get_walkbox_coordinates()
    driver.select_vertices(indices=[0])
    driver.drag_selection(primary_index=0, delta_dx=12.0, delta_dy=0.0)
    moved_coords = driver.get_walkbox_coordinates()
    assert moved_coords[0] != initial_coords[0]

    driver.step("Step 2: Press Ctrl+Z while focus is inside an inspector field")
    driver.trigger_undo_shortcut_in_inspector(redo=False)
    assert driver.get_walkbox_coordinates()[0] == initial_coords[0]

    driver.step("Step 3: Press Ctrl+Y and Ctrl+Shift+Z while focus is inside an inspector field")
    driver.trigger_undo_shortcut_in_inspector(redo=True, use_shift_z=False)
    assert driver.get_walkbox_coordinates()[0] == moved_coords[0]
    driver.trigger_undo_shortcut_in_inspector(redo=False)
    assert driver.get_walkbox_coordinates()[0] == initial_coords[0]
    driver.trigger_undo_shortcut_in_inspector(redo=True, use_shift_z=True)
    assert driver.get_walkbox_coordinates()[0] == moved_coords[0]
