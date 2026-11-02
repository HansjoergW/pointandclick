"""Inspector section for editing Patrol movement trajectory."""

from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.canvas.canvas_command_dispatcher import CanvasCommandDispatcher
from pacdesigner.commands.movement_commands import ModifyPatrolModeCommand
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel


class PatrolMovementSection(QWidget):
    """Sub-inspector widget for editing patrol trajectory mode and waypoints."""

    def __init__(
        self,
        *,
        drawing_id: str,
        context: DocumentContext,
        parent: QWidget | None = None,
    ) -> None:
        """Initialize PatrolMovementSection.

        Args:
            drawing_id: Identifier of target drawing.
            context: Document context.
            parent: Optional parent widget.
        """
        super().__init__(parent)
        self._drawing_id: str = drawing_id
        self._context: DocumentContext = context
        self._dispatcher = CanvasCommandDispatcher(
            context=context,
            converter=self._make_dummy_converter(),
        )

        self._layout = QVBoxLayout(self)
        self._form = QFormLayout()
        self._layout.addLayout(self._form)

        # Mode dropdown (pingpong / loop)
        self._mode_combo = QComboBox(self)
        self._mode_combo.addItems(["pingpong", "loop"])
        self._form.addRow("Patrol Mode:", self._mode_combo)
        self._mode_combo.currentTextChanged.connect(lambda txt: self._on_mode_changed(mode=txt))

        # Waypoints container
        self._waypoints_layout = QVBoxLayout()
        self._layout.addLayout(self._waypoints_layout)

        # Buttons
        btn_layout = QHBoxLayout()
        self._add_btn = QPushButton("+ Add Waypoint", self)
        self._add_btn.clicked.connect(self._on_add_waypoint)
        btn_layout.addWidget(self._add_btn)
        self._layout.addLayout(btn_layout)

        self._layout.addStretch()
        self.refresh()

    def _make_dummy_converter(self):
        class _C:
            def to_game_coords(self, *, x: float, y: float) -> tuple[float, float]:
                return x, y

        return _C()

    def refresh(self) -> None:
        """Synchronize form widgets with active drawing model."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            return
        movement = drawing.movement
        if not isinstance(movement, PatrolMovementConfig):
            return

        self._mode_combo.blockSignals(True)
        self._mode_combo.setCurrentText(movement.mode)
        self._mode_combo.blockSignals(False)

        # Clear and rebuild waypoint rows
        while self._waypoints_layout.count() > 0:
            item = self._waypoints_layout.takeAt(0)
            if item is not None:
                w = item.widget()
                if w is not None:
                    w.deleteLater()

        for idx, wp in enumerate(movement.waypoints):
            row_widget = QWidget(self)
            row_layout = QHBoxLayout(row_widget)
            row_layout.setContentsMargins(0, 0, 0, 0)

            lbl = QLabel(f"WP {idx + 1}:", row_widget)
            spin_x = QSpinBox(row_widget)
            spin_x.setRange(-9999, 9999)
            spin_x.setValue(int(wp.x))

            spin_y = QSpinBox(row_widget)
            spin_y.setRange(-9999, 9999)
            spin_y.setValue(int(wp.y))

            spin_x.valueChanged.connect(lambda val, i=idx: self._on_coord_changed(index=i, x=val, y=None))
            spin_y.valueChanged.connect(lambda val, i=idx: self._on_coord_changed(index=i, x=None, y=val))

            del_btn = QPushButton("✕", row_widget)
            del_btn.setMaximumWidth(28)
            del_btn.clicked.connect(lambda _, i=idx: self._on_delete_waypoint(index=i))

            row_layout.addWidget(lbl)
            row_layout.addWidget(spin_x)
            row_layout.addWidget(spin_y)
            row_layout.addWidget(del_btn)

            self._waypoints_layout.addWidget(row_widget)

    def _on_mode_changed(self, *, mode: str) -> None:
        """Handle patrol mode dropdown change."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            return
        if isinstance(drawing.movement, PatrolMovementConfig):
            old_mode = str(drawing.movement.mode)
            if old_mode != mode:
                cmd = ModifyPatrolModeCommand(
                    context=self._context,
                    drawing_id=self._drawing_id,
                    old_mode=old_mode,
                    new_mode=mode,
                )
                self._context.undo_stack.push(cmd)

    def _on_coord_changed(self, *, index: int, x: int | None, y: int | None) -> None:
        """Handle numeric edit in waypoint coordinate spinboxes."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            return
        if not isinstance(drawing.movement, PatrolMovementConfig):
            return
        if 0 <= index < len(drawing.movement.waypoints):
            old_wps = [(p.x, p.y) for p in drawing.movement.waypoints]
            new_wps = list(old_wps)
            cur_x, cur_y = new_wps[index]
            new_wps[index] = (cur_x if x is None else float(x), cur_y if y is None else float(y))
            self._dispatcher.commit_patrol_waypoints(
                drawing_id=self._drawing_id,
                old_waypoints=old_wps,
                new_waypoints=new_wps,
            )

    def _on_add_waypoint(self) -> None:
        """Append a new waypoint to the patrol sequence."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            return
        if not isinstance(drawing.movement, PatrolMovementConfig):
            return
        old_wps = [(p.x, p.y) for p in drawing.movement.waypoints]
        last_x, last_y = old_wps[-1] if old_wps else (100.0, 100.0)
        new_wps = [*list(old_wps), (last_x + 50.0, last_y)]
        self._dispatcher.commit_patrol_waypoints(
            drawing_id=self._drawing_id,
            old_waypoints=old_wps,
            new_waypoints=new_wps,
        )
        self.refresh()

    def _on_delete_waypoint(self, *, index: int) -> None:
        """Remove a waypoint from the patrol sequence."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            return
        if not isinstance(drawing.movement, PatrolMovementConfig):
            return
        if len(drawing.movement.waypoints) <= 1:
            return
        old_wps = [(p.x, p.y) for p in drawing.movement.waypoints]
        new_wps = [wp for i, wp in enumerate(old_wps) if i != index]
        self._dispatcher.commit_patrol_waypoints(
            drawing_id=self._drawing_id,
            old_waypoints=old_wps,
            new_waypoints=new_wps,
        )
        self.refresh()
