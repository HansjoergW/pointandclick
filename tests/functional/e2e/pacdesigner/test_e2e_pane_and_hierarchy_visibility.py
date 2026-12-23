"""End-to-End test for independent 3-pane toggles and selective guide/game hierarchy visibility."""

import pytest
from PySide6.QtCore import Qt
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacdesigner.canvaspane.scene_model import CanvasSceneModel


def _verify_master_pane_toggles(*, driver: DesignerAppDriver) -> None:
    """Execute Steps 1-6 of UC-DSN-002: Master pane visibility toggles."""
    window = driver.window
    context = driver.context

    # Step 1: Hide GamePane
    driver.step("Step 1: Toggle GamePane off")
    driver.toggle_main_pane(pane="game", visible=False)
    assert context.game_pane_visible is False
    assert window._game_pane.is_active is False
    assert window._guide_pane.is_active is True
    assert window._edit_pane.is_active is True

    # Step 2: Show GamePane
    driver.step("Step 2: Toggle GamePane on")
    driver.toggle_main_pane(pane="game", visible=True)
    assert context.game_pane_visible is True
    assert window._game_pane.is_active is True
    assert window._guide_pane.is_active is True
    assert window._edit_pane.is_active is True

    # Step 3: Hide GuidePane
    driver.step("Step 3: Toggle GuidePane off")
    driver.toggle_main_pane(pane="guide", visible=False)
    assert context.guide_pane_visible is False
    assert window._game_pane.is_active is True
    assert window._guide_pane.is_active is False
    assert window._edit_pane.is_active is True

    # Step 4: Show GuidePane
    driver.step("Step 4: Toggle GuidePane on")
    driver.toggle_main_pane(pane="guide", visible=True)
    assert context.guide_pane_visible is True
    assert window._game_pane.is_active is True
    assert window._guide_pane.is_active is True
    assert window._edit_pane.is_active is True

    # Step 5: Hide EditPane
    driver.step("Step 5: Toggle EditPane off")
    driver.toggle_main_pane(pane="edit", visible=False)
    assert context.edit_pane_visible is False
    assert window._game_pane.is_active is True
    assert window._guide_pane.is_active is True
    assert window._edit_pane.is_active is False

    # Step 6: Show EditPane
    driver.step("Step 6: Toggle EditPane on")
    driver.toggle_main_pane(pane="edit", visible=True)
    assert context.edit_pane_visible is True
    assert window._game_pane.is_active is True
    assert window._guide_pane.is_active is True
    assert window._edit_pane.is_active is True


def _verify_walkbox_visibility(*, driver: DesignerAppDriver, model: CanvasSceneModel) -> None:
    """Verify walkbox guide visibility toggle and repaint triggering (Steps 7-8)."""
    window = driver.window
    context = driver.context
    walkbox_element = model.get_element(entity_id="walkbox:main")
    barrel_element = model.get_element(entity_id="barrel_1")
    assert walkbox_element is not None
    assert barrel_element is not None

    # Step 7: Uncheck Walkbox in Guide column
    driver.step("Step 7: Uncheck Walkbox guide checkbox in hierarchy")
    update_count = 0
    original_update = window._canvas_view.update

    def tracked_update() -> None:
        nonlocal update_count
        update_count += 1
        original_update()

    window._canvas_view.update = tracked_update
    try:
        driver.toggle_hierarchy_visibility(item_id="walkbox:main", column="guide", checked=False)
        assert update_count > 0, "CanvasPaneWidget.update() must be triggered on hierarchy visibility change"
    finally:
        window._canvas_view.update = original_update

    assert context.get_item_visible(entity_id="walkbox:main", pane="guide") is False
    assert context.get_item_visible(entity_id="walkbox:main", pane="game") is True
    assert context.game_pane_visible is True
    assert context.guide_pane_visible is True
    assert walkbox_element.is_visible_in_guide_pane is False
    assert barrel_element.is_visible_in_guide_pane is True

    # Step 8: Re-check Walkbox in Guide column
    driver.step("Step 8: Re-check Walkbox guide checkbox in hierarchy")
    driver.toggle_hierarchy_visibility(item_id="walkbox:main", column="guide", checked=True)
    assert context.get_item_visible(entity_id="walkbox:main", pane="guide") is True
    assert walkbox_element.is_visible_in_guide_pane is True


def _verify_hierarchy_visibility_toggles(*, driver: DesignerAppDriver) -> None:
    """Execute Steps 7-12 of UC-DSN-002: Hierarchy selective visibility toggles."""
    window = driver.window
    context = driver.context
    model = window._canvas_scene_model
    tree_model = window._tree_view._model

    bg_element = model.get_element(entity_id="background")
    assert bg_element is not None
    barrel_element = model.get_element(entity_id="barrel_1")
    assert barrel_element is not None

    # Steps 7-8: Walkbox guide toggle
    _verify_walkbox_visibility(driver=driver, model=model)

    # Step 9: Uncheck Background in Game column
    driver.step("Step 9: Uncheck Background game checkbox in hierarchy")
    driver.toggle_hierarchy_visibility(item_id="background", column="game", checked=False)
    assert context.get_layer_visible(layer="background") is False
    assert bg_element.is_visible_in_game_pane is False
    assert barrel_element.is_visible_in_game_pane is True

    # Step 10: Re-check Background in Game column
    driver.step("Step 10: Re-check Background game checkbox in hierarchy")
    driver.toggle_hierarchy_visibility(item_id="background", column="game", checked=True)
    assert context.get_layer_visible(layer="background") is True
    assert bg_element.is_visible_in_game_pane is True

    # Step 11: Uncheck drawing:Visual in Game column
    driver.step("Step 11: Uncheck barrel_1:visual in Game column")
    driver.toggle_hierarchy_visibility(item_id="barrel_1:visual", column="game", checked=False)
    assert context.get_item_visible(entity_id="barrel_1", pane="game") is False
    assert barrel_element.is_visible_in_game_pane is False
    assert barrel_element.is_visible_in_guide_pane is True

    # Step 12: Uncheck drawing:Movement in Guide column
    driver.step("Step 12: Uncheck barrel_1:movement in Guide column")
    driver.toggle_hierarchy_visibility(item_id="barrel_1:movement", column="guide", checked=False)
    assert context.get_item_visible(entity_id="barrel_1:movement", pane="guide") is False

    # Check tri-state reflection on parent drawing node (barrel_1)
    barrel_parent_idx = tree_model.find_index_by_id(item_id="barrel_1", column=tree_model.COL_GUIDE)
    assert barrel_parent_idx.isValid()
    guide_state = tree_model.data(barrel_parent_idx, Qt.ItemDataRole.CheckStateRole)
    assert guide_state == Qt.CheckState.PartiallyChecked


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-002")
@pytest.mark.spec("F-DSN-CANVAS-001-C-004", "F-DSN-CANVAS-007-C-001")
def test_pane_and_hierarchy_visibility_toggles(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-002: Independent 3-Pane and Hierarchy Selective Visibility Toggles.

    Workflow:
    - Step 1: Hide GamePane -> Game items hidden, Guide and Edit unaffected.
    - Step 2: Show GamePane -> Game items restored.
    - Step 3: Hide GuidePane -> Guide wireframes hidden, Game and Edit unaffected.
    - Step 4: Show GuidePane -> Guide wireframes restored.
    - Step 5: Hide EditPane -> Edit handles hidden, Game and Guide unaffected.
    - Step 6: Show EditPane -> Edit handles restored.
    - Step 7: Uncheck Walkbox in Guide column -> Walkbox guide hidden, others visible.
    - Step 8: Re-check Walkbox in Guide column -> Walkbox guide restored.
    - Step 9: Uncheck Background in Game column -> Background hidden, foreground/drawings visible.
    - Step 10: Re-check Background in Game column -> Background restored.
    - Step 11: Uncheck drawing:Visual in Game column -> Drawing visual hidden, movement trajectory visible.
    - Step 12: Uncheck drawing:Movement in Guide column -> Trajectory line hidden, visual sprite visible.
    """
    context = designer_driver.context
    window = designer_driver.window

    # Initial state assertions
    designer_driver.step("Step 0: Verify initial default pane and hierarchy visibility")
    assert context.game_pane_visible is True
    assert context.guide_pane_visible is True
    assert context.edit_pane_visible is True
    assert window._game_pane.is_active is True
    assert window._guide_pane.is_active is True
    assert window._edit_pane.is_active is True

    # Master pane toggles (Steps 1-6)
    _verify_master_pane_toggles(driver=designer_driver)

    # Selective hierarchy toggles (Steps 7-12)
    _verify_hierarchy_visibility_toggles(driver=designer_driver)
