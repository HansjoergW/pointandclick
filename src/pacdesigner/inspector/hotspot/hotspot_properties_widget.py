"""Shared HotspotPropertiesWidget for editing standalone and embedded Hotspot metadata and actions."""

import shiboken6
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QCompleter,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.commands.cutscene_commands import UpdateHotspotActionCommand
from pacdesigner.commands.hotspot_commands import (
    AddHotspotActionCommand,
    RemoveHotspotActionCommand,
    UpdateHotspotPropertyCommand,
)
from pacdesigner.inspector.hotspot.action_suggestions import HotspotActionSuggestionProvider
from pacdesigner.inspector.numeric_spinbox import InspectorSpinBox
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.interactions.models import EmbeddedHotspotModel, HotspotModel
from pacframework.core.navigation.pixel_geometry import PixelPoint


class HotspotPropertiesWidget(QWidget):
    """Reusable editor for Hotspot metadata (`name`, `name_key`, `walk_to`, `enabled`, `visible_if`) and `actions`."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        hotspot_id: str | None = None,
        drawing_id: str | None = None,
        parent: QWidget | None = None,
    ) -> None:
        """Initialize HotspotPropertiesWidget for a standalone or embedded Hotspot target.

        Args:
            context: Active DocumentContext managing the scene and undo stack.
            hotspot_id: Standalone Hotspot identifier (mutually exclusive with `drawing_id`).
            drawing_id: Parent drawing identifier for an embedded Hotspot (mutually exclusive with `hotspot_id`).
            parent: Optional parent QWidget.

        Raises:
            ValueError: If neither or both of `hotspot_id` and `drawing_id` are provided.
        """
        super().__init__(parent)
        if (hotspot_id is None) == (drawing_id is None):
            msg = "Exactly one of 'hotspot_id' or 'drawing_id' must be provided."
            raise ValueError(msg)

        self._context: DocumentContext = context
        self._hotspot_id: str | None = hotspot_id
        self._drawing_id: str | None = drawing_id
        self._is_previewing: bool = False
        self._has_walk_to_preview_origin: bool = False
        self._preview_walk_to_origin: PixelPoint | None = None

        self._action_edits: dict[str, QLineEdit] = {}
        self._action_rows: dict[str, QWidget] = {}

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)

        self._build_metadata_form()
        self._build_actions_group()

        self.refresh()

    def _build_metadata_form(self) -> None:
        """Construct metadata form controls (`name`, `name_key`, `walk_to`, `enabled`, `visible_if`)."""
        self._form = QFormLayout()
        self._layout.addLayout(self._form)

        self._name_edit = QLineEdit(self)
        self._name_edit.setPlaceholderText("Display name shown on hover")
        self._name_edit.editingFinished.connect(self._on_name_committed)
        self._form.addRow("Name:", self._name_edit)

        self._name_key_edit = QLineEdit(self)
        self._name_key_edit.setPlaceholderText("Translation key (e.g. scene.door.name)")
        self._name_key_edit.editingFinished.connect(self._on_name_key_committed)
        self._form.addRow("Name Key:", self._name_key_edit)

        walk_to_widget = QWidget(self)
        walk_to_layout = QHBoxLayout(walk_to_widget)
        walk_to_layout.setContentsMargins(0, 0, 0, 0)

        self._walk_to_chk = QCheckBox(walk_to_widget)
        self._walk_to_chk.setToolTip("Enable or clear optional walk-to destination")
        self._walk_to_chk.toggled.connect(lambda checked: self._on_walk_to_toggled(checked=checked))

        self._walk_x_spin = InspectorSpinBox(parent=walk_to_widget)
        self._walk_x_spin.setRange(-9999, 9999)
        self._walk_y_spin = InspectorSpinBox(parent=walk_to_widget)
        self._walk_y_spin.setRange(-9999, 9999)

        self._walk_x_spin.valueChanged.connect(lambda _v: self._on_walk_to_preview())
        self._walk_y_spin.valueChanged.connect(lambda _v: self._on_walk_to_preview())
        self._walk_x_spin.editingFinished.connect(self._on_walk_to_committed)
        self._walk_y_spin.editingFinished.connect(self._on_walk_to_committed)

        walk_to_layout.addWidget(self._walk_to_chk)
        walk_to_layout.addWidget(QLabel("X:", walk_to_widget))
        walk_to_layout.addWidget(self._walk_x_spin)
        walk_to_layout.addWidget(QLabel("Y:", walk_to_widget))
        walk_to_layout.addWidget(self._walk_y_spin)
        self._form.addRow("Walk To:", walk_to_widget)

        self._enabled_chk = QCheckBox("Interactive", self)
        self._enabled_chk.setChecked(True)
        self._enabled_chk.toggled.connect(lambda checked: self._on_enabled_toggled(checked=checked))
        self._form.addRow("Enabled:", self._enabled_chk)

        self._visible_if_edit = QLineEdit(self)
        self._visible_if_edit.setPlaceholderText("Ink condition (e.g. !has_key)")
        self._visible_if_edit.editingFinished.connect(self._on_visible_if_committed)
        self._form.addRow("Visible If:", self._visible_if_edit)

    def _build_actions_group(self) -> None:
        """Construct the Actions CRUD group box with dynamic rows and `+ Add` controls."""
        self._actions_group = QGroupBox("Actions", self)
        group_layout = QVBoxLayout(self._actions_group)

        self._actions_rows_layout = QVBoxLayout()
        self._actions_rows_layout.setContentsMargins(0, 0, 0, 0)
        group_layout.addLayout(self._actions_rows_layout)

        add_row = QHBoxLayout()
        add_row.setContentsMargins(0, 0, 0, 0)
        self._new_verb_combo = QComboBox(self._actions_group)
        self._new_verb_combo.setEditable(True)
        line_edit = self._new_verb_combo.lineEdit()
        if line_edit is not None:
            line_edit.setPlaceholderText("verb (look, use, talk, walk, use_item_...)")
            line_edit.returnPressed.connect(self._on_add_action_clicked)

        self._add_action_btn = QPushButton("+ Add", self._actions_group)
        self._add_action_btn.clicked.connect(self._on_add_action_clicked)

        add_row.addWidget(self._new_verb_combo, 1)
        add_row.addWidget(self._add_action_btn)
        group_layout.addLayout(add_row)

        self._layout.addWidget(self._actions_group)

    def _resolve_target(self) -> tuple[str, HotspotModel | EmbeddedHotspotModel] | None:
        """Resolve canonical hotspot ID and mutable model for standalone or embedded mode."""
        if self._hotspot_id is not None:
            hs = self._context.get_hotspot(hotspot_id=self._hotspot_id)
            if hs is None:
                return None
            return (self._hotspot_id, hs)

        if self._drawing_id is not None:
            drawing = self._context.get_drawing(drawing_id=self._drawing_id)
            if drawing is None or drawing.hotspot is None:
                return None
            canonical_id = drawing.hotspot.id or drawing.id or "drawing"
            return (canonical_id, drawing.hotspot)
        return None

    def refresh(self) -> None:
        """Reload all metadata and action controls from the active Hotspot model."""
        if not shiboken6.isValid(self) or self._is_previewing:
            return
        resolved = self._resolve_target()
        if resolved is None:
            return
        _, hs = resolved
        self._refresh_metadata(hs=hs)
        self._refresh_actions(hs=hs)

    def _refresh_metadata(self, *, hs: HotspotModel | EmbeddedHotspotModel) -> None:
        """Synchronize metadata form controls in-place with signals blocked."""
        self._name_edit.blockSignals(True)
        self._name_edit.setText(hs.name or "")
        self._name_edit.blockSignals(False)

        self._name_key_edit.blockSignals(True)
        self._name_key_edit.setText(hs.name_key or "")
        self._name_key_edit.blockSignals(False)

        has_walk_to = hs.walk_to is not None
        self._walk_to_chk.blockSignals(True)
        self._walk_to_chk.setChecked(has_walk_to)
        self._walk_to_chk.blockSignals(False)

        self._walk_x_spin.blockSignals(True)
        self._walk_y_spin.blockSignals(True)
        self._walk_x_spin.setEnabled(has_walk_to)
        self._walk_y_spin.setEnabled(has_walk_to)
        if hs.walk_to is not None:
            self._walk_x_spin.setValue(hs.walk_to.x)
            self._walk_y_spin.setValue(hs.walk_to.y)
        else:
            self._walk_x_spin.setValue(0)
            self._walk_y_spin.setValue(0)
        self._walk_x_spin.blockSignals(False)
        self._walk_y_spin.blockSignals(False)

        self._enabled_chk.blockSignals(True)
        self._enabled_chk.setChecked(hs.enabled)
        self._enabled_chk.blockSignals(False)

        self._visible_if_edit.blockSignals(True)
        self._visible_if_edit.setText(hs.visible_if or "")
        self._visible_if_edit.blockSignals(False)

    def _refresh_actions(self, *, hs: HotspotModel | EmbeddedHotspotModel) -> None:
        """Synchronize action rows in-place, adding/removing only changed verb keys."""
        current_verbs = set(hs.actions.keys())
        for stale_verb in [v for v in list(self._action_rows.keys()) if v not in current_verbs]:
            row_widget = self._action_rows.pop(stale_verb)
            self._action_edits.pop(stale_verb, None)
            self._actions_rows_layout.removeWidget(row_widget)
            row_widget.deleteLater()

        payload_suggestions = HotspotActionSuggestionProvider.build_payload_suggestions(context=self._context)
        for verb, action_val in hs.actions.items():
            edit = self._action_edits.get(verb)
            if edit is None:
                edit = self._create_action_row(verb=verb)
            completer = QCompleter(payload_suggestions, edit)
            completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
            edit.setCompleter(completer)
            edit.blockSignals(True)
            edit.setText(action_val)
            edit.blockSignals(False)

        verb_suggestions = HotspotActionSuggestionProvider.build_verb_suggestions(
            context=self._context,
            existing_verbs=hs.actions.keys(),
        )
        self._new_verb_combo.blockSignals(True)
        prev_text = self._new_verb_combo.currentText()
        self._new_verb_combo.clear()
        self._new_verb_combo.addItems(verb_suggestions)
        self._new_verb_combo.setEditText(prev_text if prev_text not in current_verbs else "")
        self._new_verb_combo.blockSignals(False)

    def _create_action_row(self, *, verb: str) -> QLineEdit:
        """Create and register a single `(verb, payload, remove)` row widget."""
        row_widget = QWidget(self._actions_group)
        row_layout = QHBoxLayout(row_widget)
        row_layout.setContentsMargins(0, 0, 0, 0)

        label = QLabel(f"{verb}:", row_widget)
        edit = QLineEdit(row_widget)
        edit.setPlaceholderText("ink:knot | cutscene:id | change_scene:id | audio:path | text")
        edit.editingFinished.connect(lambda v=verb: self._on_action_committed(verb=v))

        remove_btn = QPushButton("-", row_widget)
        remove_btn.setFixedWidth(26)
        remove_btn.setToolTip(f"Remove '{verb}' action")
        remove_btn.clicked.connect(lambda _checked=False, v=verb: self._on_remove_action_clicked(verb=v))

        row_layout.addWidget(label)
        row_layout.addWidget(edit, 1)
        row_layout.addWidget(remove_btn)
        self._actions_rows_layout.addWidget(row_widget)

        self._action_rows[verb] = row_widget
        self._action_edits[verb] = edit
        return edit

    def _on_name_committed(self) -> None:
        """Commit Hotspot display name via UpdateHotspotPropertyCommand."""
        resolved = self._resolve_target()
        if resolved is None:
            return
        canonical_id, hs = resolved
        raw_text = self._name_edit.text().strip()
        new_name: str | None = raw_text if raw_text else None
        if hs.name == new_name:
            return
        cmd = UpdateHotspotPropertyCommand(
            context=self._context,
            hotspot_id=canonical_id,
            name=new_name,
            text=f"Rename Hotspot {canonical_id}",
        )
        self._context.push_command(command=cmd)

    def _on_name_key_committed(self) -> None:
        """Commit Hotspot translation key via UpdateHotspotPropertyCommand."""
        resolved = self._resolve_target()
        if resolved is None:
            return
        canonical_id, hs = resolved
        raw_text = self._name_key_edit.text().strip()
        new_key: str | None = raw_text if raw_text else None
        if hs.name_key == new_key:
            return
        cmd = UpdateHotspotPropertyCommand(
            context=self._context,
            hotspot_id=canonical_id,
            name_key=new_key,
            text=f"Update Hotspot {canonical_id} Name Key",
        )
        self._context.push_command(command=cmd)

    def _on_walk_to_toggled(self, *, checked: bool) -> None:
        """Toggle optional walk-to destination on or off via UpdateHotspotPropertyCommand."""
        resolved = self._resolve_target()
        if resolved is None:
            return
        canonical_id, hs = resolved
        self._walk_x_spin.setEnabled(checked)
        self._walk_y_spin.setEnabled(checked)
        if not checked:
            if hs.walk_to is None:
                return
            cmd = UpdateHotspotPropertyCommand(
                context=self._context,
                hotspot_id=canonical_id,
                walk_to=None,
                text=f"Clear Hotspot {canonical_id} Walk-To",
            )
            self._context.push_command(command=cmd)
            return

        if hs.walk_to is not None:
            return
        new_pt = PixelPoint(x=self._walk_x_spin.value(), y=self._walk_y_spin.value())
        cmd = UpdateHotspotPropertyCommand(
            context=self._context,
            hotspot_id=canonical_id,
            walk_to=new_pt,
            text=f"Enable Hotspot {canonical_id} Walk-To",
        )
        self._context.push_command(command=cmd)

    def _on_walk_to_preview(self) -> None:
        """Apply live in-place walk-to coordinate preview without pushing to undo stack."""
        resolved = self._resolve_target()
        if resolved is None:
            return
        canonical_id, hs = resolved
        if not self._has_walk_to_preview_origin:
            self._preview_walk_to_origin = hs.walk_to.model_copy(deep=True) if hs.walk_to is not None else None
            self._has_walk_to_preview_origin = True
        self._is_previewing = True
        try:
            hs.walk_to = PixelPoint(x=self._walk_x_spin.value(), y=self._walk_y_spin.value())
            self._context.hotspot_changed.emit(canonical_id)
            if self._drawing_id is not None:
                self._context.drawing_changed.emit(self._drawing_id)
        finally:
            self._is_previewing = False

    def _on_walk_to_committed(self) -> None:
        """Commit walk-to coordinate edit via atomic UpdateHotspotPropertyCommand."""
        resolved = self._resolve_target()
        if resolved is None:
            self._has_walk_to_preview_origin = False
            self._preview_walk_to_origin = None
            return
        canonical_id, hs = resolved
        origin = (
            self._preview_walk_to_origin
            if self._has_walk_to_preview_origin
            else (hs.walk_to.model_copy(deep=True) if hs.walk_to is not None else None)
        )
        self._has_walk_to_preview_origin = False
        self._preview_walk_to_origin = None

        new_pt = PixelPoint(x=self._walk_x_spin.value(), y=self._walk_y_spin.value())
        if origin is not None and origin.x == new_pt.x and origin.y == new_pt.y:
            return
        cmd = UpdateHotspotPropertyCommand(
            context=self._context,
            hotspot_id=canonical_id,
            walk_to=new_pt,
            old_walk_to=origin,
            text=f"Update Hotspot {canonical_id} Walk-To",
        )
        self._context.push_command(command=cmd)

    def _on_enabled_toggled(self, *, checked: bool) -> None:
        """Commit Hotspot enabled state via UpdateHotspotPropertyCommand."""
        resolved = self._resolve_target()
        if resolved is None:
            return
        canonical_id, hs = resolved
        if hs.enabled == checked:
            return
        cmd = UpdateHotspotPropertyCommand(
            context=self._context,
            hotspot_id=canonical_id,
            enabled=checked,
            text=f"Set Hotspot {canonical_id} Enabled",
        )
        self._context.push_command(command=cmd)

    def _on_visible_if_committed(self) -> None:
        """Commit Hotspot `visible_if` Ink condition via UpdateHotspotPropertyCommand."""
        resolved = self._resolve_target()
        if resolved is None:
            return
        canonical_id, hs = resolved
        raw_text = self._visible_if_edit.text().strip()
        new_cond: str | None = raw_text if raw_text else None
        if hs.visible_if == new_cond:
            return
        cmd = UpdateHotspotPropertyCommand(
            context=self._context,
            hotspot_id=canonical_id,
            visible_if=new_cond,
            text=f"Update Hotspot {canonical_id} Visible If",
        )
        self._context.push_command(command=cmd)

    def _on_add_action_clicked(self) -> None:
        """Add a new verb action entry via AddHotspotActionCommand and focus its payload field."""
        resolved = self._resolve_target()
        if resolved is None:
            return
        canonical_id, hs = resolved
        verb = self._new_verb_combo.currentText().strip()
        if not verb or verb in hs.actions:
            return

        cmd = AddHotspotActionCommand(
            context=self._context,
            hotspot_id=canonical_id,
            verb=verb,
            action_value="",
        )
        self._context.push_command(command=cmd)
        self._new_verb_combo.setEditText("")
        self.refresh()
        new_edit = self._action_edits.get(verb)
        if new_edit is not None:
            new_edit.setFocus()

    def _on_action_committed(self, *, verb: str) -> None:
        """Commit edited payload string for a verb via UpdateHotspotActionCommand."""
        resolved = self._resolve_target()
        edit = self._action_edits.get(verb)
        if resolved is None or edit is None:
            return
        canonical_id, hs = resolved
        new_val = edit.text().strip()
        if hs.actions.get(verb) == new_val:
            return
        cmd = UpdateHotspotActionCommand(
            context=self._context,
            hotspot_id=canonical_id,
            verb=verb,
            action_value=new_val,
        )
        self._context.push_command(command=cmd)

    def _on_remove_action_clicked(self, *, verb: str) -> None:
        """Remove a verb action entry via RemoveHotspotActionCommand."""
        resolved = self._resolve_target()
        if resolved is None:
            return
        canonical_id, hs = resolved
        if verb not in hs.actions:
            return
        cmd = RemoveHotspotActionCommand(
            context=self._context,
            hotspot_id=canonical_id,
            verb=verb,
        )
        self._context.push_command(command=cmd)
        self.refresh()
