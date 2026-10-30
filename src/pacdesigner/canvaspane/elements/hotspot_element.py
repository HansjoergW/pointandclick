"""Hotspot canvas element rendering passive reference boundary polygons and walk-to target pins on GuidePane."""

from collections.abc import Callable

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPen, QPolygonF

from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.protocols import BoundedElement


class HotspotElement:
    """Canvas element representing an interactable hotspot or scene transition exit."""

    def __init__(
        self,
        *,
        element_id: str,
        polygon: QPolygonF,
        name: str = "",
        is_exit: bool = False,
        walk_to: QPointF | None = None,
        visible: bool = True,
        on_selected: Callable[[str], None] | None = None,
        target_entity_id: str | None = None,
        target_drawable: BoundedElement | None = None,
    ) -> None:
        """Initialize HotspotElement.

        Args:
            element_id: Unique identifier for the hotspot entity.
            polygon: Qt polygon in canvas scene coordinates.
            name: Human-readable display label.
            is_exit: Whether this hotspot represents a scene exit transition.
            walk_to: Optional character walk-to position in canvas coordinates.
            visible: Whether the hotspot is visible in GuidePane.
            on_selected: Optional callback triggered on selection.
            target_entity_id: Optional ID of target drawing entity.
            target_drawable: Optional reference to DrawableElement for dynamic bounds.
        """
        self._id: str = element_id
        self._polygon: QPolygonF = polygon
        self._name: str = name
        self._is_exit: bool = is_exit
        self._walk_to: QPointF | None = walk_to
        self._visible: bool = visible
        self._on_selected: Callable[[str], None] | None = on_selected
        self._target_entity_id: str | None = target_entity_id
        self._target_drawable: object | None = target_drawable

    @property
    def id(self) -> str:
        """Unique entity identifier."""
        return self._id

    @property
    def is_exit(self) -> bool:
        """Whether this hotspot represents an exit."""
        return self._is_exit

    @property
    def polygon(self) -> QPolygonF:
        """Qt canvas coordinate polygon, dynamically computed from target drawable if linked."""
        if isinstance(self._target_drawable, BoundedElement):
            bound_rect = self._target_drawable.get_bounding_rect()
            if bound_rect is not None and not bound_rect.isEmpty():
                return QPolygonF(
                    [
                        bound_rect.topLeft(),
                        bound_rect.topRight(),
                        bound_rect.bottomRight(),
                        bound_rect.bottomLeft(),
                    ]
                )
        return self._polygon

    @property
    def walk_to(self) -> QPointF | None:
        """Optional character walk-to point."""
        return self._walk_to

    @property
    def is_visible_in_game_pane(self) -> bool:
        """Hotspots are strictly invisible in the game world preview (0% game visual)."""
        return False

    @property
    def is_visible_in_guide_pane(self) -> bool:
        """Whether this element contributes reference guides when GuidePane is active."""
        return self._visible

    def set_visible_in_game_pane(self, *, visible: bool) -> None:
        """Sets visibility in GamePane (no-op for hotspot element)."""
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
        """Depth baseline in canvas coordinates."""
        return float(self._polygon.boundingRect().bottom()) if not self._polygon.isEmpty() else 0.0

    @property
    def z_index(self) -> int:
        """Z-sorting tier for elements."""
        return 20

    def draw_game_pane(self, *, painter: QPainter) -> None:
        """Hotspots are strictly invisible on GamePane (F-DSN-CANVAS-008-C-008)."""

    def draw_guide_pane(self, *, painter: QPainter) -> None:
        """Renders color-coded dashed polygon and walk-to target pin (F-DSN-CANVAS-009-C-005, C-012)."""
        if not self._visible or self._polygon.isEmpty():
            return

        # Differentiate exits (purple/magenta) from regular interactable hotspots (amber/orange)
        if self._is_exit:
            stroke_color = QColor(220, 80, 220, 230)
            fill_color = QColor(220, 80, 220, 35)
        else:
            stroke_color = QColor(255, 170, 0, 230)
            fill_color = QColor(255, 170, 0, 35)

        pen = QPen(stroke_color, 1.5, Qt.PenStyle.DashLine)
        pen.setCosmetic(True)
        painter.setPen(pen)
        painter.setBrush(QBrush(fill_color))
        painter.drawPolygon(self._polygon)

        # Draw walk-to target crosshair and connecting line if defined (F-DSN-CANVAS-009-C-012)
        if self._walk_to is not None:
            poly_center = self._polygon.boundingRect().center()
            line_pen = QPen(stroke_color, 1.0, Qt.PenStyle.DotLine)
            line_pen.setCosmetic(True)
            painter.setPen(line_pen)
            painter.drawLine(poly_center, self._walk_to)

            pin_pen = QPen(stroke_color, 1.5, Qt.PenStyle.SolidLine)
            pin_pen.setCosmetic(True)
            painter.setPen(pin_pen)
            painter.setBrush(QBrush(stroke_color))
            painter.drawEllipse(self._walk_to, 3.5, 3.5)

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
