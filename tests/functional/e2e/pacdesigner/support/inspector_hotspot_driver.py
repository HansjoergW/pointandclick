"""Hotspot metadata and actions E2E driver mixin for DesignerAppDriver."""

from PySide6.QtCore import QStringListModel
from PySide6.QtWidgets import QApplication, QPushButton
from tests.functional.e2e.pacdesigner.support.base_driver import BaseDriver

from pacdesigner.inspector.hotspot.embedded_hotspot_section import EmbeddedHotspotSection
from pacdesigner.inspector.hotspot.hotspot_properties_widget import HotspotPropertiesWidget
from pacdesigner.inspector.hotspot_inspector import HotspotInspector


class InspectorHotspotDriverMixin(BaseDriver):
    """High-level E2E driver helpers for HotspotPropertiesWidget on standalone and embedded Hotspots."""

    def _active_hotspot_properties_widget(self) -> HotspotPropertiesWidget:
        """Resolve the active HotspotPropertiesWidget from HotspotInspector or DrawingInspector."""
        current = self.window._inspector_panel._current_widget
        if isinstance(current, HotspotInspector):
            return current.properties_widget
        if current is not None:
            section = current.findChild(EmbeddedHotspotSection)
            if section is not None:
                return section.properties_widget
        msg = f"Expected HotspotInspector or EmbeddedHotspotSection, got {type(current).__name__}"
        raise AssertionError(msg)

    def edit_hotspot_metadata_in_inspector(
        self,
        *,
        name: str | None = None,
        name_key: str | None = None,
        walk_to_enabled: bool | None = None,
        walk_to: tuple[int, int] | None = None,
        enabled: bool | None = None,
        visible_if: str | None = None,
    ) -> None:
        """Edit Hotspot metadata controls in the active inspector via real Qt signals."""
        props = self._active_hotspot_properties_widget()

        if name is not None:
            props._name_edit.setText(name)
            props._name_edit.editingFinished.emit()
        if name_key is not None:
            props._name_key_edit.setText(name_key)
            props._name_key_edit.editingFinished.emit()
        if walk_to_enabled is not None:
            props._walk_to_chk.setChecked(walk_to_enabled)
        if walk_to is not None:
            props._walk_x_spin.setValue(walk_to[0])
            props._walk_y_spin.setValue(walk_to[1])
            props._walk_y_spin.editingFinished.emit()
        if enabled is not None:
            props._enabled_chk.setChecked(enabled)
        if visible_if is not None:
            props._visible_if_edit.setText(visible_if)
            props._visible_if_edit.editingFinished.emit()

        QApplication.processEvents()
        self._pace("Edited Hotspot metadata in Inspector")

    def add_hotspot_action_in_inspector(self, *, verb: str, payload: str = "") -> None:
        """Add a verb action row via the `+ Add` button and optionally set its payload."""
        props = self._active_hotspot_properties_widget()
        props._new_verb_combo.setEditText(verb)
        props._add_action_btn.click()
        QApplication.processEvents()

        if payload:
            self.edit_hotspot_action_in_inspector(verb=verb, payload=payload)
        else:
            self._pace(f"Added Hotspot action '{verb}'")

    def edit_hotspot_action_in_inspector(self, *, verb: str, payload: str) -> None:
        """Edit an existing Hotspot action row's payload and commit via editingFinished."""
        props = self._active_hotspot_properties_widget()
        edit = props._action_edits[verb]
        edit.setText(payload)
        edit.editingFinished.emit()
        QApplication.processEvents()
        self._pace(f"Edited Hotspot action '{verb}' -> '{payload}'")

    def remove_hotspot_action_in_inspector(self, *, verb: str) -> None:
        """Click the `-` remove button on an existing Hotspot action row."""
        props = self._active_hotspot_properties_widget()
        row_widget = props._action_rows[verb]
        remove_btn = row_widget.findChild(QPushButton)
        assert remove_btn is not None, f"Remove button missing for action row '{verb}'"
        remove_btn.click()
        QApplication.processEvents()
        self._pace(f"Removed Hotspot action '{verb}'")

    def get_hotspot_action_completer_items(self, *, verb: str) -> list[str]:
        """Return the autocomplete suggestion strings attached to a verb's payload QLineEdit."""
        props = self._active_hotspot_properties_widget()
        completer = props._action_edits[verb].completer()
        assert completer is not None, f"Expected QCompleter on action '{verb}'"
        model = completer.model()
        if isinstance(model, QStringListModel):
            return list(model.stringList())
        return [str(model.data(model.index(i, 0))) for i in range(model.rowCount())]
