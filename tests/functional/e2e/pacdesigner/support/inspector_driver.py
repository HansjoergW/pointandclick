"""Property Inspector driver mixin."""

from typing import TYPE_CHECKING
from unittest.mock import patch

from PySide6.QtWidgets import QInputDialog, QLabel, QWidget
from tests.functional.e2e.pacdesigner.support.inspector_visual_driver import (
    InspectorVisualOverrideDriverMixin,
)

if TYPE_CHECKING:
    from pacdesigner.app.main_window import MainWindow


class InspectorDriverMixin(InspectorVisualOverrideDriverMixin):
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
        """Edit world_bounds width and height in SceneEnvironmentInspector."""
        from pacdesigner.inspector.environment.scene_environment_inspector import SceneEnvironmentInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, SceneEnvironmentInspector)
        if not w._custom_bounds_chk.isChecked():
            w._custom_bounds_chk.setChecked(True)
        w._wb_width_spin.setValue(width)
        w._wb_width_spin.editingFinished.emit()
        w._wb_height_spin.setValue(height)
        w._wb_height_spin.editingFinished.emit()
        self._pace(f"Edited world bounds in inspector to {width}x{height}")

    def edit_scene_perspective_in_inspector(
        self,
        *,
        enabled: bool,
        y_near: int | None = None,
        scale_near: float | None = None,
        y_far: int | None = None,
        scale_far: float | None = None,
        draw_shadow: bool | None = None,
        anchor_offset_y: int | None = None,
        elevation: int | None = None,
    ) -> None:
        """Toggle and edit Scene Global Perspective Scaling in SceneEnvironmentInspector."""
        from pacdesigner.inspector.environment.scene_environment_inspector import SceneEnvironmentInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, SceneEnvironmentInspector)
        w._perspective_group.setChecked(enabled)
        if enabled:
            if y_near is not None:
                w._y_near_spin.setValue(y_near)
                w._y_near_spin.editingFinished.emit()
            if scale_near is not None:
                w._scale_near_spin.setValue(scale_near)
                w._scale_near_spin.editingFinished.emit()
            if y_far is not None:
                w._y_far_spin.setValue(y_far)
                w._y_far_spin.editingFinished.emit()
            if scale_far is not None:
                w._scale_far_spin.setValue(scale_far)
                w._scale_far_spin.editingFinished.emit()
        self._pace("Edited Scene Global Perspective Scaling")

    def toggle_custom_world_bounds_in_inspector(self, *, enabled: bool) -> None:
        """Toggle Use Custom World Bounds checkbox in SceneEnvironmentInspector."""
        from pacdesigner.inspector.environment.scene_environment_inspector import SceneEnvironmentInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, SceneEnvironmentInspector)
        w._custom_bounds_chk.setChecked(enabled)
        self._pace(f"Toggled custom world bounds to {enabled}")

    def edit_audio_in_inspector(
        self,
        *,
        music_volume: float,
        music_loop: bool,
        fade_in: float,
        ambience_volume: float | None = None,
        ambience_fade: float | None = None,
    ) -> None:
        """Edit music and optional ambience volume, loop, and fade-in in AudioInspector."""
        from pacdesigner.inspector.environment.audio_inspector import AudioInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, AudioInspector)
        w._music_spin.setValue(music_volume)
        w._music_spin.editingFinished.emit()
        w._music_loop.setChecked(music_loop)
        w._music_fade.setValue(fade_in)
        w._music_fade.editingFinished.emit()
        if ambience_volume is not None:
            w._ambience_spin.setValue(ambience_volume)
            w._ambience_spin.editingFinished.emit()
        if ambience_fade is not None:
            w._ambience_fade.setValue(ambience_fade)
            w._ambience_fade.editingFinished.emit()
        self._pace(f"Edited audio in inspector: vol={music_volume}, loop={music_loop}, fade={fade_in}")

    def delete_walkbox_vertex_in_inspector(self, *, index: int) -> bool:
        """Click the inline delete button for walkbox vertex `index` in WalkboxInspector.

        Returns:
            True if the delete button was enabled and clicked; False if disabled by min-vertex guard.
        """
        from PySide6.QtWidgets import QApplication

        from pacdesigner.inspector.coordinate_list_widget import CoordinateListWidget

        w = self._window.inspector_panel._current_widget
        assert w is not None, "No active widget in InspectorPanel."
        coord_list = w.findChild(CoordinateListWidget)
        assert coord_list is not None, "CoordinateListWidget not found in active inspector."
        assert 0 <= index < len(coord_list._del_buttons), f"Vertex index {index} out of range."
        del_btn = coord_list._del_buttons[index]
        if not del_btn.isEnabled():
            self._pace(f"Delete button for vertex {index} is disabled (min-vertex guard)")
            return False
        del_btn.click()
        QApplication.processEvents()
        self._pace(f"Deleted walkbox vertex {index} via CoordinateListWidget delete button")
        return True

    def click_inspector_button(self, *, text_contains: str) -> None:
        """Find a QPushButton in the active inspector widget by label substring and click it."""
        from PySide6.QtWidgets import QApplication, QPushButton

        w = self._window.inspector_panel._current_widget
        assert w is not None, "No active widget in InspectorPanel."
        for btn in w.findChildren(QPushButton):
            if text_contains.lower() in btn.text().lower():
                assert btn.isEnabled(), f"Inspector button '{btn.text()}' is disabled."
                btn.click()
                QApplication.processEvents()
                self._pace(f"Clicked inspector button '{btn.text()}'")
                return
        available = [btn.text() for btn in w.findChildren(QPushButton)]
        raise AssertionError(f"Inspector button containing '{text_contains}' not found. Available: {available}")

    def trigger_add_component_action(self, *, action_text_contains: str) -> None:
        """Trigger a component QAction from DrawingInspector's '+ Add Component' menu."""
        from PySide6.QtWidgets import QApplication

        from pacdesigner.inspector.drawing_inspector import DrawingInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, DrawingInspector), "Active inspector is not DrawingInspector."
        menu = w._add_btn.menu()
        assert menu is not None, "DrawingInspector '+ Add Component' button has no QMenu."
        for act in menu.actions():
            if action_text_contains.lower() in act.text().lower():
                assert act.isEnabled(), f"Add Component action '{act.text()}' is disabled."
                act.trigger()
                QApplication.processEvents()
                self._pace(f"Triggered '+ Add Component' action '{act.text()}'")
                return
        available = [act.text() for act in menu.actions()]
        raise AssertionError(
            f"Add Component action containing '{action_text_contains}' not found. Available: {available}"
        )

    def add_entrance_in_inspector(self, *, entrance_id: str) -> None:
        """Add an entrance via EntrancesInspector's Add Entrance button (mocking QInputDialog)."""
        from pacdesigner.inspector.player.entrances_inspector import EntrancesInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, EntrancesInspector)
        with patch.object(QInputDialog, "getText", return_value=(entrance_id, True)):
            self.click_inspector_button(text_contains="Add Entrance")
        self._pace(f"Added entrance '{entrance_id}' in EntrancesInspector")

    def edit_entrance_detail_in_inspector(self, *, x: int, y: int, direction: str) -> str:
        """Edit entrance x, y, direction in EntranceDetailInspector and return read-only ID label."""
        from pacdesigner.inspector.player.entrance_detail_inspector import EntranceDetailInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, EntranceDetailInspector)
        w._x_spin.setValue(x)
        w._x_spin.editingFinished.emit()
        w._y_spin.setValue(y)
        w._y_spin.editingFinished.emit()
        w._direction_combo.setCurrentText(direction)
        self._pace(f"Edited EntranceDetailInspector to ({x}, {y}), dir='{direction}'")
        label = w.findChild(QLabel)
        assert label is not None
        return label.text()

    def edit_layer_in_inspector(
        self,
        *,
        z_index: int,
        scroll_x: float,
        scroll_y: float | None = None,
        offset_x: int | None = None,
        offset_y: int | None = None,
        repeat_x: bool | None = None,
        repeat_y: bool | None = None,
        keep_aspect_ratio: bool | None = None,
        scale_x: float | None = None,
        scale_y: float | None = None,
    ) -> None:
        """Edit parallax layer properties in LayerInspector."""
        from pacdesigner.inspector.layer_inspector import LayerInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, LayerInspector)
        w._z_index_spin.setValue(z_index)
        w._z_index_spin.editingFinished.emit()
        w._scroll_x_spin.setValue(scroll_x)
        w._scroll_x_spin.editingFinished.emit()
        if scroll_y is not None:
            w._scroll_y_spin.setValue(scroll_y)
            w._scroll_y_spin.editingFinished.emit()
        if offset_x is not None:
            w._offset_x_spin.setValue(offset_x)
            w._offset_x_spin.editingFinished.emit()
        if offset_y is not None:
            w._offset_y_spin.setValue(offset_y)
            w._offset_y_spin.editingFinished.emit()
        if keep_aspect_ratio is not None:
            w._keep_aspect_chk.setChecked(keep_aspect_ratio)
        if scale_x is not None:
            w._scale_x_spin.setValue(scale_x)
            w._scale_x_spin.editingFinished.emit()
        if scale_y is not None:
            w._scale_y_spin.setValue(scale_y)
            w._scale_y_spin.editingFinished.emit()
        if repeat_x is not None:
            w._repeat_x_chk.setChecked(repeat_x)
        if repeat_y is not None:
            w._repeat_y_chk.setChecked(repeat_y)
        self._pace(f"Edited LayerInspector: z={z_index}, scroll_x={scroll_x}")

    def edit_player_in_inspector(
        self,
        *,
        start_x: int | None = None,
        start_y: int | None = None,
        perspective_enabled: bool | None = None,
        perspective_mode: str | None = None,
        y_near: int | None = None,
        scale_near: float | None = None,
        y_far: int | None = None,
        scale_far: float | None = None,
        draw_shadow: bool | None = None,
        anchor_offset_y: int | None = None,
        elevation: int | None = None,
    ) -> None:
        """Edit start coordinates and perspective scaling in PlayerInspector."""
        from pacdesigner.inspector.player.player_inspector import PlayerInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, PlayerInspector), f"Expected PlayerInspector, got {type(w).__name__}"
        if start_x is not None:
            w._x_spin.setValue(start_x)
            w._x_spin.editingFinished.emit()
        if start_y is not None:
            w._y_spin.setValue(start_y)
            w._y_spin.editingFinished.emit()
        resolved_mode = perspective_mode
        if resolved_mode is None and perspective_enabled is not None:
            resolved_mode = "custom" if perspective_enabled else "disabled"
        if resolved_mode is not None:
            idx = w._perspective_mode_combo.findData(resolved_mode)
            assert idx >= 0, f"Unknown perspective mode: {resolved_mode}"
            w._perspective_mode_combo.setCurrentIndex(idx)
        if y_near is not None:
            w._y_near_spin.setValue(y_near)
            w._y_near_spin.editingFinished.emit()
        if scale_near is not None:
            w._scale_near_spin.setValue(scale_near)
            w._scale_near_spin.editingFinished.emit()
        if y_far is not None:
            w._y_far_spin.setValue(y_far)
            w._y_far_spin.editingFinished.emit()
        if scale_far is not None:
            w._scale_far_spin.setValue(scale_far)
            w._scale_far_spin.editingFinished.emit()
        if draw_shadow is not None:
            w._draw_shadow_chk.setChecked(draw_shadow)
        if anchor_offset_y is not None:
            w._anchor_offset_y_spin.setValue(anchor_offset_y)
            w._anchor_offset_y_spin.editingFinished.emit()
        if elevation is not None:
            w._elevation_spin.setValue(elevation)
            w._elevation_spin.editingFinished.emit()
        self._pace("Edited PlayerInspector")

    def edit_drawing_visual_and_obstacle(
        self,
        *,
        anchor_offset_y: int,
        elevation: int = 0,
        blocks_movement: bool,
        obstacle_depth: int,
        obstacle_width: int,
    ) -> dict[str, str]:
        """Edit DrawingInspector visual anchor_offset_y/elevation and obstacle fields; return ID & type labels."""
        from pacdesigner.inspector.drawing_inspector import DrawingInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, DrawingInspector)
        w._visual_section._anchor_offset_y_spin.setValue(anchor_offset_y)
        w._visual_section._anchor_offset_y_spin.editingFinished.emit()
        w._visual_section._elevation_spin.setValue(elevation)
        w._visual_section._elevation_spin.editingFinished.emit()
        w._blocks_movement_check.setChecked(blocks_movement)
        w._obstacle_depth_spin.setValue(obstacle_depth)
        w._obstacle_depth_spin.editingFinished.emit()
        w._obstacle_width_spin.setValue(obstacle_width)
        w._obstacle_width_spin.editingFinished.emit()
        self._pace("Edited DrawingInspector visual anchor_offset_y/elevation & obstacle")
        return {"id": w._id_label.text(), "type": w._type_label.text()}

    def set_drawing_draw_shadow(self, *, enabled: bool) -> None:
        """Toggle Render drop shadow checkbox in DrawingInspector."""
        from pacdesigner.inspector.drawing_inspector import DrawingInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, DrawingInspector)
        w._visual_section._draw_shadow_chk.setChecked(enabled)
        self._pace("Toggled DrawingInspector draw_shadow")

    def edit_drawing_hotspot_component(self, *, name: str, look_text: str) -> None:
        """Edit embedded hotspot name and look action in DrawingInspector."""
        from pacdesigner.inspector.drawing_inspector import DrawingInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, DrawingInspector)
        hs_sec = w._hotspot_section
        hs_sec._name_edit.setText(name)
        hs_sec._name_edit.editingFinished.emit()
        if hasattr(hs_sec, "_look_edit"):
            hs_sec._look_edit.setText(look_text)
            hs_sec._look_edit.editingFinished.emit()
        self._pace("Edited DrawingInspector hotspot component")

    def edit_drawing_perspective(
        self,
        *,
        enabled: bool,
        y_near: int | None = None,
        scale_near: float | None = None,
        y_far: int | None = None,
        scale_far: float | None = None,
        mode: str | None = None,
    ) -> None:
        """Configure DrawingPerspectiveSection 3-mode selector and values in DrawingInspector."""
        from pacdesigner.inspector.drawing_inspector import DrawingInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, DrawingInspector)
        sec = w._perspective_section
        resolved_mode = mode if mode is not None else ("custom" if enabled else "disabled")
        idx = sec._mode_combo.findData(resolved_mode)
        assert idx >= 0, f"Unknown perspective mode: {resolved_mode}"
        sec._mode_combo.setCurrentIndex(idx)
        if resolved_mode == "custom":
            if y_near is not None:
                sec._y_near_spin.setValue(y_near)
                sec._y_near_spin.editingFinished.emit()
            if scale_near is not None:
                sec._scale_near_spin.setValue(scale_near)
                sec._scale_near_spin.editingFinished.emit()
            if y_far is not None:
                sec._y_far_spin.setValue(y_far)
                sec._y_far_spin.editingFinished.emit()
            if scale_far is not None:
                sec._scale_far_spin.setValue(scale_far)
                sec._scale_far_spin.editingFinished.emit()
        self._pace("Edited DrawingPerspectiveSection")

    def attach_and_edit_drawing_audio_emitter(
        self,
        *,
        emitter_id: str,
        min_dist: int,
        max_dist: int,
        volume: float,
        attenuation: str,
        loop: bool,
        panning: bool,
    ) -> None:
        """Attach audio emitter via DrawingInspector '+ Add Component' menu and edit all fields."""
        from pacdesigner.inspector.drawing_inspector import DrawingInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, DrawingInspector)
        self.trigger_add_component_action(action_text_contains="Audio Emitter")
        sec = w._audio_section
        sec._id_edit.setText(emitter_id)
        sec._id_edit.editingFinished.emit()
        sec._volume_spin.setValue(volume)
        sec._volume_spin.editingFinished.emit()
        sec._min_distance_spin.setValue(min_dist)
        sec._min_distance_spin.editingFinished.emit()
        sec._max_distance_spin.setValue(max_dist)
        sec._max_distance_spin.editingFinished.emit()
        sec._attenuation_combo.setCurrentText(attenuation)
        sec._loop_check.setChecked(loop)
        sec._panning_check.setChecked(panning)
        self._pace(f"Attached and configured DrawingAudioSection '{emitter_id}'")

    def detach_drawing_audio_emitter(self) -> None:
        """Detach audio emitter from active DrawingInspector by clicking its Remove button."""
        from PySide6.QtWidgets import QApplication, QPushButton

        from pacdesigner.inspector.drawing_inspector import DrawingInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, DrawingInspector)
        remove_btn = next(
            (btn for btn in w._audio_section.findChildren(QPushButton) if "remove" in btn.text().lower()),
            None,
        )
        assert remove_btn is not None, "Remove button not found in DrawingAudioSection."
        remove_btn.click()
        QApplication.processEvents()
        self._pace("Detached audio emitter from DrawingInspector via Remove button")

    def edit_drawing_transform_in_inspector(
        self,
        *,
        pos_x: int | None = None,
        pos_y: int | None = None,
        width: int | None = None,
        height: int | None = None,
        lock_aspect: bool | None = None,
        reset_native: bool = False,
    ) -> None:
        """Edit unified DrawingTransformWidget controls in DrawingInspector."""
        from pacdesigner.inspector.drawing_inspector import DrawingInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, DrawingInspector)
        tw = w._transform_widget
        if lock_aspect is not None:
            tw._aspect_lock_chk.setChecked(lock_aspect)
        for spin, val in (
            (tw._pos_x_spin, pos_x),
            (tw._pos_y_spin, pos_y),
            (tw._width_spin, width),
            (tw._height_spin, height),
        ):
            if val is not None:
                spin.setValue(val)
                spin.editingFinished.emit()
        if reset_native:
            tw._reset_native_btn.click()
        self._pace("Edited DrawingInspector unified transform controls")

    def edit_patrol_movement_in_inspector(self, *, mode: str | None = None, add_waypoint: bool = False) -> None:
        """Edit PatrolMovementSection traversal mode and waypoints via live Qt widgets."""
        from pacdesigner.inspector.movement.patrol_section import PatrolMovementSection

        w = self._window.inspector_panel._current_widget
        assert w is not None
        sec = w.findChild(PatrolMovementSection)
        assert sec is not None, "PatrolMovementSection not mounted in DrawingInspector."
        if mode is not None:
            sec._mode_combo.setCurrentText(mode)
        if add_waypoint:
            sec._coordinate_list._add_btn.click()
        self._pace(f"Edited PatrolMovementSection (mode={mode}, add_waypoint={add_waypoint})")

    def edit_ellipse_movement_in_inspector(
        self,
        *,
        center_x: int,
        center_y: int,
        radius_x: int,
        radius_y: int,
        drift: int,
    ) -> None:
        """Edit EllipseMovementSection parameters via live Qt spinners."""
        from pacdesigner.inspector.movement.ellipse_section import EllipseMovementSection

        w = self._window.inspector_panel._current_widget
        assert w is not None
        sec = w.findChild(EllipseMovementSection)
        assert sec is not None, "EllipseMovementSection not mounted in DrawingInspector."
        sec._center_x_spin.setValue(center_x)
        sec._center_x_spin.editingFinished.emit()
        sec._center_y_spin.setValue(center_y)
        sec._center_y_spin.editingFinished.emit()
        sec._radius_x_spin.setValue(radius_x)
        sec._radius_x_spin.editingFinished.emit()
        sec._radius_y_spin.setValue(radius_y)
        sec._radius_y_spin.editingFinished.emit()
        sec._drift_spin.setValue(drift)
        sec._drift_spin.editingFinished.emit()
        self._pace("Edited EllipseMovementSection")

    def browse_scoped_asset_from_inspector(self, *, select_contains: str) -> dict[str, object]:
        """Click Browse Asset button in active inspector, inspect ScopedAssetPicker, and select item."""
        from PySide6.QtWidgets import QListWidget

        from pacdesigner.dialogs.scoped_asset_picker import ScopedAssetPicker

        captured: dict[str, object] = {}

        def _drive_picker(dlg: ScopedAssetPicker) -> int:
            lst = dlg.findChild(QListWidget)
            assert lst is not None
            items = [lst.item(i).text() for i in range(lst.count())]
            captured["items"] = items
            captured["has_icons"] = any(not lst.item(i).icon().isNull() for i in range(lst.count()))
            for i in range(lst.count()):
                if select_contains in lst.item(i).text():
                    lst.setCurrentRow(i)
                    break
            dlg.accept()
            return int(ScopedAssetPicker.DialogCode.Accepted)

        with patch.object(ScopedAssetPicker, "exec", new=_drive_picker):
            self.click_inspector_button(text_contains="Browse")
        return captured

    def browse_audio_from_inspector(self, *, channel: str = "music") -> dict[str, object]:
        """Click Browse button in AudioInspector, audition via Play button, and accept AudioPreviewPicker."""
        from PySide6.QtWidgets import QListWidget, QPushButton

        from pacdesigner.dialogs.audio_preview_picker import AudioPreviewPicker
        from pacdesigner.inspector.environment.audio_inspector import AudioInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, AudioInspector)
        group = w._music_group if channel == "music" else w._ambience_group
        browse_btn = next(btn for btn in group.findChildren(QPushButton) if "browse" in btn.text().lower())
        captured: dict[str, object] = {}

        def _drive_audio(dlg: AudioPreviewPicker) -> int:
            lst = dlg.findChild(QListWidget)
            assert lst is not None
            captured["items"] = [lst.item(i).text() for i in range(lst.count())]
            if lst.count() > 0:
                lst.setCurrentRow(0)
            play_btn = next(
                (
                    b
                    for b in dlg.findChildren(QPushButton)
                    if "play" in b.text().lower() or "audition" in b.text().lower()
                ),
                None,
            )
            captured["has_play_btn"] = play_btn is not None
            if play_btn is not None:
                play_btn.click()
            dlg.accept()
            return int(AudioPreviewPicker.DialogCode.Accepted)

        with patch.object(AudioPreviewPicker, "exec", new=_drive_audio):
            browse_btn.click()
        return captured

    def browse_spritesheet_from_inspector(self, *, select_contains: str) -> dict[str, object]:
        """Click Browse in DrawingInspector, exercise SpriteSheetPicker + AnimationPreviewWidget, and accept."""
        from PySide6.QtWidgets import QComboBox, QListWidget, QPushButton

        from pacdesigner.dialogs.animation_preview_widget import AnimationPreviewWidget
        from pacdesigner.dialogs.spritesheet_picker import SpriteSheetPicker

        captured: dict[str, object] = {}

        def _drive_sprite(dlg: SpriteSheetPicker) -> int:
            lst = dlg.findChild(QListWidget)
            assert lst is not None
            captured["items"] = [lst.item(i).text() for i in range(lst.count())]
            for i in range(lst.count()):
                if select_contains in lst.item(i).text():
                    lst.setCurrentRow(i)
                    break
            preview = dlg.findChild(AnimationPreviewWidget)
            captured["has_preview"] = preview is not None
            if preview is not None:
                combo = preview.findChild(QComboBox)
                captured["clips"] = [combo.itemText(i) for i in range(combo.count())] if combo is not None else []
                if combo is not None and combo.count() > 1:
                    combo.setCurrentIndex(1)
                play_btn = preview.findChild(QPushButton)
                if play_btn is not None:
                    play_btn.click()
                    play_btn.click()
            dlg.accept()
            return int(SpriteSheetPicker.DialogCode.Accepted)

        with patch.object(SpriteSheetPicker, "exec", new=_drive_sprite):
            self.click_inspector_button(text_contains="Browse")
        return captured

    def edit_static_audio_emitter_id_in_inspector(self, *, new_id: str) -> None:
        """Edit the emitter ID field in StaticAudioEmitterInspector and commit."""
        from pacdesigner.inspector.environment.static_audio_emitter_inspector import StaticAudioEmitterInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, StaticAudioEmitterInspector), (
            f"Expected StaticAudioEmitterInspector, got {type(w).__name__}"
        )
        w._id_edit.setText(new_id)
        w._id_edit.editingFinished.emit()
        self._pace(f"Edited static audio emitter ID to '{new_id}'")

    def edit_static_audio_emitter_position_and_distances(
        self,
        *,
        x: int,
        y: int,
        min_distance: int,
        max_distance: int,
    ) -> None:
        """Edit position and attenuation distance spinboxes in StaticAudioEmitterInspector."""
        from pacdesigner.inspector.environment.static_audio_emitter_inspector import StaticAudioEmitterInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, StaticAudioEmitterInspector), (
            f"Expected StaticAudioEmitterInspector, got {type(w).__name__}"
        )
        w._pos_x_spin.setValue(x)
        w._pos_x_spin.editingFinished.emit()
        w._pos_y_spin.setValue(y)
        w._pos_y_spin.editingFinished.emit()
        w._min_dist_spin.setValue(min_distance)
        w._min_dist_spin.editingFinished.emit()
        w._max_dist_spin.setValue(max_distance)
        w._max_dist_spin.editingFinished.emit()
        self._pace(f"Edited static emitter pos=({x}, {y}), dist=({min_distance}, {max_distance})")

    def edit_static_audio_emitter_playback(
        self,
        *,
        bus: str,
        volume: float,
        attenuation_model: str,
        loop: bool,
        enable_panning: bool,
        audio_file: str | None = None,
    ) -> None:
        """Edit playback parameters and optional audio asset via AudioPreviewPicker in StaticAudioEmitterInspector."""
        from pacdesigner.dialogs.audio_preview_picker import AudioPreviewPicker
        from pacdesigner.inspector.environment.static_audio_emitter_inspector import StaticAudioEmitterInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, StaticAudioEmitterInspector), (
            f"Expected StaticAudioEmitterInspector, got {type(w).__name__}"
        )
        if audio_file is not None:
            with (
                patch.object(AudioPreviewPicker, "exec", return_value=AudioPreviewPicker.DialogCode.Accepted),
                patch.object(AudioPreviewPicker, "get_selected_asset", return_value=audio_file),
            ):
                w._browse_btn.click()
        w._bus_combo.setCurrentText(bus)
        w._volume_spin.setValue(volume)
        w._volume_spin.editingFinished.emit()
        w._attenuation_combo.setCurrentText(attenuation_model)
        w._loop_check.setChecked(loop)
        w._panning_check.setChecked(enable_panning)
        self._pace(f"Edited static emitter playback bus={bus}, vol={volume}, att={attenuation_model}")

    def click_remove_static_audio_emitter_in_inspector(self) -> None:
        """Click the Remove button on StaticAudioEmitterInspector."""
        from pacdesigner.inspector.environment.static_audio_emitter_inspector import StaticAudioEmitterInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, StaticAudioEmitterInspector), (
            f"Expected StaticAudioEmitterInspector, got {type(w).__name__}"
        )
        w._remove_btn.click()
        self._pace("Clicked Remove button in StaticAudioEmitterInspector")

    def get_static_audio_emitter_inspector_values(self) -> dict[str, object]:
        """Read current displayed widget values from StaticAudioEmitterInspector."""
        from pacdesigner.inspector.environment.static_audio_emitter_inspector import StaticAudioEmitterInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, StaticAudioEmitterInspector), (
            f"Expected StaticAudioEmitterInspector, got {type(w).__name__}"
        )
        return {
            "id": w._id_edit.text(),
            "x": w._pos_x_spin.value(),
            "y": w._pos_y_spin.value(),
            "file": w._file_edit.text(),
            "bus": w._bus_combo.currentText(),
            "volume": w._volume_spin.value(),
            "min_distance": w._min_dist_spin.value(),
            "max_distance": w._max_dist_spin.value(),
            "attenuation_model": w._attenuation_combo.currentText(),
            "loop": w._loop_check.isChecked(),
            "enable_panning": w._panning_check.isChecked(),
        }
