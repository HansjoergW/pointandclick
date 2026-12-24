"""Inspector section for editing Ellipse movement trajectory parameters."""

import shiboken6
from PySide6.QtWidgets import (
    QFormLayout,
    QHBoxLayout,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.commands.movement_commands import ModifyEllipseGeometryCommand
from pacdesigner.inspector.numeric_spinbox import InspectorSpinBox
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.ellipse import EllipseMovementConfig
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel


class EllipseMovementSection(QWidget):
    """Sub-inspector widget for editing ellipse center, radii, altitude, and drift limits."""

    def __init__(
        self,
        *,
        drawing_id: str,
        context: DocumentContext,
        parent: QWidget | None = None,
    ) -> None:
        """Initialize EllipseMovementSection.

        Args:
            drawing_id: Identifier of target drawing.
            context: Document context.
            parent: Optional parent widget.
        """
        super().__init__(parent)
        self._drawing_id: str = drawing_id
        self._context: DocumentContext = context

        self._layout = QVBoxLayout(self)
        self._form = QFormLayout()
        self._layout.addLayout(self._form)

        # Center X / Y
        center_row = QHBoxLayout()
        self._center_x_spin = InspectorSpinBox(parent=self)
        self._center_x_spin.setRange(-9999, 9999)
        self._center_y_spin = InspectorSpinBox(parent=self)
        self._center_y_spin.setRange(-9999, 9999)
        center_row.addWidget(self._center_x_spin)
        center_row.addWidget(self._center_y_spin)
        self._form.addRow("Center [X, Y]:", center_row)

        self._center_x_spin.editingFinished.connect(
            lambda: self._on_center_changed(x=self._center_x_spin.value(), y=None)
        )
        self._center_y_spin.editingFinished.connect(
            lambda: self._on_center_changed(x=None, y=self._center_y_spin.value())
        )

        # Radius X / Y
        radii_row = QHBoxLayout()
        self._radius_x_spin = InspectorSpinBox(parent=self)
        self._radius_x_spin.setRange(1, 9999)
        self._radius_y_spin = InspectorSpinBox(parent=self)
        self._radius_y_spin.setRange(1, 9999)
        radii_row.addWidget(self._radius_x_spin)
        radii_row.addWidget(self._radius_y_spin)
        self._form.addRow("Radii [X, Y]:", radii_row)

        self._radius_x_spin.editingFinished.connect(
            lambda: self._on_radii_changed(rx=self._radius_x_spin.value(), ry=None)
        )
        self._radius_y_spin.editingFinished.connect(
            lambda: self._on_radii_changed(rx=None, ry=self._radius_y_spin.value())
        )

        # Altitude (render_y_offset)
        self._altitude_spin = InspectorSpinBox(parent=self)
        self._altitude_spin.setRange(0, 9999)
        self._form.addRow("Altitude (Y Offset):", self._altitude_spin)
        self._altitude_spin.editingFinished.connect(
            lambda: self._on_altitude_changed(value=self._altitude_spin.value())
        )

        # Drift envelope (render_y_offset_random)
        self._drift_spin = InspectorSpinBox(parent=self)
        self._drift_spin.setRange(0, 9999)
        self._form.addRow("Random Drift ±:", self._drift_spin)
        self._drift_spin.editingFinished.connect(lambda: self._on_drift_changed(value=self._drift_spin.value()))

        self.refresh()

    def _make_dummy_converter(self):
        class _C:
            def to_game_coords(self, *, x: float, y: float) -> tuple[float, float]:
                return x, y

        return _C()

    def refresh(self) -> None:
        """Synchronize inputs with current drawing model."""
        if not shiboken6.isValid(self):
            return
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            return
        movement = drawing.movement
        if not isinstance(movement, EllipseMovementConfig):
            return

        self._center_x_spin.blockSignals(True)
        self._center_x_spin.setValue(movement.center.x)
        self._center_x_spin.blockSignals(False)

        self._center_y_spin.blockSignals(True)
        self._center_y_spin.setValue(movement.center.y)
        self._center_y_spin.blockSignals(False)

        self._radius_x_spin.blockSignals(True)
        self._radius_x_spin.setValue(movement.radius_x)
        self._radius_x_spin.blockSignals(False)

        self._radius_y_spin.blockSignals(True)
        self._radius_y_spin.setValue(movement.radius_y)
        self._radius_y_spin.blockSignals(False)

        self._altitude_spin.blockSignals(True)
        self._altitude_spin.setValue(movement.render_y_offset)
        self._altitude_spin.blockSignals(False)

        self._drift_spin.blockSignals(True)
        self._drift_spin.setValue(movement.effective_random_max)
        self._drift_spin.blockSignals(False)

    def _on_center_changed(self, *, x: int | None, y: int | None) -> None:
        """Handle center edit."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            return
        if not isinstance(drawing.movement, EllipseMovementConfig):
            return
        old_center = (drawing.movement.center.x, drawing.movement.center.y)
        new_center = (
            x if x is not None else old_center[0],
            y if y is not None else old_center[1],
        )
        cmd = ModifyEllipseGeometryCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            old_center=PixelPoint(x=old_center[0], y=old_center[1]),
            new_center=PixelPoint(x=new_center[0], y=new_center[1]),
            old_radius_x=drawing.movement.radius_x,
            new_radius_x=drawing.movement.radius_x,
            old_radius_y=drawing.movement.radius_y,
            new_radius_y=drawing.movement.radius_y,
            old_render_y_offset=drawing.movement.render_y_offset,
            new_render_y_offset=drawing.movement.render_y_offset,
        )
        self._context.push_command(command=cmd)

    def _on_radii_changed(self, *, rx: int | None, ry: int | None) -> None:
        """Handle radius edit."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            return
        if not isinstance(drawing.movement, EllipseMovementConfig):
            return
        center = (drawing.movement.center.x, drawing.movement.center.y)
        old_rx = drawing.movement.radius_x
        old_ry = drawing.movement.radius_y
        new_rx = rx if rx is not None else old_rx
        new_ry = ry if ry is not None else old_ry
        cmd = ModifyEllipseGeometryCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            old_center=PixelPoint(x=center[0], y=center[1]),
            new_center=PixelPoint(x=center[0], y=center[1]),
            old_radius_x=old_rx,
            new_radius_x=new_rx,
            old_radius_y=old_ry,
            new_radius_y=new_ry,
            old_render_y_offset=drawing.movement.render_y_offset,
            new_render_y_offset=drawing.movement.render_y_offset,
        )
        self._context.push_command(command=cmd)

    def _on_altitude_changed(self, *, value: int) -> None:
        """Handle altitude edit."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            return
        if not isinstance(drawing.movement, EllipseMovementConfig):
            return
        center = (drawing.movement.center.x, drawing.movement.center.y)
        rx = drawing.movement.radius_x
        ry = drawing.movement.radius_y
        old_offset = drawing.movement.render_y_offset
        cmd = ModifyEllipseGeometryCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            old_center=PixelPoint(x=center[0], y=center[1]),
            new_center=PixelPoint(x=center[0], y=center[1]),
            old_radius_x=rx,
            new_radius_x=rx,
            old_radius_y=ry,
            new_radius_y=ry,
            old_render_y_offset=old_offset,
            new_render_y_offset=value,
        )
        self._context.push_command(command=cmd)

    def _on_drift_changed(self, *, value: int) -> None:
        """Handle drift edit."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            return
        if isinstance(drawing.movement, EllipseMovementConfig):
            drawing.movement.render_y_offset_random = value
            self._context.drawing_changed.emit(self._drawing_id)
