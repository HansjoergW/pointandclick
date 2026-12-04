"""End-to-End tests for DSN-CUTSCENE-EDITOR: Cutscene authoring, sequencer, gizmos, and preview."""

import pytest
from PySide6.QtCore import Qt
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacdesigner.canvaspane.cutscene_gizmo import CutsceneGizmoElement
from pacdesigner.canvaspane.protocols import CanvasMouseEvent
from pacdesigner.commands.cutscene_commands import (
    CreateCutsceneCommand,
    RenameCutsceneCommand,
    UpdateInitialCutsceneCommand,
)
from pacdesigner.cutscene.preview_player import CutscenePreviewPlayer
from pacdesigner.inspector.cutscene_step_inspector import CutsceneStepInspector
from pacframework.core.narrative.cutscenes.models import CutsceneStepWalkTo
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelPoint


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-015")
def test_e2e_cutscene_authoring_sequencer_inspector_gizmo_and_preview(
    designer_driver: DesignerAppDriver,
) -> None:
    """UC-DSN-015 Scenario A: Full cutscene authoring, step editing, gizmo drag, and preview."""
    driver = designer_driver
    ctx = driver.context

    driver.step("Step 1: Create cutscene 'intro', set as initial_cutscene, and rename to 'opening'")
    ctx.push_command(command=CreateCutsceneCommand(context=ctx, cutscene_id="intro"))
    ctx.push_command(command=UpdateInitialCutsceneCommand(context=ctx, cutscene_id="intro"))
    ctx.push_command(command=RenameCutsceneCommand(context=ctx, old_id="intro", new_id="opening"))
    assert "opening" in ctx.scene.cutscenes
    assert ctx.scene.initial_cutscene == "opening"

    driver.step("Step 2: Select 'cutscene:opening' and insert nested steps in CutsceneSequencerPanel")
    ctx.set_selection(item_id="cutscene:opening")
    sequencer = driver.window._cutscene_sequencer
    assert sequencer.current_cutscene_id == "opening"
    sequencer.insert_step_by_action(action="walk_to")
    sequencer.insert_step_by_action(action="start_dialog")
    sequencer.insert_step_by_action(action="wait")
    assert len(ctx.scene.cutscenes["opening"]) == 3

    driver.step("Step 3: Select walk_to step and verify CutsceneStepInspector mounts in InspectorPanel")
    ctx.set_cutscene_step_selection(cutscene_id="opening", step_path=(0,))
    assert isinstance(driver.window._inspector_panel._current_widget, CutsceneStepInspector)

    driver.step("Step 4: Drag walk_to target handle via CutsceneGizmoElement on EditorPane")
    gizmo = driver.window._canvas_scene_model.get_element(entity_id="cutscene:opening")
    assert isinstance(gizmo, CutsceneGizmoElement)
    _, target_h = ctx.target_dimensions
    press = CanvasMouseEvent(scene_pos=Point(x=100.0, y=float(target_h) - 100.0), button=Qt.MouseButton.LeftButton)
    assert gizmo.on_edit_mouse_press(event=press) is True
    rel = CanvasMouseEvent(scene_pos=Point(x=240.0, y=float(target_h) - 120.0), button=Qt.MouseButton.LeftButton)
    assert gizmo.on_edit_mouse_release(event=rel) is True
    step0 = ctx.scene.cutscenes["opening"][0]
    assert isinstance(step0, CutsceneStepWalkTo)
    assert step0.position == PixelPoint(x=240, y=120)

    driver.step("Step 5: Run in-editor choreography preview and verify clean restore without dirtying")
    ctx.undo_stack.setClean()
    assert ctx.is_dirty is False
    player = CutscenePreviewPlayer(context=ctx, walk_speed=200.0, dialog_preview_delay=0.5)
    player.play(cutscene_id="opening")
    player.tick(delta_time=0.5)
    player.stop()
    assert ctx.is_dirty is False
