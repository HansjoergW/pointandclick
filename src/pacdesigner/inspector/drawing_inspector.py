"""DrawingInspector providing property controls and spinboxes for scenery drawings."""

from PySide6.QtWidgets import (
    QCheckBox,
    QDoubleSpinBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.state.document_context import DocumentContext
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


class DrawingInspector(QWidget):
    """Property editor form for selected scenery Drawing."""

    def __init__(
        self,
        *,
        drawing_id: str,
        context: DocumentContext,
        parent: QWidget | None = None,
    ) -> None:
        """Initialize DrawingInspector.

        Args:
            drawing_id: Target drawing identifier.
            context: Document state manager.
            parent: Parent widget.
        """
        super().__init__(parent)
        self._drawing_id: str = drawing_id
        self._context: DocumentContext = context

        self._layout = QVBoxLayout(self)
        self._form = QFormLayout()
        self._layout.addLayout(self._form)

        self._setup_form_controls()

        from pacdesigner.inspector.hotspot.embedded_hotspot_section import EmbeddedHotspotSection

        self._hotspot_section = EmbeddedHotspotSection(
            drawing_id=self._drawing_id,
            context=self._context,
            parent=self,
        )
        self._layout.addWidget(self._hotspot_section)

        # Movement trajectory section container
        self._movement_section_widget: QWidget | None = None
        self._movement_layout = QVBoxLayout()
        self._layout.addLayout(self._movement_layout)

        self._layout.addStretch()
        self.refresh()

    def _setup_form_controls(self) -> None:
        """Initialize form controls for common drawing properties."""
        # ID display
        self._id_label = QLabel(self._drawing_id, self)
        self._form.addRow("Drawing ID:", self._id_label)

        # Type display
        self._type_label = QLabel("", self)
        self._form.addRow("Type:", self._type_label)

        # Image resource path
        self._image_edit = QLineEdit(self)
        self._image_edit.setReadOnly(True)
        self._form.addRow("Image Asset:", self._image_edit)

        # Ground offset spinbox
        self._ground_offset_spin = QSpinBox(self)
        self._ground_offset_spin.setRange(-9999, 9999)
        self._ground_offset_spin.setToolTip("Visual Y draw offset for depth sorting and ground pivot")
        self._form.addRow("Ground Offset:", self._ground_offset_spin)
        self._ground_offset_spin.valueChanged.connect(lambda val: self._on_ground_offset_changed(value=val))

        # Blocks movement checkbox
        self._blocks_movement_check = QCheckBox("Blocks Movement", self)
        self._blocks_movement_check.setToolTip("Whether this drawing blocks character pathfinding")
        self._form.addRow("Collision:", self._blocks_movement_check)
        self._blocks_movement_check.toggled.connect(lambda chk: self._on_blocks_movement_toggled(checked=chk))

        # Obstacle depth Y
        self._obstacle_depth_spin = QDoubleSpinBox(self)
        self._obstacle_depth_spin.setRange(1.0, 999.0)
        self._obstacle_depth_spin.setSingleStep(1.0)
        self._obstacle_depth_spin.setToolTip("Vertical thickness (+/- depth / 2) of obstacle footprint")
        self._form.addRow("Obstacle Depth Y:", self._obstacle_depth_spin)
        self._obstacle_depth_spin.valueChanged.connect(lambda val: self._on_obstacle_depth_changed(value=val))

        # Obstacle width (optional override)
        self._obstacle_width_spin = QDoubleSpinBox(self)
        self._obstacle_width_spin.setRange(0.0, 9999.0)
        self._obstacle_width_spin.setSingleStep(2.0)
        self._obstacle_width_spin.setSpecialValueText("Auto (Drawbox Width)")
        self._obstacle_width_spin.setToolTip("Explicit horizontal width or 0 for auto")
        self._form.addRow("Obstacle Width:", self._obstacle_width_spin)
        self._obstacle_width_spin.valueChanged.connect(lambda val: self._on_obstacle_width_changed(value=val))

        # Drawbox coordinate readouts
        drawbox_widget = QWidget(self)
        drawbox_layout = QHBoxLayout(drawbox_widget)
        drawbox_layout.setContentsMargins(0, 0, 0, 0)
        self._drawbox_min_label = QLabel("BL: -", drawbox_widget)
        self._drawbox_max_label = QLabel("TR: -", drawbox_widget)
        drawbox_layout.addWidget(self._drawbox_min_label)
        drawbox_layout.addWidget(self._drawbox_max_label)
        self._form.addRow("Drawbox (Game):", drawbox_widget)

    def refresh(self) -> None:
        """Update form controls in-place from current drawing model, blocking signals."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not drawing:
            return

        draw_type = "static_img_object"
        image_str = ""
        if isinstance(drawing, (StaticImageDrawingModel, AnimatedSpriteDrawingModel, MovingImageDrawingModel)):
            draw_type = drawing.draw_type
            image_str = str(drawing.image)
        self._type_label.setText(str(draw_type))
        self._image_edit.setText(image_str)

        self._ground_offset_spin.blockSignals(True)
        self._ground_offset_spin.setValue(int(drawing.ground_offset))
        self._ground_offset_spin.blockSignals(False)

        self._blocks_movement_check.blockSignals(True)
        self._blocks_movement_check.setChecked(bool(drawing.blocks_movement))
        self._blocks_movement_check.blockSignals(False)

        self._obstacle_depth_spin.blockSignals(True)
        self._obstacle_depth_spin.setValue(float(drawing.obstacle_depth_y))
        self._obstacle_depth_spin.blockSignals(False)

        self._obstacle_width_spin.blockSignals(True)
        custom_w = drawing.obstacle_width
        self._obstacle_width_spin.setValue(float(custom_w) if custom_w is not None else 0.0)
        self._obstacle_width_spin.blockSignals(False)

        drawbox = drawing.drawbox
        if drawbox is not None:
            self._drawbox_min_label.setText(f"BL: [{drawbox.bottom_left.x:.0f}, {drawbox.bottom_left.y:.0f}]")
            self._drawbox_max_label.setText(f"TR: [{drawbox.top_right.x:.0f}, {drawbox.top_right.y:.0f}]")
        else:
            self._drawbox_min_label.setText("BL: N/A")
            self._drawbox_max_label.setText("TR: N/A")

        self._update_movement_section(drawing=drawing)
        self._hotspot_section.refresh()

    def _update_movement_section(self, *, drawing: object) -> None:
        """Instantiate or refresh movement trajectory sub-widget."""
        from pacdesigner.inspector.movement.ellipse_section import EllipseMovementSection
        from pacdesigner.inspector.movement.patrol_section import PatrolMovementSection
        from pacdesigner.inspector.movement.registry import default_movement_inspector_registry

        movement = None
        if isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            movement = drawing.movement

        if movement is None:
            if self._movement_section_widget is not None:
                self._movement_layout.removeWidget(self._movement_section_widget)
                self._movement_section_widget.deleteLater()
                self._movement_section_widget = None
            return

        m_type = type(movement).__name__.lower().replace("movementconfig", "")
        if self._movement_section_widget is None:
            section = default_movement_inspector_registry.create_section(
                movement_type=m_type,
                drawing_id=self._drawing_id,
                context=self._context,
                parent=self,
            )
            if section is not None:
                self._movement_section_widget = section
                self._movement_layout.addWidget(section)
        elif isinstance(self._movement_section_widget, (PatrolMovementSection, EllipseMovementSection)):
            self._movement_section_widget.refresh()

    def _on_ground_offset_changed(self, *, value: int) -> None:
        """Handle ground offset change."""
        self._context.update_drawing_properties(
            drawing_id=self._drawing_id,
            ground_offset=value,
        )

    def _on_blocks_movement_toggled(self, *, checked: bool) -> None:
        """Handle blocks movement toggle."""
        self._context.update_drawing_properties(
            drawing_id=self._drawing_id,
            blocks_movement=checked,
        )

    def _on_obstacle_depth_changed(self, *, value: float) -> None:
        """Handle obstacle depth change."""
        self._context.update_drawing_properties(
            drawing_id=self._drawing_id,
            obstacle_depth_y=value,
        )

    def _on_obstacle_width_changed(self, *, value: float) -> None:
        """Handle obstacle width change."""
        self._context.update_drawing_properties(
            drawing_id=self._drawing_id,
            obstacle_width=value,
        )
