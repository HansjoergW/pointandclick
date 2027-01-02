"""HotspotInspector providing field and polygon editors for hotspot attributes."""

import shiboken6
from PySide6.QtCore import Qt, Slot
from PySide6.QtWidgets import (
    QCompleter,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.commands.cutscene_commands import UpdateHotspotActionCommand
from pacdesigner.inspector.coordinate_list_widget import CoordinateListWidget
from pacdesigner.inspector.numeric_spinbox import InspectorSpinBox
from pacdesigner.inspector.polygon_adapters import HotspotPolygonAdapter
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.pixel_geometry import PixelPoint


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
        self._adapter: HotspotPolygonAdapter = HotspotPolygonAdapter(hotspot_id=hotspot_id, context=context)
        self._is_previewing: bool = False
        self._has_walk_to_preview_origin: bool = False
        self._preview_walk_to_origin: PixelPoint | None = None

        self._layout = QVBoxLayout(self)
        self._form = QFormLayout()
        self._layout.addLayout(self._form)

        self._id_label = QLabel(hotspot_id, self)
        self._form.addRow("Hotspot ID:", self._id_label)

        self._name_edit = QLineEdit(self)
        self._form.addRow("Name / Key:", self._name_edit)
        self._name_edit.editingFinished.connect(self._on_name_committed)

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

        # Hotspot Verb Actions with cutscene:<id> autocomplete
        self._actions_group = QGroupBox("Actions", self)
        self._actions_form = QFormLayout(self._actions_group)
        self._action_edits: dict[str, QLineEdit] = {}
        self._layout.addWidget(self._actions_group)

        # Polygon Boundary Detail Widget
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

        # Connect context vertex selection to coordinate list
        self._context.vertex_selected.connect(self._on_vertex_selected_slot)

        self.refresh()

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
        """Reload form fields from active hotspot model."""
        if not shiboken6.isValid(self) or self._is_previewing:
            return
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

        self._refresh_action_editors(actions=hs.actions)

        self._coordinate_list.refresh()

    def _build_action_suggestions(self) -> list[str]:
        """Build autocomplete suggestions including cutscene:<id> triggers."""
        return [f"cutscene:{cid}" for cid in sorted(self._context.scene.cutscenes.keys())]

    def _refresh_action_editors(self, *, actions: dict[str, str]) -> None:
        """Update verb action QLineEdits and cutscene:<id> completers in-place."""
        suggestions = self._build_action_suggestions()
        for verb, action_val in actions.items():
            edit = self._action_edits.get(verb)
            if edit is None:
                edit = QLineEdit(self._actions_group)
                edit.editingFinished.connect(lambda v=verb: self._on_action_committed(verb=v))
                self._actions_form.addRow(f"{verb}:", edit)
                self._action_edits[verb] = edit
            completer = QCompleter(suggestions, edit)
            completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
            edit.setCompleter(completer)
            edit.blockSignals(True)
            edit.setText(action_val)
            edit.blockSignals(False)

    def _on_action_committed(self, *, verb: str) -> None:
        """Commit hotspot verb action edit via QUndoCommand."""
        edit = self._action_edits.get(verb)
        hs = self._context.get_hotspot(hotspot_id=self._hotspot_id)
        if edit is None or hs is None:
            return
        new_val = edit.text().strip()
        if hs.actions.get(verb) == new_val:
            return
        cmd = UpdateHotspotActionCommand(
            context=self._context,
            hotspot_id=self._hotspot_id,
            verb=verb,
            action_value=new_val,
        )
        self._context.push_command(command=cmd)

    def _on_name_committed(self) -> None:
        """Dispatch name changes to DocumentContext via QUndoCommand."""
        from pacdesigner.commands.hotspot_commands import UpdateHotspotPropertyCommand

        hs = self._context.get_hotspot(hotspot_id=self._hotspot_id)
        new_name = self._name_edit.text()
        if hs and hs.name == new_name:
            return

        cmd = UpdateHotspotPropertyCommand(
            context=self._context,
            hotspot_id=self._hotspot_id,
            name=new_name,
            text=f"Rename Hotspot {self._hotspot_id}",
        )
        self._context.push_command(command=cmd)

    def _on_walk_to_preview(self) -> None:
        """Apply live in-place walk-to preview without pushing to undo stack."""
        hs = self._context.get_hotspot(hotspot_id=self._hotspot_id)
        if not hs:
            return
        if not self._has_walk_to_preview_origin:
            self._preview_walk_to_origin = hs.walk_to.model_copy(deep=True) if hs.walk_to is not None else None
            self._has_walk_to_preview_origin = True
        self._is_previewing = True
        try:
            hs.walk_to = PixelPoint(x=self._walk_x_spin.value(), y=self._walk_y_spin.value())
            self._context.hotspot_changed.emit(self._hotspot_id)
        finally:
            self._is_previewing = False

    def _on_walk_to_committed(self) -> None:
        """Dispatch walk-to coordinate changes to DocumentContext via QUndoCommand."""
        from pacdesigner.commands.hotspot_commands import UpdateHotspotPropertyCommand

        pt = PixelPoint(x=self._walk_x_spin.value(), y=self._walk_y_spin.value())
        hs = self._context.get_hotspot(hotspot_id=self._hotspot_id)
        if not hs:
            self._has_walk_to_preview_origin = False
            self._preview_walk_to_origin = None
            return
        if self._has_walk_to_preview_origin:
            hs.walk_to = self._preview_walk_to_origin
            self._has_walk_to_preview_origin = False
            self._preview_walk_to_origin = None
        if hs.walk_to and hs.walk_to.x == pt.x and hs.walk_to.y == pt.y:
            return

        cmd = UpdateHotspotPropertyCommand(
            context=self._context,
            hotspot_id=self._hotspot_id,
            walk_to=pt,
            text=f"Update Hotspot {self._hotspot_id} Walk-To",
        )
        self._context.push_command(command=cmd)
