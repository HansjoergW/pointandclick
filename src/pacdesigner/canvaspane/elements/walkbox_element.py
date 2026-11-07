"""Walkbox canvas element rendering passive reference boundary polygons on GuidePane."""

from collections.abc import Callable

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPen, QPolygonF

from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.manipulator import PolygonManipulator
from pacdesigner.commands.vertex_commands import MoveMultipleVerticesCommand
from pacdesigner.state.document_context import DocumentContext


class WalkboxElement:
    """Canvas element representing a walkable scene polygon."""

    def __init__(
        self,
        *,
        element_id: str,
        polygon: QPolygonF,
        name: str = "",
        visible: bool = True,
        on_selected: Callable[[str], None] | None = None,
        context: DocumentContext | None = None,
        scene_height: float = 0.0,
    ) -> None:
        """Initialize WalkboxElement.

        Args:
            element_id: Unique identifier for the walkbox entity.
            polygon: Qt polygon in canvas scene coordinates.
            name: Human-readable display label.
            visible: Whether the walkbox is visible in GuidePane.
            on_selected: Optional callback triggered on selection.
        """
        self._id: str = element_id
        self._polygon: QPolygonF = polygon
        self._name: str = name
        self._visible: bool = visible
        self._on_selected: Callable[[str], None] | None = on_selected
        self._context: DocumentContext | None = context
        self._scene_height: float = scene_height

        self._manipulator: PolygonManipulator = PolygonManipulator(
            get_vertices=self._get_manipulator_vertices,
            set_vertex=self._set_manipulator_vertex,
            commit_move=self._commit_manipulator_move,
            on_selection_changed=self._on_manipulator_vertex_selected,
        )

    def _on_manipulator_vertex_selected(self, index: int | None) -> None:
        """Notify DocumentContext when a walkbox vertex is selected or deselected."""
        if self._context:
            self._context.vertex_selected.emit(index)

    def _get_manipulator_vertices(self) -> list[QPointF]:
        """Return list of QPointF vertices."""
        return [self._polygon.at(i) for i in range(self._polygon.count())]

    def _set_manipulator_vertex(self, *, index: int, pos: QPointF) -> None:
        """Update a live polygon vertex during dragging."""
        if 0 <= index < self._polygon.count():
            pts = [self._polygon.at(i) for i in range(self._polygon.count())]
            pts[index] = pos
            self._polygon = QPolygonF(pts)

    def _commit_manipulator_move(
        self,
        *,
        displacements: list[tuple[int, tuple[float, float], tuple[float, float]]],
    ) -> None:
        """Convert canvas displacements to game coordinates and dispatch command."""
        if not self._context:
            return
        game_displacements: list[tuple[int, tuple[float, float], tuple[float, float]]] = []
        for idx, old_pt, new_pt in displacements:
            old_game = (old_pt[0], self._scene_height - old_pt[1])
            new_game = (new_pt[0], self._scene_height - new_pt[1])
            game_displacements.append((idx, old_game, new_game))

        cmd = MoveMultipleVerticesCommand(
            context=self._context,
            target_type="walkbox",
            displacements=game_displacements,
            text="Move Walkbox Vertices",
        )
        self._context.push_command(command=cmd)

    def nudge(self, *, dx: float, dy: float) -> bool:
        """Nudge selected vertices by (dx, dy) in scene resolution."""
        # Convert canvas delta (dy downward) to game delta (dy upward)
        return self._manipulator.nudge(dx=dx, dy=dy)

    @property
    def selected_vertex_indices(self) -> set[int]:
        """Returns the set of currently selected vertex indices."""
        return set(self._manipulator.selected_indices)

    def restore_selected_vertex_indices(self, *, indices: set[int]) -> None:
        """Restores selected vertex indices on the manipulator."""
        self._manipulator.set_selected_indices(indices=indices)

    @property
    def id(self) -> str:
        """Unique entity identifier."""
        return self._id

    @property
    def polygon(self) -> QPolygonF:
        """Qt canvas coordinate polygon."""
        return self._polygon

    @property
    def is_visible_in_game_pane(self) -> bool:
        """Walkboxes are strictly invisible in the game world preview (0% game visual)."""
        return False

    @property
    def is_visible_in_guide_pane(self) -> bool:
        """Whether this element contributes reference guides when GuidePane is active."""
        return self._visible

    def set_visible_in_game_pane(self, *, visible: bool) -> None:
        """Sets visibility in GamePane (no-op for walkbox element)."""
        _ = visible

    def set_visible_in_guide_pane(self, *, visible: bool) -> None:
        """Sets visibility in GuidePane."""
        self._visible = visible

    @property
    def is_editable(self) -> bool:
        """Whether this element can receive interactive editing handles when selected."""
        return True

    @property
    def ground_y(self) -> float:
        """Depth baseline in canvas coordinates (top of walkbox or 0)."""
        return float(self._polygon.boundingRect().bottom()) if not self._polygon.isEmpty() else 0.0

    @property
    def z_index(self) -> int:
        """Z-sorting tier for elements."""
        return 10

    def draw_game_pane(self, *, painter: QPainter) -> None:
        """Walkboxes are strictly invisible on GamePane (F-DSN-CANVAS-008-C-008)."""

    def draw_guide_pane(self, *, painter: QPainter) -> None:
        """Renders neutral reference dashed polygon outline with translucent fill (F-DSN-CANVAS-009-C-005)."""
        if not self._visible or self._polygon.isEmpty():
            return

        pen = QPen(QColor(0, 200, 160, 220), 1.5, Qt.PenStyle.DashLine)
        pen.setCosmetic(True)
        painter.setPen(pen)
        painter.setBrush(QBrush(QColor(0, 200, 160, 30)))
        painter.drawPolygon(self._polygon)

    def draw_edit_pane(self, *, painter: QPainter) -> None:
        """Draw interactive polygon boundary outline and vertex handles on EditorPane."""
        if not self._polygon.isEmpty():
            pen = QPen(QColor(0, 220, 180, 240), 2.0, Qt.PenStyle.SolidLine)
            pen.setCosmetic(True)
            painter.setPen(pen)
            painter.setBrush(QBrush(QColor(0, 200, 160, 40)))
            painter.drawPolygon(self._polygon)
        self._manipulator.draw_handles(painter=painter)

    def on_edit_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        """Route mouse press to vertex handle manipulator."""
        return self._manipulator.on_mouse_press(event=event)

    def on_edit_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Route mouse move to vertex handle manipulator."""
        return self._manipulator.on_mouse_move(event=event)

    def on_edit_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Route mouse release to vertex handle manipulator."""
        return self._manipulator.on_mouse_release(event=event)

    def nudge(self, *, dx: float, dy: float) -> bool:
        """Nudge selected walkbox vertices by delta."""
        return self._manipulator.nudge(dx=dx, dy=dy)

    def set_zoom(self, *, zoom: float) -> None:
        """Propagate active viewport zoom to manipulator handles."""
        self._manipulator.set_zoom(zoom=zoom)
