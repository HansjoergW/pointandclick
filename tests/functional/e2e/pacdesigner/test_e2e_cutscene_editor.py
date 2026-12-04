"""End-to-End tests for DSN-CUTSCENE-EDITOR: Cutscene authoring, sequencer, gizmos, and preview."""

import pytest
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPainter
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacdesigner.canvaspane.cutscene_gizmo import CutsceneGizmoElement
from pacdesigner.canvaspane.protocols import CanvasMouseEvent
from pacdesigner.commands.cutscene_commands import UpdateInitialCutsceneCommand
from pacdesigner.inspector.cutscene_step_inspector import CutsceneStepInspector
from pacframework.core.narrative.cutscenes.models import CutsceneStepParallel, CutsceneStepWalkTo
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelPoint


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-015")
def test_e2e_cutscene_hierarchy_and_sequencer_nesting(
    designer_driver: DesignerAppDriver,
) -> None:
    """UC-DSN-015 Scenario A: Hierarchy lifecycle and cross-block nested Sequencer editing."""
    driver = designer_driver
    ctx = driver.context
    tree_view = driver.window._tree_view

    driver.step("Step 1: Create, set initial, rename, duplicate, and delete cutscenes via Hierarchy UI")
    tree_view.create_cutscene(cutscene_id="intro")
    ctx.push_command(command=UpdateInitialCutsceneCommand(context=ctx, cutscene_id="intro"))
    tree_view.rename_cutscene(old_id="intro", new_id="opening")
    assert "opening" in ctx.scene.cutscenes
    assert ctx.scene.initial_cutscene == "opening"
    copy_id = tree_view.duplicate_cutscene(cutscene_id="opening")
    assert copy_id in ctx.scene.cutscenes
    tree_view.delete_cutscene(cutscene_id=copy_id)
    assert copy_id not in ctx.scene.cutscenes

    driver.step("Step 2: Edit nested parallel block and move steps across composite blocks in Sequencer")
    ctx.set_selection(item_id="cutscene:opening")
    sequencer = driver.window._cutscene_sequencer
    assert sequencer.current_cutscene_id == "opening"
    sequencer.insert_step_by_action(action="parallel")
    sequencer.select_step(path=(0,))
    sequencer.insert_step_by_action(action="walk_to")
    sequencer.select_step(path=(0,))
    sequencer.insert_step_by_action(action="start_dialog")
    par_step = ctx.scene.cutscenes["opening"][0]
    assert isinstance(par_step, CutsceneStepParallel)
    assert len(par_step.steps) == 2

    sequencer.select_step(path=(0, 1))
    sequencer.outdent_selected_step()
    assert len(ctx.scene.cutscenes["opening"]) == 2
    assert ctx.scene.cutscenes["opening"][1].action == "start_dialog"


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-015")
def test_e2e_cutscene_inspector_gizmo_and_preview(
    designer_driver: DesignerAppDriver,
) -> None:
    """UC-DSN-015 Scenario B: Step Inspector Pick-on-Canvas, Gizmo sync, and in-editor preview."""
    driver = designer_driver
    ctx = driver.context
    driver.window._tree_view.create_cutscene(cutscene_id="opening")
    ctx.set_selection(item_id="cutscene:opening")
    sequencer = driver.window._cutscene_sequencer
    sequencer.insert_step_by_action(action="walk_to")
    sequencer.insert_step_by_action(action="start_dialog")

    driver.step("Step 1: Select walk_to step, click Pick on Canvas, and verify handle->Sequencer sync")
    ctx.set_cutscene_step_selection(cutscene_id="opening", step_path=(0,))
    inspector = driver.window._inspector_panel._current_widget
    assert isinstance(inspector, CutsceneStepInspector)
    assert sequencer.selected_step_path() == (0,)

    inspector._pick_target_btn.click()
    gizmo = driver.window._canvas_scene_model.get_element(entity_id="cutscene:opening")
    assert isinstance(gizmo, CutsceneGizmoElement)
    _, target_h = ctx.target_dimensions
    pick_evt = CanvasMouseEvent(scene_pos=Point(x=240.0, y=float(target_h) - 120.0), button=Qt.MouseButton.LeftButton)
    assert gizmo.on_edit_mouse_press(event=pick_evt) is True
    step0 = ctx.scene.cutscenes["opening"][0]
    assert isinstance(step0, CutsceneStepWalkTo)
    assert step0.position == PixelPoint(x=240, y=120)

    driver.step("Step 2: Drive MainWindow sequencer Play/Stop and verify live canvas preview + clean restore")
    ctx.undo_stack.setClean()
    assert ctx.is_dirty is False
    sequencer._play_btn.click()
    preview_player = driver.window._cutscene_preview_player
    assert preview_player.is_playing is True
    preview_player.tick(delta_time=1.0)
    preview_player.tick(delta_time=0.1)
    assert preview_player.active_callout is not None

    img = QImage(400, 300, QImage.Format.Format_ARGB32)
    painter = QPainter(img)
    gizmo.draw_guide_pane(painter=painter)
    painter.end()

    sequencer._stop_btn.click()
    assert preview_player.is_playing is False
    assert ctx.is_dirty is False
