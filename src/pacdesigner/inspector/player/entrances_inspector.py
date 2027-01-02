"""EntrancesInspector table widget allowing adding, editing, and deleting scene transitions."""

from typing import Literal, cast

import shiboken6
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QHeaderView,
    QInputDialog,
    QLabel,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.commands.scene_property_commands import RemoveEntranceCommand, SetEntranceCommand
from pacdesigner.inspector.numeric_spinbox import InspectorSpinBox
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.interactions.models import EntranceModel
from pacframework.core.navigation.pixel_geometry import PixelPoint


class EntrancesInspector(QWidget):
    """Table editor for scene entrances transitions."""

    def __init__(self, *, context: DocumentContext, parent: QWidget | None = None) -> None:
        """Initialize EntrancesInspector.

        Args:
            context: DocumentContext reference.
            parent: Parent widget.
        """
        super().__init__(parent)
        self._context: DocumentContext = context
        self._is_previewing: bool = False
        self._preview_entrance_origins: dict[str, EntranceModel] = {}

        self._layout = QVBoxLayout(self)
        header = QLabel("<h3>Scene Entrances</h3>", self)
        self._layout.addWidget(header)

        self._table = QTableWidget(self)
        self._table.setColumnCount(4)
        self._table.setHorizontalHeaderLabels(["Entrance ID", "X", "Y", "Direction"])
        header_view = self._table.horizontalHeader()
        if header_view:
            header_view.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
            header_view.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
            header_view.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
            header_view.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)

        self._layout.addWidget(self._table)

        btn_layout = QHBoxLayout()
        add_btn = QPushButton("Add Entrance...", self)
        add_btn.clicked.connect(self._on_add_entrance)
        remove_btn = QPushButton("Remove Entrance", self)
        remove_btn.clicked.connect(self._on_remove_entrance)

        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(remove_btn)
        self._layout.addLayout(btn_layout)

        self.refresh()

    def refresh(self) -> None:
        """Populate entrances table from scene model."""
        if not shiboken6.isValid(self) or self._is_previewing:
            return
        entrances = self._context.scene.player.entrances or {}
        self._table.blockSignals(True)
        self._table.setRowCount(len(entrances))

        for row, (ent_id, ent_model) in enumerate(sorted(entrances.items())):
            id_item = QTableWidgetItem(ent_id)
            id_item.setFlags(id_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self._table.setItem(row, 0, id_item)

            # X Coordinate Spinbox
            x_spin = InspectorSpinBox(parent=self._table)
            x_spin.setRange(-10000, 10000)
            x_spin.setValue(ent_model.position.x)
            x_spin.valueChanged.connect(lambda _v, r=row: self._on_row_preview(row_idx=r))
            x_spin.editingFinished.connect(lambda r=row: self._on_row_edited(row_idx=r))
            self._table.setCellWidget(row, 1, x_spin)

            # Y Coordinate Spinbox
            y_spin = InspectorSpinBox(parent=self._table)
            y_spin.setRange(-10000, 10000)
            y_spin.setValue(ent_model.position.y)
            y_spin.valueChanged.connect(lambda _v, r=row: self._on_row_preview(row_idx=r))
            y_spin.editingFinished.connect(lambda r=row: self._on_row_edited(row_idx=r))
            self._table.setCellWidget(row, 2, y_spin)

            # Direction Combobox
            dir_combo = QComboBox(self._table)
            dir_combo.addItems(["", "left", "right", "up", "down"])
            if ent_model.direction:
                dir_combo.setCurrentText(ent_model.direction)
            dir_combo.currentTextChanged.connect(lambda _, r=row: self._on_row_edited(row_idx=r))
            self._table.setCellWidget(row, 3, dir_combo)

        self._table.blockSignals(False)

    def _on_row_preview(self, *, row_idx: int) -> None:
        """Live-preview entrance coordinate edits on canvas without pushing an undo command."""
        id_item = self._table.item(row_idx, 0)
        if not id_item:
            return
        ent_id = id_item.text()
        entrances = self._context.scene.player.entrances
        if entrances is None or ent_id not in entrances:
            return
        x_widget = self._table.cellWidget(row_idx, 1)
        y_widget = self._table.cellWidget(row_idx, 2)
        if not isinstance(x_widget, QSpinBox) or not isinstance(y_widget, QSpinBox):
            return
        if ent_id not in self._preview_entrance_origins:
            self._preview_entrance_origins[ent_id] = entrances[ent_id].model_copy(deep=True)
        self._is_previewing = True
        try:
            entrances[ent_id].position = PixelPoint(x=x_widget.value(), y=y_widget.value())
            self._context.environment_changed.emit()
        finally:
            self._is_previewing = False

    def _on_row_edited(self, *, row_idx: int) -> None:
        """Update entrance model when cell widget values change."""
        id_item = self._table.item(row_idx, 0)
        if not id_item:
            return
        ent_id = id_item.text()

        x_widget = self._table.cellWidget(row_idx, 1)
        y_widget = self._table.cellWidget(row_idx, 2)
        dir_widget = self._table.cellWidget(row_idx, 3)

        if not isinstance(x_widget, QSpinBox) or not isinstance(y_widget, QSpinBox):
            return

        direction_val = dir_widget.currentText() if isinstance(dir_widget, QComboBox) else None
        direction_type = (
            cast(Literal["left", "right", "up", "down"], direction_val)
            if direction_val in {"left", "right", "up", "down"}
            else None
        )

        new_ent = EntranceModel(
            position=PixelPoint(x=x_widget.value(), y=y_widget.value()),
            direction=direction_type,
        )

        entrances = self._context.scene.player.entrances
        if entrances is not None and ent_id in self._preview_entrance_origins:
            entrances[ent_id] = self._preview_entrance_origins.pop(ent_id)
        if entrances is not None and entrances.get(ent_id) == new_ent:
            return

        cmd = SetEntranceCommand(context=self._context, entrance_id=ent_id, entrance=new_ent)
        self._context.push_command(command=cmd)

    def _on_add_entrance(self) -> None:
        """Prompt for entrance ID and instantiate new entrance."""
        ent_id, ok = QInputDialog.getText(self, "Add Scene Entrance", "Entrance ID (e.g. 'from_hallway'):")
        if not ok or not ent_id.strip():
            return

        ent_id = ent_id.strip()
        entrances = self._context.scene.player.entrances or {}
        if ent_id in entrances:
            QMessageBox.warning(self, "Duplicate ID", f"An entrance with ID '{ent_id}' already exists.")
            return

        default_ent = EntranceModel(position=PixelPoint(x=100, y=100), direction="right")
        cmd = SetEntranceCommand(context=self._context, entrance_id=ent_id, entrance=default_ent)
        self._context.push_command(command=cmd)
        self.refresh()

    def _on_remove_entrance(self) -> None:
        """Remove selected entrance from scene."""
        current_row = self._table.currentRow()
        if current_row < 0:
            return

        id_item = self._table.item(current_row, 0)
        if not id_item:
            return
        ent_id = id_item.text()

        cmd = RemoveEntranceCommand(context=self._context, entrance_id=ent_id)
        self._context.push_command(command=cmd)
        self.refresh()
