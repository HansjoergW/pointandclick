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
        """Saving as a new path pre-fills Scene Bundle path and scaffolds backgrounds/ and objects/."""
        mock_window = MagicMock()
        mock_window._context.file_path = None
        mock_window._context.project_root = tmp_path
        mock_window._context.scene.id = "room_new"
        mock_window._context.pending_zone = "town"
        bundle_dir = tmp_path / "assets" / "scenes" / "town" / "room_new"
        target_path = str(bundle_dir / "scene.yaml")

        with patch("PySide6.QtWidgets.QFileDialog.getSaveFileName", return_value=(target_path, "YAML")) as mock_dlg:
            saved = MainWindowFileActions.action_save_as_scene(window=mock_window)

        assert saved is True
        assert (bundle_dir / "backgrounds").is_dir()
        assert (bundle_dir / "objects").is_dir()
        assert mock_dlg.call_args.args[2] == target_path
        mock_window._workspace_coordinator.suppress_next_disk_change.assert_called_once()
        mock_window._context.save.assert_called_once_with(path=Path(target_path).resolve())

    def test_action_save_as_scene_returns_false_when_cancelled(self, tmp_path: Path) -> None:
        """Cancelling Save Scene As returns False without calling context.save."""
        mock_window = MagicMock()
        mock_window._context.project_root = tmp_path
        mock_window._context.scene.id = "room_new"
        mock_window._context.pending_zone = None

        with patch("PySide6.QtWidgets.QFileDialog.getSaveFileName", return_value=("", "")):
            saved = MainWindowFileActions.action_save_as_scene(window=mock_window)

        assert saved is False
        mock_window._context.save.assert_not_called()

    def test_action_new_scene_creates_default_model_and_stops_preview(self, tmp_path: Path) -> None:
        """Confirming NewSceneDialog stops preview and initializes a valid in-memory SceneModel with Zone."""
        from PySide6.QtWidgets import QDialog

        mock_window = MagicMock()
        mock_window._context.project_root = tmp_path
        mock_window._context.discover_scene_bundles.return_value = []
        mock_window._workspace_coordinator.prepare_scene_switch.return_value = True

        with patch("pacdesigner.app.main_window_file_actions.NewSceneDialog") as mock_dlg_cls:
            mock_dlg = mock_dlg_cls.return_value
            mock_dlg.exec.return_value = QDialog.DialogCode.Accepted
            mock_dlg.scene_id = "room_cellar"
            mock_dlg.zone = "noir"
            mock_dlg.background_image = None

            MainWindowFileActions.action_new_scene(window=mock_window)

        mock_window._preview_coordinator.action_stop_preview.assert_called_once()
        mock_window._context.create_new_scene.assert_called_once()
        created = mock_window._context.create_new_scene.call_args.kwargs["scene"]
        assert mock_window._context.create_new_scene.call_args.kwargs["zone"] == "noir"
        assert created.id == "room_cellar"
        assert len(created.player.walkboxes) == 1
        assert created.player.walkboxes[0].id == "walkbox_1"
        assert created.player.start_point is not None
        assert created.hotspots == []

    def test_action_open_project_respects_unsaved_changes_guard(self, tmp_path: Path) -> None:
        """Cancelling unsaved-changes guard aborts Open Project; confirming stops preview and cleans staging."""
        mock_window = MagicMock()
        mock_window._workspace_coordinator.prepare_scene_switch.return_value = False

        with patch("PySide6.QtWidgets.QFileDialog.getExistingDirectory") as mock_dir:
            MainWindowFileActions.action_open_project(window=mock_window)

        mock_dir.assert_not_called()

        mock_window._workspace_coordinator.prepare_scene_switch.return_value = True
        with patch("PySide6.QtWidgets.QFileDialog.getExistingDirectory", return_value=str(tmp_path)):
            MainWindowFileActions.action_open_project(window=mock_window)

        mock_window._preview_coordinator.action_stop_preview.assert_called_once()
        mock_window._workspace_coordinator.staging_manager.clean_all.assert_called_once()
        mock_window._context.set_project_root.assert_called_once_with(project_root=str(tmp_path))
