"""MainWindow orchestrating menus, toolbar, 3-panel split layout, and scene operations."""

from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import QFileDialog, QLabel, QMainWindow, QMessageBox, QWidget

from pacdesigner.app.layout_manager import LayoutManager
from pacdesigner.canvas.scene_canvas_view import SceneCanvasView
from pacdesigner.canvas.scene_graphics_scene import SceneGraphicsScene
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
        self._graphics_scene = SceneGraphicsScene(context=self._context)
        self._canvas_view = SceneCanvasView(scene=self._graphics_scene)
        self._inspector_panel = InspectorPanel(context=self._context)

        central_widget = LayoutManager.create_central_widget(
            tree_view=self._tree_view,
            canvas_view=self._canvas_view,
            inspector_panel=self._inspector_panel,
        )
        self.setCentralWidget(central_widget)

        self._status_label = QLabel(self)
        self.statusBar().addWidget(self._status_label)

        self._setup_actions()
        self._setup_menus()
        self._setup_toolbar()

        self._context.subscribe_dirty_changed(callback=lambda is_dirty: self._update_title(is_dirty=is_dirty))
        self._context.subscribe_scene_changed(callback=self._update_status)
        self._update_title(is_dirty=self._context.is_dirty)
        self._update_status()

    def _setup_actions(self) -> None:
        """Create menu and toolbar QActions."""
        self._open_action = QAction("&Open Scene...", self)
        self._open_action.setShortcut(QKeySequence.StandardKey.Open)
        self._open_action.triggered.connect(self.action_open_scene)

        self._save_action = QAction("&Save Scene", self)
        self._save_action.setShortcut(QKeySequence.StandardKey.Save)
        self._save_action.triggered.connect(self.action_save_scene)

        self._save_as_action = QAction("Save Scene &As...", self)
        self._save_as_action.setShortcut(QKeySequence.StandardKey.SaveAs)
        self._save_as_action.triggered.connect(self.action_save_as_scene)

        self._exit_action = QAction("E&xit", self)
        self._exit_action.setShortcut(QKeySequence.StandardKey.Quit)
        self._exit_action.triggered.connect(self.close)

    def _setup_menus(self) -> None:
        """Create application menu bar."""
        menubar = self.menuBar()
        file_menu = menubar.addMenu("&File")
        file_menu.addAction(self._open_action)
        file_menu.addAction(self._save_action)
        file_menu.addAction(self._save_as_action)
        file_menu.addSeparator()
        file_menu.addAction(self._exit_action)

    def _setup_toolbar(self) -> None:
        """Create top action toolbar."""
        toolbar = self.addToolBar("Main Toolbar")
        toolbar.setMovable(False)
        toolbar.addAction(self._open_action)
        toolbar.addAction(self._save_action)

    def action_open_scene(self) -> None:
        """Prompt user with file dialog to open scene YAML/JSON."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Open Scene",
            "",
            "Scene Definitions (*.yaml *.json);;All Files (*)",
        )
        if file_path:
            try:
                self._context.load_scene(path=file_path)
            except Exception as exc:
                QMessageBox.critical(self, "Error Loading Scene", f"Failed to load scene:\n{exc}")

    def action_save_scene(self) -> None:
        """Save active scene back to file."""
        if not self._context.file_path:
            self.action_save_as_scene()
            return
        try:
            self._context.save()
        except Exception as exc:
            QMessageBox.critical(self, "Error Saving Scene", f"Failed to save scene:\n{exc}")

    def action_save_as_scene(self) -> None:
        """Prompt user to choose destination path and save scene."""
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Scene As",
            "",
            "Scene YAML (*.yaml);;All Files (*)",
        )
        if file_path:
            try:
                self._context.save(path=file_path)
            except Exception as exc:
                QMessageBox.critical(self, "Error Saving Scene", f"Failed to save scene:\n{exc}")

    def _update_title(self, *, is_dirty: bool) -> None:
        """Update window title with filename and dirty indicator."""
        doc_name = self._context.file_path.name if self._context.file_path else "Untitled"
        dirty_flag = " *" if is_dirty else ""
        self.setWindowTitle(f"pacdesigner — {doc_name}{dirty_flag}")

    def _update_status(self) -> None:
        """Update status bar information."""
        scene_id = self._context.scene.id
        hotspots_cnt = len(self._context.scene.hotspots)
        self._status_label.setText(f"Scene: {scene_id} | Hotspots: {hotspots_cnt}")
