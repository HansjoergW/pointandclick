"""Coordinator managing preview actions, toolbar triggers, and runner lifecycle for MainWindow."""

import logging
from typing import TYPE_CHECKING

from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import QMenu, QMessageBox, QStyle, QToolBar

from pacdesigner.app.icon_provider import IconProvider
from pacdesigner.preview.models import PreviewConfigModel
from pacdesigner.preview.run_dialog import RunConfigurationDialog
from pacdesigner.preview.subprocess_runner import SubprocessPreviewRunner
from pacdesigner.state.document_context import DocumentContext

if TYPE_CHECKING:
    from pacdesigner.app.main_window import MainWindow

logger = logging.getLogger(__name__)


class PreviewActionsCoordinator:
    """Manages scene preview actions, runner synchronization, and dialogs."""

    def __init__(
        self,
        *,
        window: "MainWindow",
        context: DocumentContext,
    ) -> None:
        """Initialize coordinator.

        Args:
            window: Host MainWindow.
            context: Active DocumentContext.
        """
        self._window = window
        self._context = context
        self._runner = SubprocessPreviewRunner(parent=window)

        self._preview_config: PreviewConfigModel | None = None

        self._setup_actions()
        self._connect_runner_signals()
        self._context.scene_loaded.connect(self.action_stop_preview)

    @property
    def runner(self) -> SubprocessPreviewRunner:
        """Return the underlying preview runner."""
        return self._runner

    def _setup_actions(self) -> None:
        """Create preview actions."""
        self._run_action = QAction("&Run Preview", self._window)
        self._run_action.setIcon(IconProvider.get_icon(name="play", fallback=QStyle.StandardPixmap.SP_MediaPlay))
        self._run_action.setToolTip("Run Preview (F5)")
        self._run_action.setShortcut(QKeySequence("F5"))
        self._run_action.triggered.connect(self.action_run_preview)

        self._stop_action = QAction("&Stop Preview", self._window)
        self._stop_action.setIcon(IconProvider.get_icon(name="square", fallback=QStyle.StandardPixmap.SP_MediaStop))
        self._stop_action.setToolTip("Stop Preview (Shift+F5)")
        self._stop_action.setShortcut(QKeySequence("Shift+F5"))
        self._stop_action.setEnabled(False)
        self._stop_action.triggered.connect(self.action_stop_preview)

        self._config_action = QAction("&Run Configuration...", self._window)
        self._config_action.setIcon(
            IconProvider.get_icon(name="settings", fallback=QStyle.StandardPixmap.SP_FileDialogDetailedView)
        )
        self._config_action.setToolTip("Preview Settings...")
        self._config_action.triggered.connect(self.action_open_run_config)

    def attach_to_menu_and_toolbar(
        self,
        *,
        run_menu: QMenu,
        toolbar: QToolBar,
    ) -> None:
        """Attach preview actions to the host window's menu and toolbar."""
        run_menu.addAction(self._run_action)
        run_menu.addAction(self._stop_action)
        run_menu.addSeparator()
        run_menu.addAction(self._config_action)

        # Zone 5: Game Preview / Execution
        toolbar.addSeparator()
        run_btn = toolbar.addAction(self._run_action.icon(), "Run", self._run_action.trigger)
        run_btn.setToolTip("Run Preview (F5)")
        toolbar.addAction(self._stop_action)
        toolbar.addAction(self._config_action)

    def _connect_runner_signals(self) -> None:
        """Connect runner lifecycle signals."""
        self._runner.started.connect(self._on_preview_started)
        self._runner.finished.connect(lambda exit_code: self._on_preview_finished(exit_code=exit_code))
        self._runner.error_occurred.connect(lambda msg: self._on_preview_error(error_message=msg))

    def action_run_preview(self) -> None:
        """Launch the engine preview for the currently open scene."""
        if not self._context.project_root:
            QMessageBox.warning(
                self._window,
                "Project Root Required",
                "Please open a game project before launching the preview.",
            )
            return

        staging_mgr = self._window.workspace_coordinator.staging_manager
        scene_file_to_run: str | None = None
        if self._context.is_dirty and staging_mgr is not None:
            # Stage current in-memory scene to .pac/staging/<scene_id>.staged.yaml
            staged_path = staging_mgr.stage_scene(scene=self._context.scene)
            scene_file_to_run = str(staged_path.resolve())
        elif self._context.file_path:
            scene_file_to_run = str(self._context.file_path.resolve())

        if self._preview_config is None or self._preview_config.scene_id != self._context.scene.id:
            self._preview_config = self._load_persisted_preview_config() or PreviewConfigModel(
                scene_id=self._context.scene.id,
                scene_file_path=scene_file_to_run,
            )
        self._preview_config.scene_file_path = scene_file_to_run
        bundle_dir = self._context.scene_bundle_dir
        self._preview_config.scene_bundle_dir = str(bundle_dir) if bundle_dir is not None else None

        start_point = self._context.scene.player.start_point
        default_spawn = (float(start_point.x), float(start_point.y)) if start_point is not None else (100.0, 100.0)

        self._runner.launch(
            project_root=self._context.project_root,
            config=self._preview_config,
            default_spawn=default_spawn,
        )

    def action_stop_preview(self) -> None:
        """Stop the running engine preview child process."""
        self._runner.stop()
        if not self._runner.is_running:
            self._run_action.setEnabled(True)
            self._stop_action.setEnabled(False)

    def action_open_run_config(self) -> None:
        """Open the modal RunConfigurationDialog."""
        if self._preview_config is None or self._preview_config.scene_id != self._context.scene.id:
            self._preview_config = self._load_persisted_preview_config()
        dialog = RunConfigurationDialog(
            context=self._context,
            initial_config=self._preview_config,
            parent=self._window,
        )
        if dialog.exec():
            self._preview_config = dialog.get_preview_config()
            self._persist_preview_config(config=self._preview_config)

    def _load_persisted_preview_config(self) -> PreviewConfigModel | None:
        """Load per-scene preview configuration from SceneSettingsManager if available."""
        settings_mgr = self._window.workspace_coordinator.scene_settings_manager
        scene_id = self._context.scene.id
        if settings_mgr is None or not scene_id:
            return None
        scene_cfg = settings_mgr.load_scene_config(scene_id=scene_id)
        if scene_cfg.preview_config is None:
            return None
        return PreviewConfigModel.model_validate({**scene_cfg.preview_config, "scene_id": scene_id})

    def _persist_preview_config(self, *, config: PreviewConfigModel) -> None:
        """Persist per-scene preview configuration to SceneSettingsManager."""
        settings_mgr = self._window.workspace_coordinator.scene_settings_manager
        if settings_mgr is None or not config.scene_id:
            return
        scene_cfg = settings_mgr.load_scene_config(scene_id=config.scene_id)
        scene_cfg.preview_config = config.model_dump(exclude={"scene_file_path"})
        settings_mgr.save_scene_config(config=scene_cfg)

    def _on_preview_started(self) -> None:
        self._run_action.setEnabled(False)
        self._stop_action.setEnabled(True)
        self._window.statusBar().showMessage("Engine preview running...", 4000)

    def _on_preview_finished(self, *, exit_code: int) -> None:
        self._run_action.setEnabled(True)
        self._stop_action.setEnabled(False)
        self._window.statusBar().showMessage(f"Engine preview finished (exit code {exit_code}).", 4000)

    def _on_preview_error(self, *, error_message: str) -> None:
        self._run_action.setEnabled(True)
        self._stop_action.setEnabled(False)
        QMessageBox.critical(self._window, "Preview Error", f"Failed to execute preview:\n{error_message}")
