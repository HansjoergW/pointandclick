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
        self._is_previewing: bool = False
        self._preview_center_origin: PixelPoint | None = None
        self._preview_radii_origin: tuple[int, int] | None = None
        self._preview_drift_origin: int | None = None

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

        self._center_x_spin.valueChanged.connect(lambda _v: self._on_center_preview())
        self._center_y_spin.valueChanged.connect(lambda _v: self._on_center_preview())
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

        self._radius_x_spin.valueChanged.connect(lambda _v: self._on_radii_preview())
        self._radius_y_spin.valueChanged.connect(lambda _v: self._on_radii_preview())
        self._radius_x_spin.editingFinished.connect(
            lambda: self._on_radii_changed(rx=self._radius_x_spin.value(), ry=None)
        )
        self._radius_y_spin.editingFinished.connect(
            lambda: self._on_radii_changed(rx=None, ry=self._radius_y_spin.value())
        )

        # Drift envelope (elevation_drift)
        self._drift_spin = InspectorSpinBox(parent=self)
        self._drift_spin.setRange(0, 9999)
        self._form.addRow("Elevation Drift ±:", self._drift_spin)
        self._drift_spin.valueChanged.connect(lambda val: self._on_drift_preview(value=int(val)))
        self._drift_spin.editingFinished.connect(lambda: self._on_drift_changed(value=self._drift_spin.value()))

        self.refresh()

    def _make_dummy_converter(self):
        class _C:
            def to_game_coords(self, *, x: float, y: float) -> tuple[float, float]:
                return x, y

        return _C()

    def refresh(self) -> None:
        """Synchronize inputs with current drawing model."""
        if not shiboken6.isValid(self) or self._is_previewing:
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

        self._drift_spin.blockSignals(True)
        self._drift_spin.setValue(movement.elevation_drift)
        self._drift_spin.blockSignals(False)

    def _on_center_preview(self) -> None:
        """Live-preview ellipse center changes on canvas without pushing an undo command."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            return
        if not isinstance(drawing.movement, EllipseMovementConfig):
            return
        if self._preview_center_origin is None:
            self._preview_center_origin = drawing.movement.center.model_copy(deep=True)
        self._is_previewing = True
        try:
            drawing.movement.center = PixelPoint(x=self._center_x_spin.value(), y=self._center_y_spin.value())
            self._context.drawing_changed.emit(self._drawing_id)
        finally:
            self._is_previewing = False

    def _on_center_changed(self, *, x: int | None, y: int | None) -> None:
        """Handle center edit via atomic ModifyEllipseGeometryCommand."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            self._preview_center_origin = None
            return
        if not isinstance(drawing.movement, EllipseMovementConfig):
            self._preview_center_origin = None
            return
        origin = self._preview_center_origin or drawing.movement.center.model_copy(deep=True)
        self._preview_center_origin = None
        new_center = PixelPoint(
            x=x if x is not None else self._center_x_spin.value(),
            y=y if y is not None else self._center_y_spin.value(),
        )
        if origin == new_center:
            return
        cmd = ModifyEllipseGeometryCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            old_center=origin,
            new_center=new_center,
            old_radius_x=drawing.movement.radius_x,
            new_radius_x=drawing.movement.radius_x,
            old_radius_y=drawing.movement.radius_y,
            new_radius_y=drawing.movement.radius_y,
        )
        self._context.push_command(command=cmd)

    def _on_radii_preview(self) -> None:
        """Live-preview ellipse radii changes on canvas without pushing an undo command."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            return
        if not isinstance(drawing.movement, EllipseMovementConfig):
            return
        if self._preview_radii_origin is None:
            self._preview_radii_origin = (drawing.movement.radius_x, drawing.movement.radius_y)
        self._is_previewing = True
        try:
            drawing.movement.radius_x = self._radius_x_spin.value()
            drawing.movement.radius_y = self._radius_y_spin.value()
            self._context.drawing_changed.emit(self._drawing_id)
        finally:
            self._is_previewing = False

    def _on_radii_changed(self, *, rx: int | None, ry: int | None) -> None:
        """Handle radius edit via atomic ModifyEllipseGeometryCommand."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            self._preview_radii_origin = None
            return
        if not isinstance(drawing.movement, EllipseMovementConfig):
            self._preview_radii_origin = None
            return
        center = drawing.movement.center.model_copy(deep=True)
        old_rx, old_ry = self._preview_radii_origin or (drawing.movement.radius_x, drawing.movement.radius_y)
        self._preview_radii_origin = None
        new_rx = rx if rx is not None else self._radius_x_spin.value()
        new_ry = ry if ry is not None else self._radius_y_spin.value()
        if old_rx == new_rx and old_ry == new_ry:
            return
        cmd = ModifyEllipseGeometryCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            old_center=center,
            new_center=center,
            old_radius_x=old_rx,
            new_radius_x=new_rx,
            old_radius_y=old_ry,
            new_radius_y=new_ry,
        )
        self._context.push_command(command=cmd)

    def _on_drift_preview(self, *, value: int) -> None:
        """Live-preview elevation drift changes on canvas without pushing an undo command."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            return
        if not isinstance(drawing.movement, EllipseMovementConfig):
            return
        if self._preview_drift_origin is None:
            self._preview_drift_origin = drawing.movement.elevation_drift
        self._is_previewing = True
        try:
            drawing.movement.elevation_drift = value
            self._context.drawing_changed.emit(self._drawing_id)
        finally:
            self._is_previewing = False

    def _on_drift_changed(self, *, value: int) -> None:
        """Handle stochastic elevation drift edit via atomic undo command."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            self._preview_drift_origin = None
            return
        if not isinstance(drawing.movement, EllipseMovementConfig):
            self._preview_drift_origin = None
            return
        old_drift = (
            self._preview_drift_origin if self._preview_drift_origin is not None else drawing.movement.elevation_drift
        )
        self._preview_drift_origin = None
        if old_drift == value:
            return
        center = drawing.movement.center.model_copy(deep=True)
        cmd = ModifyEllipseGeometryCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            old_center=center,
            new_center=center,
            old_radius_x=drawing.movement.radius_x,
            new_radius_x=drawing.movement.radius_x,
            old_radius_y=drawing.movement.radius_y,
            new_radius_y=drawing.movement.radius_y,
            old_elevation_drift=old_drift,
            new_elevation_drift=value,
        )
        self._context.push_command(command=cmd)
