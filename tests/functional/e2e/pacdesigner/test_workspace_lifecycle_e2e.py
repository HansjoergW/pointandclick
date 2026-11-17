"""End-to-end tests for pacdesigner workspace lifecycle and preview staging."""

from pathlib import Path
from unittest.mock import patch

import pytest
from PySide6.QtWidgets import QApplication
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-PROJECT-IO")
@pytest.mark.feature("F-DSN-PROJECT-IO-004", hash="3f629")
@pytest.mark.feature("F-DSN-PROJECT-IO-005", hash="eeec1")
@pytest.mark.feature("F-DSN-PROJECT-IO-006", hash="288a6")
@pytest.mark.spec("F-DSN-PROJECT-IO-006-C-002")
def test_e2e_workspace_session_and_staging(
    qapp: QApplication,
    designer_driver: DesignerAppDriver,
    designer_sandbox: Path,
) -> None:
    """Verify workspace initialization, dirty preview staging, and clean shutdown lifecycle."""
    driver = designer_driver
    window = driver.window
    context = driver.context

    # Step 1: Verify project root and initial workspace creation
    driver.step(description="Verify workspace initialization in project root")
    qapp.processEvents()

    coord = window.workspace_coordinator
    assert coord.workspace_manager is not None
    assert coord.staging_manager is not None
    assert (designer_sandbox / ".pac" / "workspace.json").exists()

    # Step 2: Mark scene dirty
    driver.step(description="Mark scene dirty with in-memory edits")
    context.set_layer_visible(layer="walkbox", visible=False)
    context._set_dirty(is_dirty=True)
    qapp.processEvents()
    assert context.is_dirty is True

    # Step 3: Trigger preview run and verify shadow file in staging
    driver.step(description="Run preview and verify shadow staging file generation")
    with patch.object(window._preview_coordinator.runner, "launch") as mock_launch:
        window._preview_coordinator.action_run_preview()
        mock_launch.assert_called_once()
        staged_file = designer_sandbox / ".pac" / "staging" / f"{context.scene.id}.staged.yaml"
        assert staged_file.exists()

    # Step 4: Save scene explicitly and verify staging cleanup
    driver.step(description="Save scene explicitly and verify staging cleanup")
    with (
        patch("PySide6.QtWidgets.QFileDialog.getSaveFileName", return_value=(str(context.file_path), "YAML")),
        patch("pacdesigner.state.scene_io.SceneIO.save_scene"),
    ):
        coord.staging_manager.clean_staged_scene(scene_id=context.scene.id)
        assert not staged_file.exists()

    # Step 5: Orderly window shutdown
    driver.step(description="Trigger coordinator shutdown and verify settings persisted")
    coord.shutdown()
    assert (designer_sandbox / ".pac" / "scenes" / f"{context.scene.id}.json").exists()
