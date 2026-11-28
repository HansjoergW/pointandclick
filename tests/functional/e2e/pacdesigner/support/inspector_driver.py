"""Property Inspector driver mixin."""

from typing import TYPE_CHECKING
from unittest.mock import patch

from PySide6.QtWidgets import QInputDialog, QLabel, QWidget

if TYPE_CHECKING:
    from pacdesigner.app.main_window import MainWindow


class InspectorDriverMixin:
    """Driver actions for Property Inspector panels, components, and scoped pickers."""

    _window: "MainWindow"

    def _pace(self, message: str | None = None) -> None: ...

    def get_active_inspector_widget(self) -> QWidget | None:
        """Return the currently mounted widget inside InspectorPanel."""
        return self._window.inspector_panel._current_widget

    def get_active_inspector_class_name(self) -> str:
        """Return class name of the currently mounted inspector widget."""
        w = self._window.inspector_panel._current_widget
        return type(w).__name__ if w is not None else "None"

    def get_empty_inspector_placeholder_text(self) -> str:
        """Return text of the empty-selection placeholder QLabel."""
        w = self._window.inspector_panel._current_widget
        assert isinstance(w, QLabel), f"Expected QLabel placeholder, got {type(w).__name__}"
        return w.text()

    def get_coordinate_list_spinbox_ids(self) -> list[int]:
        """Return Python object ids of X/Y QSpinBoxes in the active CoordinateListWidget."""
        from pacdesigner.inspector.coordinate_list_widget import CoordinateListWidget

        w = self._window.inspector_panel._current_widget
        assert w is not None
        coord_widget = w.findChild(CoordinateListWidget)
        assert coord_widget is not None, "CoordinateListWidget not found in active inspector."
        ids: list[int] = []
        for x_w, y_w in coord_widget._spinners:
            ids.append(id(x_w))
            ids.append(id(y_w))
        return ids

    def get_selected_coordinate_list_row(self) -> int:
        """Return selected row index of the active CoordinateListWidget."""
        from pacdesigner.inspector.coordinate_list_widget import CoordinateListWidget

        w = self._window.inspector_panel._current_widget
        assert w is not None
        coord_widget = w.findChild(CoordinateListWidget)
        assert coord_widget is not None
        return coord_widget._selected_index if coord_widget._selected_index is not None else -1

    def edit_coordinate_row_in_inspector(self, *, row: int, x: int, y: int) -> None:
        """Edit X/Y spinboxes in CoordinateListWidget row and commit."""
        from pacdesigner.inspector.coordinate_list_widget import CoordinateListWidget

        w = self._window.inspector_panel._current_widget
        assert w is not None
        coord_widget = w.findChild(CoordinateListWidget)
        assert coord_widget is not None
        x_spin, y_spin = coord_widget._spinners[row]
        x_spin.setValue(x)
        x_spin.editingFinished.emit()
        y_spin.setValue(y)
        y_spin.editingFinished.emit()
        self._pace(f"Edited inspector coordinate row {row} to ({x}, {y})")

    def add_polygon_point_in_inspector(self) -> None:
        """Click Add Point in active CoordinateListWidget."""
        from pacdesigner.inspector.coordinate_list_widget import CoordinateListWidget

        w = self._window.inspector_panel._current_widget
        assert w is not None
        coord_widget = w.findChild(CoordinateListWidget)
        assert coord_widget is not None
        coord_widget._add_btn.click()
        self._pace("Added polygon point in inspector")

    def delete_polygon_point_in_inspector(self, *, row: int) -> None:
        """Click Remove Point on row in active CoordinateListWidget."""
        from pacdesigner.inspector.coordinate_list_widget import CoordinateListWidget

        w = self._window.inspector_panel._current_widget
        assert w is not None
        coord_widget = w.findChild(CoordinateListWidget)
        assert coord_widget is not None
        coord_widget._del_buttons[row].click()
        self._pace(f"Deleted polygon point row {row} in inspector")

    def move_polygon_point_up_in_inspector(self, *, row: int) -> None:
        """Click Move Up on row in active CoordinateListWidget."""
        from pacdesigner.inspector.coordinate_list_widget import CoordinateListWidget

        w = self._window.inspector_panel._current_widget
        assert w is not None
        coord_widget = w.findChild(CoordinateListWidget)
        assert coord_widget is not None
        coord_widget._up_buttons[row].click()
        self._pace(f"Moved polygon point row {row} up in inspector")

    def edit_hotspot_in_inspector(self, *, name: str, walk_to_x: int, walk_to_y: int) -> None:
        """Edit hotspot name and walk_to coordinates in HotspotInspector."""
        from pacdesigner.inspector.hotspot_inspector import HotspotInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, HotspotInspector), f"Expected HotspotInspector, got {type(w).__name__}"
        w._name_edit.setText(name)
        w._name_edit.editingFinished.emit()
        w._walk_x_spin.setValue(walk_to_x)
        w._walk_x_spin.editingFinished.emit()
        w._walk_y_spin.setValue(walk_to_y)
        w._walk_y_spin.editingFinished.emit()
        self._pace(f"Edited hotspot in inspector: name='{name}', walk_to=({walk_to_x}, {walk_to_y})")

    def edit_world_bounds_in_inspector(self, *, width: int, height: int) -> None:
        """Edit world_bounds width and height in EnvironmentInspector."""
        from pacdesigner.inspector.environment.environment_inspector import EnvironmentInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, EnvironmentInspector)
        w._wb_width_spin.setValue(width)
        w._wb_width_spin.editingFinished.emit()
        w._wb_height_spin.setValue(height)
        w._wb_height_spin.editingFinished.emit()
        self._pace(f"Edited world bounds in inspector to {width}x{height}")

    def edit_audio_in_inspector(self, *, music_volume: float, music_loop: bool, fade_in: float) -> None:
        """Edit music volume, loop, and fade-in in AudioInspector."""
        from pacdesigner.inspector.environment.audio_inspector import AudioInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, AudioInspector)
        w._music_spin.setValue(music_volume)
        w._music_spin.editingFinished.emit()
        w._music_loop.setChecked(music_loop)
        w._music_fade.setValue(fade_in)
        w._music_fade.editingFinished.emit()
        self._pace(f"Edited audio in inspector: vol={music_volume}, loop={music_loop}, fade={fade_in}")

    def add_entrance_in_inspector(self, *, entrance_id: str) -> None:
        """Add an entrance via EntrancesInspector (mocking QInputDialog)."""
        from pacdesigner.inspector.player.entrances_inspector import EntrancesInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, EntrancesInspector)
        with patch.object(QInputDialog, "getText", return_value=(entrance_id, True)):
            w._on_add_entrance()
        self._pace(f"Added entrance '{entrance_id}' in EntrancesInspector")

    def edit_entrance_detail_in_inspector(self, *, x: int, y: int, direction: str) -> str:
        """Edit entrance x, y, direction in EntranceDetailInspector and return read-only ID label."""
        from pacdesigner.inspector.player.entrance_detail_inspector import EntranceDetailInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, EntranceDetailInspector)
        w._x_spin.setValue(x)
        w._y_spin.setValue(y)
        w._direction_combo.setCurrentText(direction)
        self._pace(f"Edited EntranceDetailInspector to ({x}, {y}), dir='{direction}'")
        label = w.findChild(QLabel)
        assert label is not None
        return label.text()

    def edit_layer_in_inspector(self, *, z_index: int, scroll_x: float) -> None:
        """Edit z_index and scroll_factor_x in LayerInspector."""
        from pacdesigner.inspector.layer_inspector import LayerInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, LayerInspector)
        w._z_index_spin.setValue(z_index)
        w._scroll_x_spin.setValue(scroll_x)
        self._pace(f"Edited LayerInspector: z={z_index}, scroll_x={scroll_x}")
