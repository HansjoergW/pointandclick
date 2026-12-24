"""DrawingPerspectiveSection providing 3-mode perspective scaling controls for drawing models."""

from __future__ import annotations

from typing import TYPE_CHECKING

import shiboken6
from PySide6.QtCore import Slot
from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QGroupBox,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.commands.drawing_perspective_commands import UpdateDrawingPerspectiveScalingCommand
from pacdesigner.inspector.numeric_spinbox import InspectorDoubleSpinBox, InspectorSpinBox
from pacframework.core.scene.drawings import PerspectiveScalingModel
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel

if TYPE_CHECKING:
    from pacdesigner.state.document_context import DocumentContext

_MODE_INHERIT = "inherit"
_MODE_CUSTOM = "custom"
_MODE_DISABLED = "disabled"


class DrawingPerspectiveSection(QWidget):
    """Collapsible card editing 3-mode perspective scaling for scenery drawings."""

    def __init__(self, *, context: DocumentContext, parent: QWidget | None = None) -> None:
        """Initialize drawing perspective scaling card with 3-mode selector.

        Args:
            context: Active DocumentContext.
            parent: Optional parent Qt widget.
        """
        super().__init__(parent)
        self._context = context
        self._drawing_id: str | None = None
        self._is_previewing: bool = False
        self._has_preview_baseline: bool = False
        self._preview_baseline: PerspectiveScalingModel | None = None

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)

        self._group_box = QGroupBox("Perspective Scaling", self)
        form_layout = QFormLayout(self._group_box)
        form_layout.setContentsMargins(8, 8, 8, 8)

        self._mode_combo = QComboBox(self._group_box)
        self._mode_combo.addItem("Inherit (Scene Default)", _MODE_INHERIT)
        self._mode_combo.addItem("Custom Override", _MODE_CUSTOM)
        self._mode_combo.addItem("Disabled", _MODE_DISABLED)
        self._mode_combo.currentIndexChanged.connect(self._on_mode_changed)
        form_layout.addRow("Mode:", self._mode_combo)

        self._info_label = QLabel("", self._group_box)
        self._info_label.setWordWrap(True)
        self._info_label.setStyleSheet("color: #6b7280; font-style: italic;")
        form_layout.addRow(self._info_label)

        self._y_near_spin = InspectorSpinBox(parent=self._group_box)
        self._y_near_spin.setRange(0, 5000)
        self._y_near_spin.setSingleStep(5)
        self._y_near_spin.valueChanged.connect(lambda _: self._on_value_preview())
        self._y_near_spin.editingFinished.connect(self._on_value_committed)
        form_layout.addRow("Y Near:", self._y_near_spin)

        self._scale_near_spin = InspectorDoubleSpinBox(parent=self._group_box)
        self._scale_near_spin.setRange(0.01, 10.0)
        self._scale_near_spin.setSingleStep(0.05)
        self._scale_near_spin.valueChanged.connect(lambda _: self._on_value_preview())
        self._scale_near_spin.editingFinished.connect(self._on_value_committed)
        form_layout.addRow("Scale Near:", self._scale_near_spin)

        self._y_far_spin = InspectorSpinBox(parent=self._group_box)
        self._y_far_spin.setRange(0, 5000)
        self._y_far_spin.setSingleStep(5)
        self._y_far_spin.valueChanged.connect(lambda _: self._on_value_preview())
        self._y_far_spin.editingFinished.connect(self._on_value_committed)
        form_layout.addRow("Y Far:", self._y_far_spin)

        self._scale_far_spin = InspectorDoubleSpinBox(parent=self._group_box)
        self._scale_far_spin.setRange(0.01, 10.0)
        self._scale_far_spin.setSingleStep(0.05)
        self._scale_far_spin.valueChanged.connect(lambda _: self._on_value_preview())
        self._scale_far_spin.editingFinished.connect(self._on_value_committed)
        form_layout.addRow("Scale Far:", self._scale_far_spin)

        self._layout.addWidget(self._group_box)

        self._context.drawing_changed.connect(self._on_drawing_changed_slot)
        self._context.environment_changed.connect(self._on_environment_changed_slot)

    @Slot()
    def _on_drawing_changed_slot(self, drawing_id: str) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Qt slot wrapper for drawing_changed signal."""
        self._on_drawing_changed(drawing_id=drawing_id)

    @Slot()
    def _on_environment_changed_slot(self) -> None:
        """Qt slot wrapper for environment_changed signal."""
        if not shiboken6.isValid(self) or self._is_previewing:
            return
        if self._drawing_id is not None:
            self.set_drawing(drawing_id=self._drawing_id)

    def _on_drawing_changed(self, *, drawing_id: str) -> None:
        """Refresh controls when active drawing changes externally (e.g. undo/redo)."""
        if not shiboken6.isValid(self) or self._is_previewing:
            return
        if self._drawing_id == drawing_id:
            self.set_drawing(drawing_id=drawing_id)

    def set_drawing(self, *, drawing_id: str) -> None:
        """Load and bind perspective scaling model for specified drawing.

        Args:
            drawing_id: Identifier of active drawing.
        """
        if not shiboken6.isValid(self) or self._is_previewing:
            return
        self._drawing_id = drawing_id
        drawing = self._context.get_drawing(drawing_id=drawing_id)
        if not isinstance(drawing, (AnimatedSpriteDrawingModel, MovingImageDrawingModel)):
            self.setVisible(False)
            return

        self.setVisible(True)
        scene_scaling = self._context.scene.scenery.perspective_scaling
        if drawing.perspective_scaling is not None:
            mode = _MODE_CUSTOM
            display_scaling: PerspectiveScalingModel | None = drawing.perspective_scaling
        elif drawing.is_inheriting_perspective:
            mode = _MODE_INHERIT
            display_scaling = scene_scaling
        else:
            mode = _MODE_DISABLED
            display_scaling = None

        widgets = (
            self._mode_combo,
            self._y_near_spin,
            self._scale_near_spin,
            self._y_far_spin,
            self._scale_far_spin,
        )
        for widget in widgets:
            widget.blockSignals(True)
        try:
            mode_idx = self._mode_combo.findData(mode)
            self._mode_combo.setCurrentIndex(mode_idx if mode_idx >= 0 else 0)
            is_custom = mode == _MODE_CUSTOM
            for spin in (self._y_near_spin, self._scale_near_spin, self._y_far_spin, self._scale_far_spin):
                spin.setEnabled(is_custom)
            if display_scaling is not None:
                self._y_near_spin.setValue(display_scaling.y_near)
                self._scale_near_spin.setValue(display_scaling.scale_near)
                self._y_far_spin.setValue(display_scaling.y_far)
                self._scale_far_spin.setValue(display_scaling.scale_far)
        finally:
            for widget in widgets:
                widget.blockSignals(False)

        self._update_info_label(mode=mode, scene_scaling=scene_scaling)

    def _update_info_label(
        self,
        *,
        mode: str,
        scene_scaling: PerspectiveScalingModel | None,
    ) -> None:
        """Update the non-blocking informational notice for the active perspective mode."""
        if mode == _MODE_INHERIT:
            if scene_scaling is not None:
                text = (
                    f"Inheriting scene perspective (Y: {scene_scaling.y_near} -> {scene_scaling.y_far}, "
                    f"Scale: {scene_scaling.scale_near:.2f} -> {scene_scaling.scale_far:.2f})."
                )
            else:
                text = "No scene global perspective configured (using base scale)."
        elif mode == _MODE_CUSTOM and scene_scaling is not None:
            text = "Info: Overrides scene global perspective scaling."
        elif mode == _MODE_DISABLED and scene_scaling is not None:
            text = "Info: Scene global perspective scaling is disabled for this entity."
        else:
            text = ""

        self._info_label.setText(text)
        self._info_label.setVisible(bool(text))

    def _on_mode_changed(self) -> None:
        """Commit 3-mode perspective scaling transition via atomic undo command."""
        if self._drawing_id is None:
            return
        self._has_preview_baseline = False
        self._preview_baseline = None
        mode = str(self._mode_combo.currentData())

        if mode == _MODE_CUSTOM:
            scene_ps = self._context.scene.scenery.perspective_scaling
            new_scaling = (
                scene_ps.model_copy(deep=True)
                if scene_ps is not None
                else PerspectiveScalingModel(
                    y_near=self._y_near_spin.value() or 50,
                    scale_near=self._scale_near_spin.value() if self._scale_near_spin.value() > 0.01 else 1.0,
                    y_far=self._y_far_spin.value() or 150,
                    scale_far=self._scale_far_spin.value() if self._scale_far_spin.value() > 0.01 else 0.5,
                )
            )
            cmd = UpdateDrawingPerspectiveScalingCommand(
                context=self._context,
                drawing_id=self._drawing_id,
                perspective_scaling=new_scaling,
                clear_perspective_scaling=False,
                is_inheriting_perspective=True,
                text="Set Drawing Custom Perspective Scaling",
            )
        elif mode == _MODE_INHERIT:
            cmd = UpdateDrawingPerspectiveScalingCommand(
                context=self._context,
                drawing_id=self._drawing_id,
                perspective_scaling=None,
                clear_perspective_scaling=True,
                is_inheriting_perspective=True,
                text="Inherit Scene Perspective Scaling for Drawing",
            )
        else:
            cmd = UpdateDrawingPerspectiveScalingCommand(
                context=self._context,
                drawing_id=self._drawing_id,
                perspective_scaling=None,
                clear_perspective_scaling=True,
                is_inheriting_perspective=False,
                text="Disable Perspective Scaling for Drawing",
            )
        self._context.push_command(command=cmd)
        self.set_drawing(drawing_id=self._drawing_id)

    def _on_value_preview(self) -> None:
        """Live-preview custom perspective scaling changes without pushing an undo command."""
        if self._drawing_id is None or str(self._mode_combo.currentData()) != _MODE_CUSTOM:
            return
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (AnimatedSpriteDrawingModel, MovingImageDrawingModel)):
            return
        if not self._has_preview_baseline:
            current = drawing.perspective_scaling
            self._preview_baseline = current.model_copy(deep=True) if current is not None else None
            self._has_preview_baseline = True
        self._is_previewing = True
        try:
            drawing.perspective_scaling = PerspectiveScalingModel(
                y_near=self._y_near_spin.value(),
                scale_near=self._scale_near_spin.value(),
                y_far=self._y_far_spin.value(),
                scale_far=self._scale_far_spin.value(),
            )
            self._context.drawing_changed.emit(self._drawing_id)
        finally:
            self._is_previewing = False

    def _on_value_committed(self) -> None:
        """Commit edited custom perspective scaling values via atomic undo command."""
        if self._drawing_id is None or str(self._mode_combo.currentData()) != _MODE_CUSTOM:
            return
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (AnimatedSpriteDrawingModel, MovingImageDrawingModel)):
            return
        new_scaling = PerspectiveScalingModel(
            y_near=self._y_near_spin.value(),
            scale_near=self._scale_near_spin.value(),
            y_far=self._y_far_spin.value(),
            scale_far=self._scale_far_spin.value(),
        )
        if self._has_preview_baseline:
            drawing.perspective_scaling = (
                self._preview_baseline.model_copy(deep=True) if self._preview_baseline is not None else None
            )
            self._has_preview_baseline = False
            self._preview_baseline = None
        if drawing.perspective_scaling == new_scaling:
            return
        cmd = UpdateDrawingPerspectiveScalingCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            perspective_scaling=new_scaling,
        )
        self._context.push_command(command=cmd)
