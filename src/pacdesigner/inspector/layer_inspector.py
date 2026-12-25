"""LayerInspector for editing parallax SceneryLayerModel properties."""

from typing import Any

import shiboken6
from PySide6.QtWidgets import (
    QCheckBox,
    QDoubleSpinBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.commands.layer_commands import UpdateLayerPropertyCommand
from pacdesigner.dialogs.scoped_asset_picker import ScopedAssetPicker
from pacdesigner.inspector.numeric_spinbox import InspectorDoubleSpinBox, InspectorSpinBox
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.scene.models import SceneryLayerModel


class LayerInspector(QWidget):
    """Property inspector for a single parallax SceneryLayerModel."""

    def __init__(
        self,
        *,
        layer_id: str,
        context: DocumentContext,
        parent: QWidget | None = None,
    ) -> None:
        """Initialize LayerInspector.

        Args:
            layer_id: Unique identifier of the target layer.
            context: DocumentContext reference.
            parent: Parent widget.
        """
        super().__init__(parent)
        self._layer_id: str = layer_id
        self._context: DocumentContext = context
        self._is_previewing: bool = False
        self._scale_baseline: tuple[float, float] | None = None
        self._field_baselines: dict[str, Any] = {}
        self._keep_aspect_initialized: bool = False
        self._aspect_ratio: float = 1.0

        self._layout = QVBoxLayout(self)
        self._form = QFormLayout()
        self._layout.addLayout(self._form)

        self._header = QLabel(f"<h3>Layer: {layer_id}</h3>", self)
        self._form.addRow(self._header)

        self._image_edit = QLineEdit(self)
        self._image_edit.setReadOnly(True)
        browse_btn = QPushButton("Browse Asset...", self)
        browse_btn.clicked.connect(self._on_browse_clicked)
        img_layout = QHBoxLayout()
        img_layout.addWidget(self._image_edit)
        img_layout.addWidget(browse_btn)
        self._form.addRow("Image:", img_layout)

        self._z_index_spin = InspectorSpinBox(parent=self)
        self._z_index_spin.setRange(-1000, 1000)
        self._z_index_spin.valueChanged.connect(lambda val: self._on_field_preview(field_name="z_index", new_value=val))
        self._z_index_spin.editingFinished.connect(
            lambda: self._commit_field_spin(field_name="z_index", new_value=self._z_index_spin.value())
        )
        self._form.addRow("Z Index:", self._z_index_spin)

        self._setup_transform_controls()
        self._setup_scale_controls()

        self._repeat_x_chk = QCheckBox(self)
        self._repeat_x_chk.toggled.connect(lambda val: self._commit_property(field_name="repeat_x", new_value=val))
        self._form.addRow("Repeat X:", self._repeat_x_chk)

        self._repeat_y_chk = QCheckBox(self)
        self._repeat_y_chk.toggled.connect(lambda val: self._commit_property(field_name="repeat_y", new_value=val))
        self._form.addRow("Repeat Y:", self._repeat_y_chk)

        self._layout.addStretch()
        self.refresh()

    def _setup_transform_controls(self) -> None:
        """Create Scroll Factor X/Y and Offset X/Y two-tier spinboxes."""
        self._scroll_x_spin = self._make_double_spin(min_val=-10.0, max_val=10.0, step=0.05)
        self._scroll_x_spin.valueChanged.connect(
            lambda val: self._on_field_preview(field_name="scroll_factor_x", new_value=val)
        )
        self._scroll_x_spin.editingFinished.connect(
            lambda: self._commit_field_spin(field_name="scroll_factor_x", new_value=self._scroll_x_spin.value())
        )
        self._form.addRow("Scroll Factor X:", self._scroll_x_spin)

        self._scroll_y_spin = self._make_double_spin(min_val=-10.0, max_val=10.0, step=0.05)
        self._scroll_y_spin.valueChanged.connect(
            lambda val: self._on_field_preview(field_name="scroll_factor_y", new_value=val)
        )
        self._scroll_y_spin.editingFinished.connect(
            lambda: self._commit_field_spin(field_name="scroll_factor_y", new_value=self._scroll_y_spin.value())
        )
        self._form.addRow("Scroll Factor Y:", self._scroll_y_spin)

        self._offset_x_spin = self._make_int_spin(min_val=-32768, max_val=32768)
        self._offset_x_spin.valueChanged.connect(
            lambda val: self._on_field_preview(field_name="offset_x", new_value=val)
        )
        self._offset_x_spin.editingFinished.connect(
            lambda: self._commit_field_spin(field_name="offset_x", new_value=self._offset_x_spin.value())
        )
        self._form.addRow("Offset X:", self._offset_x_spin)

        self._offset_y_spin = self._make_int_spin(min_val=-32768, max_val=32768)
        self._offset_y_spin.valueChanged.connect(
            lambda val: self._on_field_preview(field_name="offset_y", new_value=val)
        )
        self._offset_y_spin.editingFinished.connect(
            lambda: self._commit_field_spin(field_name="offset_y", new_value=self._offset_y_spin.value())
        )
        self._form.addRow("Offset Y:", self._offset_y_spin)

    def _make_double_spin(self, *, min_val: float, max_val: float, step: float) -> QDoubleSpinBox:
        spin = InspectorDoubleSpinBox(parent=self)
        spin.setRange(min_val, max_val)
        spin.setSingleStep(step)
        spin.setDecimals(2)
        return spin

    def _make_int_spin(self, *, min_val: int, max_val: int) -> QSpinBox:
        spin = InspectorSpinBox(parent=self)
        spin.setRange(min_val, max_val)
        spin.setSingleStep(1)
        return spin

    def _get_layer(self) -> SceneryLayerModel | None:
        for layer in self._context.scene.scenery.layers:
            if layer.id == self._layer_id:
                return layer
        return None

    def _setup_scale_controls(self) -> None:
        """Create Scale X, Scale Y two-tier spinboxes and non-persisted Keep Aspect Ratio lock."""
        self._scale_x_spin = self._make_double_spin(min_val=0.01, max_val=100.0, step=0.05)
        self._scale_x_spin.valueChanged.connect(lambda _: self._on_scale_preview(axis="x"))
        self._scale_x_spin.editingFinished.connect(self._commit_scale)
        self._form.addRow("Scale X:", self._scale_x_spin)

        self._scale_y_spin = self._make_double_spin(min_val=0.01, max_val=100.0, step=0.05)
        self._scale_y_spin.valueChanged.connect(lambda _: self._on_scale_preview(axis="y"))
        self._scale_y_spin.editingFinished.connect(self._commit_scale)
        self._form.addRow("Scale Y:", self._scale_y_spin)

        self._keep_aspect_chk = QCheckBox("Keep Aspect Ratio", self)
        self._keep_aspect_chk.toggled.connect(lambda checked: self._on_keep_aspect_toggled(checked=checked))
        self._form.addRow(self._keep_aspect_chk)

    def _on_keep_aspect_toggled(self, *, checked: bool) -> None:
        """Capture current scale_x / scale_y ratio when Keep Aspect Ratio is turned on."""
        if checked:
            sy = self._scale_y_spin.value()
            self._aspect_ratio = self._scale_x_spin.value() / sy if sy > 0.0 else 1.0

    def _on_scale_preview(self, *, axis: str) -> None:
        """Live-preview scale changes (with optional aspect ratio lock) without pushing undo."""
        layer = self._get_layer()
        if layer is None:
            return
        if self._scale_baseline is None:
            self._scale_baseline = (layer.scale_x, layer.scale_y)
        if self._keep_aspect_chk.isChecked():
            self._sync_paired_scale_axis(changed_axis=axis)
        new_x = self._scale_x_spin.value()
        new_y = self._scale_y_spin.value()
        self._apply_live_scale_preview(scale_x=new_x, scale_y=new_y)

    def _sync_paired_scale_axis(self, *, changed_axis: str) -> None:
        """Proportionally update the paired scale spinbox clamped to [0.01, 100.0]."""
        ratio = self._aspect_ratio if self._aspect_ratio > 0.0 else 1.0
        if changed_axis == "x":
            paired_y = min(100.0, max(0.01, self._scale_x_spin.value() / ratio))
            self._scale_y_spin.blockSignals(True)
            self._scale_y_spin.setValue(paired_y)
            self._scale_y_spin.blockSignals(False)
        else:
            paired_x = min(100.0, max(0.01, self._scale_y_spin.value() * ratio))
            self._scale_x_spin.blockSignals(True)
            self._scale_x_spin.setValue(paired_x)
            self._scale_x_spin.blockSignals(False)

    def _apply_live_scale_preview(self, *, scale_x: float, scale_y: float) -> None:
        """Apply transient scale values to the active layer and emit environment_changed."""
        self._is_previewing = True
        try:
            layers = self._context.scene.scenery.layers
            for idx, layer in enumerate(layers):
                if layer.id == self._layer_id:
                    layers[idx] = layer.model_copy(update={"scale_x": scale_x, "scale_y": scale_y})
                    self._context.environment_changed.emit()
                    break
        finally:
            self._is_previewing = False

    def _commit_scale(self) -> None:
        """Restore pre-preview baseline and commit Scale X / Scale Y in one atomic undo command."""
        new_x = self._scale_x_spin.value()
        new_y = self._scale_y_spin.value()
        if self._scale_baseline is not None:
            base_x, base_y = self._scale_baseline
            self._scale_baseline = None
            layers = self._context.scene.scenery.layers
            for idx, layer in enumerate(layers):
                if layer.id == self._layer_id:
                    layers[idx] = layer.model_copy(update={"scale_x": base_x, "scale_y": base_y})
                    break
        layer = self._get_layer()
        if layer is None:
            return
        if abs(layer.scale_x - new_x) < 1e-6 and abs(layer.scale_y - new_y) < 1e-6:
            return
        cmd = UpdateLayerPropertyCommand(
            context=self._context,
            layer_id=self._layer_id,
            updates={"scale_x": new_x, "scale_y": new_y},
            text="Update Layer Scale",
        )
        self._context.push_command(command=cmd)

    def _sync_scale_controls(self, *, layer: SceneryLayerModel) -> None:
        """Synchronize Scale X, Scale Y, and Keep Aspect Ratio controls from the layer model."""
        self._scale_x_spin.setValue(layer.scale_x)
        self._scale_y_spin.setValue(layer.scale_y)
        if not self._keep_aspect_initialized:
            is_uniform = abs(layer.scale_x - layer.scale_y) < 1e-6
            self._keep_aspect_chk.setChecked(is_uniform)
            self._aspect_ratio = layer.scale_x / layer.scale_y if layer.scale_y > 0.0 else 1.0
            self._keep_aspect_initialized = True
        elif not self._keep_aspect_chk.isChecked() and layer.scale_y > 0.0:
            self._aspect_ratio = layer.scale_x / layer.scale_y

    def refresh(self) -> None:
        """Update form widgets in-place from DocumentContext."""
        if not shiboken6.isValid(self) or self._is_previewing:
            return
        layer = self._get_layer()
        if layer is None:
            return
        widgets = (
            self._z_index_spin,
            self._scroll_x_spin,
            self._scroll_y_spin,
            self._offset_x_spin,
            self._offset_y_spin,
            self._scale_x_spin,
            self._scale_y_spin,
            self._keep_aspect_chk,
            self._repeat_x_chk,
            self._repeat_y_chk,
        )
        for widget in widgets:
            widget.blockSignals(True)
        try:
            self._image_edit.setText(layer.image or "(None)")
            self._z_index_spin.setValue(layer.z_index)
            self._scroll_x_spin.setValue(layer.scroll_factor_x)
            self._scroll_y_spin.setValue(layer.scroll_factor_y)
            self._offset_x_spin.setValue(layer.offset_x)
            self._offset_y_spin.setValue(layer.offset_y)
            self._sync_scale_controls(layer=layer)
            self._repeat_x_chk.setChecked(layer.repeat_x)
            self._repeat_y_chk.setChecked(layer.repeat_y)
        finally:
            for widget in widgets:
                widget.blockSignals(False)

    def _on_field_preview(self, *, field_name: str, new_value: Any) -> None:
        """Live-preview a numeric layer field change without pushing an undo command."""
        layer = self._get_layer()
        if layer is None:
            return
        if field_name not in self._field_baselines:
            self._field_baselines[field_name] = layer.model_dump()[field_name]
        self._is_previewing = True
        try:
            layers = self._context.scene.scenery.layers
            for idx, item in enumerate(layers):
                if item.id == self._layer_id:
                    layers[idx] = item.model_copy(update={field_name: new_value})
                    self._context.environment_changed.emit()
                    break
        finally:
            self._is_previewing = False

    def _commit_field_spin(self, *, field_name: str, new_value: Any) -> None:
        """Restore pre-preview baseline and commit a numeric layer field via undo command."""
        if field_name in self._field_baselines:
            base_val = self._field_baselines.pop(field_name)
            layers = self._context.scene.scenery.layers
            for idx, item in enumerate(layers):
                if item.id == self._layer_id:
                    layers[idx] = item.model_copy(update={field_name: base_val})
                    break
        self._commit_property(field_name=field_name, new_value=new_value)

    def _commit_property(self, *, field_name: str, new_value: Any) -> None:
        layer = self._get_layer()
        if layer is None or layer.model_dump()[field_name] == new_value:
            return
        cmd = UpdateLayerPropertyCommand(
            context=self._context,
            layer_id=self._layer_id,
            field_name=field_name,
            new_value=new_value,
        )
        self._context.push_command(command=cmd)

    def _on_browse_clicked(self) -> None:
        current = self._image_edit.text() if self._image_edit.text() != "(None)" else None
        dlg = ScopedAssetPicker(
            context=self._context,
            scope_dir="assets/backgrounds",
            current_asset=current,
            scene_bundle_dir=self._context.scene_bundle_dir,
            parent=self,
        )
        if dlg.exec() == ScopedAssetPicker.DialogCode.Accepted:
            selected = dlg.get_selected_asset()
            if selected:
                self._commit_property(field_name="image", new_value=selected)
                self.refresh()
