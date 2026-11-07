"""MainWindow orchestrating menus, toolbar, 3-panel split layout, and scene operations."""

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QCloseEvent, QKeySequence
from PySide6.QtWidgets import (
    QComboBox,
    QLabel,
    QMainWindow,
    QMessageBox,
    QToolBar,
    QWidget,
)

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
from pacdesigner.hierarchy.scene_tree_view import SceneTreeView
from pacdesigner.inspector.inspector_panel import InspectorPanel
from pacdesigner.state.document_context import DocumentContext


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

        self._status_label = QLabel(self)
        self.statusBar().addWidget(self._status_label)

        self._scene_selector = QComboBox(self)
        self._scene_selector.setMinimumWidth(200)

        self._preview_coordinator = PreviewActionsCoordinator(window=self, context=self._context)
        self._workspace_coordinator = WorkspaceCoordinator(window=self, context=self._context, parent=self)

        self._setup_actions()
        self._setup_menus()
        self._setup_toolbar()

        self._context.dirty_changed.connect(lambda is_dirty: self._update_title(is_dirty=is_dirty))
        self._context.scene_loaded.connect(self._update_status)
        self._context.scene_loaded.connect(self._canvas_view.zoom_to_fit)
        self._context.scene_saved.connect(self._update_status)
        self._context.project_root_changed.connect(lambda _: self._refresh_scene_selector())
        self._context.pane_visibility_changed.connect(self._on_pane_visibility_changed)
        self._update_title(is_dirty=self._context.is_dirty)
        self._update_status()
        self._refresh_scene_selector()

        # Install application-level event filter for immediate Ctrl+Z/Ctrl+Y undo/redo in input fields
        self._undo_filter = UndoRedoShortcutFilter(context=self._context, parent=self)
        self.installEventFilter(self._undo_filter)

        # Restore workspace geometry and panes if project root already active
        if self._context.project_root:
            self._workspace_coordinator.restore_workspace_state()

    @property
    def canvas_view(self) -> CanvasPaneWidget:
        """Return the central canvas pane widget."""
        return self._canvas_view

    @property
    def workspace_coordinator(self) -> WorkspaceCoordinator:
        """Return the workspace coordinator."""
        return self._workspace_coordinator

    def _setup_actions(self) -> None:
        """Create menu and toolbar QActions."""
        self._open_project_action = QAction("Open &Project...", self)
        self._open_project_action.setShortcut(QKeySequence("Ctrl+Shift+O"))
        self._open_project_action.triggered.connect(self.action_open_project)

        self._open_action = QAction("&Open Scene...", self)
        self._open_action.setShortcut(QKeySequence.StandardKey.Open)
        self._open_action.triggered.connect(self.action_open_scene)

        self._save_action = QAction("&Save Scene", self)
        self._save_action.setShortcut(QKeySequence.StandardKey.Save)
        self._save_action.triggered.connect(self.action_save_scene)

        self._save_as_action = QAction("Save Scene &As...", self)
        self._save_as_action.setShortcut(QKeySequence.StandardKey.SaveAs)
        self._save_as_action.triggered.connect(self.action_save_as_scene)

        self._zoom_fit_action = QAction("Zoom to &Fit", self)
        self._zoom_fit_action.setShortcut(QKeySequence("Ctrl+0"))
        self._zoom_fit_action.triggered.connect(self._canvas_view.zoom_to_fit)

        # 3-Pane Visibility Actions
        self._toggle_game_pane_action = self._create_pane_action(
            text="&Game Pane",
            shortcut="Ctrl+1",
            initial=self._context.game_pane_visible,
            setter=self._context.set_game_pane_visible,
        )
        self._toggle_guide_pane_action = self._create_pane_action(
            text="Gu&ide Pane",
            shortcut="Ctrl+2",
            initial=self._context.guide_pane_visible,
            setter=self._context.set_guide_pane_visible,
        )
        self._toggle_edit_pane_action = self._create_pane_action(
            text="&Edit Pane",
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
        self._add_vertex_tool_action = self._create_tool_action(
            text="&Add Vertex",
            shortcut="A",
            tool_id="add_vertex",
        )
        self._create_hotspot_tool_action = self._create_tool_action(
            text="Create &Hotspot",
            shortcut="H",
            tool_id="create_hotspot",
        )

        self._exit_action = QAction("E&xit", self)
        self._exit_action.setShortcut(QKeySequence.StandardKey.Quit)
        self._exit_action.triggered.connect(self.close)

    def _create_pane_action(self, *, text: str, shortcut: str, initial: bool, setter: object) -> QAction:
        """Helper to create toggleable pane action."""
        act = QAction(text, self)
        act.setCheckable(True)
        act.setChecked(initial)
        act.setShortcut(QKeySequence(shortcut))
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
        file_menu = menubar.addMenu("&File")
        for act in (
            self._open_project_action,
            None,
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

        edit_menu = menubar.addMenu("&Edit")
        undo_action = self._context.undo_stack.createUndoAction(self, "&Undo")
        undo_action.setShortcut(QKeySequence.StandardKey.Undo)
        undo_action.setShortcutContext(Qt.ShortcutContext.WindowShortcut)
        redo_action = self._context.undo_stack.createRedoAction(self, "&Redo")
        redo_action.setShortcut(QKeySequence.StandardKey.Redo)
        redo_action.setShortcutContext(Qt.ShortcutContext.WindowShortcut)
        for act in (undo_action, redo_action):
            edit_menu.addAction(act)
            self.addAction(act)

        view_menu = menubar.addMenu("&View")
        view_menu.addAction(self._zoom_fit_action)
        view_menu.addSeparator()

        panes_menu = view_menu.addMenu("&Panes")
        for act in (self._toggle_game_pane_action, self._toggle_guide_pane_action, self._toggle_edit_pane_action):
            panes_menu.addAction(act)

        tools_menu = menubar.addMenu("&Tools")
        for act in (self._select_tool_action, self._add_vertex_tool_action, self._create_hotspot_tool_action):
            tools_menu.addAction(act)

        run_menu = menubar.addMenu("&Run")

        toolbar = self.addToolBar("Main Toolbar")
        toolbar.setMovable(False)
        self._preview_coordinator.attach_to_menu_and_toolbar(run_menu=run_menu, toolbar=toolbar)

    def _setup_toolbar(self) -> None:
        """Create top action toolbar."""
        toolbars = self.findChildren(QToolBar)
        toolbar = toolbars[0] if toolbars else self.addToolBar("Main Toolbar")
        toolbar.addAction(self._open_project_action)
        toolbar.addSeparator()
        toolbar.addWidget(QLabel(" Scene: "))
        self._scene_selector.currentIndexChanged.connect(lambda idx: self._on_scene_selected_from_combobox(index=idx))
        toolbar.addWidget(self._scene_selector)
        for act in (
            self._open_action,
            self._save_action,
            None,
            self._zoom_fit_action,
            None,
            self._toggle_game_pane_action,
            self._toggle_guide_pane_action,
            self._toggle_edit_pane_action,
            None,
            self._select_tool_action,
        ):
            if act is None:
                toolbar.addSeparator()
            else:
                toolbar.addAction(act)

    def _set_active_tool(self, *, tool_id: str) -> None:
        """Switch active canvas tool (stub until EditorPane integration in Phase 4)."""
        self._on_active_tool_changed(tool_id=tool_id)

    def _on_active_tool_changed(self, *, tool_id: str) -> None:
        """Synchronize checked states of toolbar/menu actions."""
        self._select_tool_action.setChecked(tool_id == "select")
        self._add_vertex_tool_action.setChecked(tool_id == "add_vertex")
        self._create_hotspot_tool_action.setChecked(tool_id == "create_hotspot")

    def closeEvent(self, event: QCloseEvent) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Ensure preview child process is terminated on window exit and workspace saved."""
        self._preview_coordinator.action_stop_preview()
        self._workspace_coordinator.shutdown()
        super().closeEvent(event)

    def action_open_project(self) -> None:
        """Prompt user with folder dialog to set game project root."""
        MainWindowFileActions.action_open_project(window=self)

    def action_open_scene(self) -> None:
        """Prompt user with file dialog to open scene YAML/JSON."""
        MainWindowFileActions.action_open_scene(window=self)

    def action_save_scene(self) -> None:
        """Save active scene back to file."""
        MainWindowFileActions.action_save_scene(window=self)

    def action_save_as_scene(self) -> None:
        """Prompt user to choose destination path and save scene."""
        MainWindowFileActions.action_save_as_scene(window=self)

    def _refresh_scene_selector(self) -> None:
        """Refresh items in the toolbar scene combobox."""
        if self._scene_selector is None:
            return
        self._scene_selector.blockSignals(True)
        self._scene_selector.clear()

        scenes = self._context.discover_scenes()
        if not scenes:
            self._scene_selector.addItem("(No scenes found)", None)
            self._scene_selector.setEnabled(False)
        else:
            self._scene_selector.setEnabled(True)
            current_active = self._context.file_path.resolve() if self._context.file_path else None
            active_index = -1
            for i, p in enumerate(scenes):
                self._scene_selector.addItem(p.name, str(p))
                if current_active and p == current_active:
                    active_index = i
            if active_index >= 0:
                self._scene_selector.setCurrentIndex(active_index)
            else:
                self._scene_selector.setCurrentIndex(0)
        self._scene_selector.blockSignals(False)

    def _on_scene_selected_from_combobox(self, *, index: int) -> None:
        """Handle scene choice from toolbar dropdown."""
        data = self._scene_selector.itemData(index)
        if data:
            target_path = Path(data)
            if target_path.exists() and target_path != self._context.file_path:
                if not self._workspace_coordinator.prepare_scene_switch():
                    self._refresh_scene_selector()
                    return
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
        """Update window title with filename and dirty indicator."""
        doc_name = self._context.file_path.name if self._context.file_path else "Untitled"
        dirty_flag = " *" if is_dirty else ""
        self.setWindowTitle(f"pacdesigner — {doc_name}{dirty_flag}")

    def _update_status(self) -> None:
        """Update status bar information."""
        scene_id = self._context.scene.id
        hotspots_cnt = len(self._context.scene.hotspots)
        proj_name = self._context.project_root.name if self._context.project_root else "None"
        self._status_label.setText(f"Project: {proj_name} | Scene: {scene_id} | Hotspots: {hotspots_cnt}")
