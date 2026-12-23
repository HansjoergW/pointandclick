"""End-to-End tests for DSN-COMMAND-UNDO: hotspot lifecycle, vertex delete/undo, and shortcut forwarding."""

import pytest
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-010")
def test_command_undo_reversible_hotspot_lifecycle(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-010 Scenario A: Adding a hotspot via UI context menu is cleanly reversible via Undo and Redo."""
    driver = designer_driver
    initial_ids = {hs.id for hs in driver.context.scene.hotspots}

    driver.step("Step 1: Create hotspot via SceneTreeView context menu and verify model & canvas presence")
    driver.create_hotspot_via_tree_context_menu()
    created_hotspots = [hs for hs in driver.context.scene.hotspots if hs.id not in initial_ids]
    assert len(created_hotspots) == 1, f"Expected 1 newly created hotspot, got {len(created_hotspots)}"
    created = created_hotspots[0]
    created_id = created.id
    expected_name = created.name
    expected_actions = dict(created.actions)
    expected_vertices = list(created.polygon.vertices) if created.polygon is not None else []

    assert driver.scene_model is not None
    assert driver.scene_model.get_element(entity_id=f"hotspot:{created_id}") is not None
    assert driver.is_dirty()

    driver.step("Step 2: Trigger Undo action and verify hotspot is removed from DocumentContext and CanvasSceneModel")
    driver.undo()
    assert driver.context.get_hotspot(hotspot_id=created_id) is None
    assert driver.scene_model.get_element(entity_id=f"hotspot:{created_id}") is None
    assert not driver.is_dirty()

    driver.step("Step 3: Trigger Redo action and verify exact geometry, actions, and metadata are restored")
    driver.redo()
    restored = driver.context.get_hotspot(hotspot_id=created_id)
    assert restored is not None
    assert restored.name == expected_name
    assert restored.actions == expected_actions
    assert restored.polygon is not None
    assert list(restored.polygon.vertices) == expected_vertices
    assert driver.scene_model.get_element(entity_id=f"hotspot:{created_id}") is not None
    assert driver.is_dirty()


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-010")
def test_command_undo_walkbox_vertex_delete_and_min_guard(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-010 Scenario B: Walkbox vertex deletion via WalkboxInspector undo restores exact index and guards < 3."""
    driver = designer_driver

    driver.step("Step 1: Select walkbox and delete vertex at index 1 via WalkboxInspector UI button (4 -> 3 vertices)")
    driver.select_tree_item(item_id="walkbox:main")
    initial_coords = driver.get_walkbox_coordinates()
    assert len(initial_coords) == 4
    removed_coord = initial_coords[1]

    deleted = driver.delete_walkbox_vertex_in_inspector(index=1)
    assert deleted is True
    after_delete = driver.get_walkbox_coordinates()
    assert len(after_delete) == 3

    driver.step(
        "Step 2: Trigger Undo action and verify deleted vertex is restored at exact original index & coordinate"
    )
    driver.undo()
    after_undo = driver.get_walkbox_coordinates()
    assert len(after_undo) == 4
    assert after_undo[1] == removed_coord

    driver.step("Step 3: Redo deletion to 3 vertices and verify UI rejects deleting below 3 vertices")
    driver.redo()
    assert len(driver.get_walkbox_coordinates()) == 3
    rejected = driver.delete_walkbox_vertex_in_inspector(index=0)
    assert rejected is False
    assert len(driver.get_walkbox_coordinates()) == 3


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-010")
def test_command_undo_forwarding_from_focused_inspector_editor(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-010 Scenario C: Live Ctrl+Z and Ctrl+Y/Ctrl+Shift+Z key events forward from focused inspector fields."""
    driver = designer_driver

    driver.step("Step 1: Select walkbox and drag vertex via real canvas mouse events so inspector shows spinboxes")
    driver.select_tree_item(item_id="walkbox:main")
    initial_coords = driver.get_walkbox_coordinates()
    driver.select_vertices(indices=[0])
    driver.drag_selection(primary_index=0, delta_dx=12.0, delta_dy=0.0)
    moved_coords = driver.get_walkbox_coordinates()
    assert moved_coords[0] != initial_coords[0]

    driver.step("Step 2: Send real Ctrl+Z QKeyEvent while focus resides inside an inspector field")
    driver.trigger_undo_shortcut_in_inspector(redo=False)
    assert driver.get_walkbox_coordinates()[0] == initial_coords[0]

    driver.step("Step 3: Send real Ctrl+Y and Ctrl+Shift+Z QKeyEvents while focus resides inside an inspector field")
    driver.trigger_undo_shortcut_in_inspector(redo=True, use_shift_z=False)
    assert driver.get_walkbox_coordinates()[0] == moved_coords[0]
    driver.trigger_undo_shortcut_in_inspector(redo=False)
    assert driver.get_walkbox_coordinates()[0] == initial_coords[0]
    driver.trigger_undo_shortcut_in_inspector(redo=True, use_shift_z=True)
    assert driver.get_walkbox_coordinates()[0] == moved_coords[0]
