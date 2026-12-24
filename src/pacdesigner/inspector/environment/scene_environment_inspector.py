"""SceneEnvironmentInspector editing scene-level world_bounds and global perspective_scaling."""

import shiboken6
from PySide6.QtWidgets import (
    QCheckBox,
    QFormLayout,
    QGroupBox,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.commands.scene_property_commands import (
    UpdateScenePerspectiveScalingCommand,
    UpdateWorldBoundsCommand,
)
from pacdesigner.inspector.numeric_spinbox import InspectorDoubleSpinBox, InspectorSpinBox
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.scene.drawings import PerspectiveScalingModel
from pacframework.core.scene.models import WorldBoundsModel


class SceneEnvironmentInspector(QWidget):
    """Property inspector mounted for the Hierarchy Tree Environment node."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        parent: QWidget | None = None,
    ) -> None:
        """Initialize SceneEnvironmentInspector.

        Args:
            context: DocumentContext reference.
            parent: Optional parent widget.
        """
        super().__init__(parent)
        self._context: DocumentContext = context
        self._is_previewing: bool = False
        self._has_preview_baseline: bool = False
        self._preview_baseline: WorldBoundsModel | None = None
        self._has_ps_preview_baseline: bool = False
        self._ps_preview_baseline: PerspectiveScalingModel | None = None

        self._layout = QVBoxLayout(self)
        self._form = QFormLayout()
        self._layout.addLayout(self._form)

        header = QLabel("<h3>Scene Environment</h3>", self)
        self._form.addRow(header)

        self._build_world_bounds_section()
        self._build_perspective_section()

        self._layout.addStretch()
        self.refresh()

    def _build_world_bounds_section(self) -> None:
        """Construct the world_bounds checkbox and dimension spinboxes."""
        self._custom_bounds_chk = QCheckBox("Use Custom World Bounds", self)
        self._custom_bounds_chk.toggled.connect(lambda checked: self._on_custom_bounds_toggled(checked=checked))
        self._form.addRow(self._custom_bounds_chk)

        self._wb_width_spin = InspectorSpinBox(parent=self)
        self._wb_width_spin.setRange(1, 32768)
        self._wb_width_spin.setSingleStep(10)
        self._wb_width_spin.valueChanged.connect(lambda _: self._on_world_bounds_preview())
        self._wb_width_spin.editingFinished.connect(self._on_world_bounds_committed)
        self._form.addRow("World Width:", self._wb_width_spin)

        self._wb_height_spin = InspectorSpinBox(parent=self)
        self._wb_height_spin.setRange(1, 32768)
        self._wb_height_spin.setSingleStep(10)
        self._wb_height_spin.valueChanged.connect(lambda _: self._on_world_bounds_preview())
        self._wb_height_spin.editingFinished.connect(self._on_world_bounds_committed)
        self._form.addRow("World Height:", self._wb_height_spin)

    def _build_perspective_section(self) -> None:
        """Construct the checkable Scene Global Perspective Scaling group box."""
        self._perspective_group = QGroupBox("Scene Global Perspective Scaling", self)
        self._perspective_group.setCheckable(True)
        self._perspective_group.setChecked(False)
        self._perspective_group.toggled.connect(lambda checked: self._on_perspective_toggled(checked=checked))

        ps_form = QFormLayout(self._perspective_group)

        self._y_near_spin = InspectorSpinBox(parent=self._perspective_group)
        self._y_near_spin.setRange(-5000, 5000)
        self._y_near_spin.setSingleStep(5)
        self._y_near_spin.valueChanged.connect(lambda _: self._on_perspective_preview())
        self._y_near_spin.editingFinished.connect(self._on_perspective_committed)
        ps_form.addRow("Y Near (Foreground):", self._y_near_spin)

        self._scale_near_spin = InspectorDoubleSpinBox(parent=self._perspective_group)
        self._scale_near_spin.setRange(0.01, 10.0)
        self._scale_near_spin.setSingleStep(0.05)
        self._scale_near_spin.valueChanged.connect(lambda _: self._on_perspective_preview())
        self._scale_near_spin.editingFinished.connect(self._on_perspective_committed)
        ps_form.addRow("Scale Near:", self._scale_near_spin)

        self._y_far_spin = InspectorSpinBox(parent=self._perspective_group)
        self._y_far_spin.setRange(-5000, 5000)
        self._y_far_spin.setSingleStep(5)
        self._y_far_spin.valueChanged.connect(lambda _: self._on_perspective_preview())
        self._y_far_spin.editingFinished.connect(self._on_perspective_committed)
        ps_form.addRow("Y Far (Background):", self._y_far_spin)

        self._scale_far_spin = InspectorDoubleSpinBox(parent=self._perspective_group)
        self._scale_far_spin.setRange(0.01, 10.0)
        self._scale_far_spin.setSingleStep(0.05)
        self._scale_far_spin.valueChanged.connect(lambda _: self._on_perspective_preview())
        self._scale_far_spin.editingFinished.connect(self._on_perspective_committed)
        ps_form.addRow("Scale Far:", self._scale_far_spin)

        self._layout.addWidget(self._perspective_group)

    def refresh(self) -> None:
        """Update form controls in-place from DocumentContext."""
        if not shiboken6.isValid(self) or self._is_previewing:
            return
        self._refresh_world_bounds()
        self._refresh_perspective_scaling()

    def _refresh_world_bounds(self) -> None:
        """Synchronize world_bounds controls from scene model."""
        bounds = self._context.scene.scenery.world_bounds
        vp_w, vp_h = self._context.viewport_dimensions
        is_custom = bounds is not None
        disp_w = bounds.width if bounds is not None else vp_w
        disp_h = bounds.height if bounds is not None else vp_h

        widgets = (self._custom_bounds_chk, self._wb_width_spin, self._wb_height_spin)
        for widget in widgets:
            widget.blockSignals(True)
        try:
            self._custom_bounds_chk.setChecked(is_custom)
            self._wb_width_spin.setEnabled(is_custom)
            self._wb_height_spin.setEnabled(is_custom)
            self._wb_width_spin.setValue(disp_w)
            self._wb_height_spin.setValue(disp_h)
        finally:
            for widget in widgets:
                widget.blockSignals(False)

    def _refresh_perspective_scaling(self) -> None:
        """Synchronize scene-level perspective_scaling controls from scene model."""
        scaling = self._context.scene.scenery.perspective_scaling
        is_enabled = scaling is not None
        widgets = (
            self._perspective_group,
            self._y_near_spin,
            self._scale_near_spin,
            self._y_far_spin,
            self._scale_far_spin,
        )
        for widget in widgets:
            widget.blockSignals(True)
        try:
            self._perspective_group.setChecked(is_enabled)
            if scaling is not None:
                self._y_near_spin.setValue(scaling.y_near)
                self._scale_near_spin.setValue(scaling.scale_near)
                self._y_far_spin.setValue(scaling.y_far)
                self._scale_far_spin.setValue(scaling.scale_far)
        finally:
            for widget in widgets:
                widget.blockSignals(False)

    def _on_custom_bounds_toggled(self, *, checked: bool) -> None:
        """Toggle scene.scenery.world_bounds between viewport defaults and None via undo command."""
        self._has_preview_baseline = False
        self._preview_baseline = None
        current = self._context.scene.scenery.world_bounds
        if checked:
            if current is None:
                vp_w, vp_h = self._context.viewport_dimensions
                cmd = UpdateWorldBoundsCommand(
                    context=self._context,
                    width=vp_w,
                    height=vp_h,
                    text="Enable Custom World Bounds",
                )
                self._context.push_command(command=cmd)
        elif current is not None:
            cmd = UpdateWorldBoundsCommand(
                context=self._context,
                width=None,
                height=None,
                text="Disable Custom World Bounds",
            )
            self._context.push_command(command=cmd)
        self.refresh()

    def _on_world_bounds_preview(self) -> None:
        """Live-preview world bounds changes on the canvas without pushing an undo command."""
        if not self._custom_bounds_chk.isChecked():
            return
        if not self._has_preview_baseline:
            current = self._context.scene.scenery.world_bounds
            self._preview_baseline = current.model_copy(deep=True) if current is not None else None
            self._has_preview_baseline = True
        self._is_previewing = True
        try:
            self._context.scene.scenery.world_bounds = WorldBoundsModel(
                width=self._wb_width_spin.value(),
                height=self._wb_height_spin.value(),
            )
            self._context.environment_changed.emit()
        finally:
            self._is_previewing = False

    def _on_world_bounds_committed(self) -> None:
        """Commit edited world bounds as a single atomic UpdateWorldBoundsCommand."""
        if not self._custom_bounds_chk.isChecked():
            return
        width = self._wb_width_spin.value()
        height = self._wb_height_spin.value()
        if self._has_preview_baseline:
            self._context.scene.scenery.world_bounds = (
                self._preview_baseline.model_copy(deep=True) if self._preview_baseline is not None else None
            )
            self._has_preview_baseline = False
            self._preview_baseline = None
        current = self._context.scene.scenery.world_bounds
        if current is not None and current.width == width and current.height == height:
            return
        cmd = UpdateWorldBoundsCommand(context=self._context, width=width, height=height)
        self._context.push_command(command=cmd)

    def _on_perspective_toggled(self, *, checked: bool) -> None:
        """Toggle scene.scenery.perspective_scaling between defaults and None via atomic undo."""
        self._has_ps_preview_baseline = False
        self._ps_preview_baseline = None
        current = self._context.scene.scenery.perspective_scaling
        if checked:
            if current is None:
                new_scaling = PerspectiveScalingModel(
                    y_near=self._y_near_spin.value() or 100,
                    scale_near=self._scale_near_spin.value() if self._scale_near_spin.value() > 0.01 else 1.5,
                    y_far=self._y_far_spin.value() or 350,
                    scale_far=self._scale_far_spin.value() if self._scale_far_spin.value() > 0.01 else 0.6,
                )
                cmd = UpdateScenePerspectiveScalingCommand(
                    context=self._context,
                    perspective_scaling=new_scaling,
                    text="Enable Scene Perspective Scaling",
                )
                self._context.push_command(command=cmd)
        elif current is not None:
            cmd = UpdateScenePerspectiveScalingCommand(
                context=self._context,
                perspective_scaling=None,
                text="Disable Scene Perspective Scaling",
            )
            self._context.push_command(command=cmd)
        self.refresh()

    def _on_perspective_preview(self) -> None:
        """Live-preview scene global perspective scaling without pushing an undo command."""
        if not self._perspective_group.isChecked():
            return
        if not self._has_ps_preview_baseline:
            current = self._context.scene.scenery.perspective_scaling
            self._ps_preview_baseline = current.model_copy(deep=True) if current is not None else None
            self._has_ps_preview_baseline = True
        self._is_previewing = True
        try:
            self._context.scene.scenery.perspective_scaling = PerspectiveScalingModel(
                y_near=self._y_near_spin.value(),
                scale_near=self._scale_near_spin.value(),
                y_far=self._y_far_spin.value(),
                scale_far=self._scale_far_spin.value(),
            )
            self._context.environment_changed.emit()
        finally:
            self._is_previewing = False

    def _on_perspective_committed(self) -> None:
        """Commit edited scene global perspective scaling as a single atomic undo command."""
        if not self._perspective_group.isChecked():
            return
        new_scaling = PerspectiveScalingModel(
            y_near=self._y_near_spin.value(),
            scale_near=self._scale_near_spin.value(),
            y_far=self._y_far_spin.value(),
            scale_far=self._scale_far_spin.value(),
        )
        if self._has_ps_preview_baseline:
            self._context.scene.scenery.perspective_scaling = (
                self._ps_preview_baseline.model_copy(deep=True) if self._ps_preview_baseline is not None else None
            )
            self._has_ps_preview_baseline = False
            self._ps_preview_baseline = None
        current = self._context.scene.scenery.perspective_scaling
        if current == new_scaling:
            return
        cmd = UpdateScenePerspectiveScalingCommand(
            context=self._context,
            perspective_scaling=new_scaling,
        )
        self._context.push_command(command=cmd)
