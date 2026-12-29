"""End-to-End tests for DSN-CUTSCENE-EDITOR: Step Inspector forms, Canvas Gizmos & Preview Transport."""

from pathlib import Path

import pytest
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPainter
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacdesigner.canvaspane.cutscene_gizmo import CutsceneGizmoElement
from pacdesigner.canvaspane.protocols import CanvasMouseEvent
from pacdesigner.inspector.cutscene_step_inspector import CutsceneStepInspector
from pacdesigner.preview.models import PreviewConfigModel
from pacdesigner.preview.run_dialog import RunConfigurationDialog
from pacframework.core.narrative.cutscenes.models import (
    CutsceneStepCameraReset,
    CutsceneStepCameraZoom,
    CutsceneStepFaceEntity,
    CutsceneStepPauseEntity,
    CutsceneStepPlayAnimation,
    CutsceneStepResumeEntity,
    CutsceneStepReturnToOrigin,
    CutsceneStepStartDialog,
    CutsceneStepWait,
    CutsceneStepWalkTo,
)
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel


def _require[T](*, value: T | None) -> T:
    """Assert an optional Qt widget reference is initialized and return it narrowed."""
    assert value is not None
    return value


def _select_step_inspector(*, driver: DesignerAppDriver, cutscene_id: str, index: int) -> CutsceneStepInspector:
    """Select a top-level cutscene step and return its active CutsceneStepInspector widget."""
    driver.context.set_cutscene_step_selection(cutscene_id=cutscene_id, step_path=(index,))
    inspector = driver.window._inspector_panel._current_widget
    assert isinstance(inspector, CutsceneStepInspector)
    return inspector


def _verify_movement_step_forms(*, driver: DesignerAppDriver, cutscene_id: str) -> None:
    """Drive walk_to, face_entity, return_to_origin, pause_entity, and resume_entity inspector forms."""
    ctx = driver.context

    insp = _select_step_inspector(driver=driver, cutscene_id=cutscene_id, index=0)
    assert "guard" in insp.available_entities()
    pos_x = _require(value=insp._pos_x_spin)
    pos_y = _require(value=insp._pos_y_spin)
    pos_x.setValue(180)
    pos_y.setValue(95)
    pos_x.editingFinished.emit()
    _require(value=insp._store_origin_check).setChecked(True)
    step0 = ctx.scene.cutscenes[cutscene_id][0]
    assert isinstance(step0, CutsceneStepWalkTo)
    assert step0.position == PixelPoint(x=180, y=95)
    assert step0.is_origin_stored is True

    _require(value=insp._target_mode_combo).setCurrentText("relative_entity")
    _require(value=insp._target_entity_combo).setCurrentText("guard")
    pos_x.setValue(24)
    pos_y.setValue(-12)
    pos_x.editingFinished.emit()
    step0_rel = ctx.scene.cutscenes[cutscene_id][0]
    assert isinstance(step0_rel, CutsceneStepWalkTo)
    assert step0_rel.target_entity_id == "guard"
    assert step0_rel.offset == PixelPoint(x=24, y=-12)

    insp_face = _select_step_inspector(driver=driver, cutscene_id=cutscene_id, index=1)
    _require(value=insp_face._entity_combo).setCurrentText("guard")
    _require(value=insp_face._direction_combo).setCurrentText("left")
    step1 = ctx.scene.cutscenes[cutscene_id][1]
    assert isinstance(step1, CutsceneStepFaceEntity)
    assert step1.entity_id == "guard"
    assert step1.direction == "left"

    for idx, expected_cls in (
        (2, CutsceneStepReturnToOrigin),
        (3, CutsceneStepPauseEntity),
        (4, CutsceneStepResumeEntity),
    ):
        insp_ent = _select_step_inspector(driver=driver, cutscene_id=cutscene_id, index=idx)
        _require(value=insp_ent._entity_combo).setCurrentText("guard")
        step_ent = ctx.scene.cutscenes[cutscene_id][idx]
        assert isinstance(step_ent, expected_cls)
        assert step_ent.entity_id == "guard"


def _verify_media_and_camera_step_forms(*, driver: DesignerAppDriver, cutscene_id: str) -> None:
    """Drive play_animation, wait, start_dialog, camera_zoom, and camera_reset inspector forms."""
    ctx = driver.context

    insp_anim = _select_step_inspector(driver=driver, cutscene_id=cutscene_id, index=5)
    _require(value=insp_anim._entity_combo).setCurrentText("guard")
    anim_combo = _require(value=insp_anim._animation_combo)
    assert anim_combo.findText("salute") >= 0
    anim_combo.setCurrentText("salute")
    _require(value=insp_anim._wait_check).setChecked(True)
    _require(value=insp_anim._loop_check).setChecked(True)
    step5 = ctx.scene.cutscenes[cutscene_id][5]
    assert isinstance(step5, CutsceneStepPlayAnimation)
    assert step5.animation == "salute"
    assert step5.loop is True
    assert step5.should_wait is False

    insp_wait = _select_step_inspector(driver=driver, cutscene_id=cutscene_id, index=6)
    wait_dur = _require(value=insp_wait._duration_spin)
    wait_dur.setValue(1.5)
    wait_dur.editingFinished.emit()
    step6 = ctx.scene.cutscenes[cutscene_id][6]
    assert isinstance(step6, CutsceneStepWait)
    assert step6.duration == 1.5

    insp_dlg = _select_step_inspector(driver=driver, cutscene_id=cutscene_id, index=7)
    dlg_edit = _require(value=insp_dlg._dialog_edit)
    dlg_edit.setText("ink:intro_knot")
    dlg_edit.editingFinished.emit()
    spk_edit = _require(value=insp_dlg._speaker_edit)
    spk_edit.setText("guard")
    spk_edit.editingFinished.emit()
    step7 = ctx.scene.cutscenes[cutscene_id][7]
    assert isinstance(step7, CutsceneStepStartDialog)
    assert step7.dialog == "ink:intro_knot"
    assert step7.speaker == "guard"


def _verify_camera_step_forms(*, driver: DesignerAppDriver, cutscene_id: str) -> None:
    """Drive camera_zoom (with target_entity_id) and camera_reset inspector forms."""
    ctx = driver.context

    insp_zoom = _select_step_inspector(driver=driver, cutscene_id=cutscene_id, index=8)
    zoom_spin = _require(value=insp_zoom._zoom_spin)
    zoom_spin.setValue(1.8)
    zoom_spin.editingFinished.emit()
    zoom_target = _require(value=insp_zoom._target_entity_combo)
    guard_idx = zoom_target.findData("guard")
    assert guard_idx >= 0
    zoom_target.setCurrentIndex(guard_idx)
    zoom_dur = _require(value=insp_zoom._duration_spin)
    zoom_dur.setValue(0.6)
    zoom_dur.editingFinished.emit()
    _require(value=insp_zoom._wait_check).setChecked(False)
    step8 = ctx.scene.cutscenes[cutscene_id][8]
    assert isinstance(step8, CutsceneStepCameraZoom)
    assert step8.zoom == 1.8
    assert step8.target_entity_id == "guard"
    assert step8.duration == 0.6
    assert step8.should_wait is False

    insp_reset = _select_step_inspector(driver=driver, cutscene_id=cutscene_id, index=9)
    reset_dur = _require(value=insp_reset._duration_spin)
    reset_dur.setValue(0.4)
    reset_dur.editingFinished.emit()
    step9 = ctx.scene.cutscenes[cutscene_id][9]
    assert isinstance(step9, CutsceneStepCameraReset)
    assert step9.duration == 0.4


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-015")
def test_e2e_cutscene_step_inspector_all_forms(
    designer_driver: DesignerAppDriver,
    tmp_path: Path,
) -> None:
    """UC-DSN-015 Scenario C1: Drive all CutsceneStepInspector parameter forms and dynamic pickers."""
    driver = designer_driver
    ctx = driver.context
    manifest_dir = tmp_path / "assets" / "sprites"
    manifest_dir.mkdir(parents=True)
    (manifest_dir / "guard.yaml").write_text(
        "sprite_id: guard\nimage: guard.png\nframe_size:\n  width: 64\n  height: 64\n"
        "animations:\n  salute:\n    frames: [0, 1, 2]\n    fps: 8.0\n",
        encoding="utf-8",
        newline="\n",
    )
    ctx.set_project_root(project_root=tmp_path)
    ctx.scene.scenery.drawings.append(
        AnimatedSpriteDrawingModel(
            id="guard",
            type="animated_sprite",
            image="sprites/guard.yaml",
            movement={"type": "stationary", "position": {"x": 100, "y": 100}},
        )
    )
    driver.window._tree_view.create_cutscene(cutscene_id="forms_demo")
    ctx.set_selection(item_id="cutscene:forms_demo")
    sequencer = driver.window._cutscene_sequencer

    driver.step("Step 1: Populate cutscene with all leaf step types")
    for action in (
        "walk_to",
        "face_entity",
        "return_to_origin",
        "pause_entity",
        "resume_entity",
        "play_animation",
        "wait",
        "start_dialog",
        "camera_zoom",
        "camera_reset",
    ):
        sequencer.insert_step_by_action(action=action)

    driver.step("Step 2: Drive movement and entity choreography step forms via Qt widgets")
    _verify_movement_step_forms(driver=driver, cutscene_id="forms_demo")

    driver.step("Step 3: Drive animation, timing, narrative, and camera step forms via Qt widgets")
    _verify_media_and_camera_step_forms(driver=driver, cutscene_id="forms_demo")
    _verify_camera_step_forms(driver=driver, cutscene_id="forms_demo")


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-015")
def test_e2e_cutscene_canvas_gizmo_pick_drag_and_selection_sync(
    designer_driver: DesignerAppDriver,
) -> None:
    """UC-DSN-015 Scenario C2: GuidePane trajectories, Pick-on-Canvas, EditorPane drag + Undo, and handle sync."""
    driver = designer_driver
    ctx = driver.context
    ctx.scene.cutscenes["choreo"] = [
        CutsceneStepWalkTo(action="walk_to", entity_id="player", position=PixelPoint(x=120, y=100)),
        CutsceneStepWalkTo(action="walk_to", entity_id="player", position=PixelPoint(x=300, y=140)),
    ]
    ctx.set_selection(item_id="cutscene:choreo")
    sequencer = driver.window._cutscene_sequencer
    _, target_h = ctx.target_dimensions

    driver.step("Step 1: Render GuidePane trajectories and use Pick on Canvas button for step 0")
    inspector = _select_step_inspector(driver=driver, cutscene_id="choreo", index=0)
    gizmo = driver.window._canvas_scene_model.get_element(entity_id="cutscene:choreo")
    assert isinstance(gizmo, CutsceneGizmoElement)
    img = QImage(400, 300, QImage.Format.Format_ARGB32)
    painter = QPainter(img)
    gizmo.draw_guide_pane(painter=painter)
    painter.end()

    inspector._pick_target_btn.click()
    pick_evt = CanvasMouseEvent(scene_pos=Point(x=240.0, y=float(target_h) - 120.0), button=Qt.MouseButton.LeftButton)
    assert gizmo.on_edit_mouse_press(event=pick_evt) is True
    step0 = ctx.scene.cutscenes["choreo"][0]
    assert isinstance(step0, CutsceneStepWalkTo)
    assert step0.position == PixelPoint(x=240, y=120)

    driver.step("Step 2: Drag step 0 handle on EditorPane and verify atomic QUndoCommand + Undo")
    gizmo = driver.window._canvas_scene_model.get_element(entity_id="cutscene:choreo")
    assert isinstance(gizmo, CutsceneGizmoElement)
    press_evt = CanvasMouseEvent(scene_pos=Point(x=240.0, y=float(target_h) - 120.0), button=Qt.MouseButton.LeftButton)
    move_evt = CanvasMouseEvent(scene_pos=Point(x=280.0, y=float(target_h) - 150.0), button=Qt.MouseButton.LeftButton)
    rel_evt = CanvasMouseEvent(scene_pos=Point(x=280.0, y=float(target_h) - 150.0), button=Qt.MouseButton.LeftButton)
    assert gizmo.on_edit_mouse_press(event=press_evt) is True
    assert gizmo.on_edit_mouse_move(event=move_evt) is True
    assert gizmo.on_edit_mouse_release(event=rel_evt) is True
    step0_dragged = ctx.scene.cutscenes["choreo"][0]
    assert isinstance(step0_dragged, CutsceneStepWalkTo)
    assert step0_dragged.position == PixelPoint(x=280, y=150)

    driver.undo()
    step0_undone = ctx.scene.cutscenes["choreo"][0]
    assert isinstance(step0_undone, CutsceneStepWalkTo)
    assert step0_undone.position == PixelPoint(x=240, y=120)

    driver.step("Step 3: Click step 1 handle on EditorPane and verify Sequencer selection sync")
    gizmo = driver.window._canvas_scene_model.get_element(entity_id="cutscene:choreo")
    assert isinstance(gizmo, CutsceneGizmoElement)
    handle1_pos = Point(x=300.0, y=float(target_h) - 140.0)
    click1_evt = CanvasMouseEvent(scene_pos=handle1_pos, button=Qt.MouseButton.LeftButton)
    assert gizmo.on_edit_mouse_press(event=click1_evt) is True
    assert gizmo.on_edit_mouse_release(event=click1_evt) is True
    assert sequencer.selected_step_path() == (1,)


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-015")
def test_e2e_cutscene_preview_transport_and_runtime_runner(
    designer_driver: DesignerAppDriver,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """UC-DSN-015 Scenario D: All 5 transport buttons (Play/Pause/Step/Stop/Reset) & MainWindow preview launch."""
    driver = designer_driver
    ctx = driver.context
    ctx.set_project_root(project_root=tmp_path)
    driver.window._tree_view.create_cutscene(cutscene_id="preview_case")
    ctx.set_selection(item_id="cutscene:preview_case")
    sequencer = driver.window._cutscene_sequencer
    sequencer.insert_step_by_action(action="walk_to")
    sequencer.insert_step_by_action(action="start_dialog")
    sequencer.insert_step_by_action(action="wait")
    ctx.undo_stack.setClean()
    assert ctx.is_dirty is False

    driver.step("Step 1: Click Play, Pause, Step, Stop, and Reset transport controls with active highlight & restore")
    preview_player = driver.window._cutscene_preview_player
    sequencer._play_btn.click()
    assert preview_player.is_playing is True
    assert bool(sequencer._active_preview_paths) is True

    sequencer._pause_btn.click()
    assert preview_player.is_playing is False

    sequencer._step_btn.click()
    assert preview_player.is_playing is False

    sequencer._play_btn.click()
    preview_player.tick(delta_time=1.0)
    preview_player.tick(delta_time=0.1)
    assert preview_player.active_callout is not None
    sequencer._step_btn.click()

    sequencer._stop_btn.click()
    assert preview_player.is_playing is False
    assert sequencer._active_preview_paths == set()
    assert ctx.is_dirty is False

    sequencer._reset_btn.click()
    assert preview_player.is_playing is False
    assert preview_player.active_callout is None
    assert ctx.is_dirty is False

    driver.step("Step 2: Configure RunConfigurationDialog via MainWindow PreviewActionsCoordinator & launch runner")
    launched: list[PreviewConfigModel] = []

    def _fake_exec(dialog_self: RunConfigurationDialog) -> int:
        idx = dialog_self._cutscene_combo.findData("preview_case")
        assert idx >= 0
        dialog_self._cutscene_combo.setCurrentIndex(idx)
        return 1

    def _fake_launch(
        *,
        project_root: Path,
        config: PreviewConfigModel,
        default_spawn: tuple[float, float] = (100.0, 100.0),
    ) -> None:
        assert project_root == tmp_path
        launched.append(config)

    monkeypatch.setattr(RunConfigurationDialog, "exec", _fake_exec)
    preview_actions = driver.window._preview_coordinator
    monkeypatch.setattr(preview_actions._runner, "launch", _fake_launch)
    preview_actions._config_action.trigger()
    preview_actions._run_action.trigger()
    assert len(launched) == 1
    assert launched[0].initial_cutscene_override == "preview_case"
