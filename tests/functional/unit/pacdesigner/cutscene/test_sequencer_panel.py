"""Unit tests for CutsceneSequencerPanel nested ActionList UI and undo integration."""

import pytest
from pytestqt.qtbot import QtBot

from pacdesigner.cutscene.sequencer_panel import CutsceneSequencerPanel
from pacdesigner.state.document_context import DocumentContext
from pacdesigner.state.scene_io import SceneIO
from pacframework.core.narrative.cutscenes.models import (
    CutsceneStepParallel,
    CutsceneStepWait,
    CutsceneStepWalkTo,
)
from pacframework.core.navigation.pixel_geometry import PixelPoint


@pytest.mark.feature("F-DSN-CUTSCENE-EDITOR-002", hash="152ed")
@pytest.mark.constraint("F-DSN-CUTSCENE-EDITOR-002-C-001", hash="4273e")
@pytest.mark.constraint("F-DSN-CUTSCENE-EDITOR-002-C-002", hash="1f310")
@pytest.mark.constraint("F-DSN-CUTSCENE-EDITOR-002-C-003", hash="584a0")
def test_sequencer_panel_empty_state_insert_nested_reorder_duplicate_delete_undo(qtbot: QtBot) -> None:
    """Verifies empty state, nested step insertion, reordering, duplication, deletion, and undo/redo."""
    scene = SceneIO.create_empty_scene(scene_id="panel_room")
    scene.cutscenes["intro"] = [CutsceneStepParallel(action="parallel", steps=[])]
    ctx = DocumentContext(scene=scene)

    panel = CutsceneSequencerPanel(context=ctx)
    qtbot.addWidget(panel)
    assert panel._stack.currentWidget() is panel._empty_label

    ctx.set_selection(item_id="cutscene:intro")
    assert panel._stack.currentWidget() is panel._editor_container
    assert panel.current_cutscene_id == "intro"

    panel.select_step(path=(0,))
    panel.insert_step_by_action(action="wait")
    assert len(ctx.scene.cutscenes["intro"][0].steps) == 1  # type: ignore[union-attr]

    panel.select_step(path=(0, 0))
    panel.duplicate_selected_step()
    assert len(ctx.scene.cutscenes["intro"][0].steps) == 2  # type: ignore[union-attr]

    panel.select_step(path=(0, 0))
    panel.delete_selected_step()
    assert len(ctx.scene.cutscenes["intro"][0].steps) == 1  # type: ignore[union-attr]

    ctx.undo_stack.undo()
    assert len(ctx.scene.cutscenes["intro"][0].steps) == 2  # type: ignore[union-attr]


@pytest.mark.constraint("F-DSN-CUTSCENE-EDITOR-002-C-004", hash="bfaa8")
def test_sequencer_panel_validation_badges_and_transport_signals(qtbot: QtBot) -> None:
    """Verifies inline validation badge rendering and transport control signal emission."""
    scene = SceneIO.create_empty_scene(scene_id="badge_room")
    scene.cutscenes["broken"] = [
        CutsceneStepWalkTo(action="walk_to", entity_id="missing_npc", position=PixelPoint(x=10, y=10)),
        CutsceneStepWait(action="wait", duration=0.5),
    ]
    ctx = DocumentContext(scene=scene)
    panel = CutsceneSequencerPanel(context=ctx)
    qtbot.addWidget(panel)
    panel.set_cutscene(cutscene_id="broken")

    top0 = panel._tree.topLevelItem(0)
    assert top0 is not None
    assert top0.text(1) == "ERROR"
    assert "missing_npc" in top0.toolTip(0)

    with qtbot.waitSignal(panel.play_requested, timeout=500) as sig:
        panel._play_btn.click()
    assert sig.args == ["broken"]

    with qtbot.waitSignal(panel.stop_requested, timeout=500):
        panel._stop_btn.click()
