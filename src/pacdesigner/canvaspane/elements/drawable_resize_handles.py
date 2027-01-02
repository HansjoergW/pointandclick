"""Zoom-invariant 5-handle (NW, N, NE, W, E) interactive resize controller for DrawableElement."""

from __future__ import annotations

from typing import Literal, Protocol

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen

from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacframework.core.navigation.geometry import Point

HandleId = Literal["nw", "n", "ne", "w", "e"]


class ResizePreviewCallback(Protocol):
    """Keyword-only callback invoked during live resize drag preview."""

    def __call__(self, *, new_width: int, new_height: int) -> None:
        """Apply live preview dimensions."""
        ...


class ResizeCommitCallback(Protocol):
    """Keyword-only callback invoked on mouse release to commit resize atomically."""

    def __call__(
        self,
        *,
        old_width: int | None,
        old_height: int | None,
        new_width: int,
        new_height: int,
    ) -> None:
        """Commit resized dimensions."""
        ...


HANDLE_IDS: tuple[HandleId, ...] = ("nw", "n", "ne", "w", "e")

_HANDLE_CURSORS: dict[HandleId, Qt.CursorShape] = {
    "nw": Qt.CursorShape.SizeFDiagCursor,
    "ne": Qt.CursorShape.SizeBDiagCursor,
    "n": Qt.CursorShape.SizeVerCursor,
    "w": Qt.CursorShape.SizeHorCursor,
    "e": Qt.CursorShape.SizeHorCursor,
}


def _extract_scene_coord(*, pos: QPointF | Point | tuple[float, float]) -> tuple[float, float]:
    """Extract (x, y) floats from a QPointF, Point, or numeric tuple."""
    if isinstance(pos, QPointF):
        return (float(pos.x()), float(pos.y()))
    if isinstance(pos, Point):
        return (float(pos.x), float(pos.y))
    return (float(pos[0]), float(pos[1]))


class DrawableResizeHandles:
    """Manages 5 zoom-invariant resize handles (NW, N, NE, W, E) on EditorPane.

    Bottom handles are intentionally omitted so they never collide with the bottom-center
    ground anchor crosshair. Dragging any handle preserves the bottom-center anchor:
    horizontal drags expand/shrink symmetrically left/right, and vertical drags expand/shrink
    upward above the fixed ground baseline.
    """

    def __init__(
        self,
        *,
        on_preview: ResizePreviewCallback,
        on_commit: ResizeCommitCallback,
        lock_aspect_ratio: bool = True,
    ) -> None:
        """Initialize DrawableResizeHandles.

        Args:
            on_preview: Callback invoked with keyword-only ``(new_width, new_height)`` during live drag preview.
            on_commit: Callback invoked on release with ``(old_width, old_height, new_width, new_height)``.
            lock_aspect_ratio: Whether corner (NW/NE) drags preserve aspect ratio by default.
        """
        self._on_preview: ResizePreviewCallback = on_preview
        self._on_commit: ResizeCommitCallback = on_commit
        self._lock_aspect_ratio: bool = bool(lock_aspect_ratio)
        self._zoom: float = 1.0

        self._active_handle: HandleId | None = None
        self._drag_start_pos: QPointF = QPointF()
        self._orig_model_width: int | None = None
        self._orig_model_height: int | None = None
        self._start_base_width: float = 1.0
        self._start_base_height: float = 1.0
        self._perspective_factor: float = 1.0
        self._preview_width: int = 1
        self._preview_height: int = 1

    @property
    def active_handle(self) -> HandleId | None:
        """Currently dragged resize handle ID, or None when idle."""
        return self._active_handle

    @property
    def is_dragging(self) -> bool:
        """Whether a resize drag is currently in progress."""
        return self._active_handle is not None

    @property
    def lock_aspect_ratio(self) -> bool:
        """Whether corner drags preserve aspect ratio."""
        return self._lock_aspect_ratio

    def set_lock_aspect_ratio(self, *, locked: bool) -> None:
        """Enable or disable corner aspect-ratio locking."""
        self._lock_aspect_ratio = bool(locked)

    def set_zoom(self, *, zoom: float) -> None:
        """Update active viewport zoom factor for zoom-invariant rendering and hit-testing."""
        self._zoom = max(0.01, float(zoom))

    @staticmethod
    def get_handle_positions(*, rect: QRectF) -> dict[HandleId, QPointF]:
        """Return canvas positions of the 5 resize handles for ``rect``."""
        cx = rect.left() + (rect.width() / 2.0)
        cy = rect.top() + (rect.height() / 2.0)
        return {
            "nw": QPointF(rect.left(), rect.top()),
            "n": QPointF(cx, rect.top()),
            "ne": QPointF(rect.right(), rect.top()),
            "w": QPointF(rect.left(), cy),
            "e": QPointF(rect.right(), cy),
        }

    @staticmethod
    def get_cursor_for_handle(*, handle_id: HandleId) -> Qt.CursorShape:
        """Return the directional Qt cursor shape for ``handle_id``."""
        return _HANDLE_CURSORS[handle_id]

    def hit_test(self, *, scene_pos: QPointF | Point | tuple[float, float], rect: QRectF | None) -> HandleId | None:
        """Return the HandleId under ``scene_pos`` within zoom-invariant hit radius, or None."""
        if rect is None or rect.isEmpty():
            return None
        sx, sy = _extract_scene_coord(pos=scene_pos)
        hit_r = 8.0 / self._zoom
        hit_r_sq = hit_r * hit_r
        positions = self.get_handle_positions(rect=rect)
        for handle_id in HANDLE_IDS:
            pt = positions[handle_id]
            dx = sx - pt.x()
            dy = sy - pt.y()
            if (dx * dx + dy * dy) <= hit_r_sq:
                return handle_id
        return None

    def draw(self, *, painter: QPainter, rect: QRectF | None) -> None:
        """Render the bounding outline and 5 zoom-invariant square resize handles on EditorPane."""
        if rect is None or rect.isEmpty():
            return

        outline_pen = QPen(QColor(0, 220, 255, 200), 1.0, Qt.PenStyle.DashLine)
        outline_pen.setCosmetic(True)
        painter.setPen(outline_pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(rect)

        half = 4.5 / self._zoom
        positions = self.get_handle_positions(rect=rect)
        for handle_id in HANDLE_IDS:
            pt = positions[handle_id]
            is_active = handle_id == self._active_handle
            color = QColor(255, 215, 0) if is_active else QColor(0, 220, 255)
            pen = QPen(color, 1.5)
            pen.setCosmetic(True)
            painter.setPen(pen)
            painter.setBrush(QColor(20, 24, 32, 220) if not is_active else QColor(255, 215, 0, 200))
            painter.drawRect(QRectF(pt.x() - half, pt.y() - half, half * 2.0, half * 2.0))

    def on_mouse_press(
        self,
        *,
        event: CanvasMouseEvent,
        rect: QRectF | None,
        model_width: int | None,
        model_height: int | None,
        native_width: float,
        native_height: float,
        perspective_factor: float,
    ) -> bool:
        """Start a resize drag if left-clicking a handle."""
        if event.button != Qt.MouseButton.LeftButton:
            return False
        hit = self.hit_test(scene_pos=event.scene_pos, rect=rect)
        if hit is None:
            return False

        sx, sy = _extract_scene_coord(pos=event.scene_pos)
        self._active_handle = hit
        self._drag_start_pos = QPointF(sx, sy)
        self._orig_model_width = model_width
        self._orig_model_height = model_height
        self._start_base_width = float(model_width) if model_width is not None else max(1.0, float(native_width))
        self._start_base_height = float(model_height) if model_height is not None else max(1.0, float(native_height))
        self._perspective_factor = max(0.01, float(perspective_factor))
        self._preview_width = max(1, round(self._start_base_width))
        self._preview_height = max(1, round(self._start_base_height))
        return True

    def compute_resized_dimensions(
        self,
        *,
        handle_id: HandleId,
        dx: float,
        dy: float,
        start_base_width: float,
        start_base_height: float,
        perspective_factor: float,
        lock_aspect_ratio: bool,
    ) -> tuple[int, int]:
        """Compute exact integer base (width, height) from canvas drag deltas ``(dx, dy)``.

        Args:
            handle_id: Active resize handle (``nw``, ``n``, ``ne``, ``w``, ``e``).
            dx: Horizontal drag delta in Qt canvas pixels (positive = right).
            dy: Vertical drag delta in Qt canvas pixels (negative = upward).
            start_base_width: Pre-drag unscaled base width in virtual pixels.
            start_base_height: Pre-drag unscaled base height in virtual pixels.
            perspective_factor: Active perspective scale multiplier at the ground anchor.
            lock_aspect_ratio: Whether corner handles preserve aspect ratio.

        Returns:
            Tuple of integer ``(new_width, new_height)`` clamped to ``>= 1``.
        """
        p = max(0.01, float(perspective_factor))
        visual_dw = 0.0
        visual_dh = 0.0

        if handle_id in ("e", "ne"):
            visual_dw = 2.0 * float(dx)
        elif handle_id in ("w", "nw"):
            visual_dw = -2.0 * float(dx)

        if handle_id in ("n", "nw", "ne"):
            visual_dh = -float(dy)

        base_dw = visual_dw / p
        base_dh = visual_dh / p

        if handle_id == "n":
            return (max(1, round(start_base_width)), max(1, round(start_base_height + base_dh)))
        if handle_id in ("w", "e"):
            return (max(1, round(start_base_width + base_dw)), max(1, round(start_base_height)))

        # Corner handles: nw / ne
        if lock_aspect_ratio and start_base_width > 0 and start_base_height > 0:
            cand_w = max(1.0, start_base_width + base_dw)
            cand_h = max(1.0, start_base_height + base_dh)
            ratio_w = cand_w / start_base_width
            ratio_h = cand_h / start_base_height
            ratio = ratio_w if abs(ratio_w - 1.0) >= abs(ratio_h - 1.0) else ratio_h
            return (max(1, round(start_base_width * ratio)), max(1, round(start_base_height * ratio)))

        return (max(1, round(start_base_width + base_dw)), max(1, round(start_base_height + base_dh)))

    def on_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Update live preview dimensions during an active resize drag."""
        if self._active_handle is None:
            return False

        sx, sy = _extract_scene_coord(pos=event.scene_pos)
        dx = sx - self._drag_start_pos.x()
        dy = sy - self._drag_start_pos.y()

        shift_held = bool(event.modifiers & Qt.KeyboardModifier.ShiftModifier)
        effective_lock = not self._lock_aspect_ratio if shift_held else self._lock_aspect_ratio

        new_w, new_h = self.compute_resized_dimensions(
            handle_id=self._active_handle,
            dx=dx,
            dy=dy,
            start_base_width=self._start_base_width,
            start_base_height=self._start_base_height,
            perspective_factor=self._perspective_factor,
            lock_aspect_ratio=effective_lock,
        )
        self._preview_width = new_w
        self._preview_height = new_h
        self._on_preview(new_width=new_w, new_height=new_h)
        return True

    def on_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Finalize resize drag and commit a single atomic size command when changed."""
        if self._active_handle is None:
            return False

        self._active_handle = None
        if self._preview_width != self._orig_model_width or self._preview_height != self._orig_model_height:
            self._on_commit(
                old_width=self._orig_model_width,
                old_height=self._orig_model_height,
                new_width=self._preview_width,
                new_height=self._preview_height,
            )
        return True
