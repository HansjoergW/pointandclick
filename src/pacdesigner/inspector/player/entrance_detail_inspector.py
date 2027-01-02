"""Individual entrance inspector for editing target entrance coordinates and properties."""

import shiboken6
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QLabel,
    QLineEdit,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.commands.scene_property_commands import SetEntranceCommand
from pacdesigner.inspector.numeric_spinbox import InspectorSpinBox
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.interactions.models import EntranceModel
from pacframework.core.navigation.pixel_geometry import PixelPoint


class EntranceDetailInspector(QWidget):
    """Inspector form for an individual scene entrance."""

    def __init__(self, *, entrance_name: str, context: DocumentContext, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._entrance_name = entrance_name
        self._context = context
        self._is_previewing: bool = False
        self._preview_entrance_origin: EntranceModel | None = None

        self._setup_ui()
        self._load_data()
        self._context.scene_loaded.connect(self._load_data)
        self._context.environment_changed.connect(self._load_data)
        self._context.entrances_changed.connect(self._load_data)

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        title = QLabel(f"<b>Entrance: {self._entrance_name}</b>")
        layout.addWidget(title)

        form = QFormLayout()

        self._initial_action_edit = QLineEdit()
        self._initial_action_edit.editingFinished.connect(self._on_property_changed)
        form.addRow("Initial Action:", self._initial_action_edit)

        self._x_spin = InspectorSpinBox()
        self._x_spin.setRange(-9999, 9999)
        self._x_spin.valueChanged.connect(lambda _v: self._on_position_preview())
        self._x_spin.editingFinished.connect(self._on_property_changed)
        form.addRow("Position X:", self._x_spin)

        self._y_spin = InspectorSpinBox()
        self._y_spin.setRange(-9999, 9999)
        self._y_spin.valueChanged.connect(lambda _v: self._on_position_preview())
        self._y_spin.editingFinished.connect(self._on_property_changed)
        form.addRow("Position Y:", self._y_spin)

        self._direction_combo = QComboBox()
        for d in ("left", "right", "up", "down"):
            self._direction_combo.addItem(d, d)
        self._direction_combo.currentIndexChanged.connect(self._on_property_changed)
        form.addRow("Facing Direction:", self._direction_combo)

        layout.addLayout(form)

    def refresh(self) -> None:
        """Reload entrance fields from the active DocumentContext."""
        if not shiboken6.isValid(self) or self._is_previewing:
            return
        self._load_data()

    def _load_data(self) -> None:
        if self._is_previewing:
            return
        entrances = self._context.scene.player.entrances if self._context.scene.player else {}
        entrance = entrances.get(self._entrance_name) if entrances else None
        if not entrance:
            return

        widgets = (self._initial_action_edit, self._x_spin, self._y_spin, self._direction_combo)
        for widget in widgets:
            widget.blockSignals(True)
        try:
            self._initial_action_edit.setText(entrance.initial_action or "")
            self._x_spin.setValue(entrance.position.x)
            self._y_spin.setValue(entrance.position.y)
            idx = self._direction_combo.findData(entrance.direction)
            if idx >= 0:
                self._direction_combo.setCurrentIndex(idx)
        finally:
            for widget in widgets:
                widget.blockSignals(False)

    def _on_position_preview(self) -> None:
        """Live-preview entrance position edits on canvas without pushing an undo command."""
        entrances = self._context.scene.player.entrances if self._context.scene.player else None
        entrance = entrances.get(self._entrance_name) if entrances else None
        if not entrance:
            return
        if self._preview_entrance_origin is None:
            self._preview_entrance_origin = entrance.model_copy(deep=True)
        self._is_previewing = True
        try:
            entrance.position = PixelPoint(x=self._x_spin.value(), y=self._y_spin.value())
            self._context.environment_changed.emit()
        finally:
            self._is_previewing = False

    def _on_property_changed(self) -> None:
        entrances = self._context.scene.player.entrances if self._context.scene.player else None
        old_entrance = entrances.get(self._entrance_name) if entrances else None
        if not old_entrance or entrances is None:
            self._preview_entrance_origin = None
            return

        if self._preview_entrance_origin is not None:
            entrances[self._entrance_name] = self._preview_entrance_origin
            old_entrance = self._preview_entrance_origin
            self._preview_entrance_origin = None

        new_entrance = EntranceModel(
            initial_action=self._initial_action_edit.text().strip() or None,
            position=PixelPoint(x=self._x_spin.value(), y=self._y_spin.value()),
            direction=self._direction_combo.currentData(),
        )
        if old_entrance == new_entrance:
            return

        cmd = SetEntranceCommand(
            context=self._context,
            entrance_id=self._entrance_name,
            entrance=new_entrance,
        )
        self._context.push_command(command=cmd)
