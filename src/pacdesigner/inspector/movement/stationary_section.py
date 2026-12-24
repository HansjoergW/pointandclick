"""Inspector section for editing stationary movement attributes (position, action, fps)."""

import shiboken6
from PySide6.QtWidgets import (
    QFormLayout,
    QHBoxLayout,
    QLineEdit,
    QWidget,
)

from pacdesigner.commands.movement_commands import ModifyStationaryMovementCommand
from pacdesigner.inspector.numeric_spinbox import InspectorDoubleSpinBox, InspectorSpinBox
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.stationary import StationaryMovementConfig
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel


class StationaryMovementSection(QWidget):
    """Sub-inspector widget for editing stationary placement, action name, and playback FPS."""

    def __init__(
        self,
        *,
        drawing_id: str,
        context: DocumentContext,
        parent: QWidget | None = None,
    ) -> None:
        """Initialize StationaryMovementSection.

        Args:
            drawing_id: Target drawing identifier.
            context: Document context.
            parent: Optional parent widget.
        """
        super().__init__(parent)
        self._drawing_id: str = drawing_id
        self._context: DocumentContext = context

        form = QFormLayout(self)
        form.setContentsMargins(0, 0, 0, 0)

        # Position X and Y
        self._x_spin = InspectorSpinBox(parent=self)
        self._x_spin.setRange(-9999, 9999)
        self._x_spin.editingFinished.connect(self._on_values_committed)

        self._y_spin = InspectorSpinBox(parent=self)
        self._y_spin.setRange(-9999, 9999)
        self._y_spin.editingFinished.connect(self._on_values_committed)

        pos_row = QHBoxLayout()
        pos_row.addWidget(self._x_spin)
        pos_row.addWidget(self._y_spin)
        form.addRow("Position (X, Y):", pos_row)

        # Action name
        self._action_edit = QLineEdit(self)
        self._action_edit.editingFinished.connect(self._on_values_committed)
        form.addRow("Action Name:", self._action_edit)

        # Optional playback FPS
        self._fps_spin = InspectorDoubleSpinBox(parent=self)
        self._fps_spin.setRange(0.0, 120.0)
        self._fps_spin.setSingleStep(1.0)
        self._fps_spin.setSpecialValueText("Default")
        self._fps_spin.editingFinished.connect(self._on_values_committed)
        form.addRow("Animation FPS:", self._fps_spin)

        self.refresh()

    def refresh(self) -> None:
        """Reload form fields from stationary movement model."""
        if not shiboken6.isValid(self):
            return
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            return
        if not isinstance(drawing.movement, StationaryMovementConfig):
            return

        cfg = drawing.movement

        self._x_spin.blockSignals(True)
        self._x_spin.setValue(cfg.position.x)
        self._x_spin.blockSignals(False)

        self._y_spin.blockSignals(True)
        self._y_spin.setValue(cfg.position.y)
        self._y_spin.blockSignals(False)

        self._action_edit.blockSignals(True)
        self._action_edit.setText(cfg.action or "loop")
        self._action_edit.blockSignals(False)

        self._fps_spin.blockSignals(True)
        self._fps_spin.setValue(float(cfg.fps) if cfg.fps is not None else 0.0)
        self._fps_spin.blockSignals(False)

    def _on_values_committed(self) -> None:
        """Dispatch undoable command to apply form values to stationary drawing model."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            return
        if not isinstance(drawing.movement, StationaryMovementConfig):
            return

        old_cfg = drawing.movement
        new_pos = PixelPoint(x=self._x_spin.value(), y=self._y_spin.value())
        action_text = self._action_edit.text().strip()
        new_action = action_text if action_text else "loop"
        fps_val = self._fps_spin.value()
        new_fps = float(fps_val) if fps_val > 0.0 else None

        if old_cfg.position != new_pos or old_cfg.action != new_action or old_cfg.fps != new_fps:
            cmd = ModifyStationaryMovementCommand(
                context=self._context,
                drawing_id=self._drawing_id,
                old_position=old_cfg.position,
                new_position=new_pos,
                old_action=old_cfg.action,
                new_action=new_action,
                old_fps=old_cfg.fps,
                new_fps=new_fps,
            )
            self._context.undo_stack.push(cmd)
