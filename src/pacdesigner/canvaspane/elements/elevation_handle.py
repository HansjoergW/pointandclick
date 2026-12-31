"""Shared vertically constrained elevation handle helper for EditorPane and GuidePane."""

from typing import Protocol

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPen

from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.manipulator import _get_coord

ELEVATION_HANDLE_INDEX: int = -1


class ElevationCommitCallback(Protocol):
    """Keyword-only callback protocol for committing elevation edits."""

    def __call__(self, *, old_elevation: int, new_elevation: int) -> None:
        """Commit an elevation change from old_elevation to new_elevation."""
        ...


class ElevationHandle:
    """Vertically constrained, zoom-invariant handle for editing entity elevation above ground.

    Active and visible strictly when ``round(elevation) != 0`` (F-DSN-CANVAS-011-C-011).
    Supports vertical mouse dragging, 1px / Shift+5px vertical arrow nudging, and selection
    preservation across projection rebuilds (P-CDE-QT6-016).
    """

    def __init__(
        self,
        *,
        elevation: float = 0.0,
        on_commit: ElevationCommitCallback | None = None,
    ) -> None:
        """Initialize ElevationHandle.

        Args:
            elevation: Initial elevation in virtual pixels above the ground plane.
            on_commit: Callback invoked as ``on_commit(old_elevation=..., new_elevation=...)`` on drag release or nudge.
        """
        self._elevation: float = float(elevation)
        self._on_commit: ElevationCommitCallback | None = on_commit
        self._selected: bool = False
        self._is_dragging: bool = False
        self._drag_start_y: float = 0.0
        self._initial_elevation: float = float(elevation)
        self._zoom: float = 1.0

    @property
    def is_active(self) -> bool:
        """Return True strictly when elevation is non-zero."""
        return round(self._elevation) != 0

    @property
    def elevation(self) -> float:
        """Current elevation value in virtual pixels."""
        return self._elevation

    def set_elevation(self, *, elevation: float) -> None:
        """Update stored elevation value."""
        self._elevation = float(elevation)

    @property
    def is_selected(self) -> bool:
        """Whether the elevation handle is currently selected."""
        return self._selected

    def set_selected(self, *, selected: bool) -> None:
        """Set selection state of the elevation handle."""
        self._selected = bool(selected) if self.is_active else False

    @property
    def is_dragging(self) -> bool:
        """Whether the elevation handle is actively being dragged."""
        return self._is_dragging

    def set_zoom(self, *, zoom: float) -> None:
        """Update active viewport zoom for zoom-invariant handle sizing and hit-testing."""
        self._zoom = max(0.01, float(zoom))

    def handle_pos(self, *, anchor: QPointF) -> QPointF:
        """Compute top-left canvas position of the elevation handle above the ground anchor."""
        return QPointF(anchor.x(), anchor.y() - self._elevation)

    def draw_guide(self, *, painter: QPainter, anchor: QPointF) -> None:
        """Render vertical elevation stem and elevated marker on GuidePane when elevation != 0."""
        if not self.is_active:
            return

        elev_pt = self.handle_pos(anchor=anchor)
        stem_pen = QPen(QColor(160, 180, 240, 180), 1.0, Qt.PenStyle.DotLine)
        stem_pen.setCosmetic(True)
        painter.setPen(stem_pen)
        painter.drawLine(anchor, elev_pt)

        marker_pen = QPen(QColor(100, 255, 100, 220), 1.5, Qt.PenStyle.SolidLine)
        marker_pen.setCosmetic(True)
        painter.setPen(marker_pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        r = 4.0
        painter.drawLine(QPointF(elev_pt.x() - r, elev_pt.y()), QPointF(elev_pt.x() + r, elev_pt.y()))
        painter.drawLine(QPointF(elev_pt.x(), elev_pt.y() - r), QPointF(elev_pt.x(), elev_pt.y() + r))

    def draw_edit_handle(self, *, painter: QPainter, anchor: QPointF) -> None:
        """Render vertical stem and zoom-invariant draggable elevation handle on EditorPane."""
        if not self.is_active:
            return

        elev_pt = self.handle_pos(anchor=anchor)
        stem_pen = QPen(QColor(160, 180, 240, 200), 1.0, Qt.PenStyle.DotLine)
        stem_pen.setCosmetic(True)
        painter.setPen(stem_pen)
        painter.drawLine(anchor, elev_pt)

        border_pen = QPen(QColor(0, 0, 0, 200), 1.0)
        border_pen.setCosmetic(True)
        painter.setPen(border_pen)
        if self._selected:
            half = 4.5 / self._zoom
            painter.setBrush(QBrush(QColor(255, 255, 255)))
        else:
            half = 3.5 / self._zoom
            painter.setBrush(QBrush(QColor(100, 255, 100)))
        painter.drawRect(QRectF(elev_pt.x() - half, elev_pt.y() - half, half * 2.0, half * 2.0))

    def on_mouse_press(self, *, event: CanvasMouseEvent, anchor: QPointF) -> bool:
        """Hit-test elevation handle on left mouse press."""
        if not self.is_active or event.button != Qt.MouseButton.LeftButton:
            return False

        sx, sy = _get_coord(pos=event.scene_pos)
        elev_pt = self.handle_pos(anchor=anchor)
        tolerance = 8.0 / self._zoom
        if abs(sx - elev_pt.x()) <= tolerance and abs(sy - elev_pt.y()) <= tolerance:
            self._selected = True
            self._is_dragging = True
            self._drag_start_y = sy
            self._initial_elevation = self._elevation
            return True

        self._selected = False
        self._is_dragging = False
        return False

    def on_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Constrained vertical drag updating elevation in virtual pixels."""
        if not self._is_dragging:
            return False

        _, sy = _get_coord(pos=event.scene_pos)
        dy = sy - self._drag_start_y
        self._elevation = float(round(self._initial_elevation - dy))
        return True

    def on_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Finalize vertical drag and invoke commit callback if elevation changed."""
        del event
        if not self._is_dragging:
            return False

        self._is_dragging = False
        old_val = round(self._initial_elevation)
        new_val = round(self._elevation)
        if new_val != old_val and self._on_commit is not None:
            self._on_commit(old_elevation=old_val, new_elevation=new_val)
        return True

    def nudge(self, *, dy: float) -> bool:
        """Nudge elevation vertically (1px or Shift+5px) when selected, committing atomically."""
        if not self._selected or not self.is_active:
            return False

        game_dy = round(-dy)
        if game_dy == 0:
            return False

        old_val = round(self._elevation)
        new_val = old_val + game_dy
        self._elevation = float(new_val)
        if self._on_commit is not None:
            self._on_commit(old_elevation=old_val, new_elevation=new_val)
        return True
