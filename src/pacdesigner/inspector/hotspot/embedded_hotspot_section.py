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
        if not shiboken6.isValid(self):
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
        """Handle name commit and update DocumentContext."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not drawing or drawing.hotspot is None:
            return
        new_name = self._name_edit.text()
        if drawing.hotspot.name == new_name:
            return
        self._context.update_drawing_hotspot(drawing_id=self._drawing_id, name=new_name)

    def _on_walk_to_committed(self) -> None:
        """Handle walk-to coordinate commit and update DocumentContext."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not drawing or drawing.hotspot is None:
            return
        new_pt = PixelPoint(x=self._walk_x_spin.value(), y=self._walk_y_spin.value())
        curr_pt = drawing.hotspot.walk_to
        if curr_pt is not None and curr_pt.x == new_pt.x and curr_pt.y == new_pt.y:
            return
        self._context.update_drawing_hotspot(drawing_id=self._drawing_id, walk_to=new_pt)
