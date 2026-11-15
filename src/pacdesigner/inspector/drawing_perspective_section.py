"""DrawingPerspectiveSection providing collapsible perspective scaling controls for drawing models."""

from __future__ import annotations

from typing import TYPE_CHECKING

import shiboken6
from PySide6.QtCore import Slot
from PySide6.QtWidgets import QDoubleSpinBox, QFormLayout, QGroupBox, QVBoxLayout, QWidget

from pacdesigner.commands.drawing_perspective_commands import UpdateDrawingPerspectiveScalingCommand
from pacframework.core.scene.models import PerspectiveScalingModel
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel

if TYPE_CHECKING:
    from pacdesigner.state.document_context import DocumentContext


class DrawingPerspectiveSection(QWidget):
    """Collapsible card editing optional perspective scaling for scenery drawings."""

    def __init__(self, *, context: DocumentContext, parent: QWidget | None = None) -> None:
        """Initialize drawing perspective scaling card with checkable group box.

        Args:
            context: Active DocumentContext.
            parent: Optional parent Qt widget.
        """
        super().__init__(parent)
        self._context = context
        self._drawing_id: str | None = None

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)

        self._group_box = QGroupBox("Perspective Scaling", self)
        self._group_box.setCheckable(True)
        self._group_box.setChecked(False)
        self._group_box.toggled.connect(lambda chk: self._on_toggled(checked=chk))

        form_layout = QFormLayout(self._group_box)
        form_layout.setContentsMargins(8, 8, 8, 8)

        self._y_near_spin = QDoubleSpinBox(self._group_box)
        self._y_near_spin.setRange(0.0, 5000.0)
        self._y_near_spin.setSingleStep(5.0)
        self._y_near_spin.valueChanged.connect(self._on_value_changed)
        form_layout.addRow("Y Near:", self._y_near_spin)

        self._scale_near_spin = QDoubleSpinBox(self._group_box)
        self._scale_near_spin.setRange(0.01, 10.0)
        self._scale_near_spin.setSingleStep(0.05)
        self._scale_near_spin.valueChanged.connect(self._on_value_changed)
        form_layout.addRow("Scale Near:", self._scale_near_spin)

        self._y_far_spin = QDoubleSpinBox(self._group_box)
        self._y_far_spin.setRange(0.0, 5000.0)
        self._y_far_spin.setSingleStep(5.0)
        self._y_far_spin.valueChanged.connect(self._on_value_changed)
        form_layout.addRow("Y Far:", self._y_far_spin)

        self._scale_far_spin = QDoubleSpinBox(self._group_box)
        self._scale_far_spin.setRange(0.01, 10.0)
        self._scale_far_spin.setSingleStep(0.05)
        self._scale_far_spin.valueChanged.connect(self._on_value_changed)
        form_layout.addRow("Scale Far:", self._scale_far_spin)

        self._layout.addWidget(self._group_box)

        # Connect document context drawing change to refresh UI
        self._context.drawing_changed.connect(self._on_drawing_changed_slot)

    @Slot()
    def _on_drawing_changed_slot(self, drawing_id: str) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Qt slot wrapper for drawing_changed signal."""
        self._on_drawing_changed(drawing_id=drawing_id)

    def _on_drawing_changed(self, *, drawing_id: str) -> None:
        """Refresh controls when active drawing changes externally (e.g. undo/redo)."""
        if not shiboken6.isValid(self):
            return
        if self._drawing_id == drawing_id:
            self.set_drawing(drawing_id=drawing_id)

    def set_drawing(self, *, drawing_id: str) -> None:
        """Load and bind perspective scaling model for specified drawing.

        Args:
            drawing_id: Identifier of active drawing.
        """
        if not shiboken6.isValid(self):
            return
        self._drawing_id = drawing_id
        drawing = self._context.get_drawing(drawing_id=drawing_id)
        if not isinstance(drawing, (AnimatedSpriteDrawingModel, MovingImageDrawingModel)):
            self.setVisible(False)
            self._group_box.setChecked(False)
            return

        self.setVisible(True)
        scaling = drawing.perspective_scaling
        self._group_box.blockSignals(True)
        self._group_box.setChecked(scaling is not None)
        self._group_box.blockSignals(False)

        if scaling is not None:
            self._y_near_spin.blockSignals(True)
            self._scale_near_spin.blockSignals(True)
            self._y_far_spin.blockSignals(True)
            self._scale_far_spin.blockSignals(True)
            try:
                self._y_near_spin.setValue(scaling.y_near)
                self._scale_near_spin.setValue(scaling.scale_near)
                self._y_far_spin.setValue(scaling.y_far)
                self._scale_far_spin.setValue(scaling.scale_far)
            finally:
                self._y_near_spin.blockSignals(False)
                self._scale_near_spin.blockSignals(False)
                self._y_far_spin.blockSignals(False)
                self._scale_far_spin.blockSignals(False)

    def _on_toggled(self, *, checked: bool) -> None:
        """Handle toggling the perspective scaling group box.

        Args:
            checked: New checked state.
        """
        if self._drawing_id is None:
            return

        new_scaling: PerspectiveScalingModel | None = None
        if checked:
            new_scaling = PerspectiveScalingModel(
                y_near=self._y_near_spin.value() or 50.0,
                scale_near=self._scale_near_spin.value() or 1.0,
                y_far=self._y_far_spin.value() or 150.0,
                scale_far=self._scale_far_spin.value() or 0.5,
            )
            self._y_near_spin.blockSignals(True)
            self._scale_near_spin.blockSignals(True)
            self._y_far_spin.blockSignals(True)
            self._scale_far_spin.blockSignals(True)
            try:
                self._y_near_spin.setValue(new_scaling.y_near)
                self._scale_near_spin.setValue(new_scaling.scale_near)
                self._y_far_spin.setValue(new_scaling.y_far)
                self._scale_far_spin.setValue(new_scaling.scale_far)
            finally:
                self._y_near_spin.blockSignals(False)
                self._scale_near_spin.blockSignals(False)
                self._y_far_spin.blockSignals(False)
                self._scale_far_spin.blockSignals(False)

        cmd = UpdateDrawingPerspectiveScalingCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            perspective_scaling=new_scaling,
            clear_perspective_scaling=not checked,
        )
        self._context.push_command(command=cmd)

    def _on_value_changed(self) -> None:
        """Handle changes in perspective scaling spinbox values."""
        if self._drawing_id is None or not self._group_box.isChecked():
            return

        new_scaling = PerspectiveScalingModel(
            y_near=self._y_near_spin.value(),
            scale_near=self._scale_near_spin.value(),
            y_far=self._y_far_spin.value(),
            scale_far=self._scale_far_spin.value(),
        )
        cmd = UpdateDrawingPerspectiveScalingCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            perspective_scaling=new_scaling,
        )
        self._context.push_command(command=cmd)
