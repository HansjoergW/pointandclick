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
    QVBoxLayout,
    QWidget,
)

from pacdesigner.commands.scene_property_commands import UpdateEnvironmentPropertyCommand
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

    def _on_browse_clicked(self) -> None:
        """Open scoped asset picker."""
        current = self._path_edit.text() if self._path_edit.text() != "(None)" else None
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
                cmd = (
                    UpdateEnvironmentPropertyCommand(context=self._context, background_image=selected)
                    if self._target_layer == "background"
                    else UpdateEnvironmentPropertyCommand(context=self._context, foreground_image=selected)
                )
                self._context.push_command(command=cmd)
                self.refresh()
