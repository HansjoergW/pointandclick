"""Unit tests for PreviewActionsCoordinator."""

from pathlib import Path
from unittest.mock import MagicMock, patch

from pacdesigner.app.main_window import MainWindow
from pacdesigner.app.preview_actions_coordinator import PreviewActionsCoordinator
from pacdesigner.state.document_context import DocumentContext
from pacdesigner.state.scene_io import SceneIO


def test_preview_actions_coordinator_setup(qtbot, tmp_path: Path) -> None:
    """Test coordinator creates actions and attaches to menu/toolbar."""
    scene = SceneIO.create_empty_scene(scene_id="scene_test")
    ctx = DocumentContext(scene=scene)
    ctx.set_project_root(project_root=tmp_path)

    window = MainWindow(context=ctx)
    qtbot.addWidget(window)

    coord = window._preview_coordinator
    assert isinstance(coord, PreviewActionsCoordinator)
    assert coord._run_action.isEnabled()
    assert not coord._stop_action.isEnabled()


@patch("pacdesigner.preview.subprocess_runner.SubprocessPreviewRunner.launch")
def test_preview_actions_coordinator_run(mock_launch: MagicMock, qtbot, tmp_path: Path) -> None:
    """Test triggering run preview calls runner.launch."""
    scene = SceneIO.create_empty_scene(scene_id="scene_test")
    ctx = DocumentContext(scene=scene)
    ctx.set_project_root(project_root=tmp_path)

    window = MainWindow(context=ctx)
    qtbot.addWidget(window)

    window._preview_coordinator.action_run_preview()
    mock_launch.assert_called_once()


def test_preview_actions_coordinator_no_project_root(qtbot) -> None:
    """Test action_run_preview without project root shows warning and aborts."""
    scene = SceneIO.create_empty_scene(scene_id="scene_test")
    ctx = DocumentContext(scene=scene)
    window = MainWindow(context=ctx)
    qtbot.addWidget(window)

    with patch("PySide6.QtWidgets.QMessageBox.warning") as mock_warn:
        window._preview_coordinator.action_run_preview()
        mock_warn.assert_called_once()


def test_preview_actions_coordinator_stop(qtbot, tmp_path: Path) -> None:
    """Test action_stop_preview delegates to runner.stop."""
    scene = SceneIO.create_empty_scene(scene_id="scene_test")
    ctx = DocumentContext(scene=scene)
    ctx.set_project_root(project_root=tmp_path)
    window = MainWindow(context=ctx)
    qtbot.addWidget(window)

    with patch.object(window._preview_coordinator._runner, "stop") as mock_stop:
        window._preview_coordinator.action_stop_preview()
        mock_stop.assert_called_once()


def test_preview_actions_coordinator_signals_and_run_config(qtbot, tmp_path: Path) -> None:
    """Test coordinator updates UI on runner signals and opens run config dialog."""
    scene = SceneIO.create_empty_scene(scene_id="scene_test")
    ctx = DocumentContext(scene=scene)
    ctx.set_project_root(project_root=tmp_path)
    window = MainWindow(context=ctx)
    qtbot.addWidget(window)

    coord = window._preview_coordinator
    coord._on_preview_started()
    assert not coord._run_action.isEnabled()
    assert coord._stop_action.isEnabled()

    coord._on_preview_finished(exit_code=0)
    assert coord._run_action.isEnabled()
    assert not coord._stop_action.isEnabled()

    with patch("PySide6.QtWidgets.QMessageBox.critical") as mock_crit:
        coord._on_preview_error(error_message="Subprocess crashed")
        mock_crit.assert_called_once()

    with patch("pacdesigner.app.preview_actions_coordinator.RunConfigurationDialog.exec", return_value=1):
        coord.action_open_run_config()
        assert coord._preview_config is not None
