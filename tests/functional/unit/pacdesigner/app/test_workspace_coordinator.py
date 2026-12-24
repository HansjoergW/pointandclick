"""Unit tests for WorkspaceCoordinator."""

import base64
from pathlib import Path
from unittest.mock import patch

import pytest
from PySide6.QtWidgets import QMessageBox

from pacdesigner.app.main_window import MainWindow
from pacdesigner.app.workspace_coordinator import WorkspaceCoordinator
from pacdesigner.state.document_context import DocumentContext


@pytest.fixture
def mock_window(qtbot, tmp_path: Path) -> MainWindow:
    """Create a MainWindow instance attached to a dummy context."""
    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)
    window = MainWindow(context=context)
    qtbot.addWidget(window, before_close_func=lambda w: w._context._set_dirty(is_dirty=False))
    return window


@pytest.mark.spec(
    "F-DSN-PROJECT-IO-004-C-004",
    "F-DSN-PROJECT-IO-005-C-002",
    "F-DSN-PROJECT-IO-006-C-005",
    "F-DSN-PROJECT-IO-006-C-006",
)
def test_workspace_coordinator_initialization(mock_window: MainWindow, tmp_path: Path) -> None:
    """Test coordinator creates managers when project root is present."""
    coord: WorkspaceCoordinator = mock_window.workspace_coordinator
    assert isinstance(coord, WorkspaceCoordinator)
    assert coord.workspace_manager is not None
    assert coord.scene_settings_manager is not None
    assert coord.staging_manager is not None
    assert coord.disk_watcher is not None


def test_on_project_root_changed_none(mock_window: MainWindow) -> None:
    """Test handling project root set to None."""
    coord = mock_window.workspace_coordinator
    coord._on_project_root_changed(project_root=None)
    assert coord.workspace_manager is None
    assert coord.scene_settings_manager is None
    assert coord.staging_manager is None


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


def test_prepare_scene_switch_dirty_discard(mock_window: MainWindow) -> None:
    """Test prepare_scene_switch discards and proceeds when user selects Discard."""
    coord = mock_window.workspace_coordinator
    mock_window._context._set_dirty(is_dirty=True)

    with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Discard):
        can_proceed = coord.prepare_scene_switch()
        assert can_proceed is True


@pytest.mark.spec("F-DSN-PROJECT-IO-004", "F-DSN-PROJECT-IO-004-C-003")
def test_restore_workspace_state(mock_window: MainWindow, tmp_path: Path) -> None:
    """Test restoring window geometry and auto-opening last scene."""
    coord = mock_window.workspace_coordinator
    assert coord.workspace_manager is not None

    scene_file = tmp_path / "last_scene.yaml"
    scene_file.write_text("id: last_scene\n", encoding="utf-8")

    geom_b64 = base64.b64encode(bytes(mock_window.saveGeometry().data())).decode("ascii")
    coord.workspace_manager.config.window.geometry_b64 = geom_b64
    coord.workspace_manager.config.window.is_maximized = True
    coord.workspace_manager.config.last_opened_scene = str(scene_file)

    with patch.object(mock_window._context, "load_scene") as mock_load:
        coord.restore_workspace_state()
        mock_load.assert_called_once_with(path=scene_file)

    # Test when last opened scene does not exist
    coord.workspace_manager.config.last_opened_scene = str(tmp_path / "non_existent.yaml")
    coord.restore_workspace_state()


@pytest.mark.spec("F-DSN-PROJECT-IO-005", "F-DSN-PROJECT-IO-005-C-004", "F-DSN-PROJECT-IO-005-C-005")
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


def test_on_external_file_modified(mock_window: MainWindow, tmp_path: Path) -> None:
    """Test handling of external file modification signal."""
    coord = mock_window.workspace_coordinator
    scene_file = tmp_path / "scene.yaml"
    scene_file.write_text("id: scene\n", encoding="utf-8")
    mock_window._context._file_path = scene_file

    with (
        patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Yes),
        patch.object(mock_window._context, "load_scene") as mock_load,
    ):
        coord._on_external_file_modified(path=str(scene_file))
        mock_load.assert_called_once_with(path=str(scene_file))


@pytest.mark.spec("F-DSN-PROJECT-IO-006", "F-DSN-PROJECT-IO-006-C-008")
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


def test_lpc_spritesheets_dir_persistence(mock_window: MainWindow, tmp_path: Path) -> None:
    """Test default and persisted LPC spritesheets directory in WorkspaceCoordinator."""
    from pacdesigner.state.workspace_models import WorkspaceConfigModel

    coord = mock_window.workspace_coordinator
    assert coord.get_lpc_spritesheets_dir() == Path(WorkspaceConfigModel().lpc_spritesheets_dir)

    custom_dir = tmp_path / "custom_lpc"
    coord.set_lpc_spritesheets_dir(path=custom_dir)
    assert coord.get_lpc_spritesheets_dir() == custom_dir
    assert coord.workspace_manager is not None
    assert coord.workspace_manager.config.lpc_spritesheets_dir == str(custom_dir)


def test_scene_settings_persist_and_restore_parallax_camera_offset(mock_window: MainWindow) -> None:
    """Persist and restore parallax camera_x alongside pan_offset and zoom on a wide scene."""
    from PySide6.QtCore import QPointF

    from pacframework.core.navigation.geometry import Dimension, Point
    from pacframework.core.scene.models import WorldBoundsModel

    coord = mock_window.workspace_coordinator
    mock_window._context.scene.scenery.world_bounds = WorldBoundsModel(width=1500, height=360)
    mock_window._game_pane.set_viewport_size(size=Dimension(width=640, height=360))
    mock_window.canvas_view.resize(493, 724)
    mock_window.canvas_view.refresh_parallax_scrollbars()

    mock_window.canvas_view.set_viewport_state(zoom=1.92, pan_offset=QPointF(0.0, 254.9))
    mock_window.canvas_view._h_scrollbar.setValue(700)
    saved_pan = QPointF(mock_window.canvas_view.pan_offset)

    coord.persist_current_scene_settings()

    # Simulate reload where viewport and scrollbars reset to defaults
    mock_window.canvas_view.set_viewport_state(zoom=1.0, pan_offset=QPointF(0.0, 0.0))
    mock_window.canvas_view._h_scrollbar.setValue(0)

    coord.restore_current_scene_settings()

    assert mock_window.canvas_view.camera_offset == Point(x=700.0, y=0.0)
    assert mock_window.canvas_view.pan_offset == saved_pan
    assert mock_window.canvas_view.is_game_pane_in_view() is True


def test_restore_stale_scene_settings_without_camera_offset_falls_back_to_zoom_to_fit(
    mock_window: MainWindow,
) -> None:
    """Pre-fix scene settings with out-of-view pan_offset and camera_x=0 recover via zoom_to_fit."""
    from pacdesigner.state.workspace_models import CameraConfigModel
    from pacframework.core.navigation.geometry import Dimension
    from pacframework.core.scene.models import WorldBoundsModel

    coord = mock_window.workspace_coordinator
    assert coord.scene_settings_manager is not None
    mock_window._context.scene.scenery.world_bounds = WorldBoundsModel(width=1500, height=360)
    mock_window._game_pane.set_viewport_size(size=Dimension(width=640, height=360))
    mock_window.canvas_view.resize(493, 724)
    mock_window.canvas_view.refresh_parallax_scrollbars()

    # Write a legacy/stale config matching the reported room_wild_west.json state (no camera_x)
    stale_cam = CameraConfigModel(center_x=-1580.84, center_y=254.9, zoom=1.92)
    coord.scene_settings_manager.update_and_save(
        scene_id=mock_window._context.scene.id,
        camera=stale_cam,
    )

    coord.restore_current_scene_settings()

    assert mock_window.canvas_view.is_game_pane_in_view() is True


@pytest.mark.spec("F-DSN-PROJECT-IO-008-C-003", "F-DSN-PROJECT-IO-008-C-004", "F-DSN-PROJECT-IO-008-C-005")
def test_prepare_scene_switch_aborts_when_save_cancelled_and_handles_clean(mock_window: MainWindow) -> None:
    """Verify prepare_scene_switch aborts if Save is cancelled/fails and passes immediately when clean."""
    coord = mock_window.workspace_coordinator

    # Clean scene proceeds without prompting
    mock_window._context._set_dirty(is_dirty=False)
    with patch.object(QMessageBox, "question") as mock_q:
        assert coord.prepare_scene_switch() is True
        mock_q.assert_not_called()

    # Dirty scene + Save chosen + Save-As cancelled -> must abort (return False)
    mock_window._context._set_dirty(is_dirty=True)
    with (
        patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Save),
        patch.object(mock_window, "action_save_scene", return_value=False),
    ):
        assert coord.prepare_scene_switch() is False

    # Dirty scene + Save chosen + Save succeeds -> proceeds (return True)
    with (
        patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Save),
        patch.object(mock_window, "action_save_scene", return_value=True),
    ):
        assert coord.prepare_scene_switch() is True

    # Dirty scene + Discard -> proceeds (return True)
    with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Discard):
        assert coord.prepare_scene_switch() is True

    # Dirty scene + Cancel -> aborts (return False)
    with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Cancel):
        assert coord.prepare_scene_switch() is False
