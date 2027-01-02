"""Inspector section for editing Patrol movement trajectory."""

import shiboken6
from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.commands.movement_commands import ModifyPatrolModeCommand
from pacdesigner.inspector.coordinate_list_widget import CoordinateListWidget
from pacdesigner.inspector.movement.patrol_adapter import PatrolWaypointsAdapter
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
        self._adapter = PatrolWaypointsAdapter(context=context, drawing_id=drawing_id)

        self._layout = QVBoxLayout(self)
        self._form = QFormLayout()
        self._layout.addLayout(self._form)

        # Mode dropdown (pingpong / loop)
        self._mode_combo = QComboBox(self)
        self._mode_combo.addItems(["pingpong", "loop"])
        self._form.addRow("Patrol Mode:", self._mode_combo)
        self._mode_combo.currentTextChanged.connect(lambda txt: self._on_mode_changed(mode=txt))

        # Reusable CoordinateListWidget for waypoints
        self._coordinate_list = CoordinateListWidget(
            adapter=self._adapter,
            label_prefix="WP",
            add_button_label="+ Add Waypoint",
            parent=self,
        )
        self._layout.addWidget(self._coordinate_list)
        self._layout.addStretch()

        self.refresh()

    @property
    def coordinate_list(self) -> CoordinateListWidget:
        """Get the embedded CoordinateListWidget."""
        return self._coordinate_list

    def refresh(self) -> None:
        """Synchronize form widgets with active drawing model."""
        if not shiboken6.isValid(self):
            return
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            return
        movement = drawing.movement
        if not isinstance(movement, PatrolMovementConfig):
            return

        self._mode_combo.blockSignals(True)
        self._mode_combo.setCurrentText(movement.mode)
        self._mode_combo.blockSignals(False)

        self._coordinate_list.refresh()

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
                self._context.push_command(command=cmd)
