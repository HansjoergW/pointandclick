"""Navigation point canvas element rendering scene entrances and player spawn pins on GuidePane."""

from collections.abc import Callable

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPen

from pacdesigner.canvaspane.events import CanvasMouseEvent


class NavigationPointElement:
    """Canvas element representing a player spawn point or scene entrance."""

    def __init__(
        self,
        *,
        element_id: str,
        position: QPointF,
        name: str = "",
        direction: str = "down",
        is_spawn: bool = False,
        visible: bool = True,
        on_selected: Callable[[str], None] | None = None,
    ) -> None:
        """Initialize NavigationPointElement.

        Args:
            element_id: Unique identifier for the navigation point entity.
            position: Qt canvas coordinates.
            name: Human-readable display label.
            direction: Character facing direction on entrance ('up', 'down', 'left', 'right').
            is_spawn: Whether this is the default scene start spawn point.
            visible: Whether the navigation pin is visible in GuidePane.
            on_selected: Optional callback triggered on selection.
        """
        self._id: str = element_id
        self._position: QPointF = position
        self._name: str = name
        self._direction: str = direction
        self._is_spawn: bool = is_spawn
        self._visible: bool = visible
        self._on_selected: Callable[[str], None] | None = on_selected

    @property
    def id(self) -> str:
        """Unique entity identifier."""
        return self._id

    @property
    def position(self) -> QPointF:
        """Qt canvas coordinate position."""
        return self._position

    @property
    def is_spawn(self) -> bool:
        """Whether this navigation point is the default spawn point."""
        return self._is_spawn

    @property
    def direction(self) -> str:
        """Facing direction."""
        return self._direction

    @property
    def is_visible_in_game_pane(self) -> bool:
        """Navigation markers are strictly invisible in game preview."""
        return False

    @property
    def is_visible_in_guide_pane(self) -> bool:
        """Whether this navigation pin contributes to GuidePane."""
        return self._visible

    def set_visible_in_game_pane(self, *, visible: bool) -> None:
        """Sets visibility in GamePane (no-op for navigation point element)."""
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
        return self._position.y()

    @property
    def z_index(self) -> int:
        """Z-sorting tier for elements."""
        return 30

    def draw_game_pane(self, *, painter: QPainter) -> None:
        """Navigation pins are strictly invisible on GamePane (F-DSN-CANVAS-008-C-008)."""

    def draw_guide_pane(self, *, painter: QPainter) -> None:
        """Renders entrance direction pin or spawn crosshair on GuidePane (F-DSN-CANVAS-009-C-011)."""
        if not self._visible:
            return

        x = self._position.x()
        y = self._position.y()

        if self._is_spawn:
            # Player start crosshair pin (bright cyan)
            color = QColor(0, 220, 255, 230)
            pen = QPen(color, 1.5, Qt.PenStyle.SolidLine)
            pen.setCosmetic(True)
            painter.setPen(pen)
            painter.setBrush(QBrush(color))
            painter.drawEllipse(self._position, 4.0, 4.0)
            # Subtle crosshair stems
            painter.drawLine(QPointF(x - 8.0, y), QPointF(x + 8.0, y))
            painter.drawLine(QPointF(x, y - 8.0), QPointF(x, y + 8.0))
        else:
            # Entrance marker (amber pin with directional stem)
            color = QColor(255, 210, 60, 230)
            pen = QPen(color, 1.5, Qt.PenStyle.SolidLine)
            pen.setCosmetic(True)
            painter.setPen(pen)
            painter.setBrush(QBrush(color))
            painter.drawEllipse(self._position, 3.5, 3.5)

            # Directional indicator
            dx, dy = 0.0, 0.0
            if self._direction == "up":
                dy = -10.0
            elif self._direction == "down":
                dy = 10.0
            elif self._direction == "left":
                dx = -10.0
            elif self._direction == "right":
                dx = 10.0
            if dx != 0.0 or dy != 0.0:
                dir_pen = QPen(color, 2.0, Qt.PenStyle.SolidLine)
                dir_pen.setCosmetic(True)
                painter.setPen(dir_pen)
                painter.drawLine(self._position, QPointF(x + dx, y + dy))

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

    def nudge(self, *, dx: float, dy: float) -> bool:
        """Nudges navigation point."""
        return False
