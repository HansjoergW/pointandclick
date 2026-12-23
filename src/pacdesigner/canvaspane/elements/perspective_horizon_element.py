"""PerspectiveHorizonElement rendering global scene y_near and y_far reference lines on GuidePane."""

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QPainter, QPen

from pacdesigner.canvaspane.events import CanvasMouseEvent


class PerspectiveHorizonElement:
    """Passive GuidePane element rendering horizontal dashed reference lines for scene perspective scaling."""

    def __init__(
        self,
        *,
        element_id: str = "scene_perspective_horizon",
        y_near: int,
        y_far: int,
        scene_width: float,
        scene_height: float,
        visible: bool = True,
    ) -> None:
        """Initialize PerspectiveHorizonElement.

        Args:
            element_id: Unique canvas element identifier.
            y_near: Scene-space Y coordinate of the near perspective plane (bottom-left origin).
            y_far: Scene-space Y coordinate of the far perspective plane (bottom-left origin).
            scene_width: Full scene width in virtual pixels (world_bounds or canvas width).
            scene_height: Scene height in virtual pixels for inverted-Y Qt coordinate projection.
            visible: Whether this reference guide is visible on GuidePane.
        """
        self._id: str = element_id
        self._y_near: int = y_near
        self._y_far: int = y_far
        self._scene_width: float = scene_width
        self._scene_height: float = scene_height
        self._guide_visible: bool = visible

    @property
    def id(self) -> str:
        """Unique entity identifier."""
        return self._id

    @property
    def y_near(self) -> int:
        """Scene-space Y coordinate of the near perspective plane."""
        return self._y_near

    @property
    def y_far(self) -> int:
        """Scene-space Y coordinate of the far perspective plane."""
        return self._y_far

    @property
    def canvas_y_near(self) -> float:
        """Qt top-left canvas Y coordinate of the near perspective horizon line."""
        return self._scene_height - float(self._y_near)

    @property
    def canvas_y_far(self) -> float:
        """Qt top-left canvas Y coordinate of the far perspective horizon line."""
        return self._scene_height - float(self._y_far)

    @property
    def is_visible_in_game_pane(self) -> bool:
        """Horizon reference lines never render on GamePane."""
        return False

    def set_visible_in_game_pane(self, *, visible: bool) -> None:
        """No-op: horizon reference lines are strictly GuidePane overlays."""
        _ = visible

    @property
    def is_visible_in_guide_pane(self) -> bool:
        """Whether horizon reference lines render when GuidePane is active."""
        return self._guide_visible

    def set_visible_in_guide_pane(self, *, visible: bool) -> None:
        """Set GuidePane visibility for horizon reference lines."""
        self._guide_visible = visible

    @property
    def is_editable(self) -> bool:
        """Horizon reference lines are non-interactive (editing is Inspector-driven)."""
        return False

    @property
    def ground_y(self) -> float:
        """Ground anchor Y coordinate for sorting."""
        return 0.0

    @property
    def z_index(self) -> int:
        """Secondary sorting tie-breaker."""
        return -50

    def draw_game_pane(self, *, painter: QPainter) -> None:
        """No-op: reference lines are omitted from GamePane."""
        _ = painter

    def draw_guide_pane(self, *, painter: QPainter) -> None:
        """Render non-interactive horizontal dashed reference lines at y_near and y_far with zero text labels."""
        if not self._guide_visible or self._scene_width <= 0.0:
            return

        painter.save()
        try:
            near_pen = QPen(QColor(0, 190, 220, 190), 1.5, Qt.PenStyle.DashLine)
            near_pen.setCosmetic(True)
            painter.setPen(near_pen)
            y_near_qt = self.canvas_y_near
            painter.drawLine(QPointF(0.0, y_near_qt), QPointF(self._scene_width, y_near_qt))

            far_pen = QPen(QColor(235, 160, 40, 190), 1.5, Qt.PenStyle.DashLine)
            far_pen.setCosmetic(True)
            painter.setPen(far_pen)
            y_far_qt = self.canvas_y_far
            painter.drawLine(QPointF(0.0, y_far_qt), QPointF(self._scene_width, y_far_qt))
        finally:
            painter.restore()

    def draw_edit_pane(self, *, painter: QPainter) -> None:
        """No-op: horizon reference lines have no interactive handles on EditorPane."""
        _ = painter

    def on_edit_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        """Return False unconditionally (non-interactive)."""
        _ = event
        return False

    def on_edit_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Return False unconditionally (non-interactive)."""
        _ = event
        return False

    def on_edit_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Return False unconditionally (non-interactive)."""
        _ = event
        return False

    def nudge(self, *, dx: float, dy: float) -> bool:
        """Return False unconditionally (non-interactive)."""
        _ = (dx, dy)
        return False
