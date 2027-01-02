"""HotspotInspector providing field and polygon editors for hotspot attributes."""

import shiboken6
from PySide6.QtCore import Slot
from PySide6.QtWidgets import (
    QFormLayout,
    QGroupBox,
    QLabel,
    QLineEdit,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.inspector.coordinate_list_widget import CoordinateListWidget
from pacdesigner.inspector.hotspot.hotspot_properties_widget import HotspotPropertiesWidget
from pacdesigner.inspector.numeric_spinbox import InspectorSpinBox
from pacdesigner.inspector.polygon_adapters import HotspotPolygonAdapter
from pacdesigner.state.document_context import DocumentContext


class HotspotInspector(QWidget):
    """Property editor form for a selected standalone Hotspot."""

    def __init__(
        self,
        *,
        hotspot_id: str,
        context: DocumentContext,
        parent: QWidget | None = None,
    ) -> None:
        """Initialize HotspotInspector.

        Args:
            hotspot_id: Target hotspot ID.
            context: Document state manager.
            parent: Parent widget.
        """
        super().__init__(parent)
        self._hotspot_id: str = hotspot_id
        self._context: DocumentContext = context
        self._adapter: HotspotPolygonAdapter = HotspotPolygonAdapter(hotspot_id=hotspot_id, context=context)

        self._layout = QVBoxLayout(self)

        header_form = QFormLayout()
        self._id_label = QLabel(hotspot_id, self)
        header_form.addRow("Hotspot ID:", self._id_label)
        self._layout.addLayout(header_form)

        self._properties = HotspotPropertiesWidget(context=context, hotspot_id=hotspot_id, parent=self)
        self._layout.addWidget(self._properties)

        self._polygon_group = QGroupBox("Polygon Boundary", self)
        group_layout = QVBoxLayout(self._polygon_group)
        self._coordinate_list = CoordinateListWidget(
            adapter=self._adapter,
            label_prefix="#",
            add_button_label="+ Add Point",
            parent=self._polygon_group,
        )
        group_layout.addWidget(self._coordinate_list)
        self._layout.addWidget(self._polygon_group)

        self._layout.addStretch()

        self._context.vertex_selected.connect(self._on_vertex_selected_slot)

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

    def _on_walk_to_committed(self) -> None:
        """Delegate walk-to commit to the shared properties widget."""
        self._properties._on_walk_to_committed()

    @Slot()
    def _on_vertex_selected_slot(self, index: object) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Qt slot wrapper for vertex_selected signal."""
        self._on_vertex_selected(index=index)

    def _on_vertex_selected(self, *, index: object) -> None:
        """Highlight matching coordinate row when canvas vertex is selected."""
        if not shiboken6.isValid(self):
            return
        if isinstance(index, int):
            self._coordinate_list.set_selected_vertex(index=index)
        elif index is None:
            self._coordinate_list._selected_index = None
            self._coordinate_list._apply_row_selection_styles()

    @property
    def coordinate_list(self) -> CoordinateListWidget:
        """Get embedded CoordinateListWidget."""
        return self._coordinate_list

    def refresh(self) -> None:
        """Reload form fields and polygon vertices from active hotspot model."""
        if not shiboken6.isValid(self):
            return
        self._properties.refresh()
        self._coordinate_list.refresh()
