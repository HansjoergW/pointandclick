"""Canvas element for static positional audio emitters on GuidePane and EditorPane."""

from __future__ import annotations

from typing import TYPE_CHECKING

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen

from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.manipulator import _get_coord
from pacdesigner.commands.static_audio_commands import UpdateStaticAudioEmitterCommand
from pacframework.core.navigation.pixel_geometry import PixelPoint

if TYPE_CHECKING:
    from pacdesigner.state.document_context import DocumentContext

_GUIDE_INNER_COLOR = QColor(45, 200, 190, 210)
_GUIDE_OUTER_COLOR = QColor(45, 200, 190, 150)
_EDIT_INNER_COLOR = QColor(255, 210, 60, 235)
_EDIT_OUTER_COLOR = QColor(255, 210, 60, 175)
_HANDLE_FILL_COLOR = QColor(255, 210, 60, 240)
_HANDLE_BORDER_COLOR = QColor(25, 25, 25, 255)
_BASE_HANDLE_RADIUS = 6.0
_BASE_HIT_RADIUS = 10.0


class StaticAudioEmitterElement:
    """Canvas element rendering static positional audio attenuation rings and drag handle."""

    def __init__(
        self,
        *,
        emitter_id: str,
        position: QPointF,
        min_distance: float,
        max_distance: float,
        visible: bool = True,
        context: DocumentContext | None = None,
        scene_height: float = 0.0,
    ) -> None:
        """Initialize StaticAudioEmitterElement.

        Args:
            emitter_id: Unique emitter identifier (without ``audio_emitter:`` prefix).
            position: Emitter center in Qt canvas coordinates.
            min_distance: Inner full-volume radius in virtual pixels.
            max_distance: Outer zero-volume falloff radius in virtual pixels.
            visible: Initial GuidePane visibility state.
            context: Optional DocumentContext for committing position edits.
            scene_height: Total scene height in virtual pixels for Y-axis inversion.
        """
        self._emitter_id: str = emitter_id
        self._id: str = f"audio_emitter:{emitter_id}"
        self._position: QPointF = QPointF(position)
        self._min_distance: float = max(0.0, float(min_distance))
        self._max_distance: float = max(1.0, self._min_distance, float(max_distance))
        self._visible_guide: bool = visible
        self._context: DocumentContext | None = context
        self._scene_height: float = scene_height
        self._zoom: float = 1.0
        self._is_dragging: bool = False
        self._drag_start: QPointF = QPointF()
        self._initial_pos: QPointF = QPointF()

    @property
    def id(self) -> str:
        """Return unique canvas element identifier."""
        return self._id

    @property
    def emitter_id(self) -> str:
        """Return bare static audio emitter identifier."""
        return self._emitter_id

    @property
    def position(self) -> QPointF:
        """Return current emitter center in Qt canvas coordinates."""
        return QPointF(self._position)

    @property
    def min_distance(self) -> float:
        """Return inner full-volume radius in virtual pixels."""
        return self._min_distance

    @property
    def max_distance(self) -> float:
        """Return outer zero-volume falloff radius in virtual pixels."""
        return self._max_distance

    @property
    def zoom(self) -> float:
        """Return active viewport zoom factor."""
        return self._zoom

    @property
    def is_visible_in_game_pane(self) -> bool:
        """Static audio emitters are never drawn on GamePane."""
        return False

    def set_visible_in_game_pane(self, *, visible: bool) -> None:
        """Ignore GamePane visibility changes (always non-rendering on GamePane)."""
        _ = visible

    @property
    def is_visible_in_guide_pane(self) -> bool:
        """Return whether GuidePane rings are enabled for this emitter."""
        return self._visible_guide

    def set_visible_in_guide_pane(self, *, visible: bool) -> None:
        """Set GuidePane visibility state."""
        self._visible_guide = visible

    @property
    def is_editable(self) -> bool:
        """Static audio emitters support interactive position editing on EditorPane."""
        return True

    @property
    def ground_y(self) -> float:
        """Return ground anchor Y coordinate."""
        return 0.0

    @property
    def z_index(self) -> int:
        """Return secondary sorting tie-breaker."""
        return 0

    def set_zoom(self, *, zoom: float) -> None:
        """Update active viewport zoom for zoom-invariant handle rendering and hit testing."""
        self._zoom = max(float(zoom), 0.05)

    def get_bounding_rect(self) -> QRectF:
        """Return bounding rectangle covering the outer attenuation ring."""
        r = max(self._max_distance, _BASE_HIT_RADIUS)
        return QRectF(
            self._position.x() - r,
            self._position.y() - r,
            r * 2.0,
            r * 2.0,
        )

    def draw_game_pane(self, *, painter: QPainter) -> None:
        """No-op renderer for GamePane because static audio emitters are guide and editor overlays only."""
        _ = painter

    def draw_guide_pane(self, *, painter: QPainter) -> None:
        """Render non-interactive center anchor and concentric attenuation rings on GuidePane."""
        if not self._visible_guide:
            return
        painter.save()
        self._draw_attenuation_rings(
            painter=painter,
            inner_color=_GUIDE_INNER_COLOR,
            outer_color=_GUIDE_OUTER_COLOR,
        )
        self._draw_guide_anchor(painter=painter)
        painter.restore()

    def draw_edit_pane(self, *, painter: QPainter) -> None:
        """Render concentric preview circles and zoom-invariant draggable handle on EditorPane."""
        painter.save()
        self._draw_attenuation_rings(
            painter=painter,
            inner_color=_EDIT_INNER_COLOR,
            outer_color=_EDIT_OUTER_COLOR,
        )
        self._draw_edit_handle(painter=painter)
        painter.restore()

    def _draw_attenuation_rings(
        self,
        *,
        painter: QPainter,
        inner_color: QColor,
        outer_color: QColor,
    ) -> None:
        """Draw concentric min_distance (solid) and max_distance (dashed) circles."""
        inv_zoom = 1.0 / self._zoom
        painter.setBrush(Qt.BrushStyle.NoBrush)

        if self._min_distance > 0.0:
            inner_pen = QPen(inner_color, 1.5 * inv_zoom, Qt.PenStyle.SolidLine)
            painter.setPen(inner_pen)
            painter.drawEllipse(self._position, self._min_distance, self._min_distance)

        outer_pen = QPen(outer_color, 1.5 * inv_zoom, Qt.PenStyle.DashLine)
        painter.setPen(outer_pen)
        painter.drawEllipse(self._position, self._max_distance, self._max_distance)

    def _draw_guide_anchor(self, *, painter: QPainter) -> None:
        """Draw passive center crosshair and emitter ID label on GuidePane."""
        inv_zoom = 1.0 / self._zoom
        arm = 5.0 * inv_zoom
        pen = QPen(_GUIDE_INNER_COLOR, 1.5 * inv_zoom, Qt.PenStyle.SolidLine)
        painter.setPen(pen)
        cx, cy = self._position.x(), self._position.y()
        painter.drawLine(QPointF(cx - arm, cy), QPointF(cx + arm, cy))
        painter.drawLine(QPointF(cx, cy - arm), QPointF(cx, cy + arm))

        font = QFont()
        font.setPointSizeF(max(6.0, 9.0 * inv_zoom))
        painter.setFont(font)
        painter.drawText(QPointF(cx + 8.0 * inv_zoom, cy - 6.0 * inv_zoom), self._emitter_id)

    def _draw_edit_handle(self, *, painter: QPainter) -> None:
        """Draw zoom-invariant draggable position handle at emitter center."""
        inv_zoom = 1.0 / self._zoom
        handle_radius = _BASE_HANDLE_RADIUS * inv_zoom
        pen = QPen(_HANDLE_BORDER_COLOR, 1.5 * inv_zoom, Qt.PenStyle.SolidLine)
        painter.setPen(pen)
        painter.setBrush(QBrush(_HANDLE_FILL_COLOR))
        painter.drawEllipse(self._position, handle_radius, handle_radius)

    def on_edit_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        """Start dragging if left mouse press hits the zoom-invariant center handle."""
        if event.button != Qt.MouseButton.LeftButton:
            return False
        sx, sy = _get_coord(pos=event.scene_pos)
        hit_radius = _BASE_HIT_RADIUS / self._zoom
        dx = sx - self._position.x()
        dy = sy - self._position.y()
        if (dx * dx + dy * dy) <= (hit_radius * hit_radius):
            self._is_dragging = True
            self._drag_start = QPointF(sx, sy)
            self._initial_pos = QPointF(self._position)
            return True
        return False

    def on_edit_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Update live drag position in integer virtual-pixel increments."""
        if not self._is_dragging:
            return False
        sx, sy = _get_coord(pos=event.scene_pos)
        new_x = round(self._initial_pos.x() + (sx - self._drag_start.x()))
        new_y = round(self._initial_pos.y() + (sy - self._drag_start.y()))
        self._position = QPointF(float(new_x), float(new_y))
        return True

    def on_edit_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Commit translated emitter position via atomic UpdateStaticAudioEmitterCommand."""
        _ = event
        if not self._is_dragging:
            return False
        self._is_dragging = False
        self._commit_position(canvas_x=round(self._position.x()), canvas_y=round(self._position.y()))
        return True

    def nudge(self, *, dx: float, dy: float) -> bool:
        """Translate emitter position by delta (dx, dy) via atomic UpdateStaticAudioEmitterCommand."""
        if self._context is None:
            return False
        new_canvas_x = round(self._position.x() + dx)
        new_canvas_y = round(self._position.y() + dy)
        self._position = QPointF(float(new_canvas_x), float(new_canvas_y))
        return self._commit_position(canvas_x=new_canvas_x, canvas_y=new_canvas_y)

    def _commit_position(self, *, canvas_x: int, canvas_y: int) -> bool:
        """Push UpdateStaticAudioEmitterCommand if game-space PixelPoint changed."""
        if self._context is None:
            return False
        current = self._context.get_static_audio_emitter(emitter_id=self._emitter_id)
        if current is None:
            return False
        new_point = PixelPoint(x=canvas_x, y=round(self._scene_height - canvas_y))
        if current.position == new_point:
            return True
        updated = current.model_copy(update={"position": new_point})
        cmd = UpdateStaticAudioEmitterCommand(
            context=self._context,
            old_emitter=current,
            new_emitter=updated,
            text=f"Move Audio Emitter '{self._emitter_id}'",
        )
        self._context.push_command(command=cmd)
        return True
