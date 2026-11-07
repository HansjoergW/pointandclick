"""Unit tests for MainWindowFileActions."""

from unittest.mock import MagicMock, patch

from pacdesigner.app.main_window_file_actions import MainWindowFileActions


def test_main_window_file_actions_open_project() -> None:
    """Verify action_open_project invokes QFileDialog and updates context."""
    window = MagicMock()
    window._workspace_coordinator.prepare_scene_switch.return_value = True
    window._context.project_root = None

    with patch(
        "pacdesigner.app.main_window_file_actions.QFileDialog.getExistingDirectory", return_value="/new/project"
    ):
        MainWindowFileActions.action_open_project(window=window)

    window._context.set_project_root.assert_called_once_with(project_root="/new/project")
    window._workspace_coordinator.restore_workspace_state.assert_called_once()


def test_main_window_file_actions_open_scene() -> None:
    """Verify action_open_scene loads selected scene file."""
    window = MagicMock()
    window._workspace_coordinator.prepare_scene_switch.return_value = True
    window._context.project_root = None

    with patch(
        "pacdesigner.app.main_window_file_actions.QFileDialog.getOpenFileName", return_value=("/path/scene.yaml", "")
    ):
        MainWindowFileActions.action_open_scene(window=window)

    window._context.load_scene.assert_called_once_with(path="/path/scene.yaml")


def test_main_window_file_actions_save_scene() -> None:
    """Verify action_save_scene delegates to save or save_as."""
    window = MagicMock()
    window._context.file_path = None
    with patch(
        "pacdesigner.app.main_window_file_actions.QFileDialog.getSaveFileName", return_value=("/saved/scene.yaml", "")
    ):
        MainWindowFileActions.action_save_scene(window=window)
    window._context.save.assert_called_once_with(path="/saved/scene.yaml")


def test_main_window_file_actions_save_scene_with_existing_path() -> None:
    """Verify action_save_scene calls context.save() directly when path exists."""
    window = MagicMock()
    window._context.file_path = "/existing/scene.yaml"
    MainWindowFileActions.action_save_scene(window=window)
    window._context.save.assert_called_once_with()


def test_main_window_file_actions_open_scene_error() -> None:
    """Verify action_open_scene catches exceptions and displays error."""
    window = MagicMock()
    window._workspace_coordinator.prepare_scene_switch.return_value = True
    window._context.project_root = None
    window._context.load_scene.side_effect = RuntimeError("Invalid Scene")

    with (
        patch(
            "pacdesigner.app.main_window_file_actions.QFileDialog.getOpenFileName",
            return_value=("/path/scene.yaml", ""),
        ),
        patch("pacdesigner.app.main_window_file_actions.QMessageBox.critical") as mock_crit,
    ):
        MainWindowFileActions.action_open_scene(window=window)
        mock_crit.assert_called_once()
