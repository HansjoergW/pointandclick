"""3-Pane Canvas viewport, selection, and direct manipulation driver mixin."""

from typing import TYPE_CHECKING, Literal

from pacdesigner.canvaspane.elements.walkbox_element import WalkboxElement

if TYPE_CHECKING:
    from pacdesigner.app.main_window import MainWindow
    from pacdesigner.canvaspane.scene_model import CanvasSceneModel
    from pacdesigner.state.document_context import DocumentContext


class CanvasDriverMixin:
    """Driver actions for CanvasPaneWidget viewport, panes, selection, and gizmos."""

    _window: "MainWindow"
    _context: "DocumentContext"
    _scene_model: "CanvasSceneModel | None"

    def _pace(self, message: str | None = None) -> None: ...

    def select_tool(self, *, tool_id: str) -> None:
        """Switch active canvas tool (no-op in 3-pane canvas architecture)."""
        self._pace(f"Selected canvas tool: '{tool_id}'")

    def select_walkbox(self) -> None:
        """Select the walkbox item in context and sync canvas pane selection."""
        self._context.set_selection(item_id="walkbox")
        if self._scene_model is not None:
            self._scene_model.set_selection(entity_id="walkbox_main")
        self._pace("Selected Walkbox entity")

    def select_vertices(self, *, indices: list[int]) -> None:
        """Select specific vertex handles on the walkbox element.

        Args:
            indices: List of vertex indices to select.
        """
        if self._scene_model is None:
            return
        walkbox_elem = self._scene_model.get_element(entity_id="walkbox_main")
        if isinstance(walkbox_elem, WalkboxElement):
            walkbox_elem._manipulator.clear_selection()
            for idx in indices:
                walkbox_elem._manipulator._selected_indices.add(idx)
        self._pace(f"Selected vertex handles: {indices}")

    def drag_selection(
        self,
        *,
        primary_index: int,
        delta_dx: float,
        delta_dy: float,
    ) -> None:
        """Drag selected vertices via direct manipulator delta.

        Args:
            primary_index: The vertex handle on which mouse press initiates.
            delta_dx: Drag delta X in scene coordinates.
            delta_dy: Drag delta Y in scene coordinates.
        """
        if self._scene_model is None:
            return
        walkbox_elem = self._scene_model.get_element(entity_id="walkbox_main")
        if isinstance(walkbox_elem, WalkboxElement):
            walkbox_elem._manipulator.nudge(dx=delta_dx, dy=delta_dy)
        self._pace(f"Dragged selection by ({delta_dx}, {delta_dy})")

    def get_walkbox_coordinates(self) -> list[tuple[float, float]]:
        """Get the current walkbox coordinates from DocumentContext in game coordinates."""
        scene = self._context.scene
        if scene.player is None or scene.player.walkbox is None:
            return []
        return [(float(pt.x), float(pt.y)) for pt in scene.player.walkbox.vertices]

    def toggle_main_pane(self, *, pane: Literal["game", "guide", "edit"], visible: bool) -> None:
        """Toggle master pane visibility action.

        Args:
            pane: Pane identifier ('game', 'guide', or 'edit').
            visible: Desired visibility state.
        """
        if pane == "game":
            self._window._toggle_game_pane_action.setChecked(visible)
        elif pane == "guide":
            self._window._toggle_guide_pane_action.setChecked(visible)
        elif pane == "edit":
            self._window._toggle_edit_pane_action.setChecked(visible)
        self._pace(f"Toggled pane '{pane}' visibility to {visible}")
