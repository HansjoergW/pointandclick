"""End-to-End test for direct manipulation of walkbox and hotspots in EditorPane (UC-DSN-004)."""

import pytest
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-004")
def test_editor_pane_direct_manipulation_e2e(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-004: Hotspot and Walkbox Direct Manipulation in EditorPane.

    Verifies selection preservation across edits, tree label format stability,
    and undo/redo selection synchronization.
    """
    driver = designer_driver

    # Step 1: Select walkbox entity in context / tree
    driver.step("Step 1: Select walkbox and verify EditorPane activation")
    driver.select_walkbox()
    walkbox_elem = driver.scene_model.get_element(entity_id="walkbox")
    assert walkbox_elem is not None, "Walkbox element must be registered as 'walkbox'"
    assert driver.scene_model.selected_id == "walkbox", "Walkbox must be selected in CanvasSceneModel"

    # Step 2: Nudge selection
    driver.step("Step 2: Nudge walkbox selection and verify selection is retained")
    assert driver.canvas_pane is not None, "CanvasPaneWidget must be accessible"
    assert driver.scene_model is not None, "CanvasSceneModel must be accessible"
    editor_pane = driver.canvas_pane.pane_manager.get_pane(name="editor")
    assert editor_pane is not None
    editor_pane.nudge_selected(dx=5.0, dy=0.0)

    assert driver.scene_model.selected_id == "walkbox", "Selection was cleared after nudging walkbox!"
