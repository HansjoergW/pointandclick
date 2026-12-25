"""File dialog and scene IO action handlers for MainWindow."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from PySide6.QtGui import QImageReader
from PySide6.QtWidgets import QDialog, QFileDialog, QMessageBox

from pacdesigner.dialogs.new_scene_dialog import NewSceneDialog
from pacdesigner.state.project_resolver import ProjectResolver
from pacdesigner.state.scene_io import SceneIO
from pacframework.core.json.loader import load_data_file
from pacframework.core.navigation import PixelPoint, PixelPolygon
from pacframework.core.scene.models import PlayerSceneModel, SceneModel, SceneryModel, WalkboxModel

if TYPE_CHECKING:
    from pacdesigner.app.main_window import MainWindow

DEFAULT_VIRTUAL_WIDTH: int = 1920
DEFAULT_VIRTUAL_HEIGHT: int = 1080


class MainWindowFileActions:
    """Helper encapsulating file open/new/save dialog actions for MainWindow."""

    @staticmethod
    def _resolve_initial_scene_dimensions(*, project_root: Path, background_image: str | None) -> tuple[int, int]:
        """Resolve integer scene dimensions from selected background, game_config, or 1920x1080 fallback."""
        if background_image:
            bg_path = Path(background_image)
            if not bg_path.is_absolute():
                assets_candidate = project_root / "assets" / background_image
                bg_path = assets_candidate if assets_candidate.is_file() else project_root / background_image
            if bg_path.is_file():
                reader = QImageReader(str(bg_path))
                size = reader.size()
                if size.isValid() and size.width() > 0 and size.height() > 0:
                    return (int(size.width()), int(size.height()))

        for cfg_name in ("game_config.yaml", "game_config.json"):
            cfg_path = project_root / "assets" / "config" / cfg_name
            if cfg_path.is_file():
                try:
                    raw = load_data_file(path=cfg_path)
                    resolution = raw.get("resolution", {}) if isinstance(raw, dict) else {}
                    vw = int(resolution.get("virtual_width", 0))
                    vh = int(resolution.get("virtual_height", 0))
                    if vw > 0 and vh > 0:
                        return (vw, vh)
                except Exception:
                    pass

        return (DEFAULT_VIRTUAL_WIDTH, DEFAULT_VIRTUAL_HEIGHT)

    @staticmethod
    def _build_new_scene_model(
        *,
        scene_id: str,
        background_image: str | None,
        project_root: Path,
    ) -> SceneModel:
        """Build a schema-valid in-memory SceneModel with default walkbox_1 and centered player start_point."""
        width, height = MainWindowFileActions._resolve_initial_scene_dimensions(
            project_root=project_root,
            background_image=background_image,
        )
        left = max(1, round(width * 0.1))
        right = max(left + 2, round(width * 0.9))
        bottom = max(1, round(height * 0.08))
        top = max(bottom + 2, round(height * 0.45))
        start_x = (left + right) // 2
        start_y = (bottom + top) // 2

        walkbox = WalkboxModel(
            id="walkbox_1",
            polygon=PixelPolygon(
                vertices=[
                    PixelPoint(x=left, y=bottom),
                    PixelPoint(x=right, y=bottom),
                    PixelPoint(x=right, y=top),
                    PixelPoint(x=left, y=top),
                ]
            ),
        )
        return SceneModel(
            id=scene_id,
            player=PlayerSceneModel(
                start_point=PixelPoint(x=start_x, y=start_y),
                walkboxes=[walkbox],
            ),
            scenery=SceneryModel(background_image=background_image),
            hotspots=[],
        )

    @staticmethod
    def action_new_scene(*, window: MainWindow) -> None:
        """Prompt user for a new Scene ID and optional background, initializing the scene in memory."""
        project_root = window._context.project_root
        if project_root is None:
            return

        bundles = window._context.discover_scene_bundles()
        existing_stems = {b.scene_id for b in bundles}
        existing_ids: set[str] = {b.scene_id for b in bundles}
        for bundle in bundles:
            try:
                loaded = SceneIO.load_scene(path=bundle.scene_file)
                existing_ids.add(loaded.id)
            except Exception:
                continue

        dialog = NewSceneDialog(
            existing_scene_ids=existing_ids,
            existing_file_stems=existing_stems,
            existing_zones=ProjectResolver.list_zones(project_root=project_root),
            context=window._context,
            parent=window,
        )
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        if not window._workspace_coordinator.prepare_scene_switch():
            return

        new_scene = MainWindowFileActions._build_new_scene_model(
            scene_id=dialog.scene_id,
            background_image=dialog.background_image,
            project_root=project_root,
        )
        window._preview_coordinator.action_stop_preview()
        window._context.create_new_scene(scene=new_scene, zone=dialog.zone)

    @staticmethod
    def action_open_project(*, window: MainWindow) -> None:
        """Prompt user to select a game project directory after guarding unsaved changes."""
        if not window._workspace_coordinator.prepare_scene_switch():
            return
        dir_path = QFileDialog.getExistingDirectory(
            window,
            "Select Game Project Root",
            str(window._context.project_root) if window._context.project_root else "",
        )
        if dir_path:
            window._preview_coordinator.action_stop_preview()
            staging_mgr = window._workspace_coordinator.staging_manager
            if staging_mgr is not None:
                staging_mgr.clean_all()
            window._context.set_project_root(project_root=dir_path)
            window._workspace_coordinator.restore_workspace_state()

    @staticmethod
    def action_open_scene(*, window: MainWindow) -> None:
        """Prompt user with file dialog to open scene YAML/JSON."""
        if not window._workspace_coordinator.prepare_scene_switch():
            return
        start_dir = ""
        if window._context.project_root:
            scenes_dir = window._context.project_root / "assets" / "scenes"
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
    def action_save_scene(*, window: MainWindow) -> bool:
        """Save active scene back to file.

        Returns:
            True if saved successfully, False if cancelled or failed.
        """
        if not window._context.file_path:
            return MainWindowFileActions.action_save_as_scene(window=window)
        try:
            window._workspace_coordinator.suppress_next_disk_change()
            window._context.save()
            return True
        except Exception as exc:
            QMessageBox.critical(window, "Error Saving Scene", f"Failed to save scene:\n{exc}")
            return False

    @staticmethod
    def action_save_as_scene(*, window: MainWindow) -> bool:
        """Prompt user to choose destination path and save scene.

        Returns:
            True if saved successfully, False if cancelled or failed.
        """
        default_path = ""
        if window._context.file_path is not None:
            default_path = str(window._context.file_path)
        elif window._context.project_root is not None:
            scene_id = window._context.scene.id or "new_scene"
            zone = window._context.pending_zone
            base_scenes = window._context.project_root / "assets" / "scenes"
            bundle_dir = base_scenes / zone / scene_id if zone else base_scenes / scene_id
            default_path = str(bundle_dir / "scene.yaml")

        file_path, _ = QFileDialog.getSaveFileName(
            window,
            "Save Scene As",
            default_path,
            "Scene YAML (*.yaml);;All Files (*)",
        )
        if not file_path:
            return False
        try:
            target = Path(file_path).resolve()
            target.parent.mkdir(parents=True, exist_ok=True)
            (target.parent / "backgrounds").mkdir(exist_ok=True)
            (target.parent / "objects").mkdir(exist_ok=True)
            window._workspace_coordinator.suppress_next_disk_change()
            window._context.save(path=target)
            return True
        except Exception as exc:
            QMessageBox.critical(window, "Error Saving Scene", f"Failed to save scene:\n{exc}")
            return False
