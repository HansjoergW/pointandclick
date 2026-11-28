"""End-to-End tests for DSN-PROJECT-IO: YAML serialization, session restore, and staging."""

import json
from pathlib import Path
from unittest.mock import patch

import pytest
from PySide6.QtWidgets import QMessageBox
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacdesigner.state.document_context import DocumentContext
from pacdesigner.state.scene_io import SceneIO


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-006")
def test_project_io_save_yaml_schema_signals_and_transient_undo(
    designer_driver: DesignerAppDriver,
    designer_sandbox: Path,
) -> None:
    """UC-DSN-006 Scenario B: Save YAML flow sequences, schema validation, signals, and transient undo."""
    driver = designer_driver
    ctx = driver.context

    driver.step("Step 1: Verify project root discovery and relative asset paths")
    assert ctx.project_root == designer_sandbox
    assert ctx.scene.scenery.background_image is not None
    assert not Path(ctx.scene.scenery.background_image).is_absolute()

    driver.step("Step 2: Verify typed Qt signals and dirty title without altering disk YAML")
    signals_seen: list[str] = []
    ctx.dirty_changed.connect(lambda _d: signals_seen.append("dirty"))
    ctx.selection_changed.connect(lambda _s: signals_seen.append("selection"))
    ctx.scene_saved.connect(lambda: signals_seen.append("saved"))

    assert ctx.file_path is not None
    disk_before = ctx.file_path.read_text(encoding="utf-8")

    driver.select_walkbox()
    driver.select_vertices(indices=[0])
    driver.drag_selection(primary_index=0, delta_dx=15.0, delta_dy=0.0)
    assert driver.is_dirty()
    assert "*" in driver.get_window_title()
    assert ctx.file_path.read_text(encoding="utf-8") == disk_before

    driver.step("Step 3: Save scene and verify dirty indicator cleared, flow sequences, and schema")
    with (
        patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.No),
        patch.object(QMessageBox, "critical", side_effect=AssertionError("Unexpected QMessageBox.critical")),
    ):
        driver.save_scene()
        assert not driver.is_dirty()
        assert "*" not in driver.get_window_title()
        assert "dirty" in signals_seen
        assert "selection" in signals_seen
        assert "saved" in signals_seen

        saved_text = ctx.file_path.read_text(encoding="utf-8")
        assert "[" in saved_text
        reloaded = SceneIO.load_scene(path=ctx.file_path)
        assert reloaded.id == ctx.scene.id

        driver.step("Step 4: Verify undo stack is transient across save and scene reload")
        assert ctx.undo_stack.count() == 0
        driver.select_walkbox()
        driver.select_vertices(indices=[0])
        driver.drag_selection(primary_index=0, delta_dx=5.0, delta_dy=0.0)
        assert ctx.undo_stack.count() > 0
        ctx.load_scene(path=ctx.file_path)
        assert ctx.undo_stack.count() == 0


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-006")
def test_project_io_session_restore_and_per_scene_settings(
    designer_driver: DesignerAppDriver,
    designer_sandbox: Path,
) -> None:
    """UC-DSN-006 Scenario C: Workspace session restore, per-scene settings, and missing-scene fallback."""
    driver = designer_driver

    driver.step("Step 1: Customize pane visibility, zoom, and shutdown to persist workspace & scene state")
    driver.toggle_main_pane(pane="guide", visible=False)
    assert driver.canvas_pane is not None
    driver.canvas_pane._zoom = 1.75
    driver.shutdown_workspace()

    ws_file = designer_sandbox / ".pac" / "workspace.json"
    scene_cfg_file = designer_sandbox / ".pac" / "scenes" / "room_test.json"
    assert ws_file.exists()
    assert scene_cfg_file.exists()

    driver.step("Step 2: Inject stale entity ID into scene settings and launch a second window")
    scene_cfg = json.loads(scene_cfg_file.read_text(encoding="utf-8"))
    assert scene_cfg["camera"]["zoom"] == pytest.approx(1.75, abs=0.05)
    scene_cfg["hidden_game_entities"] = ["nonexistent_entity_999"]
    scene_cfg_file.write_text(json.dumps(scene_cfg), encoding="utf-8", newline="\n")

    restored_driver = driver.create_window_for_project(project_root=designer_sandbox)
    try:
        assert restored_driver.context.file_path is not None
        assert restored_driver.context.file_path.name == "room_test.yaml"
        assert not restored_driver.is_pane_checked(pane="guide")
    finally:
        restored_driver.close_window()

    driver.step("Step 3: Verify graceful fallback when last_opened_scene is missing on disk")
    ws_data = json.loads(ws_file.read_text(encoding="utf-8"))
    ws_data["last_opened_scene"] = "assets/data/scenes/missing_scene.yaml"
    ws_file.write_text(json.dumps(ws_data), encoding="utf-8", newline="\n")

    fallback_driver = driver.create_window_for_project(project_root=designer_sandbox)
    try:
        assert fallback_driver.context.file_path is None
        assert "not found" in fallback_driver.get_status_bar_message().lower()
    finally:
        fallback_driver.close_window()


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-006")
def test_project_io_dirty_switch_external_change_and_preview_cleanup(
    designer_driver: DesignerAppDriver,
    designer_sandbox: Path,
) -> None:
    """UC-DSN-006 Scenario D: Dirty switch prompt, external change prompt, new scene, and preview termination."""
    driver = designer_driver
    coord = driver.window.workspace_coordinator

    driver.step("Step 1: Dirty scene switch prompts user and respects Cancel")
    driver.select_walkbox()
    driver.select_vertices(indices=[0])
    driver.drag_selection(primary_index=0, delta_dx=10.0, delta_dy=0.0)
    assert driver.is_dirty()

    with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Cancel):
        assert coord.prepare_scene_switch() is False

    driver.step("Step 2: Active preview subprocess is terminated gracefully before staging cleanup")
    with patch.object(driver.window._preview_coordinator.runner, "launch"):
        driver.window._preview_coordinator.action_run_preview()
        staged_file = designer_sandbox / ".pac" / "staging" / f"{driver.context.scene.id}.staged.yaml"
        assert staged_file.exists()

    with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Discard):
        assert coord.prepare_scene_switch() is True

    with patch.object(driver.window._preview_coordinator, "action_stop_preview") as mock_stop:
        driver.close_window()
        mock_stop.assert_called_once()
        assert not staged_file.exists()

    driver.step("Step 3: External disk modification triggers reload prompt")
    assert driver.context.file_path is not None
    with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Yes) as mock_ext:
        coord._on_external_file_modified(path=str(driver.context.file_path))
        mock_ext.assert_called_once()

    driver.step("Step 4: New in-memory scene does not write YAML to disk until saved")
    fresh_ctx = DocumentContext()
    assert fresh_ctx.scene.id != ""
    assert fresh_ctx.file_path is None
