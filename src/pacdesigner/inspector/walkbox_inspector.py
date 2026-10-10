"""WalkboxInspector providing numeric coordinate editors for walkbox polygon."""

from PySide6.QtWidgets import (
    QGroupBox,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.inspector.polygon_adapters import WalkboxPolygonAdapter
from pacdesigner.inspector.polygon_detail_widget import PolygonDetailWidget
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
        self._polygon_detail = PolygonDetailWidget(adapter=self._adapter, parent=self._vertices_group)
        group_layout.addWidget(self._polygon_detail)
        self._layout.addWidget(self._vertices_group)
        self._layout.addStretch()

        self.refresh()

    @property
    def polygon_detail(self) -> PolygonDetailWidget:
        """Get the embedded PolygonDetailWidget."""
        return self._polygon_detail

    @property
    def _spinners(self) -> list[tuple[object, object]]:
        """Compatibility property forwarding to polygon detail spinners."""
        return [(s[0], s[1]) for s in self._polygon_detail._spinners]

    def refresh(self) -> None:
        """Reload form data from current walkbox model."""
        walkbox = self._context.scene.player.walkbox
        if walkbox is not None:
            count = len(walkbox.vertices) if walkbox.vertices else 0
            self._info_label.setText(f"Total Vertices: {count}")
            self._polygon_detail.refresh()
        else:
            self._info_label.setText("Total Vertices: 0")
