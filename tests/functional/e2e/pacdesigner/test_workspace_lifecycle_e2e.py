"""End-to-end tests for pacdesigner workspace lifecycle and preview staging."""

from pathlib import Path

import pytest
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-006")
@pytest.mark.feature("F-DSN-PROJECT-IO-004", hash="3f629")
@pytest.mark.feature("F-DSN-PROJECT-IO-005", hash="eeec1")
@pytest.mark.feature("F-DSN-PROJECT-IO-006", hash="288a6")
@pytest.mark.spec("F-DSN-PROJECT-IO-006-C-002")
def test_e2e_workspace_session_and_staging(
    designer_driver: DesignerAppDriver,
    designer_sandbox: Path,
) -> None:
    """Verify workspace initialization, live dirty preview staging, real UI save cleanup, and window close."""
    driver = designer_driver
    context = driver.context

    # Step 1: Verify project root and initial workspace creation
    driver.step(description="Step 1: Verify workspace initialization in project root")
    coord = driver.window.workspace_coordinator
    assert coord.workspace_manager is not None
    assert coord.staging_manager is not None
    assert (designer_sandbox / ".pac" / "workspace.json").exists()

    # Step 2: Make real UI edit on canvas and toggle guide layer in hierarchy
    driver.step(description="Step 2: Make real UI edit via canvas vertex drag and toggle walkbox guide")
    assert context.file_path is not None
    disk_before = context.file_path.read_text(encoding="utf-8")
    driver.toggle_hierarchy_visibility(item_id="walkbox:main", column="guide", checked=False)
    driver.select_walkbox()
    driver.select_vertices(indices=[0])
    driver.drag_selection(primary_index=0, delta_dx=12.0, delta_dy=0.0)
    assert driver.is_dirty()
    assert context.file_path.read_text(encoding="utf-8") == disk_before

    # Step 3: Trigger live Run Preview toolbar action and verify staged YAML path is passed
    driver.step(description="Step 3: Launch preview via live Run action and verify staged YAML handoff")
    _program, args = driver.launch_preview_mocked()
    staged_file = designer_sandbox / ".pac" / "staging" / f"{context.scene.id}.staged.yaml"
    assert staged_file.exists()
    assert str(staged_file) in args

    # Step 4: Trigger live File -> Save Scene action and verify automatic staging cleanup
    driver.step(description="Step 4: Trigger live File -> Save Scene and verify automatic staging cleanup")
    driver.save_scene()
    assert not driver.is_dirty()
    assert not staged_file.exists()

    # Step 5: Close window cleanly via closeEvent and verify per-scene settings persisted
    driver.step(description="Step 5: Close MainWindow cleanly and verify .pac/scenes/<id>.json persisted")
    driver.close_window()
    assert (designer_sandbox / ".pac" / "scenes" / f"{context.scene.id}.json").exists()


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-006")
@pytest.mark.usecase("UC-DSN-008")
@pytest.mark.feature("F-DSN-PROJECT-IO-007", hash="4aa76")
@pytest.mark.feature("F-DSN-PROJECT-IO-008", hash="aa163")
@pytest.mark.feature("F-DSN-SHELL-005", hash="7304e")
@pytest.mark.constraint("F-DSN-PROJECT-IO-007-C-001", hash="5f22c")
@pytest.mark.constraint("F-DSN-PROJECT-IO-007-C-002", hash="af641")
@pytest.mark.constraint("F-DSN-PROJECT-IO-007-C-003", hash="b8c85")
@pytest.mark.constraint("F-DSN-PROJECT-IO-007-C-004", hash="69c55")
@pytest.mark.constraint("F-DSN-PROJECT-IO-008-C-001", hash="3b0e5")
@pytest.mark.constraint("F-DSN-PROJECT-IO-008-C-002", hash="89999")
@pytest.mark.constraint("F-DSN-PROJECT-IO-008-C-003", hash="95765")
@pytest.mark.constraint("F-DSN-PROJECT-IO-008-C-004", hash="6b014")
@pytest.mark.constraint("F-DSN-PROJECT-IO-008-C-005", hash="b4d7c")
@pytest.mark.constraint("F-DSN-SHELL-005-C-001", hash="d12f5")
@pytest.mark.constraint("F-DSN-SHELL-005-C-002", hash="924c6")
@pytest.mark.constraint("F-DSN-SHELL-005-C-003", hash="a4f61")
def test_e2e_new_scene_initialization_first_save_and_exit_guard(
    designer_driver: DesignerAppDriver,
    designer_sandbox: Path,
) -> None:
    """Verify New Scene creation via shell action, pre-filled first save, and unsaved-changes exit guard."""
    from unittest.mock import patch

    from PySide6.QtGui import QCloseEvent
    from PySide6.QtWidgets import QDialog, QMessageBox

    driver = designer_driver
    window = driver.window
    context = driver.context

    # Step 1: Verify New Scene action is present in File menu & toolbar and enabled for active project
    driver.step(description="Step 1: Verify New Scene action is enabled in File menu and Toolbar Zone 1")
    assert window._new_scene_action.isEnabled()

    # Step 2: Trigger New Scene action and confirm dialog with unique Scene ID
    driver.step(description="Step 2: Trigger New Scene action and initialize room_harbor in memory")
    with patch("pacdesigner.app.main_window_file_actions.NewSceneDialog") as mock_dlg_cls:
        mock_dlg = mock_dlg_cls.return_value
        mock_dlg.exec.return_value = QDialog.DialogCode.Accepted
        mock_dlg.scene_id = "room_harbor"
        mock_dlg.zone = None
        mock_dlg.background_image = None
        window._new_scene_action.trigger()

    assert context.scene.id == "room_harbor"
    assert context.file_path is None
    assert driver.is_dirty()
    assert len(context.scene.player.walkboxes) == 1
    assert context.scene.player.walkboxes[0].id == "walkbox_1"
    assert "room_harbor *" in window.windowTitle()

    # Step 3: Attempt to close window while dirty -> Cancel aborts exit
    driver.step(description="Step 3: Attempt window close while dirty and verify Cancel aborts exit")
    cancel_ev = QCloseEvent()
    with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Cancel):
        window.closeEvent(cancel_ev)
    assert not cancel_ev.isAccepted()
    assert context.scene.id == "room_harbor"

    # Step 4: Save newly initialized scene via pre-populated Save Scene As path
    driver.step(description="Step 4: Save new scene via Save Scene action and verify Scene Bundle scaffolding")
    expected_bundle = designer_sandbox / "assets" / "scenes" / "room_harbor"
    expected_path = str(expected_bundle / "scene.yaml")
    with patch("PySide6.QtWidgets.QFileDialog.getSaveFileName", return_value=(expected_path, "YAML")) as mock_save:
        driver.save_scene()
    assert mock_save.call_args.args[2] == expected_path
    assert not driver.is_dirty()
    assert (expected_bundle / "scene.yaml").is_file()
    assert (expected_bundle / "backgrounds").is_dir()
    assert (expected_bundle / "objects").is_dir()
    assert "scene.yaml" in window.windowTitle()

    # Step 5: Clean exit proceeds immediately without prompting
    driver.step(description="Step 5: Verify clean window close proceeds immediately without confirmation prompt")
    clean_ev = QCloseEvent()
    with patch.object(QMessageBox, "question") as mock_q:
        window.closeEvent(clean_ev)
    mock_q.assert_not_called()
    assert clean_ev.isAccepted()
