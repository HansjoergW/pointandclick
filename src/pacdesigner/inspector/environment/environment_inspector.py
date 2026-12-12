"""EnvironmentInspector editing background and foreground image layers."""

from pathlib import Path

import shiboken6
from PySide6.QtGui import QImageReader
from PySide6.QtWidgets import (
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.commands.scene_property_commands import (
    UpdateEnvironmentPropertyCommand,
    UpdateWorldBoundsCommand,
)
from pacdesigner.dialogs.scoped_asset_picker import ScopedAssetPicker
from pacdesigner.state.document_context import DocumentContext


class EnvironmentInspector(QWidget):
    """Property inspector for scene environment background and foreground graphics."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        target_layer: str = "background",
        parent: QWidget | None = None,
    ) -> None:
        """Initialize EnvironmentInspector.

        Args:
            context: DocumentContext reference.
            target_layer: 'background' or 'foreground'.
            parent: Parent widget.
        """
        super().__init__(parent)
        self._context: DocumentContext = context
        self._target_layer: str = target_layer

        self._layout = QVBoxLayout(self)
        self._form = QFormLayout()
        self._layout.addLayout(self._form)

        title = "Background Image" if target_layer == "background" else "Foreground Image"
        header = QLabel(f"<h3>{title}</h3>", self)
        self._form.addRow(header)

        self._path_edit = QLineEdit(self)
        self._path_edit.setReadOnly(True)

        browse_btn = QPushButton("Browse Asset...", self)
        browse_btn.clicked.connect(self._on_browse_clicked)

        path_layout = QHBoxLayout()
        path_layout.addWidget(self._path_edit)
        path_layout.addWidget(browse_btn)
        self._form.addRow("Asset Path:", path_layout)

        self._dims_label = QLabel("N/A", self)
        self._form.addRow("Dimensions:", self._dims_label)

        bounds_header = QLabel("<h3>World Bounds</h3>", self)
        self._form.addRow(bounds_header)

        self._wb_width_spin = QSpinBox(self)
        self._wb_width_spin.setRange(1, 32768)
        self._wb_width_spin.setSingleStep(10)
        self._wb_width_spin.editingFinished.connect(self._on_world_bounds_changed)
        self._form.addRow("World Width:", self._wb_width_spin)

        self._wb_height_spin = QSpinBox(self)
        self._wb_height_spin.setRange(1, 32768)
        self._wb_height_spin.setSingleStep(10)
        self._wb_height_spin.editingFinished.connect(self._on_world_bounds_changed)
        self._form.addRow("World Height:", self._wb_height_spin)

        self._layout.addStretch()
        self.refresh()

    def refresh(self) -> None:
        """Update fields from active scene model."""
        if not shiboken6.isValid(self):
            return
        scenery = self._context.scene.scenery
        current_path = scenery.background_image if self._target_layer == "background" else scenery.foreground_image
        self._path_edit.setText(current_path or "(None)")

        if current_path:
            root = self._context.project_root or Path.cwd()
            abs_path = root / current_path
            reader = QImageReader(str(abs_path))
            sz = reader.size()
            if sz.isValid():
                self._dims_label.setText(f"{sz.width()} x {sz.height()} px")
            else:
                self._dims_label.setText("File not found or unreadable")
        else:
            self._dims_label.setText("(None)")

        bounds = scenery.world_bounds
        wb_w = bounds.width if bounds is not None else 1280
        wb_h = bounds.height if bounds is not None else 720
        self._wb_width_spin.blockSignals(True)
        self._wb_height_spin.blockSignals(True)
        self._wb_width_spin.setValue(wb_w)
        self._wb_height_spin.setValue(wb_h)
        self._wb_width_spin.blockSignals(False)
        self._wb_height_spin.blockSignals(False)

    def _on_world_bounds_changed(self) -> None:
        """Push UpdateWorldBoundsCommand when world bounds spinboxes are edited."""
        width = self._wb_width_spin.value()
        height = self._wb_height_spin.value()
        current = self._context.scene.scenery.world_bounds
        if current is not None and current.width == width and current.height == height:
            return
        cmd = UpdateWorldBoundsCommand(context=self._context, width=width, height=height)
        self._context.push_command(command=cmd)

    def _on_browse_clicked(self) -> None:
        """Open scoped asset picker."""
        current = self._path_edit.text() if self._path_edit.text() != "(None)" else None
        dlg = ScopedAssetPicker(
            context=self._context,
            scope_dir="assets/backgrounds",
            current_asset=current,
            parent=self,
        )
        if dlg.exec() == ScopedAssetPicker.DialogCode.Accepted:
            selected = dlg.get_selected_asset()
            if selected:
                cmd = (
                    UpdateEnvironmentPropertyCommand(context=self._context, background_image=selected)
                    if self._target_layer == "background"
                    else UpdateEnvironmentPropertyCommand(context=self._context, foreground_image=selected)
                )
                self._context.push_command(command=cmd)
                self.refresh()
