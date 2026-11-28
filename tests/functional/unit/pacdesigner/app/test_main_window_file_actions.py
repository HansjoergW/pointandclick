"""Unit tests for MainWindowFileActions disk-watcher suppression on save."""

from pathlib import Path
from unittest.mock import MagicMock, patch

from pacdesigner.app.main_window_file_actions import MainWindowFileActions


class TestMainWindowFileActions:
    """Tests for MainWindowFileActions save suppression behavior."""

    def test_action_save_scene_suppresses_disk_watcher(self, tmp_path: Path) -> None:
        """Saving an active scene suppresses the next disk watcher notification."""
        mock_window = MagicMock()
        mock_window._context.file_path = tmp_path / "room_test.yaml"

        MainWindowFileActions.action_save_scene(window=mock_window)

        mock_window._workspace_coordinator.suppress_next_disk_change.assert_called_once()
        mock_window._context.save.assert_called_once()

    def test_action_save_as_scene_suppresses_disk_watcher(self, tmp_path: Path) -> None:
        """Saving as a new path suppresses the next disk watcher notification."""
        mock_window = MagicMock()
        target_path = str(tmp_path / "room_new.yaml")

        with patch("PySide6.QtWidgets.QFileDialog.getSaveFileName", return_value=(target_path, "YAML")):
            MainWindowFileActions.action_save_as_scene(window=mock_window)

        mock_window._workspace_coordinator.suppress_next_disk_change.assert_called_once()
        mock_window._context.save.assert_called_once_with(path=target_path)
