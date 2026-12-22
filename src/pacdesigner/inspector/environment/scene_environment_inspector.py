"""SceneEnvironmentInspector editing scene-level world_bounds configuration."""

import shiboken6
from PySide6.QtWidgets import (
    QCheckBox,
    QFormLayout,
    QLabel,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.commands.scene_property_commands import UpdateWorldBoundsCommand
from pacdesigner.state.document_context import DocumentContext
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

        self._layout = QVBoxLayout(self)
        self._form = QFormLayout()
        self._layout.addLayout(self._form)

        header = QLabel("<h3>Scene Environment</h3>", self)
        self._form.addRow(header)

        self._custom_bounds_chk = QCheckBox("Use Custom World Bounds", self)
        self._custom_bounds_chk.toggled.connect(lambda checked: self._on_custom_bounds_toggled(checked=checked))
        self._form.addRow(self._custom_bounds_chk)

        self._wb_width_spin = QSpinBox(self)
        self._wb_width_spin.setRange(1, 32768)
        self._wb_width_spin.setSingleStep(10)
        self._wb_width_spin.valueChanged.connect(lambda _: self._on_world_bounds_preview())
        self._wb_width_spin.editingFinished.connect(self._on_world_bounds_committed)
        self._form.addRow("World Width:", self._wb_width_spin)

        self._wb_height_spin = QSpinBox(self)
        self._wb_height_spin.setRange(1, 32768)
        self._wb_height_spin.setSingleStep(10)
        self._wb_height_spin.valueChanged.connect(lambda _: self._on_world_bounds_preview())
        self._wb_height_spin.editingFinished.connect(self._on_world_bounds_committed)
        self._form.addRow("World Height:", self._wb_height_spin)

        self._layout.addStretch()
        self.refresh()

    def refresh(self) -> None:
        """Update form controls in-place from DocumentContext."""
        if not shiboken6.isValid(self) or self._is_previewing:
            return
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
