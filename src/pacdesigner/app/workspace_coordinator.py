"""Coordinator managing workspace persistence, scene configuration, and preview lifecycle."""

import base64
import logging
from pathlib import Path
from typing import TYPE_CHECKING

from PySide6.QtCore import QByteArray, QObject, QPointF
from PySide6.QtWidgets import QMessageBox

from pacdesigner.state.disk_watcher import DiskChangeWatcher
from pacdesigner.state.document_context import DocumentContext
from pacdesigner.state.scene_settings_manager import SceneSettingsManager
from pacdesigner.state.staging_manager import StagingManager
from pacdesigner.state.workspace_manager import WorkspaceManager
from pacdesigner.state.workspace_models import (
    CameraConfigModel,
    GuidesConfigModel,
    PaneVisibilityModel,
    WindowStateModel,
)
from pacframework.core.navigation.geometry import Point

if TYPE_CHECKING:
    from pacdesigner.app.main_window import MainWindow

logger = logging.getLogger(__name__)


class WorkspaceCoordinator(QObject):
    """Coordinates .pac workspace state, scene settings auto-save/restore, and preview staging."""

    def __init__(
        self,
        *,
        window: "MainWindow",
        context: DocumentContext,
        parent: QObject | None = None,
    ) -> None:
        """Initialize workspace coordinator."""
        super().__init__(parent)
        self._window: MainWindow = window
        self._context: DocumentContext = context

        self._workspace_manager: WorkspaceManager | None = None
        self._scene_settings_manager: SceneSettingsManager | None = None
        self._staging_manager: StagingManager | None = None

        self._disk_watcher: DiskChangeWatcher = DiskChangeWatcher(parent=self)
        self._disk_watcher.file_modified.connect(lambda p: self._on_external_file_modified(path=p))

        self._context.project_root_changed.connect(lambda r: self._on_project_root_changed(project_root=r))
        self._context.scene_loaded.connect(self._on_scene_loaded)
        self._context.scene_saved.connect(self._on_scene_saved)

        # Initialize immediately if project root is already set on context
        if self._context.project_root:
            self._on_project_root_changed(project_root=self._context.project_root)

    @property
    def workspace_manager(self) -> WorkspaceManager | None:
        """Return active WorkspaceManager, if project root is set."""
        return self._workspace_manager

    @property
    def scene_settings_manager(self) -> SceneSettingsManager | None:
        """Return active SceneSettingsManager, if project root is set."""
        return self._scene_settings_manager

    @property
    def staging_manager(self) -> StagingManager | None:
        """Return active StagingManager, if project root is set."""
        return self._staging_manager

    @property
    def disk_watcher(self) -> DiskChangeWatcher:
        """Return the active DiskChangeWatcher."""
        return self._disk_watcher

    def _on_project_root_changed(self, *, project_root: Path | None) -> None:
        """Re-initialize managers when project root changes."""
        if project_root is None:
            self._workspace_manager = None
            self._scene_settings_manager = None
            self._staging_manager = None
            return

        self._workspace_manager = WorkspaceManager(project_root=project_root)
        self._workspace_manager.load_config()
        self._workspace_manager.save_config()
        self._scene_settings_manager = SceneSettingsManager(project_root=project_root)
        self._staging_manager = StagingManager(project_root=project_root)

    def restore_workspace_state(self) -> None:
        """Restore window geometry, maximized state, and pane visibility from workspace."""
        if self._workspace_manager is None:
            return
        cfg = self._workspace_manager.config

        # Restore window geometry
        if cfg.window.geometry_b64:
            try:
                geom_bytes = base64.b64decode(cfg.window.geometry_b64.encode("ascii"))
                self._window.restoreGeometry(QByteArray(geom_bytes))
            except Exception:
                logger.exception("Failed to restore window geometry from workspace")

        if cfg.window.is_maximized:
            self._window.showMaximized()

        # Restore panes
        self._context.set_pane_visible(pane="game", visible=cfg.panes.game_pane_visible)
        self._context.set_pane_visible(pane="guide", visible=cfg.panes.guide_pane_visible)
        self._context.set_pane_visible(pane="edit", visible=cfg.panes.edit_pane_visible)
        self._window.tree_view.setVisible(cfg.panes.hierarchy_visible)
        self._window.inspector_panel.setVisible(cfg.panes.inspector_visible)

        # Attempt to auto-open last scene if recorded
        if cfg.last_opened_scene:
            scene_path = Path(cfg.last_opened_scene)
            if not scene_path.is_absolute() and self._context.project_root:
                scene_path = self._context.project_root / scene_path

            if scene_path.exists():
                try:
                    self._context.load_scene(path=scene_path)
                except Exception:
                    logger.exception("Failed to auto-load last scene %s", scene_path)
            else:
                logger.warning("Last opened scene does not exist: %s", scene_path)
                self._window.statusBar().showMessage(
                    f"Warning: Last opened scene '{scene_path.name}' not found.",
                    6000,
                )

    def save_workspace_state(self) -> None:
        """Save window geometry, maximized state, and panes into workspace config."""
        if self._workspace_manager is None:
            return

        geom_b64 = base64.b64encode(bytes(self._window.saveGeometry().data())).decode("ascii")
        window_state = WindowStateModel(
            is_maximized=self._window.isMaximized(),
            geometry_b64=geom_b64,
            splitter_sizes=[250, 800, 300],
        )
        panes_state = PaneVisibilityModel(
            hierarchy_visible=self._window.tree_view.isVisible(),
            inspector_visible=self._window.inspector_panel.isVisible(),
            game_pane_visible=self._context.game_pane_visible,
            guide_pane_visible=self._context.guide_pane_visible,
            edit_pane_visible=self._context.edit_pane_visible,
        )
        self._workspace_manager.config.window = window_state
        self._workspace_manager.config.panes = panes_state
        self._workspace_manager.save_config()

    def persist_current_scene_settings(self) -> None:
        """Save current camera viewport and guide settings to .pac/scenes/<scene_id>.json."""
        if self._scene_settings_manager is None or not self._context.scene.id:
            return

        cam = CameraConfigModel(
            center_x=self._window.canvas_view.pan_offset.x(),
            center_y=self._window.canvas_view.pan_offset.y(),
            zoom=self._window.canvas_view.current_zoom,
            camera_x=self._window.canvas_view.camera_offset.x,
            camera_y=self._window.canvas_view.camera_offset.y,
        )
        walkbox_visible = self._context.get_layer_visible(layer="walkbox") and all(
            self._context.get_item_visible(entity_id=f"walkbox:{wb.id}", pane="guide")
            for wb in self._context.scene.player.walkboxes
        )
        guides = GuidesConfigModel(
            background_visible=self._context.get_layer_visible(layer="background"),
            foreground_visible=self._context.get_layer_visible(layer="foreground"),
            walkbox_visible=walkbox_visible,
            hotspots_visible=self._context.get_layer_visible(layer="hotspots"),
            drawings_visible=self._context.get_layer_visible(layer="drawings"),
        )
        self._scene_settings_manager.update_and_save(
            scene_id=self._context.scene.id,
            camera=cam,
            guides=guides,
        )

    def _collect_valid_entity_ids(self) -> set[str]:
        """Collect all valid entity identifiers defined in the active scene."""
        scene = self._context.scene
        valid_ids: set[str] = set()
        valid_ids.update(hs.id for hs in scene.hotspots)
        valid_ids.update(dr.id for dr in scene.scenery.drawings if dr.id is not None)
        if scene.player.entrances:
            valid_ids.update(scene.player.entrances.keys())
        valid_ids.update(scene.cutscenes.keys())
        return valid_ids

    def restore_current_scene_settings(self) -> None:
        """Restore camera viewport and guide settings from .pac/scenes/<scene_id>.json."""
        if self._scene_settings_manager is None or not self._context.scene.id:
            return

        cfg_path = self._scene_settings_manager.get_scene_config_path(scene_id=self._context.scene.id)
        has_saved_cfg = cfg_path.is_file()
        cfg = self._scene_settings_manager.load_scene_config(scene_id=self._context.scene.id)
        if has_saved_cfg and cfg.camera.zoom > 0:
            self._window.canvas_view.refresh_parallax_scrollbars()
            self._window.canvas_view.set_viewport_state(
                zoom=cfg.camera.zoom,
                pan_offset=QPointF(cfg.camera.center_x, cfg.camera.center_y),
                camera_offset=Point(x=cfg.camera.camera_x, y=cfg.camera.camera_y),
            )
            if not self._window.canvas_view.is_game_pane_in_view():
                logger.warning(
                    "Restored viewport for scene '%s' left GamePane out of view; falling back to zoom_to_fit.",
                    self._context.scene.id,
                )
                self._window.canvas_view.zoom_to_fit()
        self._context.set_layer_visible(layer="background", visible=cfg.guides.background_visible)
        self._context.set_layer_visible(layer="foreground", visible=cfg.guides.foreground_visible)
        self._context.set_layer_visible(layer="walkbox", visible=cfg.guides.walkbox_visible)
        self._context.set_item_visibility(entity_id="walkboxes", pane="guide", visible=cfg.guides.walkbox_visible)
        for wb in self._context.scene.player.walkboxes:
            self._context.set_item_visibility(
                entity_id=f"walkbox:{wb.id}", pane="guide", visible=cfg.guides.walkbox_visible
            )
        self._context.set_layer_visible(layer="hotspots", visible=cfg.guides.hotspots_visible)
        self._context.set_layer_visible(layer="drawings", visible=cfg.guides.drawings_visible)

        if cfg.hidden_game_entities:
            valid_ids = self._collect_valid_entity_ids()
            invalid_ids = [eid for eid in cfg.hidden_game_entities if eid not in valid_ids]
            if invalid_ids:
                cfg.hidden_game_entities = [eid for eid in cfg.hidden_game_entities if eid in valid_ids]
                self._scene_settings_manager.save_scene_config(config=cfg)
                logger.warning("Discarded invalid scene entity references for %s: %s", cfg.scene_id, invalid_ids)
                self._window.statusBar().showMessage(
                    f"Warning: Discarded missing scene entity reference(s): {', '.join(invalid_ids)}",
                    6000,
                )

    def prepare_scene_switch(self, *, persist_settings: bool = True) -> bool:
        """Check for unsaved changes before switching scenes, projects, or exiting.

        Args:
            persist_settings: Whether to persist current scene settings before proceeding.

        Returns:
            True if the transition or exit can proceed, False if cancelled or save failed.
        """
        if self._context.scene is None or not self._context.is_dirty:
            if persist_settings:
                self.persist_current_scene_settings()
            return True

        res = QMessageBox.question(
            self._window,
            "Unsaved Changes",
            f"The scene '{self._context.scene.id}' has unsaved changes.\nDo you want to save before proceeding?",
            QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Discard | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Save,
        )

        if res == QMessageBox.StandardButton.Save:
            self._disk_watcher.suppress_next_change()
            if not self._window.action_save_scene():
                return False
            if persist_settings:
                self.persist_current_scene_settings()
            return True
        if res == QMessageBox.StandardButton.Discard:
            if persist_settings:
                self.persist_current_scene_settings()
            return True
        return False

    def _on_scene_loaded(self) -> None:
        """Handle scene loaded: watch file, update recent list, and restore scene settings."""
        if self._context.file_path:
            self._disk_watcher.watch_file(file_path=self._context.file_path)
            if self._workspace_manager:
                self._workspace_manager.record_opened_scene(scene_path=str(self._context.file_path))
                self._workspace_manager.save_config()

        if self._staging_manager is not None:
            self._staging_manager.clean_all()
        self.restore_current_scene_settings()

    def _on_scene_saved(self) -> None:
        """Handle scene saved: clean staging and watch saved file."""
        if self._staging_manager and self._context.scene.id:
            self._staging_manager.clean_staged_scene(scene_id=self._context.scene.id)
        if self._context.file_path:
            self._disk_watcher.watch_file(file_path=self._context.file_path)

    def _on_external_file_modified(self, *, path: str) -> None:
        """Prompt user on external file modification."""
        if not self._context.file_path or str(self._context.file_path) != path:
            return

        res = QMessageBox.question(
            self._window,
            "File Modified Externally",
            f"The scene file '{Path(path).name}' has been modified outside the editor.\n"
            "Do you want to reload it from disk (discarding unsaved changes)?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.Yes,
        )
        if res == QMessageBox.StandardButton.Yes:
            self._context.load_scene(path=path)
            self._window.statusBar().showMessage("Scene reloaded from disk.", 4000)

    def get_lpc_spritesheets_dir(self) -> Path:
        """Return the configured LPC spritesheets directory path."""
        if self._workspace_manager is not None:
            return Path(self._workspace_manager.config.lpc_spritesheets_dir)
        return Path("localtools/lpc-spritesheets/")

    def set_lpc_spritesheets_dir(self, *, path: Path) -> None:
        """Persist the configured LPC spritesheets directory path."""
        if self._workspace_manager is not None:
            self._workspace_manager.config.lpc_spritesheets_dir = str(path)
            self._workspace_manager.save_config()

    def suppress_next_disk_change(self) -> None:
        """Suppress the next disk watcher event triggered by an internal designer save."""
        self._disk_watcher.suppress_next_change()

    def shutdown(self) -> None:
        """Perform orderly shutdown: stop preview, persist settings, clean staging."""
        self._disk_watcher.watch_file(file_path=None)
        self.persist_current_scene_settings()
        self.save_workspace_state()
        if self._staging_manager:
            self._staging_manager.clean_all()
