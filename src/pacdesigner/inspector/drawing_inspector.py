"""Composite drawing inspector hosting collapsible component cards with focus anchors."""

import shiboken6
from pydantic import BaseModel
from PySide6.QtWidgets import (
    QCheckBox,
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
    UpdateDrawingObstacleCommand,
)
from pacdesigner.inspector.drawing_audio_section import DrawingAudioSection
from pacdesigner.inspector.drawing_perspective_section import DrawingPerspectiveSection
from pacdesigner.inspector.drawing_visual_section import DrawingVisualSection
from pacdesigner.inspector.hotspot.embedded_hotspot_section import EmbeddedHotspotSection
from pacdesigner.inspector.numeric_spinbox import InspectorSpinBox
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
        self._is_previewing: bool = False
        self._obstacle_depth_preview_baseline: int | None = None
        self._obstacle_width_preview_baseline: int | None = None
        self._has_obstacle_width_baseline: bool = False

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(4, 4, 4, 4)

        # Header: ID, Type
        self._setup_identity_header()

        # Visual section (Image/Drawbox)
        self._visual_section = DrawingVisualSection(
            drawing_id=self._drawing_id,
            context=self._context,
            parent=self,
        )
        self._sections["visual"] = self._visual_section
        self._layout.addWidget(self._visual_section)

        # Backwards compatibility handles for tests
        self._image_edit = self._visual_section._image_edit
        self._anchor_offset_y_spin = self._visual_section._anchor_offset_y_spin
        self._elevation_spin = self._visual_section._elevation_spin
        self._drawbox_group = self._visual_section._drawbox_group
        self._x1_spin = self._visual_section._x1_spin
        self._y1_spin = self._visual_section._y1_spin
        self._x2_spin = self._visual_section._x2_spin
        self._y2_spin = self._visual_section._y2_spin
        self._aspect_lock_chk = self._visual_section._aspect_lock_chk
        self._flip_x_chk = self._visual_section._flip_x_chk
        self._flip_y_chk = self._visual_section._flip_y_chk

        # Movement section
        self._setup_movement_section()

        # Embedded Hotspot section
        self._setup_hotspot_section()

        # Obstacle footprint section
        self._setup_obstacle_section()

        # Perspective scaling section
        self._setup_perspective_section()

        # Audio emitter section
        self._setup_audio_section()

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

    def _setup_movement_section(self) -> None:
        """Create movement trajectory section container."""
        self._movement_box = QGroupBox("Movement Trajectory", self)
        self._movement_layout = QVBoxLayout(self._movement_box)

        self._movement_widget_holder = QVBoxLayout()
        self._movement_layout.addLayout(self._movement_widget_holder)
        self._movement_subwidget: QWidget | None = None
        self._movement_section_widget: QWidget | None = self._movement_box

        remove_btn = QPushButton("Remove Movement", self._movement_box)
        remove_btn.clicked.connect(lambda: self._on_remove_component(component_type="movement"))
        self._movement_layout.addWidget(remove_btn)

        self._sections["movement"] = self._movement_box
        self._layout.addWidget(self._movement_box)

    def _setup_hotspot_section(self) -> None:
        """Create embedded hotspot section container."""
        self._hotspot_box = QGroupBox("Interaction Hotspot", self)
        layout = QVBoxLayout(self._hotspot_box)

        self._hotspot_section = EmbeddedHotspotSection(
            drawing_id=self._drawing_id,
            context=self._context,
            parent=self._hotspot_box,
        )
        layout.addWidget(self._hotspot_section)

        remove_btn = QPushButton("Remove Hotspot", self._hotspot_box)
        remove_btn.clicked.connect(lambda: self._on_remove_component(component_type="hotspot"))
        layout.addWidget(remove_btn)

        self._sections["hotspot"] = self._hotspot_box
        self._layout.addWidget(self._hotspot_box)

    def _setup_obstacle_section(self) -> None:
        """Create obstacle blocking component card."""
        self._obstacle_box = QGroupBox("Obstacle & Collision Footprint", self)
        form = QFormLayout(self._obstacle_box)

        self._blocks_movement_check = QCheckBox("Blocks Character Movement", self._obstacle_box)
        self._blocks_movement_check.toggled.connect(lambda chk: self._on_blocks_movement_toggled(checked=chk))
        form.addRow("", self._blocks_movement_check)

        self._obstacle_depth_spin = InspectorSpinBox(parent=self._obstacle_box)
        self._obstacle_depth_spin.setRange(0, 999)
        self._obstacle_depth_spin.setSingleStep(1)
        self._obstacle_depth_spin.valueChanged.connect(lambda val: self._on_obstacle_depth_preview(value=val))
        self._obstacle_depth_spin.editingFinished.connect(
            lambda: self._on_obstacle_depth_committed(value=self._obstacle_depth_spin.value())
        )
        form.addRow("Depth (Y):", self._obstacle_depth_spin)

        self._obstacle_width_spin = InspectorSpinBox(parent=self._obstacle_box)
        self._obstacle_width_spin.setRange(0, 999)
        self._obstacle_width_spin.setSingleStep(1)
        self._obstacle_width_spin.setSpecialValueText("Auto (Drawbox Width)")
        self._obstacle_width_spin.valueChanged.connect(lambda val: self._on_obstacle_width_preview(value=val))
        self._obstacle_width_spin.editingFinished.connect(
            lambda: self._on_obstacle_width_committed(value=self._obstacle_width_spin.value())
        )
        form.addRow("Width (X):", self._obstacle_width_spin)

        remove_btn = QPushButton("Remove Obstacle Component", self._obstacle_box)
        remove_btn.clicked.connect(lambda: self._on_remove_component(component_type="obstacle"))
        form.addRow("", remove_btn)

        self._sections["obstacle"] = self._obstacle_box
        self._layout.addWidget(self._obstacle_box)

    def _setup_perspective_section(self) -> None:
        """Create perspective scaling component card."""
        self._perspective_section = DrawingPerspectiveSection(
            context=self._context,
            parent=self,
        )
        self._sections["perspective"] = self._perspective_section
        self._layout.addWidget(self._perspective_section)

    def _setup_audio_section(self) -> None:
        """Create positional audio emitter component card."""
        self._audio_section = DrawingAudioSection(
            drawing_id=self._drawing_id,
            context=self._context,
            on_remove=lambda: self._on_remove_component(component_type="audio"),
            parent=self,
        )
        self._sections["audio"] = self._audio_section
        self._layout.addWidget(self._audio_section)

    def _setup_add_component_bar(self) -> None:
        """Create '+ Add Component' dropdown button."""
        bar = QHBoxLayout()
        self._add_btn = QPushButton("+ Add Component", self)
        menu = QMenu(self._add_btn)

        self._act_add_hotspot = menu.addAction("Interaction Hotspot")
        self._act_add_hotspot.triggered.connect(lambda: self._on_add_component(component_type="hotspot"))

        self._act_add_movement = menu.addAction("Movement Trajectory")
        self._act_add_movement.triggered.connect(lambda: self._on_add_component(component_type="movement"))

        self._act_add_obstacle = menu.addAction("Obstacle Footprint")
        self._act_add_obstacle.triggered.connect(lambda: self._on_add_component(component_type="obstacle"))

        self._act_add_audio = menu.addAction("Audio Emitter")
        self._act_add_audio.triggered.connect(lambda: self._on_add_component(component_type="audio"))

        self._add_btn.setMenu(menu)
        bar.addWidget(self._add_btn)
        self._layout.addLayout(bar)

    def focus_section(self, *, aspect_name: str) -> None:
        """Scroll to and visually focus the target component section card.

        Args:
            aspect_name: Name of section ('visual', 'movement', 'hotspot', 'obstacle', 'perspective', 'audio').
        """
        section = self._sections.get(aspect_name)
        if not section or not section.isVisible():
            return

        parent = self.parentWidget()
        while parent:
            if isinstance(parent, QScrollArea):
                parent.ensureWidgetVisible(section)
                break
            parent = parent.parentWidget()

    def refresh(self) -> None:
        """Update form controls from active drawing model."""
        if self._is_previewing or not shiboken6.isValid(self):
            return
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not drawing:
            return

        self._id_label.setText(drawing.id or "")
        dtype = type(drawing).__name__
        if isinstance(drawing, (StaticImageDrawingModel, MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            dtype = drawing.draw_type
        self._type_label.setText(str(dtype))

        # Visual section refresh
        is_static = isinstance(drawing, StaticImageDrawingModel)
        img_val = "(None)"
        object_id_val: str | None = None
        scale_val: float | None = None
        speed_val: float | None = None
        shadow_val: bool | None = None

        if isinstance(drawing, (StaticImageDrawingModel, MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            img_val = drawing.image
        if isinstance(drawing, (StaticImageDrawingModel, MovingImageDrawingModel)):
            object_id_val = drawing.object_id
        if isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            scale_val = drawing.scale
            speed_val = drawing.speed
            shadow_val = drawing.draw_shadow

        db_coords = (
            [
                drawing.drawbox.bottom_left.x,
                drawing.drawbox.bottom_left.y,
                drawing.drawbox.top_right.x,
                drawing.drawbox.top_right.y,
            ]
            if drawing.drawbox
            else None
        )
        is_flippable = isinstance(drawing, (StaticImageDrawingModel, MovingImageDrawingModel))
        is_flipped_x = (
            drawing.is_flipped_x if isinstance(drawing, (StaticImageDrawingModel, MovingImageDrawingModel)) else False
        )
        is_flipped_y = (
            drawing.is_flipped_y if isinstance(drawing, (StaticImageDrawingModel, MovingImageDrawingModel)) else False
        )

        self._visual_section.refresh(
            image_text=img_val,
            is_static=is_static,
            drawbox=db_coords,
            anchor_offset_y=drawing.anchor_offset_y,
            elevation=drawing.elevation,
            object_id=object_id_val,
            scale=scale_val,
            speed=speed_val,
            draw_shadow=shadow_val,
            is_flippable=is_flippable,
            is_flipped_x=is_flipped_x,
            is_flipped_y=is_flipped_y,
        )

        # Movement section
        has_movement = isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)) and (
            drawing.movement is not None
        )
        self._movement_box.setVisible(has_movement)
        if has_movement:
            self._update_movement_section(drawing=drawing)

        # Hotspot section
        has_hotspot = drawing.hotspot is not None
        self._hotspot_box.setVisible(has_hotspot)
        if has_hotspot:
            self._hotspot_section.refresh()

        # Obstacle section
        has_obstacle = self._refresh_obstacle_section(drawing=drawing)

        # Perspective scaling section
        self._perspective_section.set_drawing(drawing_id=self._drawing_id)

        # Audio emitter section
        has_audio = self._context.get_drawing_audio_emitter(drawing_id=self._drawing_id) is not None
        self._audio_section.setVisible(has_audio)
        if has_audio:
            self._audio_section.refresh()

        # Add Component actions
        self._act_add_hotspot.setEnabled(drawing.hotspot is None)
        can_move = isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel))
        has_current_movement = can_move and drawing.movement is not None
        self._act_add_movement.setEnabled(can_move and not has_current_movement)
        self._act_add_obstacle.setEnabled(not has_obstacle)
        self._act_add_audio.setEnabled(not has_audio)

    def _refresh_obstacle_section(self, *, drawing: DrawingBaseModel) -> bool:
        """Synchronize obstacle widgets in-place and return whether the obstacle card is active."""
        has_obstacle = drawing.blocks_movement or drawing.obstacle_depth_y != 6 or drawing.obstacle_width is not None
        self._obstacle_box.setVisible(has_obstacle)
        self._blocks_movement_check.blockSignals(True)
        self._blocks_movement_check.setChecked(drawing.blocks_movement)
        self._blocks_movement_check.blockSignals(False)

        self._obstacle_depth_spin.blockSignals(True)
        self._obstacle_depth_spin.setValue(drawing.obstacle_depth_y)
        self._obstacle_depth_spin.blockSignals(False)

        self._obstacle_width_spin.blockSignals(True)
        self._obstacle_width_spin.setValue(drawing.obstacle_width if drawing.obstacle_width is not None else 0)
        self._obstacle_width_spin.blockSignals(False)
        return has_obstacle

    def _update_movement_section(self, *, drawing: DrawingBaseModel) -> None:
        """Update trajectory section widget."""
        if not isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)) or not drawing.movement:
            if self._movement_subwidget:
                self._movement_subwidget.deleteLater()
                self._movement_subwidget = None
            return

        from pacdesigner.inspector.movement.registry import default_movement_inspector_registry

        mv_type = "stationary"
        if isinstance(drawing.movement, dict):
            mv_type = drawing.movement.get("type", "stationary")
        elif isinstance(drawing.movement, BaseModel):
            mv_type = type(drawing.movement).__name__.lower().removesuffix("movementconfig")

        if self._movement_subwidget is not None and self._current_movement_type != mv_type:
            self._movement_subwidget.deleteLater()
            self._movement_subwidget = None

        if not self._movement_subwidget:
            self._movement_subwidget = default_movement_inspector_registry.create_section(
                movement_type=mv_type,
                drawing_id=self._drawing_id,
                context=self._context,
                parent=self._movement_box,
            )
            self._current_movement_type = mv_type
            if self._movement_subwidget:
                self._movement_widget_holder.addWidget(self._movement_subwidget)
        else:
            from pacdesigner.inspector.inspector_panel import InspectorWidgetProtocol

            if isinstance(self._movement_subwidget, InspectorWidgetProtocol):
                self._movement_subwidget.refresh()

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

    def _on_blocks_movement_toggled(self, *, checked: bool) -> None:
        """Commit blocks_movement change via an atomic undoable command."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if drawing is None or drawing.blocks_movement == checked:
            return
        cmd = UpdateDrawingObstacleCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            blocks_movement=checked,
            old_blocks_movement=drawing.blocks_movement,
        )
        self._context.push_command(command=cmd)

    def _on_obstacle_depth_preview(self, *, value: int) -> None:
        """Live-preview obstacle depth on canvas without pushing an undo command."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if drawing is None:
            return
        if self._obstacle_depth_preview_baseline is None:
            self._obstacle_depth_preview_baseline = drawing.obstacle_depth_y
        self._is_previewing = True
        try:
            drawing.obstacle_depth_y = value
            self._context.drawing_changed.emit(self._drawing_id)
        finally:
            self._is_previewing = False

    def _on_obstacle_depth_committed(self, *, value: int) -> None:
        """Commit obstacle depth edit as a single atomic undoable command."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if drawing is None:
            self._obstacle_depth_preview_baseline = None
            return
        baseline = (
            self._obstacle_depth_preview_baseline
            if self._obstacle_depth_preview_baseline is not None
            else drawing.obstacle_depth_y
        )
        self._obstacle_depth_preview_baseline = None
        if value == baseline:
            return
        cmd = UpdateDrawingObstacleCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            obstacle_depth_y=value,
            old_obstacle_depth_y=baseline,
        )
        self._context.push_command(command=cmd)

    def _on_obstacle_width_preview(self, *, value: int) -> None:
        """Live-preview obstacle width on canvas without pushing an undo command."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if drawing is None:
            return
        if not self._has_obstacle_width_baseline:
            self._obstacle_width_preview_baseline = drawing.obstacle_width
            self._has_obstacle_width_baseline = True
        width_val = None if value <= 0 else value
        self._is_previewing = True
        try:
            drawing.obstacle_width = width_val
            self._context.drawing_changed.emit(self._drawing_id)
        finally:
            self._is_previewing = False

    def _on_obstacle_width_committed(self, *, value: int) -> None:
        """Commit obstacle width edit as a single atomic undoable command."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if drawing is None:
            self._obstacle_width_preview_baseline = None
            self._has_obstacle_width_baseline = False
            return
        baseline = (
            self._obstacle_width_preview_baseline if self._has_obstacle_width_baseline else drawing.obstacle_width
        )
        self._obstacle_width_preview_baseline = None
        self._has_obstacle_width_baseline = False
        width_val = None if value <= 0 else value
        if width_val == baseline:
            return
        cmd = UpdateDrawingObstacleCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            obstacle_width=width_val,
            clear_obstacle_width=width_val is None,
            old_obstacle_width=baseline,
            has_old_obstacle_width=True,
        )
        self._context.push_command(command=cmd)
