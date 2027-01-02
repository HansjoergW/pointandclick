"""Unit tests for CutsceneStepInspector dynamic pickers and schema-driven forms."""

from pathlib import Path

import pytest
from pytestqt.qtbot import QtBot

from pacdesigner.inspector.cutscene_step_inspector import CutsceneStepInspector
from pacdesigner.inspector.inspector_panel import InspectorPanel
from pacdesigner.state.document_context import DocumentContext
from pacdesigner.state.scene_io import SceneIO
from pacframework.core.narrative.cutscenes.models import (
    CutsceneStepCameraReset,
    CutsceneStepCameraZoom,
    CutsceneStepPlayAnimation,
    CutsceneStepStartDialog,
    CutsceneStepWait,
    CutsceneStepWalkTo,
)
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel


@pytest.mark.feature("F-DSN-CUTSCENE-EDITOR-003", hash="d4f60")
@pytest.mark.constraint("F-DSN-CUTSCENE-EDITOR-003-C-001", hash="5d48b")
@pytest.mark.constraint("F-DSN-CUTSCENE-EDITOR-003-C-002", hash="4b398")
def test_walk_to_mode_switching_and_entity_dropdown(qtbot: QtBot) -> None:
    """Verifies dynamic entity selector and walk_to absolute/relative_entity + store_origin switching."""
    scene = SceneIO.create_empty_scene(scene_id="step_room")
    scene.scenery.drawings.append(
        AnimatedSpriteDrawingModel(
            id="guard",
            type="animated_sprite",
            image="sprites/guard.yaml",
            movement={"type": "stationary", "position": {"x": 100, "y": 100}},
        )
    )
    scene.cutscenes["intro"] = [
        CutsceneStepWalkTo(action="walk_to", entity_id="player", position=PixelPoint(x=50, y=60))
    ]
    ctx = DocumentContext(scene=scene)

    insp = CutsceneStepInspector(context=ctx, cutscene_id="intro", step_path=(0,))
    qtbot.addWidget(insp)
    assert "player" in insp.available_entities()
    assert "guard" in insp.available_entities()

    assert insp._target_mode_combo is not None
    assert insp._target_entity_combo is not None
    assert insp._store_origin_check is not None
    insp._target_mode_combo.setCurrentText("relative_entity")
    insp._target_entity_combo.setCurrentText("guard")
    insp._store_origin_check.setChecked(True)

    updated = ctx.scene.cutscenes["intro"][0]
    assert isinstance(updated, CutsceneStepWalkTo)
    assert updated.target == "relative_entity"
    assert updated.target_entity_id == "guard"
    assert updated.is_origin_stored is True


@pytest.mark.constraint("F-DSN-CUTSCENE-EDITOR-003-C-003", hash="2c147")
def test_play_animation_manifest_keys_and_wait_duration(qtbot: QtBot, tmp_path: Path) -> None:
    """Verifies play_animation reads Sprite-Sheet Manifest keys and wait edits duration."""
    manifest_dir = tmp_path / "assets" / "sprites"
    manifest_dir.mkdir(parents=True)
    manifest_file = manifest_dir / "guard.yaml"
    manifest_file.write_text(
        "sprite_id: guard\nimage: guard.png\nframe_size:\n  width: 64\n  height: 64\n"
        "animations:\n  salute:\n    frames: [0, 1, 2, 3]\n    fps: 8.0\n"
        "  idle_south:\n    frames: [0]\n    fps: 8.0\n",
        encoding="utf-8",
    )
    scene = SceneIO.create_empty_scene(scene_id="anim_room")
    scene.scenery.drawings.append(
        AnimatedSpriteDrawingModel(
            id="guard",
            type="animated_sprite",
            image="sprites/guard.yaml",
            movement={"type": "stationary", "position": {"x": 100, "y": 100}},
        )
    )
    scene.cutscenes["c1"] = [
        CutsceneStepPlayAnimation(
            action="play_animation", entity_id="guard", animation="salute", loop=False, wait=True
        ),
        CutsceneStepWait(action="wait", duration=1.0),
    ]
    ctx = DocumentContext(scene=scene)
    ctx.set_project_root(project_root=tmp_path)

    anim_insp = CutsceneStepInspector(context=ctx, cutscene_id="c1", step_path=(0,))
    qtbot.addWidget(anim_insp)
    keys = anim_insp.resolve_entity_animations(entity_id="guard")
    assert "salute" in keys
    assert anim_insp._loop_check is not None
    assert anim_insp._wait_check is not None
    anim_insp._loop_check.setChecked(True)
    updated_anim = ctx.scene.cutscenes["c1"][0]
    assert isinstance(updated_anim, CutsceneStepPlayAnimation)
    assert updated_anim.loop is True
    assert updated_anim.should_wait is False

    wait_insp = CutsceneStepInspector(context=ctx, cutscene_id="c1", step_path=(1,))
    qtbot.addWidget(wait_insp)
    assert wait_insp._duration_spin is not None
    wait_insp._duration_spin.setValue(2.5)
    wait_insp._commit_changes()
    updated_wait = ctx.scene.cutscenes["c1"][1]
    assert isinstance(updated_wait, CutsceneStepWait)
    assert updated_wait.duration == 2.5


@pytest.mark.constraint("F-DSN-CUTSCENE-EDITOR-003-C-004", hash="f5a6b")
def test_dialog_and_camera_step_inspectors_and_panel_mounting(qtbot: QtBot) -> None:
    """Verifies start_dialog, camera_zoom, camera_reset forms and InspectorPanel mounting."""
    scene = SceneIO.create_empty_scene(scene_id="cam_room")
    scene.cutscenes["c2"] = [
        CutsceneStepStartDialog(action="start_dialog", dialog="ink:greet", speaker="Guard"),
        CutsceneStepCameraZoom(action="camera_zoom", zoom=1.8, duration=0.6, target_entity_id="player", wait=True),
        CutsceneStepCameraReset(action="camera_reset", duration=0.4, wait=False),
    ]
    ctx = DocumentContext(scene=scene)
    panel = InspectorPanel(context=ctx)
    qtbot.addWidget(panel)

    ctx.set_cutscene_step_selection(cutscene_id="c2", step_path=(0,))
    assert isinstance(panel._current_widget, CutsceneStepInspector)
    assert panel._current_widget._dialog_edit is not None
    assert panel._current_widget._dialog_edit.text() == "ink:greet"

    ctx.set_cutscene_step_selection(cutscene_id="c2", step_path=(1,))
    assert isinstance(panel._current_widget, CutsceneStepInspector)
    assert panel._current_widget._zoom_spin is not None
    assert panel._current_widget._zoom_spin.value() == pytest.approx(1.8)

    ctx.set_cutscene_step_selection(cutscene_id="c2", step_path=(2,))
    assert isinstance(panel._current_widget, CutsceneStepInspector)
    assert panel._current_widget._duration_spin is not None
    assert panel._current_widget._duration_spin.value() == pytest.approx(0.4)


def test_cutscene_step_inspector_live_preview_and_atomic_undo(qtbot: QtBot) -> None:
    """Verify CutsceneStepInspector position and zoom spinboxes preview live and preserve origin on undo."""
    scene = SceneIO.create_empty_scene(scene_id="preview_room")
    scene.cutscenes["c3"] = [
        CutsceneStepWalkTo(action="walk_to", entity_id="player", target="absolute", position=PixelPoint(x=50, y=60)),
        CutsceneStepCameraZoom(action="camera_zoom", zoom=1.5, duration=0.5, target_entity_id="player", wait=True),
    ]
    ctx = DocumentContext(scene=scene)
    changed: list[str] = []
    ctx.cutscene_changed.connect(changed.append)

    walk_insp = CutsceneStepInspector(context=ctx, cutscene_id="c3", step_path=(0,))
    qtbot.addWidget(walk_insp)
    assert walk_insp._pos_x_spin is not None
    walk_insp._pos_x_spin.setValue(180)
    step0 = ctx.scene.cutscenes["c3"][0]
    assert isinstance(step0, CutsceneStepWalkTo)
    assert step0.position == PixelPoint(x=180, y=60)
    assert "c3" in changed
    assert ctx.undo_stack.count() == 0

    walk_insp._pos_x_spin.editingFinished.emit()
    assert ctx.undo_stack.count() == 1
    ctx.undo_stack.undo()
    step0_undone = ctx.scene.cutscenes["c3"][0]
    assert isinstance(step0_undone, CutsceneStepWalkTo)
    assert step0_undone.position == PixelPoint(x=50, y=60)

    changed.clear()
    zoom_insp = CutsceneStepInspector(context=ctx, cutscene_id="c3", step_path=(1,))
    qtbot.addWidget(zoom_insp)
    assert zoom_insp._zoom_spin is not None
    zoom_insp._zoom_spin.setValue(2.4)
    step1 = ctx.scene.cutscenes["c3"][1]
    assert isinstance(step1, CutsceneStepCameraZoom)
    assert step1.zoom == pytest.approx(2.4)
    assert "c3" in changed
    zoom_insp._zoom_spin.editingFinished.emit()
    ctx.undo_stack.undo()
    step1_undone = ctx.scene.cutscenes["c3"][1]
    assert isinstance(step1_undone, CutsceneStepCameraZoom)
    assert step1_undone.zoom == pytest.approx(1.5)
