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

        self._z_index_spin = QSpinBox(self)
        self._z_index_spin.setRange(-1000, 1000)
        self._z_index_spin.valueChanged.connect(lambda val: self._commit_property(field_name="z_index", new_value=val))
        self._form.addRow("Z Index:", self._z_index_spin)

        self._scroll_x_spin = self._make_double_spin(min_val=-10.0, max_val=10.0, step=0.05)
        self._scroll_x_spin.valueChanged.connect(
            lambda val: self._commit_property(field_name="scroll_factor_x", new_value=val)
        )
        self._form.addRow("Scroll Factor X:", self._scroll_x_spin)

        self._scroll_y_spin = self._make_double_spin(min_val=-10.0, max_val=10.0, step=0.05)
        self._scroll_y_spin.valueChanged.connect(
            lambda val: self._commit_property(field_name="scroll_factor_y", new_value=val)
        )
        self._form.addRow("Scroll Factor Y:", self._scroll_y_spin)

        self._offset_x_spin = self._make_int_spin(min_val=-32768, max_val=32768)
        self._offset_x_spin.valueChanged.connect(
            lambda val: self._commit_property(field_name="offset_x", new_value=val)
        )
        self._form.addRow("Offset X:", self._offset_x_spin)

        self._offset_y_spin = self._make_int_spin(min_val=-32768, max_val=32768)
        self._offset_y_spin.valueChanged.connect(
            lambda val: self._commit_property(field_name="offset_y", new_value=val)
        )
        self._form.addRow("Offset Y:", self._offset_y_spin)

        self._repeat_x_chk = QCheckBox(self)
        self._repeat_x_chk.toggled.connect(lambda val: self._commit_property(field_name="repeat_x", new_value=val))
        self._form.addRow("Repeat X:", self._repeat_x_chk)

        self._repeat_y_chk = QCheckBox(self)
        self._repeat_y_chk.toggled.connect(lambda val: self._commit_property(field_name="repeat_y", new_value=val))
        self._form.addRow("Repeat Y:", self._repeat_y_chk)

        self._layout.addStretch()
        self.refresh()

    def _make_double_spin(self, *, min_val: float, max_val: float, step: float) -> QDoubleSpinBox:
        spin = QDoubleSpinBox(self)
        spin.setRange(min_val, max_val)
        spin.setSingleStep(step)
        spin.setDecimals(2)
        return spin

    def _make_int_spin(self, *, min_val: int, max_val: int) -> QSpinBox:
        spin = QSpinBox(self)
        spin.setRange(min_val, max_val)
        spin.setSingleStep(1)
        return spin

    def _get_layer(self) -> SceneryLayerModel | None:
        for layer in self._context.scene.scenery.layers:
            if layer.id == self._layer_id:
                return layer
        return None

    def refresh(self) -> None:
        """Update form widgets in-place from DocumentContext."""
        if not shiboken6.isValid(self):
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
            self._repeat_x_chk.setChecked(layer.repeat_x)
            self._repeat_y_chk.setChecked(layer.repeat_y)
        finally:
            for widget in widgets:
                widget.blockSignals(False)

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
            parent=self,
        )
        if dlg.exec() == ScopedAssetPicker.DialogCode.Accepted:
            selected = dlg.get_selected_asset()
            if selected:
                self._commit_property(field_name="image", new_value=selected)
                self.refresh()
