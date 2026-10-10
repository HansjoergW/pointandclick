"""Reusable widget for inspecting, reordering, and editing polygon vertices."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QDoubleSpinBox,
    QHBoxLayout,
    QHeaderView,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.inspector.polygon_adapters import PolygonAdapterProtocol


class PolygonDetailWidget(QWidget):
    """Reusable widget for inspecting, reordering, and editing polygon vertices."""

    vertex_selected = Signal(int)

    def __init__(
        self,
        *,
        adapter: PolygonAdapterProtocol,
        parent: QWidget | None = None,
    ) -> None:
        """Initialize PolygonDetailWidget.

        Args:
            adapter: Data adapter conforming to PolygonAdapterProtocol.
            parent: Optional parent widget.
        """
        super().__init__(parent)
        self._adapter: PolygonAdapterProtocol = adapter
        self._spinners: list[tuple[QDoubleSpinBox, QDoubleSpinBox]] = []
        self._start_values: list[tuple[float, float]] = []
        self._is_updating: bool = False

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Table showing vertices
        self._table = QTableWidget(self)
        self._table.setColumnCount(3)
        self._table.setHorizontalHeaderLabels(["#", "X", "Y"])
        header = self._table.horizontalHeader()
        if header:
            header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
            header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
            header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self._table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self._table.itemSelectionChanged.connect(self._on_table_selection_changed)
        layout.addWidget(self._table)

        # Action Buttons toolbar
        btn_layout = QHBoxLayout()
        btn_layout.setContentsMargins(0, 0, 0, 0)
        self._add_btn = QPushButton("Add Point", self)
        self._del_btn = QPushButton("Delete Point", self)
        self._up_btn = QPushButton("Up", self)
        self._down_btn = QPushButton("Down", self)

        self._add_btn.clicked.connect(self._on_add_point)
        self._del_btn.clicked.connect(self._on_delete_point)
        self._up_btn.clicked.connect(self._on_move_up)
        self._down_btn.clicked.connect(self._on_move_down)

        btn_layout.addWidget(self._add_btn)
        btn_layout.addWidget(self._del_btn)
        btn_layout.addWidget(self._up_btn)
        btn_layout.addWidget(self._down_btn)
        layout.addLayout(btn_layout)

        self._adapter.connect_changed(slot=self.refresh)
        self.refresh()

    def set_selected_vertex(self, *, index: int) -> None:
        """Highlight and scroll to a vertex row from external canvas selection.

        Args:
            index: Vertex index to select.
        """
        if 0 <= index < self._table.rowCount():
            self._table.blockSignals(True)
            self._table.selectRow(index)
            self._table.blockSignals(False)

    def refresh(self) -> None:
        """Reload table rows from adapter model."""
        vertices = self._adapter.get_vertices()
        self._update_button_states(count=len(vertices))

        # In-place update when vertex count matches to preserve active spinboxes
        if len(self._spinners) == len(vertices):
            self._is_updating = True
            try:
                for (x_spin, y_spin), (vx, vy) in zip(self._spinners, vertices, strict=False):
                    x_spin.blockSignals(True)
                    y_spin.blockSignals(True)
                    x_spin.setValue(vx)
                    y_spin.setValue(vy)
                    x_spin.blockSignals(False)
                    y_spin.blockSignals(False)
            finally:
                self._is_updating = False
            return

        # Reconstruct rows when vertex count changed
        self._is_updating = True
        try:
            self._table.setRowCount(len(vertices))
            self._spinners.clear()
            self._start_values.clear()

            for i, (vx, vy) in enumerate(vertices):
                idx_item = QTableWidgetItem(str(i))
                idx_item.setFlags(idx_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self._table.setItem(i, 0, idx_item)

                x_spin = QDoubleSpinBox(self)
                x_spin.setRange(-9999.0, 9999.0)
                x_spin.setValue(vx)

                y_spin = QDoubleSpinBox(self)
                y_spin.setRange(-9999.0, 9999.0)
                y_spin.setValue(vy)

                x_spin.valueChanged.connect(self._create_realtime_handler(index=i))
                y_spin.valueChanged.connect(self._create_realtime_handler(index=i))
                x_spin.editingFinished.connect(self._create_commit_handler(index=i))
                y_spin.editingFinished.connect(self._create_commit_handler(index=i))

                self._table.setCellWidget(i, 1, x_spin)
                self._table.setCellWidget(i, 2, y_spin)
                self._spinners.append((x_spin, y_spin))
                self._start_values.append((vx, vy))
        finally:
            self._is_updating = False

    def _update_button_states(self, *, count: int) -> None:
        """Enable or disable mutation buttons based on vertex count constraints."""
        min_verts = self._adapter.min_vertices()
        self._del_btn.setEnabled(count > min_verts)

    def _on_table_selection_changed(self) -> None:
        """Emit vertex_selected when table row is selected."""
        rows = self._table.selectionModel().selectedRows() if self._table.selectionModel() else []
        if rows:
            self.vertex_selected.emit(rows[0].row())

    def _create_realtime_handler(self, *, index: int) -> object:
        """Return slot for real-time visual coordinate dispatch."""

        def handler() -> None:
            if self._is_updating or index >= len(self._spinners):
                return
            x_val = self._spinners[index][0].value()
            y_val = self._spinners[index][1].value()
            self._adapter.update_vertex(index=index, coord=(x_val, y_val))

        return handler

    def _create_commit_handler(self, *, index: int) -> object:
        """Return slot for committing an atomic undoable move command."""

        def handler() -> None:
            if self._is_updating or index >= len(self._spinners) or index >= len(self._start_values):
                return
            x_spin, y_spin = self._spinners[index]
            start_x, start_y = self._start_values[index]
            cur_x = x_spin.value()
            cur_y = y_spin.value()
            if (start_x, start_y) != (cur_x, cur_y):
                self._adapter.create_move_command(
                    index=index,
                    old_coord=(start_x, start_y),
                    new_coord=(cur_x, cur_y),
                )
                self._start_values[index] = (cur_x, cur_y)

        return handler

    def _on_add_point(self) -> None:
        """Insert midpoint between selected vertex and its neighbor."""
        verts = self._adapter.get_vertices()
        if not verts:
            self._adapter.create_insert_command(index=0, coord=(100.0, 100.0))
            return

        rows = self._table.selectionModel().selectedRows() if self._table.selectionModel() else []
        sel_idx = rows[0].row() if rows else len(verts) - 1
        next_idx = (sel_idx + 1) % len(verts)
        p1 = verts[sel_idx]
        p2 = verts[next_idx]
        midpoint = ((p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0)
        insert_idx = sel_idx + 1
        self._adapter.create_insert_command(index=insert_idx, coord=midpoint)
        self.set_selected_vertex(index=insert_idx)

    def _on_delete_point(self) -> None:
        """Delete selected vertex if above minimum threshold."""
        verts = self._adapter.get_vertices()
        if len(verts) <= self._adapter.min_vertices():
            return
        rows = self._table.selectionModel().selectedRows() if self._table.selectionModel() else []
        if not rows:
            return
        del_idx = rows[0].row()
        del_coord = verts[del_idx]
        self._adapter.create_delete_command(index=del_idx, deleted_coord=del_coord)

    def _on_move_up(self) -> None:
        """Move selected vertex up in list."""
        rows = self._table.selectionModel().selectedRows() if self._table.selectionModel() else []
        if not rows:
            return
        idx = rows[0].row()
        if idx > 0:
            self._adapter.create_reorder_command(from_index=idx, to_index=idx - 1)
            self.set_selected_vertex(index=idx - 1)

    def _on_move_down(self) -> None:
        """Move selected vertex down in list."""
        rows = self._table.selectionModel().selectedRows() if self._table.selectionModel() else []
        if not rows:
            return
        idx = rows[0].row()
        verts = self._adapter.get_vertices()
        if idx < len(verts) - 1:
            self._adapter.create_reorder_command(from_index=idx, to_index=idx + 1)
            self.set_selected_vertex(index=idx + 1)
