"""End-to-End test for walkbox multi-vertex manipulation and undo/redo."""

import pytest
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-001")
def test_walkbox_multi_vertex_drag_and_undo(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-001: Multi-Vertex Selection, Move and Undo in Walkbox.

    Steps:
    1. Select the walkbox item.
    2. Select multiple vertices (indices 0 and 1).
    3. Drag the selection by (+20, -15).
    4. Verify that vertices moved and the document became dirty.
    5. Trigger undo and verify geometry reverted to original.
    6. Trigger redo and verify geometry re-applied displacement.
    """
    driver = designer_driver

    # Step 1: Select walkbox
    driver.step("Step 1: Select walkbox entity and inspect initial coordinates")
    driver.select_tree_item(item_id="walkbox:main")
    initial_coords = driver.get_walkbox_coordinates()
    assert len(initial_coords) == 4, f"Expected 4 initial vertices, got {len(initial_coords)}"
    assert not driver.is_dirty(), "Document should be clean initially."
    assert driver.context.undo_stack.count() == 0

    # Step 2: Select multiple vertices (0 and 1) via real Shift+click
    driver.step("Step 2: Select multiple vertices (indices 0 and 1)")
    driver.select_vertices(indices=[0, 1])

    # Step 3: Drag selection by delta (dx=20, dy=-15 in scene coords) via real mouse drag
    driver.step("Step 3: Drag selection by delta (dx=+20, dy=-15)")
    driver.drag_selection(primary_index=0, delta_dx=20.0, delta_dy=-15.0)

    # Step 4: Verify coordinates moved and exactly one atomic command was committed
    driver.step("Step 4: Verify coordinates displaced, single atomic command committed, and document dirty")
    assert driver.context.undo_stack.count() == 1, (
        f"Multi-vertex drag must commit exactly 1 atomic undo command, got {driver.context.undo_stack.count()}"
    )
    moved_coords = driver.get_walkbox_coordinates()
    assert moved_coords != initial_coords, "Coordinates should change after drag."
    assert driver.is_dirty(), "Document should become dirty after vertex displacement."

    # In Qt scene space: Y down. In game space: Y up (y_game = H - y_qt).
    # Since dy=-15 in scene space (moved up in Qt), game Y increases by +15.
    # dx=+20 in scene space -> game X increases by +20.
    # We allow a realistic 1.0 pixel tolerance due to viewport-to-scene coordinate mapping and zoom quantization.
    v0_init = initial_coords[0]
    v0_moved = moved_coords[0]
    v1_init = initial_coords[1]
    v1_moved = moved_coords[1]
    assert abs(v0_moved[0] - (v0_init[0] + 20.0)) <= 1.0, f"Expected X≈{v0_init[0] + 20}, got {v0_moved[0]}"
    assert abs(v0_moved[1] - (v0_init[1] + 15.0)) <= 1.0, f"Expected Y≈{v0_init[1] + 15}, got {v0_moved[1]}"
    assert abs(v1_moved[0] - (v1_init[0] + 20.0)) <= 1.0, f"Expected X≈{v1_init[0] + 20}, got {v1_moved[0]}"
    assert abs(v1_moved[1] - (v1_init[1] + 15.0)) <= 1.0, f"Expected Y≈{v1_init[1] + 15}, got {v1_moved[1]}"

    # Step 5: Trigger Undo
    driver.step("Step 5: Trigger Undo and verify coordinates revert to initial")
    driver.undo()
    reverted_coords = driver.get_walkbox_coordinates()
    assert reverted_coords == initial_coords, f"Expected reverted coords {initial_coords}, got {reverted_coords}"
    assert not driver.is_dirty(), "Document should be clean after undoing all changes."

    # Step 6: Trigger Redo
    driver.step("Step 6: Trigger Redo and verify displaced coordinates re-apply")
    driver.redo()
    redone_coords = driver.get_walkbox_coordinates()
    assert redone_coords == moved_coords, f"Expected redone coords {moved_coords}, got {redone_coords}"
    assert driver.is_dirty(), "Document should be dirty after redoing displacement."


def _verify_walkbox_inspector_rename_and_condition(*, driver: DesignerAppDriver) -> None:
    """Verify duplicate ID rejection, valid rename, and enabled_if trimming via QLineEdit signals."""
    from PySide6.QtWidgets import QApplication

    from pacdesigner.inspector.walkbox_inspector import WalkboxInspector

    insp = driver.window.inspector_panel._current_widget
    assert isinstance(insp, WalkboxInspector)
    insp.id_edit.setText("main")
    insp.id_edit.editingFinished.emit()
    QApplication.processEvents()
    assert insp.id_edit.text() == "walkbox_1"

    insp.id_edit.setText("alcove")
    insp.id_edit.editingFinished.emit()
    QApplication.processEvents()
    assert driver.context.selected_item_id == "walkbox:alcove"
    insp = driver.window.inspector_panel._current_widget
    assert isinstance(insp, WalkboxInspector)

    insp.enabled_if_edit.setText("  bridge_open  ")
    insp.enabled_if_edit.editingFinished.emit()
    QApplication.processEvents()
    alcove_wb = driver.context.get_walkbox(walkbox_id="alcove")
    assert alcove_wb is not None
    assert alcove_wb.enabled_if == "bridge_open"


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-001")
def test_multi_walkbox_lifecycle_connectivity_and_inspector(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-001: Multi-walkbox creation, WalkboxInspector ID/enabled_if, connectivity highlights, and delete/undo."""
    from PySide6.QtWidgets import QLabel

    from pacdesigner.canvaspane.elements.walkbox_element import WalkboxConnectivityElement, WalkboxElement
    from pacdesigner.inspector.walkbox_inspector import WalkboxInspector

    driver = designer_driver

    driver.step("Step 1: Verify Walkboxes group node mounts empty placeholder and activates no edit handles")
    driver.select_tree_item(item_id="walkboxes")
    assert isinstance(driver.window.inspector_panel._current_widget, QLabel)
    assert driver.scene_model is not None
    assert driver.scene_model.selected_id is None

    driver.step("Step 2: Add a second walkbox via hierarchy context menu QAction and verify auto-selection")
    driver.add_walkbox_via_tree_context_menu()
    assert [wb.id for wb in driver.context.scene.player.walkboxes] == ["main", "walkbox_1"]
    assert driver.context.selected_item_id == "walkbox:walkbox_1"
    assert isinstance(driver.window.inspector_panel._current_widget, WalkboxInspector)

    driver.step("Step 3: Rename walkbox_1 to alcove and set enabled_if via QLineEdit signals, rejecting duplicate IDs")
    _verify_walkbox_inspector_rename_and_condition(driver=driver)

    driver.step("Step 4: Verify GuidePane conditional outline and connectivity highlight between overlapping walkboxes")
    alcove_elem = driver.scene_model.get_element(entity_id="walkbox:alcove")
    assert isinstance(alcove_elem, WalkboxElement)
    assert alcove_elem.is_conditional is True
    driver.context.update_walkbox_vertices(
        walkbox_id="alcove",
        vertices=[(60, 40), (140, 40), (140, 90), (60, 90)],
    )
    conn_elem = driver.scene_model.get_element(entity_id="walkbox_connectivity")
    assert isinstance(conn_elem, WalkboxConnectivityElement)
    assert len(conn_elem.overlap_polygons) >= 1

    driver.step("Step 5: Delete alcove walkbox via Del key and verify undo restores it at exact index")
    driver.select_tree_item(item_id="walkbox:alcove")
    driver.press_delete_on_tree()
    assert [wb.id for wb in driver.context.scene.player.walkboxes] == ["main"]
    assert driver.context.selected_item_id is None

    driver.select_tree_item(item_id="walkbox:main")
    driver.press_delete_on_tree()
    assert [wb.id for wb in driver.context.scene.player.walkboxes] == ["main"]

    driver.undo()
    assert [wb.id for wb in driver.context.scene.player.walkboxes] == ["main", "alcove"]
    assert driver.context.scene.player.walkboxes[1].enabled_if == "bridge_open"
