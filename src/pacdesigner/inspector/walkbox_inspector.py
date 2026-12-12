"""WalkboxInspector providing numeric coordinate editors for walkbox polygon."""

import shiboken6
from PySide6.QtCore import Slot
from PySide6.QtWidgets import (
    QGroupBox,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.inspector.coordinate_list_widget import CoordinateListWidget
from pacdesigner.inspector.polygon_adapters import WalkboxPolygonAdapter
from pacdesigner.state.document_context import DocumentContext


class WalkboxInspector(QWidget):
    """Property editor form for Walkbox polygon vertices."""

    def __init__(self, *, context: DocumentContext, parent: QWidget | None = None) -> None:
        """Initialize WalkboxInspector.

        Args:
            context: Document state manager.
            parent: Parent widget.
        """
        super().__init__(parent)
        self._context: DocumentContext = context
        self._adapter: WalkboxPolygonAdapter = WalkboxPolygonAdapter(context=context)

        self._layout = QVBoxLayout(self)

        self._info_label = QLabel(self)
        self._layout.addWidget(self._info_label)

        self._vertices_group = QGroupBox("Polygon Vertices", self)
        group_layout = QVBoxLayout(self._vertices_group)
        self._coordinate_list = CoordinateListWidget(
            adapter=self._adapter,
            label_prefix="#",
            add_button_label="+ Add Point",
            parent=self._vertices_group,
        )
        group_layout.addWidget(self._coordinate_list)
        self._layout.addWidget(self._vertices_group)
        self._layout.addStretch()

        # Connect context vertex selection to coordinate list
        self._context.vertex_selected.connect(self._on_vertex_selected_slot)

        self.refresh()

    @Slot()
    def _on_vertex_selected_slot(self, index: object) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Qt slot wrapper for vertex_selected signal."""
        self._on_vertex_selected(index=index)

    def _on_vertex_selected(self, *, index: object) -> None:
        """Highlight matching coordinate row when canvas vertex is selected."""
        if not shiboken6.isValid(self):
            return
        if isinstance(index, int):
            self._coordinate_list.set_selected_vertex(index=index)
        elif index is None:
            self._coordinate_list._selected_index = None
            self._coordinate_list._apply_row_selection_styles()

    @property
    def coordinate_list(self) -> CoordinateListWidget:
        """Get the embedded CoordinateListWidget."""
        return self._coordinate_list

    @property
    def _spinners(self) -> list[tuple[object, object]]:
        """Compatibility property forwarding to coordinate list spinners."""
        return [(s[0], s[1]) for s in self._coordinate_list._spinners]

    def refresh(self) -> None:
        """Reload form data from current walkbox model."""
        if not shiboken6.isValid(self):
            return
        walkbox = self._context.scene.player.walkbox
        if walkbox is not None:
            count = len(walkbox.vertices) if walkbox.vertices else 0
            self._info_label.setText(f"Total Vertices: {count}")
            self._coordinate_list.refresh()
        else:
            self._info_label.setText("Total Vertices: 0")
