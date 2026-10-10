"""WalkboxInspector providing numeric coordinate editors for walkbox polygon."""

from PySide6.QtWidgets import (
    QDoubleSpinBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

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
        self._layout = QVBoxLayout(self)

        self._info_label = QLabel(self)
        self._layout.addWidget(self._info_label)

        self._vertices_group = QGroupBox("Polygon Vertices", self)
        self._vertices_layout = QFormLayout(self._vertices_group)
        self._layout.addWidget(self._vertices_group)
        self._layout.addStretch()

        self._spinners: list[tuple[QDoubleSpinBox, QDoubleSpinBox]] = []
        self.refresh()

    def refresh(self) -> None:
        """Reload form data from current walkbox model."""
        walkbox = self._context.scene.player.walkbox
        self._info_label.setText(f"Total Vertices: {len(walkbox.vertices)}")

        # In-place update when vertex count matches to prevent deleting active event dispatchers
        if len(self._spinners) == len(walkbox.vertices):
            for (x_spin, y_spin), vertex in zip(self._spinners, walkbox.vertices, strict=False):
                x_spin.blockSignals(True)
                y_spin.blockSignals(True)
                x_spin.setValue(vertex.x)
                y_spin.setValue(vertex.y)
                x_spin.blockSignals(False)
                y_spin.blockSignals(False)
            return

        # Reconstruct rows only when vertex count actually changed
        while self._vertices_layout.rowCount() > 0:
            self._vertices_layout.removeRow(0)
        self._spinners.clear()

        for i, vertex in enumerate(walkbox.vertices):
            row_widget = QWidget(self)
            row_layout = QHBoxLayout(row_widget)
            row_layout.setContentsMargins(0, 0, 0, 0)

            x_spin = QDoubleSpinBox(row_widget)
            x_spin.setRange(-9999.0, 9999.0)
            x_spin.setValue(vertex.x)

            y_spin = QDoubleSpinBox(row_widget)
            y_spin.setRange(-9999.0, 9999.0)
            y_spin.setValue(vertex.y)

            x_spin.valueChanged.connect(self._on_spinner_changed)
            y_spin.valueChanged.connect(self._on_spinner_changed)

            row_layout.addWidget(QLabel("X:", row_widget))
            row_layout.addWidget(x_spin)
            row_layout.addWidget(QLabel("Y:", row_widget))
            row_layout.addWidget(y_spin)

            self._vertices_layout.addRow(f"Vertex {i}:", row_widget)
            self._spinners.append((x_spin, y_spin))

    def _on_spinner_changed(self) -> None:
        """Collect spinner coordinates and dispatch to DocumentContext."""
        new_coords = [(x_spin.value(), y_spin.value()) for x_spin, y_spin in self._spinners]
        self._context.update_walkbox_vertices(vertices=new_coords)
