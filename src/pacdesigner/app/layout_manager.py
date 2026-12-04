"""LayoutManager responsible for structuring panels into QSplitter layouts."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDockWidget, QMainWindow, QSplitter, QWidget

from pacdesigner.hierarchy.scene_tree_view import SceneTreeView
from pacdesigner.inspector.inspector_panel import InspectorPanel


class LayoutManager:
    """Helper managing 3-panel split layout construction."""

    @staticmethod
    def create_central_widget(
        *,
        tree_view: SceneTreeView,
        canvas_view: QWidget,
        inspector_panel: InspectorPanel,
    ) -> QWidget:
        """Create a 3-panel horizontal splitter containing tree, canvas, and inspector.

        Args:
            tree_view: Left hierarchy tree.
            canvas_view: Center 2D canvas viewport.
            inspector_panel: Right property inspector.

        Returns:
            The configured root QSplitter widget.
        """
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(tree_view)
        splitter.addWidget(canvas_view)
        splitter.addWidget(inspector_panel)

        # Set default proportions: 220px tree, 800px canvas, 260px inspector
        splitter.setSizes([220, 800, 260])
        splitter.setCollapsible(0, False)
        splitter.setCollapsible(1, False)
        splitter.setCollapsible(2, False)

        return splitter

    @staticmethod
    def create_cutscene_dock(*, sequencer_panel: QWidget, parent: QMainWindow) -> QDockWidget:
        """Create and dock the Cutscene Sequencer panel at the bottom of the main window.

        Args:
            sequencer_panel: CutsceneSequencerPanel widget instance.
            parent: Owning QMainWindow.

        Returns:
            Configured QDockWidget attached to BottomDockWidgetArea.
        """
        dock = QDockWidget("Cutscene Sequencer", parent)
        dock.setObjectName("CutsceneSequencerDock")
        dock.setWidget(sequencer_panel)
        dock.setAllowedAreas(Qt.DockWidgetArea.BottomDockWidgetArea | Qt.DockWidgetArea.TopDockWidgetArea)
        parent.addDockWidget(Qt.DockWidgetArea.BottomDockWidgetArea, dock)
        dock.hide()
        return dock
