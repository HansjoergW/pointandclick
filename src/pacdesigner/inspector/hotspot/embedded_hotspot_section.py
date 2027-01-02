"""EmbeddedHotspotSection widget for inspecting and editing drawing interaction attributes."""

import shiboken6
from PySide6.QtWidgets import QGroupBox, QLineEdit, QVBoxLayout, QWidget

from pacdesigner.inspector.hotspot.hotspot_properties_widget import HotspotPropertiesWidget
from pacdesigner.inspector.numeric_spinbox import InspectorSpinBox
from pacdesigner.state.document_context import DocumentContext


class EmbeddedHotspotSection(QGroupBox):
    """Section widget providing full metadata and actions controls for embedded drawing hotspots."""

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

        layout = QVBoxLayout(self)
        self._properties = HotspotPropertiesWidget(context=context, drawing_id=drawing_id, parent=self)
        layout.addWidget(self._properties)

        self.refresh()

    @property
    def properties_widget(self) -> HotspotPropertiesWidget:
        """Return the embedded HotspotPropertiesWidget."""
        return self._properties

    @property
    def _name_edit(self) -> QLineEdit:
        """Expose name input from the shared properties widget."""
        return self._properties._name_edit

    @property
    def _walk_x_spin(self) -> InspectorSpinBox:
        """Expose walk-to X spinbox from the shared properties widget."""
        return self._properties._walk_x_spin

    @property
    def _walk_y_spin(self) -> InspectorSpinBox:
        """Expose walk-to Y spinbox from the shared properties widget."""
        return self._properties._walk_y_spin

    @property
    def _action_edits(self) -> dict[str, QLineEdit]:
        """Expose verb action line edits from the shared properties widget."""
        return self._properties._action_edits

    def _on_name_committed(self) -> None:
        """Delegate name commit to the shared properties widget."""
        self._properties._on_name_committed()

    def _on_walk_to_committed(self) -> None:
        """Delegate walk-to commit to the shared properties widget."""
        self._properties._on_walk_to_committed()

    def refresh(self) -> None:
        """Reload form controls from the drawing's embedded hotspot model."""
        if not shiboken6.isValid(self):
            return
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not drawing or drawing.hotspot is None:
            self.setVisible(False)
            return

        self.setVisible(True)
        self._properties.refresh()
