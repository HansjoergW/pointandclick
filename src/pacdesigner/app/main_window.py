"""MainWindow orchestrating menus, toolbar, 3-panel split layout, and scene operations."""

from pathlib import Path

from PySide6.QtCore import QSettings, QSize, Qt
from PySide6.QtGui import QAction, QCloseEvent, QKeySequence
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QLabel,
    QMainWindow,
    QMessageBox,
    QStyle,
    QToolBar,
    QWidget,
)

from pacdesigner.app.icon_provider import IconProvider
from pacdesigner.app.layout_manager import LayoutManager
from pacdesigner.app.main_window_file_actions import MainWindowFileActions
from pacdesigner.app.preview_actions_coordinator import PreviewActionsCoordinator
from pacdesigner.app.undo_shortcut_filter import UndoRedoShortcutFilter
from pacdesigner.app.workspace_coordinator import WorkspaceCoordinator
from pacdesigner.canvaspane.canvas_pane_widget import CanvasPaneWidget
from pacdesigner.canvaspane.pane_manager import CanvasPaneManager
from pacdesigner.canvaspane.panes.editor_pane import EditorPane
from pacdesigner.canvaspane.panes.game_pane import GamePane
from pacdesigner.canvaspane.panes.guide_pane import GuidePane
from pacdesigner.canvaspane.projection_builder import SceneProjectionBuilder
from pacdesigner.canvaspane.scene_model import CanvasSceneModel
from pacdesigner.cutscene.sequencer_panel import CutsceneSequencerPanel
from pacdesigner.hierarchy.scene_tree_view import SceneTreeView
from pacdesigner.inspector.inspector_panel import InspectorPanel
from pacdesigner.state.document_context import DocumentContext
from pacdesigner.state.project_resolver import ProjectResolver
from pacframework.core.navigation.geometry import Dimension


class MainWindow(QMainWindow):
    """Main desktop application window for pacdesigner."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        parent: QWidget | None = None,
    ) -> None:
        """Initialize MainWindow.

        Args:
            context: Document state manager.
            parent: Parent widget.
        """
        super().__init__(parent)
        self._context: DocumentContext = context

        self.setWindowTitle("pacdesigner — Point & Click Scene Designer")
        self.resize(1280, 800)

        # Setup child components
        self._tree_view = SceneTreeView(context=self._context)
        self._inspector_panel = InspectorPanel(context=self._context)

        # Setup 3-Pane Canvas Architecture components (Phase 3 GuidePane integration)
        self._canvas_scene_model = CanvasSceneModel(parent=self)
        self._projection_builder = SceneProjectionBuilder(
            context=self._context,
            scene_model=self._canvas_scene_model,
            parent=self,
        )
        self._game_pane = GamePane(model=self._canvas_scene_model, active=self._context.game_pane_visible)
        self._guide_pane = GuidePane(model=self._canvas_scene_model, active=self._context.guide_pane_visible)
        self._edit_pane = EditorPane(model=self._canvas_scene_model, active=self._context.edit_pane_visible)
        self._pane_manager = CanvasPaneManager(panes=[self._game_pane, self._guide_pane, self._edit_pane])
        self._canvas_view = CanvasPaneWidget(
            pane_manager=self._pane_manager,
            context=self._context,
            parent=self,
        )

        central_widget = LayoutManager.create_central_widget(
            tree_view=self._tree_view,
            canvas_view=self._canvas_view,
            inspector_panel=self._inspector_panel,
        )
        self.setCentralWidget(central_widget)
        self._setup_cutscene_dock()

        self._status_label = QLabel(self)
        self.statusBar().addWidget(self._status_label)
        self._coords_label = QLabel("", self)
        self.statusBar().addPermanentWidget(self._coords_label)

        self._scene_selector = QComboBox(self)
        self._scene_selector.setMinimumWidth(200)

        self._context.scene_loaded.connect(self._canvas_view.zoom_to_fit)
        self._preview_coordinator = PreviewActionsCoordinator(window=self, context=self._context)
        self._workspace_coordinator = WorkspaceCoordinator(window=self, context=self._context, parent=self)

        self._setup_actions()
        self._setup_menus()
        self._setup_toolbar()

        self._connect_context_signals()
        self._sync_game_pane_viewport()
        self._update_title(is_dirty=self._context.is_dirty)
        self._update_status()
        self._refresh_scene_selector()

        # Install application-level event filter for immediate Ctrl+Z/Ctrl+Y undo/redo in input fields
        self._undo_filter = UndoRedoShortcutFilter(context=self._context, window=self, parent=self)
        app = QApplication.instance()
        if app is not None:
            app.installEventFilter(self._undo_filter)

        # Restore workspace geometry and panes if project root already active
        if self._context.project_root:
            self._workspace_coordinator.restore_workspace_state()

    def _connect_context_signals(self) -> None:
        """Connect DocumentContext and canvas signals to MainWindow UI update slots."""
        self._context.dirty_changed.connect(lambda is_dirty: self._update_title(is_dirty=is_dirty))
        self._context.dirty_changed.connect(lambda _: self._update_status())
        self._context.scene_loaded.connect(lambda: self._update_title(is_dirty=self._context.is_dirty))
        self._context.scene_loaded.connect(self._update_status)
        self._context.scene_loaded.connect(self._refresh_scene_selector)
        self._context.scene_loaded.connect(self._sync_game_pane_viewport)
        self._context.scene_saved.connect(self._update_status)
        self._context.scene_saved.connect(self._refresh_scene_selector)
        self._context.project_root_changed.connect(lambda _: self._refresh_scene_selector())
        self._context.project_root_changed.connect(lambda _: self._sync_game_pane_viewport())
        self._context.environment_changed.connect(self._sync_game_pane_viewport)
        self._context.pane_visibility_changed.connect(self._on_pane_visibility_changed)
        self._canvas_view.cursor_moved.connect(self._update_cursor_coords)
        self._canvas_view.cursor_left.connect(self._coords_label.clear)

    def _setup_cutscene_dock(self) -> None:
        """Create and wire the dockable Cutscene Sequencer panel and preview player."""
        from pacdesigner.cutscene.preview_player import CutscenePreviewPlayer

        self._cutscene_sequencer = CutsceneSequencerPanel(context=self._context, parent=self)
        self._cutscene_preview_player = CutscenePreviewPlayer(context=self._context, parent=self)
        self._cutscene_sequencer.play_requested.connect(lambda cid: self._cutscene_preview_player.play(cutscene_id=cid))
        self._cutscene_sequencer.pause_requested.connect(self._cutscene_preview_player.pause)
        self._cutscene_sequencer.stop_requested.connect(self._cutscene_preview_player.stop)
        self._cutscene_sequencer.step_forward_requested.connect(
            lambda: self._cutscene_preview_player.step_forward(cutscene_id=self._cutscene_sequencer.current_cutscene_id)
        )
        self._cutscene_sequencer.reset_requested.connect(self._cutscene_preview_player.reset)
        self._cutscene_preview_player.active_steps_changed.connect(
            lambda paths: self._cutscene_sequencer.set_active_preview_paths(paths=paths)
        )
        self._cutscene_preview_player.state_updated.connect(self._canvas_view.update)
        self._cutscene_preview_player.callout_changed.connect(lambda _: self._canvas_view.update())
        self._projection_builder.set_cutscene_preview_player(player=self._cutscene_preview_player)
        self._cutscene_dock = LayoutManager.create_cutscene_dock(
            sequencer_panel=self._cutscene_sequencer,
            parent=self,
        )
        self._context.selection_changed.connect(lambda item_id: self._on_cutscene_dock_selection(item_id=item_id))

    def _on_cutscene_dock_selection(self, *, item_id: object) -> None:
        """Reveal the Cutscene Sequencer dock when a cutscene is selected."""
        if isinstance(item_id, str) and item_id.startswith("cutscene:"):
            self._cutscene_dock.show()

    def _sync_game_pane_viewport(self) -> None:
        """Synchronize GamePane clipping viewport with project virtual resolution."""
        vw, vh = self._context.viewport_dimensions
        self._pane_manager.set_viewport_size(size=Dimension(width=float(vw), height=float(vh)))
        self._canvas_view.refresh_parallax_scrollbars()
        self._canvas_view.update()

    @property
    def canvas_view(self) -> CanvasPaneWidget:
        """Return the central canvas pane widget."""
        return self._canvas_view

    @property
    def tree_view(self) -> SceneTreeView:
        """Return the scene hierarchy tree view."""
        return self._tree_view

    @property
    def inspector_panel(self) -> InspectorPanel:
        """Return the property inspector panel."""
        return self._inspector_panel

    @property
    def workspace_coordinator(self) -> WorkspaceCoordinator:
        """Return the workspace coordinator."""
        return self._workspace_coordinator

    def _setup_file_actions(self) -> None:
        """Create file menu and toolbar QActions."""
        self._open_project_action = QAction("Open &Project...", self)
        self._open_project_action.setIcon(
            IconProvider.get_icon(name="folder-open", fallback=QStyle.StandardPixmap.SP_DialogOpenButton)
        )
        self._open_project_action.setToolTip("Open Project... (Ctrl+Shift+O)")
        self._open_project_action.setShortcut(QKeySequence("Ctrl+Shift+O"))
        self._open_project_action.triggered.connect(self.action_open_project)

        self._new_scene_action = QAction("&New Scene...", self)
        self._new_scene_action.setIcon(
            IconProvider.get_icon(name="file-plus", fallback=QStyle.StandardPixmap.SP_FileIcon)
        )
        self._new_scene_action.setToolTip("New Scene... (Ctrl+N)")
        self._new_scene_action.setShortcut(QKeySequence.StandardKey.New)
        self._new_scene_action.triggered.connect(self.action_new_scene)

        self._open_action = QAction("&Open Scene...", self)
        self._open_action.setShortcut(QKeySequence.StandardKey.Open)
        self._open_action.triggered.connect(self.action_open_scene)

        self._save_action = QAction("&Save Scene", self)
        self._save_action.setIcon(
            IconProvider.get_icon(name="save", fallback=QStyle.StandardPixmap.SP_DialogSaveButton)
        )
        self._save_action.setToolTip("Save Scene (Ctrl+S)")
        self._save_action.setShortcut(QKeySequence.StandardKey.Save)
        self._save_action.triggered.connect(self.action_save_scene)

        self._save_as_action = QAction("Save Scene &As...", self)
        self._save_as_action.setShortcut(QKeySequence.StandardKey.SaveAs)
        self._save_as_action.triggered.connect(self.action_save_as_scene)

    def _setup_actions(self) -> None:
        """Create menu and toolbar QActions."""
        self._setup_file_actions()

        self._undo_action = self._context.undo_stack.createUndoAction(self, "&Undo")
        self._undo_action.setIcon(IconProvider.get_icon(name="undo", fallback=QStyle.StandardPixmap.SP_ArrowBack))
        self._undo_action.setToolTip("Undo (Ctrl+Z)")
        self._undo_action.setShortcut(QKeySequence.StandardKey.Undo)
        self._undo_action.setShortcutContext(Qt.ShortcutContext.WindowShortcut)

        self._redo_action = self._context.undo_stack.createRedoAction(self, "&Redo")
        self._redo_action.setIcon(IconProvider.get_icon(name="redo", fallback=QStyle.StandardPixmap.SP_ArrowForward))
        self._redo_action.setToolTip("Redo (Ctrl+Y)")
        self._redo_action.setShortcut(QKeySequence.StandardKey.Redo)
        self._redo_action.setShortcutContext(Qt.ShortcutContext.WindowShortcut)
        self.addAction(self._undo_action)
        self.addAction(self._redo_action)

        self._zoom_fit_action = QAction("Zoom to &Fit", self)
        self._zoom_fit_action.setIcon(
            IconProvider.get_icon(name="maximize", fallback=QStyle.StandardPixmap.SP_TitleBarMaxButton)
        )
        self._zoom_fit_action.setToolTip("Zoom to Fit (Ctrl+0)")
        self._zoom_fit_action.setShortcut(QKeySequence("Ctrl+0"))
        self._zoom_fit_action.triggered.connect(self._canvas_view.zoom_to_fit)

        # 3-Pane Visibility Actions
        self._toggle_game_pane_action = self._create_pane_action(
            text="&Game Pane",
            icon_name="gamepad",
            fallback_icon=QStyle.StandardPixmap.SP_DesktopIcon,
            shortcut="Ctrl+1",
            initial=self._context.game_pane_visible,
            setter=self._context.set_game_pane_visible,
        )
        raw_pin = QSettings("PACFramework", "PACDesigner").value("canvas/pin_game_pane")
        if raw_pin is None:
            pin_initial = True
        elif isinstance(raw_pin, str):
            pin_initial = raw_pin.lower() not in ("false", "0", "")
        else:
            pin_initial = bool(raw_pin)
        self._canvas_view.set_pin_game_pane(pinned=pin_initial)
        self._pin_game_pane_action = self._create_pane_action(
            text="&Pin GamePane",
            icon_name="pin",
            fallback_icon=QStyle.StandardPixmap.SP_TitleBarShadeButton,
            shortcut="",
            initial=pin_initial,
            setter=self._on_pin_game_pane_toggled,
        )
        self._toggle_guide_pane_action = self._create_pane_action(
            text="Gu&ide Pane",
            icon_name="ruler",
            fallback_icon=QStyle.StandardPixmap.SP_FileDialogDetailedView,
            shortcut="Ctrl+2",
            initial=self._context.guide_pane_visible,
            setter=self._context.set_guide_pane_visible,
        )
        self._toggle_edit_pane_action = self._create_pane_action(
            text="&Edit Pane",
            icon_name="layers",
            fallback_icon=QStyle.StandardPixmap.SP_FileDialogDetailedView,
            shortcut="Ctrl+3",
            initial=self._context.edit_pane_visible,
            setter=self._context.set_edit_pane_visible,
        )

        # Tool Mode Actions
        self._select_tool_action = self._create_tool_action(
            text="&Select / Move",
            shortcut="S",
            tool_id="select",
            default=True,
        )
        self._setup_lpc_actions()

        # Help Actions
        self._documentation_action = QAction("&Documentation", self)
        self._documentation_action.setShortcut(QKeySequence("F1"))
        self._documentation_action.triggered.connect(self._show_documentation)

        self._shortcuts_action = QAction("&Keyboard Shortcuts", self)
        self._shortcuts_action.triggered.connect(self._show_shortcuts)

        self._about_action = QAction("&About pacdesigner", self)
        self._about_action.triggered.connect(self._show_about_dialog)

        self._exit_action = QAction("E&xit", self)
        self._exit_action.setShortcut(QKeySequence.StandardKey.Quit)
        self._exit_action.triggered.connect(self.close)

    def _create_pane_action(
        self,
        *,
        text: str,
        icon_name: str,
        fallback_icon: QStyle.StandardPixmap,
        shortcut: str,
        initial: bool,
        setter: object,
    ) -> QAction:
        """Helper to create toggleable pane action."""
        act = QAction(text, self)
        act.setIcon(IconProvider.get_icon(name=icon_name, fallback=fallback_icon))
        act.setCheckable(True)
        act.setChecked(initial)
        act.setShortcut(QKeySequence(shortcut))
        act.setToolTip(f"{text.replace('&', '')} ({shortcut})")
        act.toggled.connect(lambda chk: setter(visible=chk))  # type: ignore[operator]
        return act

    def _create_tool_action(self, *, text: str, shortcut: str, tool_id: str, default: bool = False) -> QAction:
        """Helper to create selectable tool action."""
        act = QAction(text, self)
        act.setCheckable(True)
        act.setChecked(default)
        act.setShortcut(QKeySequence(shortcut))
        act.triggered.connect(lambda: self._set_active_tool(tool_id=tool_id))
        return act

    def _setup_menus(self) -> None:
        """Create application menu bar."""
        menubar = self.menuBar()

        # 1. File Menu
        file_menu = menubar.addMenu("&File")
        for act in (
            self._open_project_action,
            None,
            self._new_scene_action,
            self._open_action,
            self._save_action,
            self._save_as_action,
            None,
            self._exit_action,
        ):
            if act is None:
                file_menu.addSeparator()
            else:
                file_menu.addAction(act)

        # 2. Edit Menu
        edit_menu = menubar.addMenu("&Edit")
        for act in (self._undo_action, self._redo_action):
            edit_menu.addAction(act)

        # 3. View Menu
        view_menu = menubar.addMenu("&View")
        view_menu.addAction(self._zoom_fit_action)
        view_menu.addSeparator()

        panes_menu = view_menu.addMenu("&Panes")
        for act in (
            self._toggle_game_pane_action,
            self._pin_game_pane_action,
            self._toggle_guide_pane_action,
            self._toggle_edit_pane_action,
        ):
            panes_menu.addAction(act)

        # 4. Tools Menu
        tools_menu = menubar.addMenu("&Tools")
        tools_menu.addAction(self._select_tool_action)
        tools_menu.addSeparator()
        tools_menu.addAction(self._lpc_sprite_creator_action)
        tools_menu.addAction(self._set_lpc_spritesheets_dir_action)

        # 5. Run Menu
        run_menu = menubar.addMenu("&Run")

        # 6. Help Menu
        help_menu = menubar.addMenu("&Help")
        help_menu.addAction(self._documentation_action)
        help_menu.addAction(self._shortcuts_action)
        help_menu.addSeparator()
        help_menu.addAction(self._about_action)

        toolbar = self.addToolBar("Main Toolbar")
        toolbar.setMovable(False)
        toolbar.setIconSize(QSize(18, 18))

        self._build_project_zone(toolbar=toolbar)
        self._build_history_zone(toolbar=toolbar)
        self._build_scene_zone(toolbar=toolbar)
        self._build_view_zone(toolbar=toolbar)

        # Attach preview actions to run_menu and toolbar (Zone 5)
        self._preview_coordinator.attach_to_menu_and_toolbar(run_menu=run_menu, toolbar=toolbar)

        # Zone 6: Tools
        toolbar.addSeparator()
        toolbar.addAction(self._lpc_sprite_creator_action)

    def _setup_toolbar(self) -> None:
        """Create top action toolbar."""
        # Main toolbar construction is handled via _setup_menus with decomposed zone builders.
        pass

    def _build_project_zone(self, *, toolbar: QToolBar) -> None:
        """Build Zone 1: Project & Document Operations."""
        toolbar.addAction(self._open_project_action)
        toolbar.addAction(self._new_scene_action)
        toolbar.addAction(self._save_action)

    def _build_history_zone(self, *, toolbar: QToolBar) -> None:
        """Build Zone 2: Edit & History."""
        toolbar.addSeparator()
        toolbar.addAction(self._undo_action)
        toolbar.addAction(self._redo_action)

    def _build_scene_zone(self, *, toolbar: QToolBar) -> None:
        """Build Zone 3: Scene Navigation."""
        toolbar.addSeparator()
        toolbar.addWidget(QLabel(" Scene: "))
        self._scene_selector.currentIndexChanged.connect(lambda idx: self._on_scene_selected_from_combobox(index=idx))
        toolbar.addWidget(self._scene_selector)

    def _build_view_zone(self, *, toolbar: QToolBar) -> None:
        """Build Zone 4: Canvas Navigation & 3-Pane Layer Toggles."""
        toolbar.addSeparator()
        toolbar.addAction(self._zoom_fit_action)
        toolbar.addSeparator()
        toolbar.addAction(self._toggle_game_pane_action)
        toolbar.addAction(self._pin_game_pane_action)
        toolbar.addAction(self._toggle_guide_pane_action)
        toolbar.addAction(self._toggle_edit_pane_action)

    def _on_pin_game_pane_toggled(self, *, visible: bool) -> None:
        """Update stationary GamePane mode and persist preference in QSettings."""
        self._canvas_view.set_pin_game_pane(pinned=visible)
        QSettings("PACFramework", "PACDesigner").setValue("canvas/pin_game_pane", visible)

    def _show_documentation(self) -> None:
        """Show documentation info dialog."""
        QMessageBox.information(
            self,
            "pacdesigner Documentation",
            "Refer to docs/product/specs/dsn/ for Scene Designer specifications and shortcuts.",
        )

    def _show_shortcuts(self) -> None:
        """Show keyboard shortcuts dialog."""
        shortcuts_text = (
            "Keyboard Shortcuts:\n\n"
            "Ctrl+Shift+O: Open Project\n"
            "Ctrl+O: Open Scene\n"
            "Ctrl+S: Save Scene\n"
            "Ctrl+Z: Undo\n"
            "Ctrl+Y: Redo\n"
            "Ctrl+0: Zoom to Fit\n"
            "Ctrl+1: Toggle Game Pane\n"
            "Ctrl+2: Toggle Guide Pane\n"
            "Ctrl+3: Toggle Edit Pane\n"
            "F5: Run Preview\n"
            "Shift+F5: Stop Preview\n"
            "S: Select / Move Tool"
        )
        QMessageBox.information(self, "Keyboard Shortcuts", shortcuts_text)

    def _show_about_dialog(self) -> None:
        """Show about dialog."""
        QMessageBox.about(
            self,
            "About pacdesigner",
            "pacdesigner — Scene Designer for Point & Click Adventure Engine\nVersion 0.1.0\nPython / PySide6",
        )

    def _set_active_tool(self, *, tool_id: str) -> None:
        """Switch active canvas tool (stub until EditorPane integration in Phase 4)."""
        self._on_active_tool_changed(tool_id=tool_id)

    def _on_active_tool_changed(self, *, tool_id: str) -> None:
        """Synchronize checked states of toolbar/menu actions."""
        self._select_tool_action.setChecked(tool_id == "select")

    def _update_cursor_coords(self, x: float, y: float) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Update the status bar coordinate label with current canvas cursor position."""
        self._coords_label.setText(f"X: {round(x)}, Y: {round(y)}")

    def closeEvent(self, event: QCloseEvent) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Guard unsaved changes, terminate preview child process, and persist workspace on exit."""
        if not self._workspace_coordinator.prepare_scene_switch(persist_settings=False):
            event.ignore()
            return
        app = QApplication.instance()
        if app is not None:
            app.removeEventFilter(self._undo_filter)
        self._preview_coordinator.action_stop_preview()
        self._workspace_coordinator.shutdown()
        super().closeEvent(event)

    def action_open_project(self) -> None:
        """Prompt user with folder dialog to set game project root."""
        MainWindowFileActions.action_open_project(window=self)

    def action_new_scene(self) -> None:
        """Prompt user to create and initialize a new scene in memory."""
        MainWindowFileActions.action_new_scene(window=self)

    def action_open_scene(self) -> None:
        """Prompt user with file dialog to open scene YAML/JSON."""
        MainWindowFileActions.action_open_scene(window=self)

    def action_save_scene(self) -> bool:
        """Save active scene back to file, returning True when saved."""
        return MainWindowFileActions.action_save_scene(window=self)

    def action_save_as_scene(self) -> bool:
        """Prompt user to choose destination path and save scene, returning True when saved."""
        return MainWindowFileActions.action_save_as_scene(window=self)

    def _refresh_scene_selector(self) -> None:
        """Refresh items in the toolbar scene combobox."""
        if self._scene_selector is None:
            return
        self._scene_selector.blockSignals(True)
        self._scene_selector.clear()

        bundles = self._context.discover_scene_bundles()
        is_unsaved_new = self._context.file_path is None and self._context.is_dirty
        if not bundles and not is_unsaved_new:
            self._scene_selector.addItem("(No scenes found)", None)
            self._scene_selector.setEnabled(False)
        else:
            self._scene_selector.setEnabled(True)
            offset = 0
            if is_unsaved_new:
                pending_zone = self._context.pending_zone
                prefix = f"{pending_zone} / " if pending_zone else ""
                self._scene_selector.addItem(f"{prefix}{self._context.scene.id} (unsaved)", None)
                offset = 1
            current_active = self._context.file_path.resolve() if self._context.file_path else None
            active_index = 0 if is_unsaved_new else -1
            for i, bundle in enumerate(bundles):
                label = ProjectResolver.format_bundle_label(bundle=bundle)
                resolved_file = bundle.scene_file.resolve()
                self._scene_selector.addItem(label, str(resolved_file))
                if current_active and resolved_file == current_active:
                    active_index = i + offset
            if active_index >= 0:
                self._scene_selector.setCurrentIndex(active_index)
            else:
                self._scene_selector.setCurrentIndex(0)
        self._scene_selector.blockSignals(False)

        has_workspace = self._context.file_path is not None or self._context.project_root is not None
        self._new_scene_action.setEnabled(self._context.project_root is not None)
        self._save_action.setEnabled(has_workspace)
        self._save_as_action.setEnabled(has_workspace)
        self._zoom_fit_action.setEnabled(has_workspace)
        if not self._preview_coordinator.runner.is_running:
            self._preview_coordinator._run_action.setEnabled(has_workspace)

    def _on_scene_selected_from_combobox(self, *, index: int) -> None:
        """Handle scene choice from toolbar dropdown."""
        data = self._scene_selector.itemData(index)
        if data:
            target_path = Path(data)
            if target_path.exists() and target_path != self._context.file_path:
                if not self._workspace_coordinator.prepare_scene_switch():
                    self._refresh_scene_selector()
                    return
                self._preview_coordinator.action_stop_preview()
                try:
                    self._context.load_scene(path=target_path)
                except Exception as exc:
                    QMessageBox.critical(self, "Error Loading Scene", f"Failed to load scene:\n{exc}")

    def _on_pane_visibility_changed(self, pane: str, visible: bool) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Synchronize pane toggle actions and active states."""
        if pane == "game":
            self._game_pane.set_active(active=visible)
            self._toggle_game_pane_action.setChecked(visible)
        elif pane == "guide":
            self._guide_pane.set_active(active=visible)
            self._toggle_guide_pane_action.setChecked(visible)
        elif pane == "edit":
            self._edit_pane.set_active(active=visible)
            self._toggle_edit_pane_action.setChecked(visible)
        self._canvas_view.update()

    def _update_title(self, *, is_dirty: bool) -> None:
        """Update window title with filename or scene ID and dirty indicator."""
        doc_name = self._context.file_path.name if self._context.file_path else (self._context.scene.id or "Untitled")
        dirty_flag = " *" if is_dirty else ""
        self.setWindowTitle(f"pacdesigner — {doc_name}{dirty_flag}")

    def _setup_lpc_actions(self) -> None:
        """Create LPC Sprite Creator menu and toolbar actions."""
        self._lpc_sprite_creator_action = QAction(
            IconProvider.get_icon(
                name="sprite-creator",
                fallback=QStyle.StandardPixmap.SP_FileDialogDetailedView,
            ),
            "&LPC Sprite Creator...",
            self,
        )
        self._lpc_sprite_creator_action.setToolTip("Open LPC Sprite Creator")
        self._lpc_sprite_creator_action.triggered.connect(lambda: self._open_lpc_sprite_creator())

        self._set_lpc_spritesheets_dir_action = QAction("Set LPC &Spritesheets Directory...", self)
        self._set_lpc_spritesheets_dir_action.triggered.connect(self._set_lpc_spritesheets_dir)

    def _open_lpc_sprite_creator(self) -> None:
        """Open the LPC Sprite Creator dialog with configured resources and project sprites dir."""
        from pacdesigner.sprite_creator.dialog import LpcSpriteCreatorDialog

        assets_dir = self._workspace_coordinator.get_lpc_spritesheets_dir()
        default_dir = (
            self._context.project_root / "assets" / "shared" / "sprites"
            if self._context.project_root is not None
            else None
        )
        dialog = LpcSpriteCreatorDialog(assets_dir=assets_dir, default_dir=default_dir, parent=self)
        dialog.exec()

    def _set_lpc_spritesheets_dir(self) -> None:
        """Prompt the user to select and persist the LPC spritesheets resources directory."""
        from PySide6.QtWidgets import QFileDialog

        current = self._workspace_coordinator.get_lpc_spritesheets_dir()
        selected = QFileDialog.getExistingDirectory(
            self,
            "Select LPC Spritesheets Directory",
            str(current),
        )
        if selected:
            self._workspace_coordinator.set_lpc_spritesheets_dir(path=Path(selected))

    def _update_status(self) -> None:
        """Update status bar information."""
        dirty_marker = "*" if self._context.is_dirty else ""
        scene_id = f"{self._context.scene.id}{dirty_marker}"
        hotspots_cnt = len(self._context.scene.hotspots)
        proj_name = self._context.project_root.name if self._context.project_root else "None"
        self._status_label.setText(f"Project: {proj_name} | Scene: {scene_id} | Hotspots: {hotspots_cnt}")
