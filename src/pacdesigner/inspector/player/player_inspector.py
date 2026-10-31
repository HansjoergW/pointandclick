"""PlayerInspector configuring player start position, state, and perspective scaling."""

from PySide6.QtWidgets import (
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.commands.scene_property_commands import UpdatePlayerPropertyCommand
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.geometry import Point
from pacframework.core.scene.models import PerspectiveScalingModel


class PlayerInspector(QWidget):
    """Property editor for player spawn coordinates, action, and scene-level perspective scaling."""

    def __init__(self, *, context: DocumentContext, parent: QWidget | None = None) -> None:
        """Initialize PlayerInspector.

        Args:
            context: DocumentContext reference.
            parent: Parent widget.
        """
        super().__init__(parent)
        self._context: DocumentContext = context

        self._layout = QVBoxLayout(self)
        self._form = QFormLayout()
        self._layout.addLayout(self._form)

        header = QLabel("<h3>Player Configuration</h3>", self)
        self._form.addRow(header)

        # Start position (X, Y)
        pos_layout = QHBoxLayout()
        self._x_spin = QDoubleSpinBox(self)
        self._x_spin.setRange(-10000.0, 10000.0)
        self._x_spin.setPrefix("X: ")
        self._x_spin.editingFinished.connect(self._on_values_committed)

        self._y_spin = QDoubleSpinBox(self)
        self._y_spin.setRange(-10000.0, 10000.0)
        self._y_spin.setPrefix("Y: ")
        self._y_spin.editingFinished.connect(self._on_values_committed)

        pos_layout.addWidget(self._x_spin)
        pos_layout.addWidget(self._y_spin)
        self._form.addRow("Start Position:", pos_layout)

        # Initial action
        self._action_combo = QComboBox(self)
        self._action_combo.addItems(["wait", "idle", "walk", "custom"])
        self._action_combo.currentTextChanged.connect(self._on_values_committed)
        self._form.addRow("Initial Action:", self._action_combo)

        # Perspective scaling box
        self._scaling_box = QGroupBox("Scene Perspective Scaling", self)
        self._scaling_box.setCheckable(True)
        self._scaling_box.toggled.connect(lambda checked: self._on_scaling_toggled(checked=checked))
        scale_form = QFormLayout(self._scaling_box)

        self._y_near_spin = QDoubleSpinBox(self._scaling_box)
        self._y_near_spin.setRange(-5000.0, 5000.0)
        self._y_near_spin.editingFinished.connect(self._on_values_committed)
        scale_form.addRow("Y Near (Foreground):", self._y_near_spin)

        self._scale_near_spin = QDoubleSpinBox(self._scaling_box)
        self._scale_near_spin.setRange(0.01, 10.0)
        self._scale_near_spin.setSingleStep(0.05)
        self._scale_near_spin.editingFinished.connect(self._on_values_committed)
        scale_form.addRow("Scale Near:", self._scale_near_spin)

        self._y_far_spin = QDoubleSpinBox(self._scaling_box)
        self._y_far_spin.setRange(-5000.0, 5000.0)
        self._y_far_spin.editingFinished.connect(self._on_values_committed)
        scale_form.addRow("Y Far (Background):", self._y_far_spin)

        self._scale_far_spin = QDoubleSpinBox(self._scaling_box)
        self._scale_far_spin.setRange(0.01, 10.0)
        self._scale_far_spin.setSingleStep(0.05)
        self._scale_far_spin.editingFinished.connect(self._on_values_committed)
        scale_form.addRow("Scale Far:", self._scale_far_spin)

        self._layout.addWidget(self._scaling_box)
        self._layout.addStretch()

        self.refresh()

    def refresh(self) -> None:
        """Update fields from player scene model."""
        player = self._context.scene.player

        self._x_spin.blockSignals(True)
        self._y_spin.blockSignals(True)
        if player.start_point is not None:
            self._x_spin.setValue(player.start_point.x)
            self._y_spin.setValue(player.start_point.y)
        else:
            self._x_spin.setValue(0.0)
            self._y_spin.setValue(0.0)
        self._x_spin.blockSignals(False)
        self._y_spin.blockSignals(False)

        self._action_combo.blockSignals(True)
        current_action = player.initial_action or "wait"
        if self._action_combo.findText(current_action) < 0:
            self._action_combo.addItem(current_action)
        self._action_combo.setCurrentText(current_action)
        self._action_combo.blockSignals(False)

        scaling = player.perspective_scaling
        self._scaling_box.blockSignals(True)
        self._scaling_box.setChecked(scaling is not None)
        self._scaling_box.blockSignals(False)

        if scaling is not None:
            self._y_near_spin.blockSignals(True)
            self._y_near_spin.setValue(scaling.y_near)
            self._y_near_spin.blockSignals(False)

            self._scale_near_spin.blockSignals(True)
            self._scale_near_spin.setValue(scaling.scale_near)
            self._scale_near_spin.blockSignals(False)

            self._y_far_spin.blockSignals(True)
            self._y_far_spin.setValue(scaling.y_far)
            self._y_far_spin.blockSignals(False)

            self._scale_far_spin.blockSignals(True)
            self._scale_far_spin.setValue(scaling.scale_far)
            self._scale_far_spin.blockSignals(False)

    def _on_scaling_toggled(self, *, checked: bool) -> None:
        """Handle toggle of perspective scaling checkbox."""
        if checked:
            new_scaling = PerspectiveScalingModel(
                y_near=self._y_near_spin.value() or 100.0,
                scale_near=self._scale_near_spin.value() or 1.0,
                y_far=self._y_far_spin.value() or 300.0,
                scale_far=self._scale_far_spin.value() or 0.5,
            )
            cmd = UpdatePlayerPropertyCommand(context=self._context, perspective_scaling=new_scaling)
            self._context.push_command(command=cmd)
        else:
            cmd = UpdatePlayerPropertyCommand(context=self._context, clear_perspective_scaling=True)
            self._context.push_command(command=cmd)
        self.refresh()

    def _on_values_committed(self) -> None:
        """Handle editing finished on coordinate and parameter spinboxes."""
        new_start = Point(x=self._x_spin.value(), y=self._y_spin.value())
        new_action = self._action_combo.currentText()

        new_scaling: PerspectiveScalingModel | None = None
        if self._scaling_box.isChecked():
            new_scaling = PerspectiveScalingModel(
                y_near=self._y_near_spin.value(),
                scale_near=self._scale_near_spin.value(),
                y_far=self._y_far_spin.value(),
                scale_far=self._scale_far_spin.value(),
            )

        cmd = UpdatePlayerPropertyCommand(
            context=self._context,
            start_point=new_start,
            initial_action=new_action,
            perspective_scaling=new_scaling,
            clear_perspective_scaling=not self._scaling_box.isChecked(),
        )
        self._context.push_command(command=cmd)
        self.refresh()
