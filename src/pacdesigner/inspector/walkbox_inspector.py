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

            x_spin.editingFinished.connect(self._create_vertex_commit_handler(index=i))
            y_spin.editingFinished.connect(self._create_vertex_commit_handler(index=i))

            row_layout.addWidget(QLabel("X:", row_widget))
            row_layout.addWidget(x_spin)
            row_layout.addWidget(QLabel("Y:", row_widget))
            row_layout.addWidget(y_spin)

            self._vertices_layout.addRow(f"Vertex {i}:", row_widget)
            self._spinners.append((x_spin, y_spin))

    def _create_vertex_commit_handler(self, *, index: int) -> object:
        """Factory for index-specific vertex commit callback."""

        def handler() -> None:
            self._on_vertex_committed(index=index)

        return handler

    def _on_vertex_committed(self, *, index: int) -> None:
        """Push MoveWalkboxVertexCommand when spinner edits finish."""
        from pacdesigner.commands.vertex_commands import MoveWalkboxVertexCommand

        if index >= len(self._spinners):
            return
        x_spin, y_spin = self._spinners[index]
        new_coord = (x_spin.value(), y_spin.value())

        walkbox = self._context.scene.player.walkbox
        if not walkbox or index >= len(walkbox.vertices):
            return
        current_v = walkbox.vertices[index]
        if current_v.x == new_coord[0] and current_v.y == new_coord[1]:
            return

        cmd = MoveWalkboxVertexCommand(
            context=self._context,
            index=index,
            old_coord=(current_v.x, current_v.y),
            new_coord=new_coord,
            text=f"Move Walkbox Vertex {index}",
        )
        self._context.push_command(command=cmd)
