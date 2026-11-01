"""Unit tests for WorkspaceCoordinator."""

from pathlib import Path
from unittest.mock import patch

import pytest
from PySide6.QtWidgets import QMessageBox

from pacdesigner.app.main_window import MainWindow
from pacdesigner.state.document_context import DocumentContext


@pytest.fixture
def mock_window(qtbot, tmp_path: Path) -> MainWindow:
    """Create a MainWindow instance attached to a dummy context."""
    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)
    window = MainWindow(context=context)
    qtbot.addWidget(window)
    return window


def test_workspace_coordinator_initialization(mock_window: MainWindow, tmp_path: Path) -> None:
    """Test coordinator creates managers when project root is present."""
    coord = mock_window.workspace_coordinator
    assert coord.workspace_manager is not None
    assert coord.scene_settings_manager is not None
    assert coord.staging_manager is not None
    assert coord.disk_watcher is not None


def test_prepare_scene_switch_clean(mock_window: MainWindow) -> None:
    """Test prepare_scene_switch proceeds immediately when document is clean."""
    coord = mock_window.workspace_coordinator
    assert not mock_window._context.is_dirty
    assert coord.prepare_scene_switch() is True


def test_prepare_scene_switch_dirty_cancel(mock_window: MainWindow) -> None:
    """Test prepare_scene_switch cancels when user selects Cancel in dialog."""
    coord = mock_window.workspace_coordinator
    mock_window._context._set_dirty(is_dirty=True)

    with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Cancel):
        can_proceed = coord.prepare_scene_switch()
        assert can_proceed is False


def test_prepare_scene_switch_dirty_save(mock_window: MainWindow) -> None:
    """Test prepare_scene_switch saves scene when user selects Save."""
    coord = mock_window.workspace_coordinator
    mock_window._context._set_dirty(is_dirty=True)

    with (
        patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Save),
        patch.object(mock_window, "action_save_scene") as mock_save,
    ):
        can_proceed = coord.prepare_scene_switch()
        assert can_proceed is True
        mock_save.assert_called_once()


def test_scene_settings_persist_and_restore(mock_window: MainWindow) -> None:
    """Test saving and restoring scene camera and guides."""
    coord = mock_window.workspace_coordinator
    mock_window._context.set_layer_visible(layer="walkbox", visible=False)

    coord.persist_current_scene_settings()

    # Reset layer to True, then restore
    mock_window._context.set_layer_visible(layer="walkbox", visible=True)
    assert mock_window._context.get_layer_visible(layer="walkbox") is True

    coord.restore_current_scene_settings()
    assert mock_window._context.get_layer_visible(layer="walkbox") is False


def test_shutdown_lifecycle(mock_window: MainWindow) -> None:
    """Test coordinator shutdown cleans staging and persists workspace."""
    coord = mock_window.workspace_coordinator
    staging_mgr = coord.staging_manager
    assert staging_mgr is not None

    staging_mgr.stage_scene(scene=mock_window._context.scene)
    assert len(list(staging_mgr.staging_dir.iterdir())) > 0

    coord.shutdown()
    assert len(list(staging_mgr.staging_dir.iterdir())) == 0
    assert coord.workspace_manager is not None
    assert coord.workspace_manager.workspace_file.exists()
