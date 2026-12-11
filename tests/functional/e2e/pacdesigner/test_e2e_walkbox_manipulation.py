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
    driver.select_tree_item(item_id="walkbox")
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
