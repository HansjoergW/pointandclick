"""Unit tests for CutsceneGizmoElement handle drag, click-to-pick, and bidirectional selection."""

import pytest
from PySide6.QtCore import Qt
from pytestqt.qtbot import QtBot

from pacdesigner.canvaspane.cutscene_gizmo import CutsceneGizmoElement
from pacdesigner.canvaspane.projection_builder import SceneProjectionBuilder
from pacdesigner.canvaspane.protocols import CanvasMouseEvent
from pacdesigner.canvaspane.scene_model import CanvasSceneModel
from pacdesigner.state.document_context import DocumentContext
from pacdesigner.state.scene_io import SceneIO
from pacframework.core.narrative.cutscenes.models import CutsceneStepWalkTo
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelPoint


@pytest.mark.feature("F-DSN-CUTSCENE-EDITOR-004", hash="c3477")
@pytest.mark.constraint("F-DSN-CUTSCENE-EDITOR-004-C-002", hash="957ce")
def test_cutscene_gizmo_drag_select_and_click_to_pick_with_undo(qtbot: QtBot) -> None:
    """Verifies dragging handles commits QUndoCommand, selects step, and click-to-pick updates target."""
    scene = SceneIO.create_empty_scene(scene_id="gizmo_room")
    scene.cutscenes["walk_seq"] = [
        CutsceneStepWalkTo(action="walk_to", entity_id="player", position=PixelPoint(x=200, y=100))
    ]
    ctx = DocumentContext(scene=scene)
    gizmo = CutsceneGizmoElement(context=ctx, cutscene_id="walk_seq", scene_height=720.0)

    # Press on handle at game (200, 100) -> Qt (200, 620)
    press = CanvasMouseEvent(scene_pos=Point(x=200.0, y=620.0), button=Qt.MouseButton.LeftButton)
    assert gizmo.on_edit_mouse_press(event=press) is True
    assert ctx.selected_cutscene_id == "walk_seq"
    assert ctx.selected_step_path == (0,)

    # Drag to game (260, 140) -> Qt (260, 580)
    move = CanvasMouseEvent(scene_pos=Point(x=260.0, y=580.0), button=Qt.MouseButton.LeftButton)
    assert gizmo.on_edit_mouse_move(event=move) is True
    rel = CanvasMouseEvent(scene_pos=Point(x=260.0, y=580.0), button=Qt.MouseButton.LeftButton)
    assert gizmo.on_edit_mouse_release(event=rel) is True

    step = ctx.scene.cutscenes["walk_seq"][0]
    assert isinstance(step, CutsceneStepWalkTo)
    assert step.position == PixelPoint(x=260, y=140)

    # Undo restores original (200, 100)
    ctx.undo_stack.undo()
    step_undone = ctx.scene.cutscenes["walk_seq"][0]
    assert isinstance(step_undone, CutsceneStepWalkTo)
    assert step_undone.position == PixelPoint(x=200, y=100)

    # Click-to-pick mode sets target directly on next click
    gizmo.set_pick_mode(step_path=(0,))
    pick = CanvasMouseEvent(scene_pos=Point(x=310.0, y=520.0), button=Qt.MouseButton.LeftButton)
    assert gizmo.on_edit_mouse_press(event=pick) is True
    step_picked = ctx.scene.cutscenes["walk_seq"][0]
    assert isinstance(step_picked, CutsceneStepWalkTo)
    assert step_picked.position == PixelPoint(x=310, y=200)


def test_projection_builder_projects_cutscene_gizmo_on_selection(qtbot: QtBot) -> None:
    """Verifies SceneProjectionBuilder adds CutsceneGizmoElement when a cutscene is selected."""
    scene = SceneIO.create_empty_scene(scene_id="proj_room")
    scene.cutscenes["intro"] = [
        CutsceneStepWalkTo(action="walk_to", entity_id="player", position=PixelPoint(x=120, y=90))
    ]
    ctx = DocumentContext(scene=scene)
    canvas_model = CanvasSceneModel()
    _builder = SceneProjectionBuilder(context=ctx, scene_model=canvas_model)

    ctx.set_selection(item_id="cutscene:intro")
    elem = canvas_model.get_element(entity_id="cutscene:intro")
    assert isinstance(elem, CutsceneGizmoElement)
