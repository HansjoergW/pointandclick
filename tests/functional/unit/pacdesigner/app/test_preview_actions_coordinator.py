"""Unit tests for PreviewActionsCoordinator."""

from pathlib import Path
from unittest.mock import MagicMock, patch

from pacdesigner.app.main_window import MainWindow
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
