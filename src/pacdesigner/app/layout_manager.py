"""LayoutManager responsible for structuring panels into QSplitter layouts."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QSplitter, QWidget

from pacdesigner.canvas.scene_canvas_view import SceneCanvasView
from pacdesigner.hierarchy.scene_tree_view import SceneTreeView
from pacdesigner.inspector.inspector_panel import InspectorPanel


class LayoutManager:
    """Helper managing 3-panel split layout construction."""

    @staticmethod
    def create_central_widget(
        *,
        tree_view: SceneTreeView,
        canvas_view: SceneCanvasView,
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
