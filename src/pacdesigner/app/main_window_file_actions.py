"""File dialog and scene IO action handlers for MainWindow."""

from __future__ import annotations

from typing import TYPE_CHECKING

from PySide6.QtWidgets import QFileDialog, QMessageBox

if TYPE_CHECKING:
    from pacdesigner.app.main_window import MainWindow


class MainWindowFileActions:
    """Helper encapsulating file open/save dialog actions for MainWindow."""

    @staticmethod
    def action_open_project(*, window: MainWindow) -> None:
        """Prompt user to select a game project directory."""
        dir_path = QFileDialog.getExistingDirectory(
            window,
            "Select Game Project Root",
            str(window._context.project_root) if window._context.project_root else "",
        )
        if dir_path:
            window._context.set_project_root(project_root=dir_path)
            window._workspace_coordinator.restore_workspace_state()

    @staticmethod
    def action_open_scene(*, window: MainWindow) -> None:
        """Prompt user with file dialog to open scene YAML/JSON."""
        if not window._workspace_coordinator.prepare_scene_switch():
            return
        start_dir = ""
        if window._context.project_root:
            scenes_dir = window._context.project_root / "assets" / "data" / "scenes"
            start_dir = str(scenes_dir if scenes_dir.exists() else window._context.project_root)

        file_path, _ = QFileDialog.getOpenFileName(
            window,
            "Open Scene",
            start_dir,
            "Scene Definitions (*.yaml *.json);;All Files (*)",
        )
        if file_path:
            window._preview_coordinator.action_stop_preview()
            try:
                window._context.load_scene(path=file_path)
            except Exception as exc:
                QMessageBox.critical(window, "Error Loading Scene", f"Failed to load scene:\n{exc}")

    @staticmethod
    def action_save_scene(*, window: MainWindow) -> None:
        """Save active scene back to file."""
        if not window._context.file_path:
            MainWindowFileActions.action_save_as_scene(window=window)
            return
        try:
            window._workspace_coordinator.suppress_next_disk_change()
            window._context.save()
        except Exception as exc:
            QMessageBox.critical(window, "Error Saving Scene", f"Failed to save scene:\n{exc}")

    @staticmethod
    def action_save_as_scene(*, window: MainWindow) -> None:
        """Prompt user to choose destination path and save scene."""
        file_path, _ = QFileDialog.getSaveFileName(
            window,
            "Save Scene As",
            "",
            "Scene YAML (*.yaml);;All Files (*)",
        )
        if file_path:
            try:
                window._workspace_coordinator.suppress_next_disk_change()
                window._context.save(path=file_path)
            except Exception as exc:
                QMessageBox.critical(window, "Error Saving Scene", f"Failed to save scene:\n{exc}")
