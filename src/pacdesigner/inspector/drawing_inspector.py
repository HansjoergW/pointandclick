"""Composite drawing inspector hosting collapsible component cards with focus anchors."""

from pathlib import Path

from PySide6.QtGui import QImageReader
from PySide6.QtWidgets import (
    QCheckBox,
    QDoubleSpinBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMenu,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.commands.drawing_commands import (
    AttachEntityComponentCommand,
    DetachEntityComponentCommand,
)
from pacdesigner.inspector.dialogs.scoped_asset_picker import ScopedAssetPicker
from pacdesigner.inspector.hotspot.embedded_hotspot_section import EmbeddedHotspotSection
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.scene.drawings import DrawingBaseModel
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


class DrawingInspector(QWidget):
    """Unified composite Drawing inspector presenting all entity components as focusable cards."""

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
        self._sections: dict[str, QWidget] = {}

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(4, 4, 4, 4)

        # Header: ID, Type
        self._setup_identity_header()

        # Visual section (Image/Drawbox)
        self._setup_visual_section()

        # Movement section
        self._setup_movement_section()

        # Embedded Hotspot section
        self._setup_hotspot_section()

        # Obstacle footprint section
        self._setup_obstacle_section()

        # Add Component toolbar
        self._setup_add_component_bar()

        self._layout.addStretch()
        self.refresh()

    def _setup_identity_header(self) -> None:
        """Create identity header widget."""
        box = QGroupBox("Drawing Entity", self)
        form = QFormLayout(box)

        self._id_label = QLineEdit(box)
        self._id_label.setReadOnly(True)
        form.addRow("ID:", self._id_label)

        self._type_label = QLabel(box)
        form.addRow("Type:", self._type_label)

        self._sections["identity"] = box
        self._layout.addWidget(box)

    def _setup_visual_section(self) -> None:
        """Create visual component card."""
        box = QGroupBox("Visual Graphic", self)
        form = QFormLayout(box)

        self._image_edit = QLineEdit(box)
        self._image_edit.setReadOnly(True)
        browse_btn = QPushButton("Browse Asset...", box)
        browse_btn.clicked.connect(self._on_browse_asset)

        asset_layout = QHBoxLayout()
        asset_layout.addWidget(self._image_edit)
        asset_layout.addWidget(browse_btn)
        form.addRow("Asset:", asset_layout)

        # Static drawbox controls
        self._drawbox_group = QGroupBox("Drawbox Coordinates", box)
        db_form = QFormLayout(self._drawbox_group)

        self._aspect_lock_chk = QCheckBox("Lock Aspect Ratio", self._drawbox_group)
        self._aspect_lock_chk.setChecked(True)
        db_form.addRow(self._aspect_lock_chk)

        # Min X / Max X
        x_layout = QHBoxLayout()
        self._x1_spin = QDoubleSpinBox(self._drawbox_group)
        self._x1_spin.setRange(-10000.0, 10000.0)
        self._x1_spin.setPrefix("X1: ")
        self._x1_spin.editingFinished.connect(self._on_drawbox_x_changed)

        self._x2_spin = QDoubleSpinBox(self._drawbox_group)
        self._x2_spin.setRange(-10000.0, 10000.0)
        self._x2_spin.setPrefix("X2: ")
        self._x2_spin.editingFinished.connect(self._on_drawbox_x_changed)

        x_layout.addWidget(self._x1_spin)
        x_layout.addWidget(self._x2_spin)
        db_form.addRow("Horizontal:", x_layout)

        # Min Y / Max Y
        y_layout = QHBoxLayout()
        self._y1_spin = QDoubleSpinBox(self._drawbox_group)
        self._y1_spin.setRange(-10000.0, 10000.0)
        self._y1_spin.setPrefix("Y1: ")
        self._y1_spin.editingFinished.connect(self._on_drawbox_y_changed)

        self._y2_spin = QDoubleSpinBox(self._drawbox_group)
        self._y2_spin.setRange(-10000.0, 10000.0)
        self._y2_spin.setPrefix("Y2: ")
        self._y2_spin.editingFinished.connect(self._on_drawbox_y_changed)

        y_layout.addWidget(self._y1_spin)
        y_layout.addWidget(self._y2_spin)
        db_form.addRow("Vertical:", y_layout)

        form.addRow(self._drawbox_group)

        # Ground offset
        self._ground_offset_spin = QDoubleSpinBox(box)
        self._ground_offset_spin.setRange(-500.0, 500.0)
        self._ground_offset_spin.setSingleStep(1.0)
        self._ground_offset_spin.setToolTip("Vertical visual offset for ground alignment and depth sorting")
        self._ground_offset_spin.valueChanged.connect(lambda val: self._on_ground_offset_changed(value=val))
        form.addRow("Ground Offset:", self._ground_offset_spin)

        self._sections["visual"] = box
        self._layout.addWidget(box)

    def _setup_movement_section(self) -> None:
        """Create movement trajectory section container."""
        self._movement_box = QGroupBox("Movement Trajectory", self)
        self._movement_layout = QVBoxLayout(self._movement_box)

        # Dynamic sub-widget container
        self._movement_widget_holder = QVBoxLayout()
        self._movement_layout.addLayout(self._movement_widget_holder)
        self._movement_subwidget: QWidget | None = None

        remove_btn = QPushButton("Remove Movement", self._movement_box)
        remove_btn.clicked.connect(lambda: self._on_remove_component(component_type="movement"))
        self._movement_layout.addWidget(remove_btn)

        self._sections["movement"] = self._movement_box
        self._layout.addWidget(self._movement_box)

    def _setup_hotspot_section(self) -> None:
        """Create embedded hotspot component section."""
        self._hotspot_box = QGroupBox("Interaction Hotspot", self)
        layout = QVBoxLayout(self._hotspot_box)

        self._hotspot_widget = EmbeddedHotspotSection(
            drawing_id=self._drawing_id,
            context=self._context,
            parent=self._hotspot_box,
        )
        layout.addWidget(self._hotspot_widget)

        remove_btn = QPushButton("Remove Hotspot", self._hotspot_box)
        remove_btn.clicked.connect(lambda: self._on_remove_component(component_type="hotspot"))
        layout.addWidget(remove_btn)

        self._sections["hotspot"] = self._hotspot_box
        self._layout.addWidget(self._hotspot_box)

    def _setup_obstacle_section(self) -> None:
        """Create obstacle collision section."""
        self._obstacle_box = QGroupBox("Navigation Obstacle", self)
        form = QFormLayout(self._obstacle_box)

        self._blocks_movement_check = QCheckBox("Blocks Player Movement", self._obstacle_box)
        self._blocks_movement_check.toggled.connect(lambda chk: self._on_blocks_movement_toggled(checked=chk))
        form.addRow(self._blocks_movement_check)

        self._obstacle_depth_spin = QDoubleSpinBox(self._obstacle_box)
        self._obstacle_depth_spin.setRange(0.0, 500.0)
        self._obstacle_depth_spin.setSingleStep(5.0)
        self._obstacle_depth_spin.valueChanged.connect(lambda val: self._on_obstacle_depth_changed(value=val))
        form.addRow("Obstacle Depth Y:", self._obstacle_depth_spin)

        self._obstacle_width_spin = QDoubleSpinBox(self._obstacle_box)
        self._obstacle_width_spin.setRange(0.0, 1000.0)
        self._obstacle_width_spin.setSingleStep(5.0)
        self._obstacle_width_spin.setSpecialValueText("Auto (Drawbox Width)")
        self._obstacle_width_spin.valueChanged.connect(lambda val: self._on_obstacle_width_changed(value=val))
        form.addRow("Obstacle Width:", self._obstacle_width_spin)

        remove_btn = QPushButton("Remove Obstacle", self._obstacle_box)
        remove_btn.clicked.connect(lambda: self._on_remove_component(component_type="obstacle"))
        form.addRow(remove_btn)

        self._sections["obstacle"] = self._obstacle_box
        self._layout.addWidget(self._obstacle_box)

    def _setup_add_component_bar(self) -> None:
        """Toolbar button with popup menu to dynamically add components."""
        add_btn = QPushButton("[+ Add Component]", self)
        menu = QMenu(self)

        act_hotspot = menu.addAction("Hotspot")
        act_hotspot.triggered.connect(lambda: self._on_add_component(component_type="hotspot"))

        act_movement = menu.addAction("Movement")
        act_movement.triggered.connect(lambda: self._on_add_component(component_type="movement"))

        act_obstacle = menu.addAction("Obstacle")
        act_obstacle.triggered.connect(lambda: self._on_add_component(component_type="obstacle"))

        add_btn.setMenu(menu)
        self._layout.addWidget(add_btn)

    def focus_section(self, *, aspect_name: str) -> None:
        """Expand and scroll to a specific section."""
        widget = self._sections.get(aspect_name)
        if not widget:
            return

        widget.show()
        # Find parent scroll area if mounted inside one
        parent = self.parent()
        while parent:
            if isinstance(parent, QScrollArea):
                parent.ensureWidgetVisible(widget)
                break
            parent = parent.parent()

        # Temporary highlight border
        widget.setStyleSheet("QGroupBox { border: 2px solid #3498db; }")

    def refresh(self) -> None:
        """Update form controls from active drawing model."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not drawing:
            return

        self._id_label.setText(drawing.id or "")
        dtype = getattr(drawing, "type", None) or getattr(drawing, "draw_type", None) or type(drawing).__name__
        self._type_label.setText(str(dtype))
        self._image_edit.setText(getattr(drawing, "image", None) or getattr(drawing, "spritesheet", None) or "(None)")

        # Drawbox
        is_static = isinstance(drawing, StaticImageDrawingModel)
        self._drawbox_group.setVisible(is_static)
        if is_static and drawing.drawbox is not None:
            db = drawing.drawbox
            self._x1_spin.blockSignals(True)
            self._x1_spin.setValue(db.bottom_left.x)
            self._x1_spin.blockSignals(False)

            self._x2_spin.blockSignals(True)
            self._x2_spin.setValue(db.top_right.x)
            self._x2_spin.blockSignals(False)

            self._y1_spin.blockSignals(True)
            self._y1_spin.setValue(db.bottom_left.y)
            self._y1_spin.blockSignals(False)

            self._y2_spin.blockSignals(True)
            self._y2_spin.setValue(db.top_right.y)
            self._y2_spin.blockSignals(False)

        # Ground offset
        self._ground_offset_spin.blockSignals(True)
        self._ground_offset_spin.setValue(float(drawing.ground_offset))
        self._ground_offset_spin.blockSignals(False)

        # Obstacle
        has_obstacle = drawing.blocks_movement
        self._obstacle_box.setVisible(has_obstacle)
        self._blocks_movement_check.blockSignals(True)
        self._blocks_movement_check.setChecked(drawing.blocks_movement)
        self._blocks_movement_check.blockSignals(False)

        self._obstacle_depth_spin.blockSignals(True)
        self._obstacle_depth_spin.setValue(float(drawing.obstacle_depth_y))
        self._obstacle_depth_spin.blockSignals(False)

        self._obstacle_width_spin.blockSignals(True)
        self._obstacle_width_spin.setValue(float(drawing.obstacle_width or 0.0))
        self._obstacle_width_spin.blockSignals(False)

        # Hotspot
        has_hotspot = drawing.hotspot is not None
        self._hotspot_box.setVisible(has_hotspot)
        if has_hotspot:
            self._hotspot_widget.refresh()

        # Movement
        has_movement = (
            isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)) and drawing.movement is not None
        )
        self._movement_box.setVisible(has_movement)
        self._update_movement_section(drawing=drawing)

    def _update_movement_section(self, *, drawing: DrawingBaseModel) -> None:
        """Update trajectory section widget."""
        if not isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)) or not drawing.movement:
            if self._movement_subwidget:
                self._movement_subwidget.deleteLater()
                self._movement_subwidget = None
            return

        from pacdesigner.inspector.movement.registry import default_movement_inspector_registry

        mv_type = (
            drawing.movement.type
            if hasattr(drawing.movement, "type")
            else drawing.movement.get("type", "stationary")
            if isinstance(drawing.movement, dict)
            else "stationary"
        )

        if not self._movement_subwidget:
            self._movement_subwidget = default_movement_inspector_registry.create_section(
                movement_type=mv_type,
                drawing_id=self._drawing_id,
                context=self._context,
                parent=self._movement_box,
            )
            if self._movement_subwidget:
                self._movement_widget_holder.addWidget(self._movement_subwidget)
        else:
            refresh_fn = getattr(self._movement_subwidget, "refresh", None)
            if callable(refresh_fn):
                refresh_fn()

    def _on_browse_asset(self) -> None:
        """Open scoped asset picker for drawing image."""
        dlg = ScopedAssetPicker(
            context=self._context,
            scope_dir="assets/objects",
            current_asset=self._image_edit.text() if self._image_edit.text() != "(None)" else None,
            parent=self,
        )
        if dlg.exec() == ScopedAssetPicker.DialogCode.Accepted:
            selected = dlg.get_selected_asset()
            if selected:
                self._context.update_drawing_properties(
                    drawing_id=self._drawing_id,
                    image=selected,
                )
                self.refresh()

    def _on_drawbox_x_changed(self) -> None:
        """Recalculate Y bounds if aspect is locked."""
        x1, x2 = self._x1_spin.value(), self._x2_spin.value()
        w = abs(x2 - x1)
        if self._aspect_lock_chk.isChecked():
            aspect = self._get_native_aspect()
            h = w / aspect if aspect > 0.0 else w
            y1 = self._y1_spin.value()
            self._y2_spin.setValue(y1 + h)

        self._commit_drawbox()

    def _on_drawbox_y_changed(self) -> None:
        """Recalculate X bounds if aspect is locked."""
        y1, y2 = self._y1_spin.value(), self._y2_spin.value()
        h = abs(y2 - y1)
        if self._aspect_lock_chk.isChecked():
            aspect = self._get_native_aspect()
            w = h * aspect if aspect > 0.0 else h
            x1 = self._x1_spin.value()
            self._x2_spin.setValue(x1 + w)

        self._commit_drawbox()

    def _get_native_aspect(self) -> float:
        """Read native aspect ratio (width / height) from image file."""
        asset_path = self._image_edit.text()
        if not asset_path or asset_path == "(None)":
            return 1.0

        root = self._context.project_root or Path.cwd()
        abs_p = root / asset_path
        reader = QImageReader(str(abs_p))
        sz = reader.size()
        if sz.isValid() and sz.height() > 0:
            return sz.width() / sz.height()
        return 1.0

    def _commit_drawbox(self) -> None:
        """Commit drawbox coordinates to drawing model."""
        new_box = [self._x1_spin.value(), self._y1_spin.value(), self._x2_spin.value(), self._y2_spin.value()]
        self._context.update_drawing_properties(drawing_id=self._drawing_id, drawbox=new_box)

    def _on_add_component(self, *, component_type: str) -> None:
        """Attach a new component to this drawing."""
        cmd = AttachEntityComponentCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            component_type=component_type,
        )
        self._context.push_command(command=cmd)
        self.refresh()
        self.focus_section(aspect_name=component_type)

    def _on_remove_component(self, *, component_type: str) -> None:
        """Detach a component from this drawing."""
        cmd = DetachEntityComponentCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            component_type=component_type,
        )
        self._context.push_command(command=cmd)
        self.refresh()

    def _on_ground_offset_changed(self, *, value: float) -> None:
        """Update ground offset."""
        self._context.update_drawing_properties(drawing_id=self._drawing_id, ground_offset=int(value))

    def _on_blocks_movement_toggled(self, *, checked: bool) -> None:
        """Update blocks movement collision."""
        self._context.update_drawing_properties(drawing_id=self._drawing_id, blocks_movement=checked)
        self._obstacle_box.setVisible(checked)

    def _on_obstacle_depth_changed(self, *, value: float) -> None:
        """Update obstacle depth."""
        self._context.update_drawing_properties(drawing_id=self._drawing_id, obstacle_depth_y=value)

    def _on_obstacle_width_changed(self, *, value: float) -> None:
        """Update obstacle width."""
        width_val = None if value <= 0.0 else value
        self._context.update_drawing_properties(drawing_id=self._drawing_id, obstacle_width=width_val)
