"""EmbeddedHotspotSection widget for inspecting and editing drawing interaction attributes."""

import shiboken6
from PySide6.QtWidgets import (
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QWidget,
)

from pacdesigner.commands.hotspot_commands import UpdateDrawingEmbeddedHotspotCommand
from pacdesigner.inspector.numeric_spinbox import InspectorSpinBox
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.pixel_geometry import PixelPoint


class EmbeddedHotspotSection(QGroupBox):
    """Section widget providing property controls for embedded drawing hotspots."""

    def __init__(
        self,
        *,
        drawing_id: str,
        context: DocumentContext,
        parent: QWidget | None = None,
    ) -> None:
        """Initialize EmbeddedHotspotSection.

        Args:
            drawing_id: Identifier of the parent drawing entity.
            context: Document state manager.
            parent: Parent widget.
        """
        super().__init__("Hotspot Interaction", parent)
        self._drawing_id: str = drawing_id
        self._context: DocumentContext = context
        self._is_previewing: bool = False
        self._has_walk_to_preview_origin: bool = False
        self._preview_walk_to_origin: PixelPoint | None = None

        self._form = QFormLayout(self)

        self._name_edit = QLineEdit(self)
        self._name_edit.setPlaceholderText("Display name shown on hover")
        self._name_edit.editingFinished.connect(self._on_name_committed)
        self._form.addRow("Name:", self._name_edit)

        # Walk-to coordinates
        walk_to_widget = QWidget(self)
        walk_to_layout = QHBoxLayout(walk_to_widget)
        walk_to_layout.setContentsMargins(0, 0, 0, 0)

        self._walk_x_spin = InspectorSpinBox(parent=walk_to_widget)
        self._walk_x_spin.setRange(-9999, 9999)
        self._walk_y_spin = InspectorSpinBox(parent=walk_to_widget)
        self._walk_y_spin.setRange(-9999, 9999)

        self._walk_x_spin.valueChanged.connect(lambda _v: self._on_walk_to_preview())
        self._walk_y_spin.valueChanged.connect(lambda _v: self._on_walk_to_preview())
        self._walk_x_spin.editingFinished.connect(self._on_walk_to_committed)
        self._walk_y_spin.editingFinished.connect(self._on_walk_to_committed)

        walk_to_layout.addWidget(QLabel("X:", walk_to_widget))
        walk_to_layout.addWidget(self._walk_x_spin)
        walk_to_layout.addWidget(QLabel("Y:", walk_to_widget))
        walk_to_layout.addWidget(self._walk_y_spin)
        self._form.addRow("Walk To:", walk_to_widget)

        self.refresh()

    def refresh(self) -> None:
        """Reload form controls from the drawing's embedded hotspot model."""
        if not shiboken6.isValid(self) or self._is_previewing:
            return
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not drawing or drawing.hotspot is None:
            self.setVisible(False)
            return

        self.setVisible(True)
        hs = drawing.hotspot

        self._name_edit.blockSignals(True)
        self._name_edit.setText(hs.name or "")
        self._name_edit.blockSignals(False)

        self._walk_x_spin.blockSignals(True)
        self._walk_y_spin.blockSignals(True)
        if hs.walk_to:
            self._walk_x_spin.setValue(hs.walk_to.x)
            self._walk_y_spin.setValue(hs.walk_to.y)
        else:
            self._walk_x_spin.setValue(0)
            self._walk_y_spin.setValue(0)
        self._walk_x_spin.blockSignals(False)
        self._walk_y_spin.blockSignals(False)

    def _on_name_committed(self) -> None:
        """Commit embedded hotspot name via atomic UpdateDrawingEmbeddedHotspotCommand."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not drawing or drawing.hotspot is None:
            return
        new_name = self._name_edit.text()
        if drawing.hotspot.name == new_name:
            return
        cmd = UpdateDrawingEmbeddedHotspotCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            new_name=new_name,
            update_name=True,
        )
        self._context.push_command(command=cmd)

    def _on_walk_to_preview(self) -> None:
        """Apply live in-place walk-to preview without pushing to undo stack."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not drawing or drawing.hotspot is None:
            return
        if not self._has_walk_to_preview_origin:
            self._preview_walk_to_origin = (
                drawing.hotspot.walk_to.model_copy(deep=True) if drawing.hotspot.walk_to is not None else None
            )
            self._has_walk_to_preview_origin = True
        self._is_previewing = True
        try:
            drawing.hotspot.walk_to = PixelPoint(x=self._walk_x_spin.value(), y=self._walk_y_spin.value())
            self._context.drawing_changed.emit(self._drawing_id)
            if drawing.hotspot.id is not None:
                self._context.hotspot_changed.emit(drawing.hotspot.id)
        finally:
            self._is_previewing = False

    def _on_walk_to_committed(self) -> None:
        """Commit walk-to coordinate edit via atomic UpdateDrawingEmbeddedHotspotCommand."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not drawing or drawing.hotspot is None:
            self._has_walk_to_preview_origin = False
            self._preview_walk_to_origin = None
            return
        origin = (
            self._preview_walk_to_origin
            if self._has_walk_to_preview_origin
            else (drawing.hotspot.walk_to.model_copy(deep=True) if drawing.hotspot.walk_to is not None else None)
        )
        self._has_walk_to_preview_origin = False
        self._preview_walk_to_origin = None
        new_pt = PixelPoint(x=self._walk_x_spin.value(), y=self._walk_y_spin.value())
        if origin is not None and origin.x == new_pt.x and origin.y == new_pt.y:
            return
        cmd = UpdateDrawingEmbeddedHotspotCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            new_walk_to=new_pt,
            old_walk_to=origin,
            has_old_walk_to=True,
            update_walk_to=True,
        )
        self._context.push_command(command=cmd)
