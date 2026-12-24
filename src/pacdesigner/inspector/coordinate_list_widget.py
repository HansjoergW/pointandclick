"""Reusable coordinate list editing widget with inline reordering, deletion, and insertion controls."""

from collections.abc import Callable
from typing import Protocol, runtime_checkable

import shiboken6
from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.inspector.numeric_spinbox import InspectorSpinBox


@runtime_checkable
class CoordinateListAdapterProtocol(Protocol):
    """Protocol abstracting ordered 2D integer virtual-pixel coordinate collections."""

    def get_coordinates(self) -> list[tuple[int, int]]:
        """Get list of (x, y) integer virtual-pixel coordinates."""
        ...

    def update_coordinate(self, *, index: int, coord: tuple[int, int]) -> None:
        """Update a single coordinate in the underlying model in-memory."""
        ...

    def min_coordinates(self) -> int:
        """Get the minimum allowable coordinate count."""
        ...

    def connect_changed(self, *, slot: Callable[[], None]) -> None:
        """Connect model change notification signal to slot."""
        ...

    def create_move_command(
        self,
        *,
        index: int,
        old_coord: tuple[int, int],
        new_coord: tuple[int, int],
    ) -> None:
        """Commit an atomic move command to document context."""
        ...

    def create_insert_command(
        self,
        *,
        index: int,
        coord: tuple[int, int],
    ) -> None:
        """Commit an insert command to document context."""
        ...

    def create_delete_command(
        self,
        *,
        index: int,
        deleted_coord: tuple[int, int],
    ) -> None:
        """Commit a delete command to document context."""
        ...

    def create_reorder_command(
        self,
        *,
        from_index: int,
        to_index: int,
    ) -> None:
        """Commit a reorder command to document context."""
        ...


class CoordinateListWidget(QWidget):
    """Reusable widget for inspecting, reordering, and editing coordinate sequences."""

    vertex_selected = Signal(int)

    def __init__(
        self,
        *,
        adapter: CoordinateListAdapterProtocol,
        label_prefix: str = "#",
        add_button_label: str = "+ Add Point",
        parent: QWidget | None = None,
    ) -> None:
        """Initialize CoordinateListWidget.

        Args:
            adapter: Data adapter conforming to CoordinateListAdapterProtocol.
            label_prefix: Prefix for coordinate index labels.
            add_button_label: Text for the bottom append button.
            parent: Optional parent widget.
        """
        super().__init__(parent)
        self._adapter: CoordinateListAdapterProtocol = adapter
        self._label_prefix: str = label_prefix
        self._add_button_label: str = add_button_label

        self._spinners: list[tuple[QSpinBox, QSpinBox]] = []
        self._start_values: list[tuple[int, int]] = []
        self._row_widgets: list[QWidget] = []
        self._up_buttons: list[QPushButton] = []
        self._down_buttons: list[QPushButton] = []
        self._del_buttons: list[QPushButton] = []
        self._selected_index: int | None = None
        self._is_updating: bool = False
        self._in_realtime_update: bool = False

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(4)

        self._rows_container = QVBoxLayout()
        self._rows_container.setContentsMargins(0, 0, 0, 0)
        self._rows_container.setSpacing(2)
        self._layout.addLayout(self._rows_container)

        self._add_btn = QPushButton(self._add_button_label, self)
        self._add_btn.clicked.connect(self._on_add_coordinate)
        self._layout.addWidget(self._add_btn)

        self._adapter.connect_changed(slot=self.refresh)
        self.refresh()

    def set_selected_vertex(self, *, index: int) -> None:
        """Highlight a coordinate row from external canvas selection.

        Args:
            index: Coordinate index to select.
        """
        if 0 <= index < len(self._row_widgets):
            self._selected_index = index
            self._apply_row_selection_styles()
            from PySide6.QtWidgets import QScrollArea

            parent = self.parentWidget()
            while parent is not None:
                if isinstance(parent, QScrollArea):
                    parent.ensureWidgetVisible(self._row_widgets[index])
                    break
                parent = parent.parentWidget()

    def refresh(self) -> None:
        """Reload rows from adapter model."""
        if not shiboken6.isValid(self):
            return

        coords = self._adapter.get_coordinates()

        if len(self._spinners) == len(coords) and all(
            shiboken6.isValid(xs) and shiboken6.isValid(ys) for xs, ys in self._spinners
        ):
            self._is_updating = True
            try:
                for (x_spin, y_spin), (cx, cy) in zip(self._spinners, coords, strict=False):
                    x_spin.blockSignals(True)
                    y_spin.blockSignals(True)
                    x_spin.setValue(cx)
                    y_spin.setValue(cy)
                    x_spin.blockSignals(False)
                    y_spin.blockSignals(False)
                if not self._in_realtime_update:
                    self._start_values = list(coords)
                self._update_inline_button_states(count=len(coords))
                self._apply_row_selection_styles()
            finally:
                self._is_updating = False
            return

        self._rebuild_rows(coords=coords)

    def _clear_rows_container(self) -> None:
        """Remove all existing row widgets from layout."""
        while self._rows_container.count() > 0:
            item = self._rows_container.takeAt(0)
            if item is not None:
                w = item.widget()
                if w is not None:
                    w.deleteLater()

        self._spinners.clear()
        self._start_values.clear()
        self._row_widgets.clear()
        self._up_buttons.clear()
        self._down_buttons.clear()
        self._del_buttons.clear()

    def _create_row_spinbox(self, *, value: int, index: int) -> QSpinBox:
        """Create and configure an integer virtual-pixel coordinate spinbox."""
        spin = InspectorSpinBox(parent=self)
        spin.setKeyboardTracking(False)
        spin.setRange(-9999, 9999)
        spin.setValue(value)
        spin.valueChanged.connect(self._create_realtime_handler(index=index))
        spin.editingFinished.connect(self._create_commit_handler(index=index))
        return spin

    def _build_row_widget(self, *, index: int, coord: tuple[int, int]) -> QWidget:
        """Construct a single row widget with label, spinboxes, and inline action buttons."""
        cx, cy = coord
        row_widget = QWidget(self)
        row_layout = QHBoxLayout(row_widget)
        row_layout.setContentsMargins(2, 2, 2, 2)
        row_layout.setSpacing(4)

        prefix_sep = " " if not self._label_prefix.endswith("#") else ""
        lbl = QLabel(f"{self._label_prefix}{prefix_sep}{index}:", row_widget)
        lbl.setMinimumWidth(42)

        x_spin = self._create_row_spinbox(value=cx, index=index)
        y_spin = self._create_row_spinbox(value=cy, index=index)

        up_btn = QPushButton("▲", row_widget)
        up_btn.setFixedWidth(24)
        up_btn.clicked.connect(self._create_move_up_handler(index=index))

        down_btn = QPushButton("▼", row_widget)
        down_btn.setFixedWidth(24)
        down_btn.clicked.connect(self._create_move_down_handler(index=index))

        del_btn = QPushButton("✕", row_widget)
        del_btn.setFixedWidth(24)
        del_btn.clicked.connect(self._create_delete_handler(index=index))

        row_layout.addWidget(lbl)
        row_layout.addWidget(x_spin)
        row_layout.addWidget(y_spin)
        row_layout.addWidget(up_btn)
        row_layout.addWidget(down_btn)
        row_layout.addWidget(del_btn)

        row_widget.mousePressEvent = lambda event, idx=index: self._on_row_clicked(index=idx)

        self._row_widgets.append(row_widget)
        self._spinners.append((x_spin, y_spin))
        self._start_values.append((cx, cy))
        self._up_buttons.append(up_btn)
        self._down_buttons.append(down_btn)
        self._del_buttons.append(del_btn)
        return row_widget

    def _rebuild_rows(self, *, coords: list[tuple[int, int]]) -> None:
        """Reconstruct all row widgets when coordinate count changes."""
        self._is_updating = True
        try:
            self._clear_rows_container()
            for i, coord in enumerate(coords):
                row_widget = self._build_row_widget(index=i, coord=coord)
                self._rows_container.addWidget(row_widget)

            self._update_inline_button_states(count=len(coords))
            self._apply_row_selection_styles()
        finally:
            self._is_updating = False

    def _update_inline_button_states(self, *, count: int) -> None:
        """Enable or disable inline row action buttons based on position and min count."""
        min_allowed = self._adapter.min_coordinates()
        for idx in range(count):
            self._up_buttons[idx].setEnabled(idx > 0)
            self._down_buttons[idx].setEnabled(idx < count - 1)
            self._del_buttons[idx].setEnabled(count > min_allowed)

    def _apply_row_selection_styles(self) -> None:
        """Update visual styling for selected row."""
        for idx, row in enumerate(self._row_widgets):
            if idx == self._selected_index:
                row.setStyleSheet("background-color: rgba(60, 120, 216, 0.25); border-radius: 3px;")
            else:
                row.setStyleSheet("")

    def _on_row_clicked(self, *, index: int) -> None:
        """Select row on click and emit vertex_selected signal."""
        self._selected_index = index
        self._apply_row_selection_styles()
        self.vertex_selected.emit(index)

    def _create_realtime_handler(self, *, index: int) -> Callable[[], None]:
        """Return slot for real-time coordinate dispatch without creating undo commands."""

        def handler() -> None:
            if self._is_updating or index >= len(self._spinners):
                return
            x_val = self._spinners[index][0].value()
            y_val = self._spinners[index][1].value()
            self._selected_index = index
            self._apply_row_selection_styles()
            self.vertex_selected.emit(index)
            self._in_realtime_update = True
            try:
                self._adapter.update_coordinate(index=index, coord=(x_val, y_val))
            finally:
                self._in_realtime_update = False

        return handler

    def _create_commit_handler(self, *, index: int) -> Callable[[], None]:
        """Return slot for committing an atomic move command on editingFinished."""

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

    def _create_move_up_handler(self, *, index: int) -> Callable[[], None]:
        """Return slot for swapping coordinate with previous index."""

        def handler() -> None:
            if index > 0:
                self._adapter.create_reorder_command(from_index=index, to_index=index - 1)
                self.set_selected_vertex(index=index - 1)
                self.vertex_selected.emit(index - 1)

        return handler

    def _create_move_down_handler(self, *, index: int) -> Callable[[], None]:
        """Return slot for swapping coordinate with next index."""

        def handler() -> None:
            coords = self._adapter.get_coordinates()
            if index < len(coords) - 1:
                self._adapter.create_reorder_command(from_index=index, to_index=index + 1)
                self.set_selected_vertex(index=index + 1)
                self.vertex_selected.emit(index + 1)

        return handler

    def _create_delete_handler(self, *, index: int) -> Callable[[], None]:
        """Return slot for deleting coordinate at index."""

        def handler() -> None:
            coords = self._adapter.get_coordinates()
            if len(coords) <= self._adapter.min_coordinates():
                return
            del_coord = coords[index]
            self._adapter.create_delete_command(index=index, deleted_coord=del_coord)
            new_count = len(coords) - 1
            if new_count > 0:
                new_sel = min(index, new_count - 1)
                self.set_selected_vertex(index=new_sel)
                self.vertex_selected.emit(new_sel)

        return handler

    def _on_add_coordinate(self) -> None:
        """Insert a new coordinate with intelligent offset based on current selection."""
        coords = self._adapter.get_coordinates()
        if not coords:
            self._adapter.create_insert_command(index=0, coord=(100, 100))
            self.set_selected_vertex(index=0)
            self.vertex_selected.emit(0)
            return

        sel_idx = self._selected_index if self._selected_index is not None else len(coords) - 1
        sel_idx = max(0, min(sel_idx, len(coords) - 1))

        if sel_idx < len(coords) - 1:
            p1 = coords[sel_idx]
            p2 = coords[sel_idx + 1]
            new_coord = (round((p1[0] + p2[0]) / 2.0), round((p1[1] + p2[1]) / 2.0))
            insert_idx = sel_idx + 1
        else:
            last_x, last_y = coords[-1]
            new_coord = (last_x + 50, last_y)
            insert_idx = len(coords)

        self._adapter.create_insert_command(index=insert_idx, coord=new_coord)
        self.set_selected_vertex(index=insert_idx)
        self.vertex_selected.emit(insert_idx)
