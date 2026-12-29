"""Unit tests for PreviewActionsCoordinator per-scene config persistence."""

from pathlib import Path
from typing import TYPE_CHECKING, cast
from unittest.mock import MagicMock, patch

import pytest
from PySide6.QtWidgets import QMainWindow

from pacdesigner.app.preview_actions_coordinator import PreviewActionsCoordinator
from pacdesigner.preview.models import PreviewConfigModel
from pacdesigner.state.document_context import DocumentContext
from pacdesigner.state.scene_settings_manager import SceneSettingsManager

if TYPE_CHECKING:
    from pacdesigner.app.main_window import MainWindow


@pytest.mark.spec("F-DSN-PREVIEW-RUNNER-005-C-003")
def test_preview_config_persists_per_scene(qtbot: object, tmp_path: Path) -> None:
    """Test preview configuration settings persist per scene across sessions."""
    settings_mgr = SceneSettingsManager(project_root=tmp_path)
    context = DocumentContext()
    context.scene.id = "alley_scene"
    context.set_project_root(project_root=tmp_path)

    mock_window = QMainWindow()
    qtbot.addWidget(mock_window)
    mock_window.workspace_coordinator = MagicMock()
    mock_window.workspace_coordinator.scene_settings_manager = settings_mgr
    mock_window.workspace_coordinator.staging_manager = None

    coordinator = PreviewActionsCoordinator(
        window=cast("MainWindow", mock_window),
        context=context,
    )

    expected_config = PreviewConfigModel(
        scene_id="alley_scene",
        entrance_id="door_west",
        disable_menu=False,
    )

    with patch("pacdesigner.app.preview_actions_coordinator.RunConfigurationDialog") as mock_dlg_cls:
        mock_dlg = mock_dlg_cls.return_value
        mock_dlg.exec.return_value = True
        mock_dlg.get_preview_config.return_value = expected_config
        coordinator.action_open_run_config()

    # Simulate a fresh coordinator/session loading from disk
    fresh_coordinator = PreviewActionsCoordinator(
        window=cast("MainWindow", mock_window),
        context=context,
    )
    loaded = fresh_coordinator._load_persisted_preview_config()
    assert loaded is not None
    assert loaded.scene_id == "alley_scene"
    assert loaded.entrance_id == "door_west"
    assert loaded.disable_menu is False


def test_action_run_preview_uses_scene_start_point_as_default_spawn(qtbot: object, tmp_path: Path) -> None:
    """Reproduce TASK-333: launching preview without custom spawn forwards scene start_point."""
    from pacframework.core.navigation.pixel_geometry import PixelPoint

    context = DocumentContext()
    context.scene.id = "jungle_trail"
    context.scene.player.start_point = PixelPoint(x=187, y=45)
    context.set_project_root(project_root=tmp_path)

    mock_window = QMainWindow()
    qtbot.addWidget(mock_window)
    mock_window.workspace_coordinator = MagicMock()
    mock_window.workspace_coordinator.scene_settings_manager = None
    mock_window.workspace_coordinator.staging_manager = None

    coordinator = PreviewActionsCoordinator(
        window=cast("MainWindow", mock_window),
        context=context,
    )

    with patch.object(coordinator._runner, "launch", return_value=True) as mock_launch:
        coordinator.action_run_preview()

    mock_launch.assert_called_once()
    assert mock_launch.call_args.kwargs["default_spawn"] == (187.0, 45.0)
