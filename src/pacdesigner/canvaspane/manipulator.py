"""Handle state and direct manipulation helpers for canvas editing elements."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QPainter, QPen

from pacdesigner.canvaspane.events import CanvasMouseEvent


def _get_coord(*, pos: Any) -> tuple[float, float]:
    """Extract (x, y) coordinates safely from QPointF or Point."""
    if isinstance(pos, QPointF):
        return (float(pos.x()), float(pos.y()))
    return (float(pos.x), float(pos.y))


@dataclass
class VertexHandle:
    """Representation of an interactive geometry vertex handle in canvas coordinates."""

    index: int
    pos: QPointF
    selected: bool = False


class PolygonManipulator:
    """Manages vertex handle selection, multi-selection, dragging, and nudging for polygons.

    Coordinates are in canvas scene coordinates (with Y downward).
    """

    HANDLE_RADIUS: float = 6.0

    def __init__(
        self,
        *,
        get_vertices: Callable[[], list[QPointF]],
        set_vertex: Callable[..., None],
        commit_move: Callable[..., None],
        on_selection_changed: Callable[..., None] | None = None,
    ) -> None:
        """Initialize PolygonManipulator.

        Args:
            get_vertices: Callback returning list of current vertex coordinates in canvas space.
            set_vertex: Callback updating live vertex coordinate during dragging or nudging.
            commit_move: Callback pushing atomic command with displacements [(idx, old_xy, new_xy)].
            on_selection_changed: Optional callback when a single vertex index is selected or deselected.
        """
        self._get_vertices: Callable[[], list[QPointF]] = get_vertices
        self._set_vertex: Callable[..., None] = set_vertex
        self._commit_move: Callable[..., None] = commit_move
        self._on_selection_changed: Callable[..., None] | None = on_selection_changed

        self._selected_indices: set[int] = set()
        self._is_dragging: bool = False
        self._drag_start_pos: QPointF = QPointF()
        self._initial_coords: dict[int, QPointF] = {}
        self._zoom: float = 1.0

    @property
    def zoom(self) -> float:
        """Current viewport zoom factor applied to handle sizing."""
        return self._zoom

    def set_zoom(self, *, zoom: float) -> None:
        """Set active zoom factor to ensure handles remain zoom-invariant.

        Args:
            zoom: Viewport zoom scale factor.
        """
        if zoom > 0.0:
            self._zoom = float(zoom)

    def _get_handle_radius(self, *, is_sel: bool) -> float:
        """Calculate zoom-invariant handle radius in scene coordinates."""
        base_screen_r = self.HANDLE_RADIUS + (1.5 if is_sel else 0.0)
        return base_screen_r / max(self._zoom, 0.01)

    def _get_hit_tolerance_sq(self) -> float:
        """Calculate zoom-invariant hit tolerance squared in scene coordinates."""
        tolerance_screen = self.HANDLE_RADIUS
        tolerance_scene = tolerance_screen / max(self._zoom, 0.01)
        return tolerance_scene * tolerance_scene

    @property
    def selected_indices(self) -> set[int]:
        """Set of currently selected vertex indices."""
        return set(self._selected_indices)

    def set_selected_indices(self, *, indices: set[int]) -> None:
        """Set currently selected vertex indices."""
        self._selected_indices = set(indices)

    @property
    def is_dragging(self) -> bool:
        """Whether a drag gesture is currently in progress."""
        return self._is_dragging

    def select_index(self, *, index: int) -> None:
        """Select a single vertex index."""
        self._selected_indices = {index}
        if self._on_selection_changed:
            self._on_selection_changed(index=index)

    def clear_selection(self) -> None:
        """Deselect all active handles."""
        self._selected_indices.clear()
        if self._on_selection_changed:
            self._on_selection_changed(index=None)

    def hit_test(self, *, scene_pos: Any) -> int | None:
        """Find vertex handle index within handle radius of the given scene position."""
        vertices = self._get_vertices()
        sx, sy = _get_coord(pos=scene_pos)
        pt = QPointF(sx, sy)
        radius_sq = self._get_hit_tolerance_sq()
        for idx, v in enumerate(vertices):
            dx = v.x() - pt.x()
            dy = v.y() - pt.y()
            if (dx * dx + dy * dy) <= radius_sq:
                return idx
        return None

    def draw_handles(self, *, painter: QPainter) -> None:
        """Render high-contrast, zoom-invariant vertex handles on EditorPane."""
        vertices = self._get_vertices()
        if not vertices:
            return

        for idx, v in enumerate(vertices):
            is_sel = idx in self._selected_indices
            if is_sel:
                pen = QPen(QColor(255, 255, 255), 2.0)
                brush_color = QColor(255, 215, 0)  # High-contrast Gold
            else:
                pen = QPen(QColor(0, 0, 0), 1.5)
                brush_color = QColor(0, 220, 255)  # Cyan

            pen.setCosmetic(True)
            painter.setPen(pen)
            painter.setBrush(brush_color)
            r = self._get_handle_radius(is_sel=is_sel)
            painter.drawEllipse(v, r, r)

    def on_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        """Handle mouse press on vertex handles. Consumes event only on hit."""
        if event.button != Qt.MouseButton.LeftButton:
            return False

        hit_idx = self.hit_test(scene_pos=event.scene_pos)
        if hit_idx is None:
            # Clicking empty canvas space deselects handles
            if self._selected_indices:
                self.clear_selection()
                return True
            return False

        is_shift = bool(event.modifiers & Qt.KeyboardModifier.ShiftModifier)
        if is_shift:
            if hit_idx in self._selected_indices:
                self._selected_indices.remove(hit_idx)
            else:
                self._selected_indices.add(hit_idx)
        else:
            if hit_idx not in self._selected_indices:
                self._selected_indices = {hit_idx}

        if self._on_selection_changed:
            self._on_selection_changed(index=hit_idx)

        self._is_dragging = True
        sx, sy = _get_coord(pos=event.scene_pos)
        self._drag_start_pos = QPointF(sx, sy)
        vertices = self._get_vertices()
        self._initial_coords = {idx: QPointF(vertices[idx]) for idx in self._selected_indices if idx < len(vertices)}
        return True

    def on_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Handle synchronous dragging of selected vertices."""
        if not self._is_dragging:
            return False

        sx, sy = _get_coord(pos=event.scene_pos)
        curr = QPointF(sx, sy)
        dx = curr.x() - self._drag_start_pos.x()
        dy = curr.y() - self._drag_start_pos.y()

        for idx, initial_pos in self._initial_coords.items():
            new_pos = QPointF(initial_pos.x() + dx, initial_pos.y() + dy)
            self._set_vertex(index=idx, pos=new_pos)
        return True

    def on_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Commit atomic move command on drag release."""
        if not self._is_dragging:
            return False

        self._is_dragging = False
        sx, sy = _get_coord(pos=event.scene_pos)
        curr = QPointF(sx, sy)
        dx = curr.x() - self._drag_start_pos.x()
        dy = curr.y() - self._drag_start_pos.y()

        if abs(dx) > 1e-4 or abs(dy) > 1e-4:
            displacements: list[tuple[int, tuple[float, float], tuple[float, float]]] = []
            for idx, initial_pos in self._initial_coords.items():
                old_pt = (initial_pos.x(), initial_pos.y())
                new_pt = (initial_pos.x() + dx, initial_pos.y() + dy)
                displacements.append((idx, old_pt, new_pt))
            if displacements:
                self._commit_move(displacements=displacements)

        self._initial_coords.clear()
        return True

    def nudge(self, *, dx: float, dy: float) -> bool:
        """Nudge all selected vertices by (dx, dy) with atomic command commit."""
        if not self._selected_indices:
            return False

        vertices = self._get_vertices()
        displacements: list[tuple[int, tuple[float, float], tuple[float, float]]] = []
        for idx in self._selected_indices:
            if idx < len(vertices):
                old_pos = vertices[idx]
                new_pos = QPointF(old_pos.x() + dx, old_pos.y() + dy)
                self._set_vertex(index=idx, pos=new_pos)
                displacements.append((idx, (old_pos.x(), old_pos.y()), (new_pos.x(), new_pos.y())))

        if displacements:
            self._commit_move(displacements=displacements)
            return True
        return False
