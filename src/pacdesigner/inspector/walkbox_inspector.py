"""WalkboxInspector providing ID, enabled_if, and numeric coordinate editors for a walkbox polygon."""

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

from pacdesigner.commands.walkbox_commands import UpdateWalkboxPropertyCommand
from pacdesigner.inspector.coordinate_list_widget import CoordinateListWidget
from pacdesigner.inspector.polygon_adapters import WalkboxPolygonAdapter
from pacdesigner.state.document_context import DocumentContext


class WalkboxInspector(QWidget):
    """Property editor form for a named WalkboxModel and its polygon vertices."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        walkbox_id: str | None = None,
        parent: QWidget | None = None,
    ) -> None:
        """Initialize WalkboxInspector.

        Args:
            context: Document state manager.
            walkbox_id: Identifier of the targeted WalkboxModel (defaults to first walkbox if omitted).
            parent: Parent widget.
        """
        super().__init__(parent)
        self._context: DocumentContext = context
        resolved_id = walkbox_id or (context.scene.player.walkboxes[0].id if context.scene.player.walkboxes else "")
        self._walkbox_id: str = resolved_id
        self._adapter: WalkboxPolygonAdapter = WalkboxPolygonAdapter(context=context, walkbox_id=resolved_id)

        self._layout = QVBoxLayout(self)

        self._meta_group = QGroupBox("Walkbox Properties", self)
        meta_form = QFormLayout(self._meta_group)
        self._id_edit = QLineEdit(self._meta_group)
        self._id_edit.editingFinished.connect(self._on_id_committed)
        meta_form.addRow("ID:", self._id_edit)

        self._enabled_if_edit = QLineEdit(self._meta_group)
        self._enabled_if_edit.setPlaceholderText("Optional Ink condition (e.g. bridge_open, !locked)")
        self._enabled_if_edit.editingFinished.connect(self._on_enabled_if_committed)
        meta_form.addRow("Enabled If:", self._enabled_if_edit)

        self._info_label = QLabel(self._meta_group)
        meta_form.addRow("Vertices:", self._info_label)
        self._layout.addWidget(self._meta_group)

        self._vertices_group = QGroupBox("Polygon Vertices", self)
        group_layout = QVBoxLayout(self._vertices_group)
        self._coordinate_list = CoordinateListWidget(
            adapter=self._adapter,
            label_prefix="#",
            add_button_label="+ Add Point",
            parent=self._vertices_group,
        )
        group_layout.addWidget(self._coordinate_list)
        self._layout.addWidget(self._vertices_group)
        self._layout.addStretch()

        self._context.vertex_selected.connect(self._on_vertex_selected_slot)
        self.refresh()

    @property
    def walkbox_id(self) -> str:
        """Identifier of the currently inspected WalkboxModel."""
        return self._walkbox_id

    @property
    def id_edit(self) -> QLineEdit:
        """Editable walkbox ID input."""
        return self._id_edit

    @property
    def enabled_if_edit(self) -> QLineEdit:
        """Editable enabled_if condition input."""
        return self._enabled_if_edit

    def _on_id_committed(self) -> None:
        """Validate and commit walkbox ID rename via atomic QUndoCommand."""
        wb = self._context.get_walkbox(walkbox_id=self._walkbox_id)
        if wb is None:
            return
        candidate = self._id_edit.text().strip()
        if candidate == wb.id:
            return
        if not self._context.is_walkbox_id_unique(candidate_id=candidate, exclude_id=wb.id):
            self._id_edit.blockSignals(True)
            self._id_edit.setText(wb.id)
            self._id_edit.blockSignals(False)
            return
        old_snap = wb.model_copy(deep=True)
        new_snap = wb.model_copy(deep=True)
        new_snap.id = candidate
        self._walkbox_id = candidate
        self._adapter.walkbox_id = candidate
        self._context.push_command(
            command=UpdateWalkboxPropertyCommand(
                context=self._context,
                old_walkbox=old_snap,
                new_walkbox=new_snap,
                text=f"Rename Walkbox '{old_snap.id}' to '{candidate}'",
            )
        )

    def _on_enabled_if_committed(self) -> None:
        """Trim and commit enabled_if condition edit via atomic QUndoCommand."""
        wb = self._context.get_walkbox(walkbox_id=self._walkbox_id)
        if wb is None:
            return
        raw = self._enabled_if_edit.text().strip()
        new_cond: str | None = raw if raw else None
        if new_cond == wb.enabled_if:
            return
        old_snap = wb.model_copy(deep=True)
        new_snap = wb.model_copy(deep=True)
        new_snap.enabled_if = new_cond
        self._context.push_command(
            command=UpdateWalkboxPropertyCommand(
                context=self._context,
                old_walkbox=old_snap,
                new_walkbox=new_snap,
                text="Update Walkbox Condition",
            )
        )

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
        """Get the embedded CoordinateListWidget."""
        return self._coordinate_list

    @property
    def _spinners(self) -> list[tuple[object, object]]:
        """Compatibility property forwarding to coordinate list spinners."""
        return [(s[0], s[1]) for s in self._coordinate_list._spinners]

    def refresh(self) -> None:
        """Reload form data from current walkbox model in-place."""
        if not shiboken6.isValid(self):
            return
        walkbox = self._context.get_walkbox(walkbox_id=self._walkbox_id)
        if walkbox is not None and walkbox.polygon is not None:
            self._id_edit.blockSignals(True)
            self._id_edit.setText(walkbox.id)
            self._id_edit.blockSignals(False)
            self._enabled_if_edit.blockSignals(True)
            self._enabled_if_edit.setText(walkbox.enabled_if or "")
            self._enabled_if_edit.blockSignals(False)
            count = len(walkbox.polygon.vertices)
            self._info_label.setText(f"Total Vertices: {count}")
            self._coordinate_list.refresh()
        else:
            self._info_label.setText("Total Vertices: 0")
