"""Drawable canvas element combining visual drawing strategy and movement gizmo."""

from collections.abc import Callable

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter

from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.protocols import Drawing, MovementGizmo
from pacframework.core.scene.drawings import PerspectiveScalingModel


def calculate_perspective_scale(
    *, ground_y: float, base_scale: float, perspective: PerspectiveScalingModel | None
) -> float:
    """Calculates effective scale factor with runtime framework parity.

    Args:
        ground_y: The entity's ground anchor Y coordinate.
        base_scale: Base scaling multiplier.
        perspective: Optional perspective scaling configuration.

    Returns:
        Effective scale multiplier.
    """
    if perspective is None:
        return base_scale

    if perspective.y_far == perspective.y_near:
        return base_scale * perspective.scale_near

    y_min = min(perspective.y_near, perspective.y_far)
    y_max = max(perspective.y_near, perspective.y_far)
    clamped_y = max(y_min, min(y_max, ground_y))

    t = (clamped_y - perspective.y_near) / (perspective.y_far - perspective.y_near)
    factor = perspective.scale_near + t * (perspective.scale_far - perspective.scale_near)
    return base_scale * factor


class DrawableElement:
    """Canvas element presenting a scenery drawing or character sprite."""

    def __init__(
        self,
        *,
        element_id: str,
        drawing: Drawing,
        movement: MovementGizmo | None = None,
        ground_y: float = 0.0,
        z_index: int = 0,
        pivot: QPointF | None = None,
        drawbox_rect: QRectF | None = None,
        base_scale: float = 1.0,
        perspective_scaling: PerspectiveScalingModel | None = None,
        scene_ground_y: float | None = None,
        visible: bool = True,
        on_selected: Callable[[str], None] | None = None,
    ) -> None:
        """Initialize DrawableElement.

        Args:
            element_id: Unique entity identifier.
            drawing: Visual Drawing strategy.
            movement: Optional MovementGizmo strategy.
            ground_y: Ground level Y coordinate for depth sorting.
            z_index: Secondary sorting tie-breaker.
            pivot: Anchor point in scene coordinates.
            drawbox_rect: Optional pre-calculated drawbox bounds in canvas coordinates.
            base_scale: Base scale multiplier.
            perspective_scaling: Optional perspective scaling model.
            scene_ground_y: Optional un-inverted game coordinate Y for perspective scaling.
            visible: Whether the element is visible.
            on_selected: Optional callback on element selection.
        """
        self._id: str = element_id
        self._drawing: Drawing = drawing
        self._movement: MovementGizmo | None = movement
        self._ground_y: float = float(ground_y)
        self._z_index: int = z_index
        self._pivot: QPointF = pivot if pivot is not None else QPointF(0.0, float(ground_y))
        self._drawbox_rect: QRectF | None = drawbox_rect
        self._base_scale: float = max(0.01, float(base_scale))
        self._perspective_scaling: PerspectiveScalingModel | None = perspective_scaling
        self._scene_ground_y: float = float(scene_ground_y) if scene_ground_y is not None else float(ground_y)
        self._visible: bool = visible
        self._on_selected: Callable[[str], None] | None = on_selected

    @property
    def id(self) -> str:
        """Unique entity identifier."""
        return self._id

    @property
    def is_visible_in_game_pane(self) -> bool:
        """Whether this element is drawn on the GamePane."""
        return self._visible

    def set_visible_in_game_pane(self, *, visible: bool) -> None:
        """Sets visibility in GamePane."""
        self._visible = visible

    @property
    def is_visible_in_guide_pane(self) -> bool:
        """Whether this element contributes reference guides when GuidePane is active."""
        return self._movement is not None

    @property
    def is_editable(self) -> bool:
        """Whether this element can receive interactive editing handles when selected."""
        return True

    @property
    def ground_y(self) -> float:
        """Ground Y coordinate used for depth sorting."""
        return self._ground_y

    def set_ground_y(self, *, ground_y: float) -> None:
        """Sets ground Y coordinate."""
        self._ground_y = float(ground_y)

    @property
    def z_index(self) -> int:
        """Secondary sorting tie-breaker."""
        return self._z_index

    @property
    def pivot(self) -> QPointF:
        """Scene ground pivot coordinate."""
        return self._pivot

    def set_pivot(self, *, pivot: QPointF) -> None:
        """Sets scene ground pivot coordinate."""
        self._pivot = pivot

    @property
    def drawing(self) -> Drawing:
        """Attached visual Drawing strategy."""
        return self._drawing

    @property
    def movement(self) -> MovementGizmo | None:
        """Attached MovementGizmo strategy, if any."""
        return self._movement

    @property
    def drawbox_rect(self) -> QRectF | None:
        """Optional pre-calculated drawbox bounds in canvas coordinates."""
        return self._drawbox_rect

    @property
    def base_scale(self) -> float:
        """Base scale multiplier."""
        return self._base_scale

    @property
    def scene_ground_y(self) -> float:
        """Game scene ground Y coordinate (un-inverted) used for perspective scaling."""
        return self._scene_ground_y

    def set_scene_ground_y(self, *, scene_ground_y: float) -> None:
        """Sets game scene ground Y coordinate."""
        self._scene_ground_y = float(scene_ground_y)

    @property
    def effective_scale(self) -> float:
        """Effective scale multiplier combining base scale and perspective scaling."""
        return calculate_perspective_scale(
            ground_y=self._scene_ground_y,
            base_scale=self._base_scale,
            perspective=self._perspective_scaling,
        )

    def draw_game_pane(self, *, painter: QPainter) -> None:
        """Renders the entity sprite with drop shadow, scaling, and altitude offset."""
        if not self._visible:
            return

        pix = self._drawing.get_pixmap()
        if pix is None or pix.isNull():
            return

        scale = self.effective_scale
        scaled_w = float(pix.width()) * scale
        scaled_h = float(pix.height()) * scale

        # Ground anchor X is centered at pivot.x; Y is at pivot.y
        # Inverted Qt coordinate space: top-left X = pivot.x - scaled_w / 2
        # Ground level is pivot.y. With altitude offset render_y_offset:
        # Inverted Qt: higher in world = smaller Y in Qt canvas -> y - render_y_offset
        dest_x = self._pivot.x() - (scaled_w / 2.0)
        dest_y = self._pivot.y() - scaled_h - (self._drawing.render_y_offset * scale)

        # 1. Render drop shadow at ground anchor if enabled
        if self._drawing.draw_shadow:
            painter.save()
            shadow_w = max(6.0, scaled_w * 0.6)
            shadow_h = max(3.0, shadow_w * 0.3)
            shadow_rect = QRectF(
                self._pivot.x() - shadow_w / 2.0,
                self._pivot.y() - shadow_h / 2.0,
                shadow_w,
                shadow_h,
            )
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(QColor(0, 0, 0, 90)))
            painter.drawEllipse(shadow_rect)
            painter.restore()

        # 2. Render pixmap (fitting drawbox if defined, or scaling around pivot)
        if self._drawbox_rect is not None:
            painter.drawPixmap(self._drawbox_rect, pix, QRectF(pix.rect()))
        else:
            target_rect = QRectF(dest_x, dest_y, scaled_w, scaled_h)
            painter.drawPixmap(target_rect, pix, QRectF(pix.rect()))

    def draw_guide_pane(self, *, painter: QPainter) -> None:
        """Renders passive movement trajectory reference guides if gizmo exists."""
        if self._movement is not None:
            self._movement.draw_guide(painter=painter)

    def draw_edit_pane(self, *, painter: QPainter) -> None:
        """Renders interactive movement gizmo handles if gizmo exists."""
        if self._movement is not None:
            self._movement.draw_edit_handles(painter=painter)

    def on_edit_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        """Delegates mouse press to movement gizmo if present."""
        if self._movement is not None:
            return self._movement.on_mouse_press(event=event)
        return False

    def on_edit_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Delegates mouse drag to movement gizmo if present."""
        if self._movement is not None:
            return self._movement.on_mouse_move(event=event)
        return False

    def on_edit_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Delegates mouse release to movement gizmo if present."""
        if self._movement is not None:
            return self._movement.on_mouse_release(event=event)
        return False
