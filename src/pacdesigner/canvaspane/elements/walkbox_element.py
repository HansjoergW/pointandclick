"""Walkbox canvas element rendering passive reference boundary polygons on GuidePane."""

from collections.abc import Callable

from PySide6.QtCore import Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPen, QPolygonF

from pacdesigner.canvaspane.events import CanvasMouseEvent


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
        """Interactive handles are rendered in Phase 4 EditorPane."""

    def on_edit_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        """Interactive mouse handling implemented in Phase 4 EditorPane."""
        return False

    def on_edit_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Interactive mouse handling implemented in Phase 4 EditorPane."""
        return False

    def on_edit_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Interactive mouse handling implemented in Phase 4 EditorPane."""
        return False
