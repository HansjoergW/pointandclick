"""Inspector visual override helper mixin for DesignerAppDriver."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pacdesigner.app.main_window import MainWindow


class InspectorVisualOverrideDriverMixin:
    """Driver helpers for inspecting and resetting Sprite-Sheet Manifest visual overrides."""

    _window: MainWindow

    def _pace(self, message: str = "") -> None:  # pragma: no cover - provided by BaseDriver
        raise NotImplementedError

    def reset_player_visual_override(self, *, field: str) -> None:
        """Click the Reset-to-Inherit button for a PlayerInspector visual field."""
        from pacdesigner.inspector.player.player_inspector import PlayerInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, PlayerInspector), f"Expected PlayerInspector, got {type(w).__name__}"
        rows = {
            "draw_shadow": w._draw_shadow_row,
            "anchor_offset_y": w._anchor_offset_y_row,
            "elevation": w._elevation_row,
        }
        assert field in rows, f"Unknown player visual field: {field}"
        rows[field].reset_button.click()
        self._pace(f"Reset PlayerInspector {field}")

    def get_player_visual_display_state(self) -> tuple[bool, int, int, str, str, str]:
        """Return (draw_shadow, anchor_offset_y, elevation, shadow_hint, anchor_hint, elev_hint)."""
        from pacdesigner.inspector.player.player_inspector import PlayerInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, PlayerInspector), f"Expected PlayerInspector, got {type(w).__name__}"
        return (
            w._draw_shadow_chk.isChecked(),
            w._anchor_offset_y_spin.value(),
            w._elevation_spin.value(),
            w._draw_shadow_row.status_label.text(),
            w._anchor_offset_y_row.status_label.text(),
            w._elevation_row.status_label.text(),
        )

    def edit_drawing_vertical_offsets(
        self,
        *,
        anchor_offset_y: int | None = None,
        elevation: int | None = None,
    ) -> None:
        """Edit anchor_offset_y and/or elevation spinboxes in DrawingInspector."""
        from pacdesigner.inspector.drawing_inspector import DrawingInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, DrawingInspector)
        vs = w._visual_section
        if anchor_offset_y is not None:
            vs._anchor_offset_y_spin.setValue(anchor_offset_y)
            vs._anchor_offset_y_spin.editingFinished.emit()
        if elevation is not None:
            vs._elevation_spin.setValue(elevation)
            vs._elevation_spin.editingFinished.emit()
        self._pace("Edited DrawingInspector vertical offsets")

    def reset_drawing_visual_override(self, *, field: str) -> None:
        """Click the Reset-to-Inherit button for a DrawingVisualSection visual field."""
        from pacdesigner.inspector.drawing_inspector import DrawingInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, DrawingInspector)
        vs = w._visual_section
        rows = {
            "draw_shadow": vs._draw_shadow_row,
            "anchor_offset_y": vs._anchor_offset_y_row,
            "elevation": vs._elevation_row,
        }
        assert field in rows, f"Unknown drawing visual field: {field}"
        rows[field].reset_button.click()
        self._pace(f"Reset DrawingInspector {field}")

    def get_drawing_visual_display_state(self) -> tuple[bool, int, int, str, str, str]:
        """Return (draw_shadow, anchor_offset_y, elevation, shadow_hint, anchor_hint, elev_hint)."""
        from pacdesigner.inspector.drawing_inspector import DrawingInspector

        w = self._window.inspector_panel._current_widget
        assert isinstance(w, DrawingInspector)
        vs = w._visual_section
        return (
            vs._draw_shadow_chk.isChecked(),
            vs._anchor_offset_y_spin.value(),
            vs._elevation_spin.value(),
            vs._draw_shadow_row.status_label.text(),
            vs._anchor_offset_y_row.status_label.text(),
            vs._elevation_row.status_label.text(),
        )
