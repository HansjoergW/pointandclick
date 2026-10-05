"""HotspotInspector providing field editors for hotspot attributes."""

from PySide6.QtWidgets import (
    QDoubleSpinBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.geometry import Point


class HotspotInspector(QWidget):
    """Property editor form for selected Hotspot."""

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

        self._layout = QVBoxLayout(self)
        self._form = QFormLayout()
        self._layout.addLayout(self._form)
        self._layout.addStretch()

        self._id_label = QLabel(hotspot_id, self)
        self._form.addRow("Hotspot ID:", self._id_label)

        self._name_edit = QLineEdit(self)
        self._form.addRow("Name / Key:", self._name_edit)
        self._name_edit.textEdited.connect(lambda txt: self._on_name_edited(new_text=txt))

        # Walk-to coordinates
        walk_to_widget = QWidget(self)
        walk_to_layout = QHBoxLayout(walk_to_widget)
        walk_to_layout.setContentsMargins(0, 0, 0, 0)

        self._walk_x_spin = QDoubleSpinBox(walk_to_widget)
        self._walk_x_spin.setRange(-9999.0, 9999.0)
        self._walk_y_spin = QDoubleSpinBox(walk_to_widget)
        self._walk_y_spin.setRange(-9999.0, 9999.0)

        self._walk_x_spin.valueChanged.connect(self._on_walk_to_changed)
        self._walk_y_spin.valueChanged.connect(self._on_walk_to_changed)

        walk_to_layout.addWidget(QLabel("X:", walk_to_widget))
        walk_to_layout.addWidget(self._walk_x_spin)
        walk_to_layout.addWidget(QLabel("Y:", walk_to_widget))
        walk_to_layout.addWidget(self._walk_y_spin)
        self._form.addRow("Walk To:", walk_to_widget)

        self.refresh()

    def refresh(self) -> None:
        """Reload form fields from active hotspot model."""
        hs = self._context.get_hotspot(hotspot_id=self._hotspot_id)
        if not hs:
            return

        self._name_edit.blockSignals(True)
        self._name_edit.setText(hs.name or "")
        self._name_edit.blockSignals(False)

        self._walk_x_spin.blockSignals(True)
        self._walk_y_spin.blockSignals(True)
        if hs.walk_to:
            self._walk_x_spin.setValue(hs.walk_to.x)
            self._walk_y_spin.setValue(hs.walk_to.y)
        self._walk_x_spin.blockSignals(False)
        self._walk_y_spin.blockSignals(False)

    def _on_name_edited(self, *, new_text: str) -> None:
        """Dispatch name changes to DocumentContext."""
        self._context.update_hotspot_properties(hotspot_id=self._hotspot_id, name=new_text)

    def _on_walk_to_changed(self) -> None:
        """Dispatch walk-to coordinate changes to DocumentContext."""
        pt = Point(x=self._walk_x_spin.value(), y=self._walk_y_spin.value())
        self._context.update_hotspot_properties(hotspot_id=self._hotspot_id, walk_to=pt)
