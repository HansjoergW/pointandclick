"""Walkbox canvas element rendering passive reference boundary polygons on GuidePane."""

from collections.abc import Callable

from PySide6.QtCore import QLineF, QPointF, Qt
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
        walkbox_id: str | None = None,
        is_conditional: bool = False,
        name: str = "",
        visible: bool = True,
        on_selected: Callable[[str], None] | None = None,
        context: DocumentContext | None = None,
        scene_height: float = 0.0,
    ) -> None:
        """Initialize WalkboxElement.

        Args:
            element_id: Unique identifier for the walkbox element (e.g. 'walkbox:main').
            polygon: Qt polygon in canvas scene coordinates.
            walkbox_id: Canonical WalkboxModel ID (derived from element_id if omitted).
            is_conditional: True when WalkboxModel.enabled_if is set (rendered dashed on GuidePane).
            name: Human-readable display label.
            visible: Whether the walkbox is visible in GuidePane.
            on_selected: Optional callback triggered on selection.
        """
        self._id: str = element_id
        self._walkbox_id: str = walkbox_id or element_id.removeprefix("walkbox:")
        self._is_conditional: bool = is_conditional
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

    def _on_manipulator_vertex_selected(self, *, index: int | None) -> None:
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
        game_displacements: list[tuple[int, tuple[int, int], tuple[int, int]]] = []
        for idx, old_pt, new_pt in displacements:
            old_game = (round(old_pt[0]), round(self._scene_height - old_pt[1]))
            new_game = (round(new_pt[0]), round(self._scene_height - new_pt[1]))
            game_displacements.append((idx, old_game, new_game))

        cmd = MoveMultipleVerticesCommand(
            context=self._context,
            target_type="walkbox",
            target_id=self._walkbox_id,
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

    @property
    def is_conditional(self) -> bool:
        """Whether this walkbox is gated by an enabled_if condition."""
        return self._is_conditional

    def _draw_polygon_outline(self, *, painter: QPainter) -> None:
        """Render walkbox outline on GuidePane (dashed when conditional, solid otherwise)."""
        pen_style = Qt.PenStyle.DashLine if self._is_conditional else Qt.PenStyle.SolidLine
        color = QColor(235, 185, 60, 220) if self._is_conditional else QColor(0, 200, 160, 220)
        fill = QColor(235, 185, 60, 25) if self._is_conditional else QColor(0, 200, 160, 30)
        pen = QPen(color, 1.5, pen_style)
        pen.setCosmetic(True)
        painter.setPen(pen)
        painter.setBrush(QBrush(fill))
        painter.drawPolygon(self._polygon)

    def draw_guide_pane(self, *, painter: QPainter) -> None:
        """Renders neutral reference polygon outline with translucent fill (F-DSN-CANVAS-009-C-005, C-017)."""
        if not self._visible or self._polygon.isEmpty():
            return
        self._draw_polygon_outline(painter=painter)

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

    def set_zoom(self, *, zoom: float) -> None:
        """Propagate active viewport zoom to manipulator handles."""
        self._manipulator.set_zoom(zoom=zoom)


class WalkboxConnectivityElement:
    """Non-interactive GuidePane overlay highlighting overlap regions and shared portal edges."""

    def __init__(
        self,
        *,
        overlap_polygons: list[QPolygonF],
        shared_edges: list[QLineF],
        visible: bool = True,
    ) -> None:
        """Initialize WalkboxConnectivityElement."""
        self._id: str = "walkbox_connectivity"
        self._overlap_polygons: list[QPolygonF] = overlap_polygons
        self._shared_edges: list[QLineF] = shared_edges
        self._visible: bool = visible

    @property
    def id(self) -> str:
        """Unique entity identifier."""
        return self._id

    @property
    def overlap_polygons(self) -> list[QPolygonF]:
        """Overlap polygons rendered on GuidePane."""
        return self._overlap_polygons

    @property
    def shared_edges(self) -> list[QLineF]:
        """Shared portal edges rendered on GuidePane."""
        return self._shared_edges

    @property
    def is_visible_in_game_pane(self) -> bool:
        """Connectivity overlays are never drawn on GamePane."""
        return False

    @property
    def is_visible_in_guide_pane(self) -> bool:
        """Whether connectivity highlights are visible on GuidePane."""
        return self._visible

    def set_visible_in_game_pane(self, *, visible: bool) -> None:
        """No-op for GamePane visibility."""
        _ = visible

    def set_visible_in_guide_pane(self, *, visible: bool) -> None:
        """Toggle whether overlap and portal connectivity overlays render on GuidePane."""
        self._visible = visible

    @property
    def is_editable(self) -> bool:
        """Connectivity overlays are strictly non-interactive."""
        return False

    @property
    def ground_y(self) -> float:
        """Depth baseline."""
        return 0.0

    @property
    def z_index(self) -> int:
        """Render just above walkbox outlines on GuidePane."""
        return 11

    def draw_game_pane(self, *, painter: QPainter) -> None:
        """Never drawn on GamePane."""

    def draw_guide_pane(self, *, painter: QPainter) -> None:
        """Draw subtle connectivity highlights for overlapping interiors and shared portal edges."""
        if not self._visible:
            return
        if self._overlap_polygons:
            overlap_pen = QPen(QColor(80, 235, 255, 160), 1.5, Qt.PenStyle.SolidLine)
            overlap_pen.setCosmetic(True)
            painter.setPen(overlap_pen)
            painter.setBrush(QBrush(QColor(80, 235, 255, 45)))
            for poly in self._overlap_polygons:
                if not poly.isEmpty():
                    painter.drawPolygon(poly)
        if self._shared_edges:
            edge_pen = QPen(QColor(80, 235, 255, 230), 2.5, Qt.PenStyle.SolidLine)
            edge_pen.setCosmetic(True)
            painter.setPen(edge_pen)
            for edge in self._shared_edges:
                painter.drawLine(edge)

    def draw_edit_pane(self, *, painter: QPainter) -> None:
        """Not editable on EditorPane."""

    def on_edit_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        """Reject EditorPane mouse press events because connectivity overlays are passive."""
        _ = event
        return False

    def on_edit_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Reject EditorPane mouse move events because connectivity overlays are passive."""
        _ = event
        return False

    def on_edit_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Reject EditorPane mouse release events because connectivity overlays are passive."""
        _ = event
        return False

    def nudge(self, *, dx: float, dy: float) -> bool:
        """Ignore keyboard arrow nudges because connectivity overlays are non-interactive."""
        _ = (dx, dy)
        return False

    def set_zoom(self, *, zoom: float) -> None:
        """Accept viewport zoom updates without mutating cosmetic pen widths."""
        _ = zoom
