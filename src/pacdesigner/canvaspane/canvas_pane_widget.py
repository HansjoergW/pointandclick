"""CanvasPaneWidget embedding CanvasPaneManager rendering and view navigation."""

from typing import override

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QKeyEvent, QMouseEvent, QPainter, QPaintEvent, QResizeEvent, QWheelEvent
from PySide6.QtWidgets import QScrollBar, QWidget

from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.pane_manager import CanvasPaneManager
from pacdesigner.canvaspane.panes.editor_pane import EditorPane
from pacdesigner.canvaspane.panes.game_pane import GamePane
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.geometry import Point


class CanvasPaneWidget(QWidget):
    """Interactive viewport widget displaying the autonomous 3-pane canvas architecture."""

    ZOOM_FACTOR: float = 1.15
    MIN_ZOOM: float = 0.2
    MAX_ZOOM: float = 10.0
    cursor_moved = Signal(float, float)
    cursor_left = Signal()

    def __init__(
        self,
        *,
        pane_manager: CanvasPaneManager,
        context: DocumentContext,
        parent: QWidget | None = None,
    ) -> None:
        """Initialize CanvasPaneWidget.

        Args:
            pane_manager: Coordinator managing active canvas panes.
            context: Document state manager.
            parent: Optional parent QWidget.
        """
        super().__init__(parent)
        self._pane_manager: CanvasPaneManager = pane_manager
        self._context: DocumentContext = context

        self._zoom: float = 1.0
        self._pan_offset: QPointF = QPointF(0.0, 0.0)
        self._is_panning: bool = False
        self._last_pan_pos: QPointF = QPointF()
        self._pin_game_pane: bool = True
        self._last_camera_offset: Point = Point(x=0.0, y=0.0)

        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        self._h_scrollbar: QScrollBar = QScrollBar(Qt.Orientation.Horizontal, self)
        self._v_scrollbar: QScrollBar = QScrollBar(Qt.Orientation.Vertical, self)
        self._h_scrollbar.valueChanged.connect(self._on_parallax_scroll_changed)
        self._v_scrollbar.valueChanged.connect(self._on_parallax_scroll_changed)
        self._update_parallax_scrollbars()

        # Repaint whenever document scene or tree selection updates
        self._context.scene_loaded.connect(self._on_scene_loaded)
        self._context.scene_loaded.connect(lambda: self._update_parallax_scrollbars())
        self._context.selection_changed.connect(lambda _: self.update())
        self._context.entity_visibility_changed.connect(lambda _id, _vis: self.update())
        self._context.layer_visibility_changed.connect(lambda _layer, _vis: self.update())
        self._context.item_visibility_changed.connect(lambda *_args: self.update())
        self._context.walkbox_changed.connect(lambda: self.update())
        self._context.hotspot_changed.connect(lambda _: self.update())
        self._context.drawing_changed.connect(lambda _: self.update())

    @property
    def pane_manager(self) -> CanvasPaneManager:
        """Return the managed CanvasPaneManager."""
        return self._pane_manager

    @property
    def current_zoom(self) -> float:
        """Return the current zoom level."""
        return self._zoom

    @property
    def pan_offset(self) -> QPointF:
        """Return the current pan offset (viewport pixels)."""
        return self._pan_offset

    @property
    def pin_game_pane(self) -> bool:
        """Whether GamePane remains stationary on screen during parallax scrollbar scrubbing."""
        return self._pin_game_pane

    @property
    def camera_offset(self) -> Point:
        """Return the current virtual GamePane parallax camera offset."""
        return self._last_camera_offset

    def set_pin_game_pane(self, *, pinned: bool) -> None:
        """Sets whether GamePane remains stationary during parallax scrollbar scrubbing.

        Args:
            pinned: True to keep GamePane stationary; False to pan GamePane across the scene.
        """
        self._pin_game_pane = pinned

    def set_viewport_state(
        self,
        *,
        zoom: float,
        pan_offset: QPointF,
        camera_offset: Point | None = None,
    ) -> None:
        """Set zoom factor, pan offset, and optional parallax camera offset directly.

        Args:
            zoom: Target zoom factor (clamped to ``[MIN_ZOOM, MAX_ZOOM]``).
            pan_offset: Target canvas pan offset in viewport pixels.
            camera_offset: Optional virtual GamePane camera offset to restore without shifting ``pan_offset``.
        """
        self._zoom = max(self.MIN_ZOOM, min(zoom, self.MAX_ZOOM))
        self._pan_offset = pan_offset
        if camera_offset is not None:
            self._apply_camera_offset(offset=camera_offset)
        self.update()

    def is_game_pane_in_view(self) -> bool:
        """Return True if the GamePane clipping viewport intersects the visible canvas area."""
        if self.width() <= 0 or self.height() <= 0:
            return True

        top_left = self._viewport_to_scene(pt=QPointF(0.0, 0.0))
        bottom_right = self._viewport_to_scene(pt=QPointF(float(self.width()), float(self.height())))

        game_pane = self._pane_manager.get_pane(name="game_pane")
        vp_w = (
            float(game_pane.viewport_width)
            if isinstance(game_pane, GamePane)
            else float(GamePane.DEFAULT_VIEWPORT_WIDTH)
        )
        vp_h = (
            float(game_pane.viewport_height)
            if isinstance(game_pane, GamePane)
            else float(GamePane.DEFAULT_VIEWPORT_HEIGHT)
        )
        return (
            top_left.x < self._last_camera_offset.x + vp_w
            and bottom_right.x > self._last_camera_offset.x
            and top_left.y < self._last_camera_offset.y + vp_h
            and bottom_right.y > self._last_camera_offset.y
        )

    def _apply_camera_offset(self, *, offset: Point) -> None:
        """Apply virtual camera offset to scrollbars and GamePane with signals blocked."""
        clamped_x = max(0, min(round(offset.x), self._h_scrollbar.maximum()))
        clamped_y = max(0, min(round(offset.y), self._v_scrollbar.maximum()))
        self._h_scrollbar.blockSignals(True)
        self._v_scrollbar.blockSignals(True)
        try:
            self._h_scrollbar.setValue(clamped_x)
            self._v_scrollbar.setValue(clamped_y)
        finally:
            self._h_scrollbar.blockSignals(False)
            self._v_scrollbar.blockSignals(False)
        self._last_camera_offset = Point(x=float(clamped_x), y=float(clamped_y))
        self._pane_manager.set_camera_offset(offset=self._last_camera_offset)

    def _reset_parallax_scrollbars(self) -> None:
        """Reset parallax scrollbars and virtual camera offset to (0, 0) without shifting pan_offset."""
        self._apply_camera_offset(offset=Point(x=0.0, y=0.0))

    def zoom_to_fit(self) -> None:
        """Fit scene dimensions within viewport."""
        w, h = self._context.target_dimensions
        if w <= 0 or h <= 0 or self.width() <= 0 or self.height() <= 0:
            return

        scale_x = self.width() / w
        scale_y = self.height() / h
        self._zoom = max(self.MIN_ZOOM, min(scale_x, scale_y, self.MAX_ZOOM))

        # Center scene inside viewport
        scene_w_scaled = w * self._zoom
        scene_h_scaled = h * self._zoom
        self._pan_offset = QPointF(
            (self.width() - scene_w_scaled) / 2.0,
            (self.height() - scene_h_scaled) / 2.0,
        )
        self.update()

    def _on_scene_loaded(self) -> None:
        """Handle scene loaded signal by resetting parallax scrollbars, centering, and repainting."""
        self._reset_parallax_scrollbars()
        self._update_parallax_scrollbars()
        self.zoom_to_fit()
        self.update()

    def _viewport_to_scene(self, *, pt: QPointF) -> Point:
        """Convert viewport pixel coordinates to unscaled canvas scene coordinates."""
        scene_x = (pt.x() - self._pan_offset.x()) / self._zoom
        scene_y = (pt.y() - self._pan_offset.y()) / self._zoom
        return Point(x=scene_x, y=scene_y)

    @override
    def paintEvent(self, event: QPaintEvent) -> None:
        """Render background canvas canvas and delegate to CanvasPaneManager."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)

        # Fill background neutral color
        painter.fillRect(self.rect(), QColor(30, 30, 30))

        target_w, target_h = self._context.target_dimensions

        painter.save()
        painter.translate(self._pan_offset)
        painter.scale(self._zoom, self._zoom)

        # Draw scene bounding boundary frame
        painter.fillRect(QRectF(0.0, 0.0, float(target_w), float(target_h)), QColor(20, 20, 20))

        # Propagate zoom to EditorPane for zoom-invariant handles
        editor_pane = self._pane_manager.get_pane(name="editor_pane")
        if isinstance(editor_pane, EditorPane):
            editor_pane.set_zoom(zoom=self._zoom)

        # Delegate rendering across all active panes bottom-up
        self._pane_manager.render(painter=painter)

        painter.restore()

    @override
    def wheelEvent(self, event: QWheelEvent) -> None:
        """Handle mouse wheel zooming centered on cursor."""
        angle_delta = event.angleDelta().y()
        if angle_delta == 0:
            return

        factor = self.ZOOM_FACTOR if angle_delta > 0 else 1.0 / self.ZOOM_FACTOR
        new_zoom = max(self.MIN_ZOOM, min(self._zoom * factor, self.MAX_ZOOM))

        if new_zoom != self._zoom:
            cursor_pos = event.position()
            # Preserve cursor anchor in scene space
            self._pan_offset = cursor_pos - (cursor_pos - self._pan_offset) * (new_zoom / self._zoom)
            self._zoom = new_zoom
            self.update()

        event.accept()

    @override
    def mousePressEvent(self, event: QMouseEvent) -> None:
        """Forward mouse press to pane manager or start viewport pan on middle/right button."""
        if event.button() in (Qt.MouseButton.MiddleButton, Qt.MouseButton.RightButton):
            self._is_panning = True
            self._last_pan_pos = event.position()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()
            return

        scene_pos = self._viewport_to_scene(pt=event.position())
        self._emit_cursor_coords(scene_pos=scene_pos)
        canvas_event = CanvasMouseEvent(
            scene_pos=scene_pos,
            button=event.button(),
            modifiers=event.modifiers(),
        )
        if self._pane_manager.dispatch_mouse_press(event=canvas_event):
            self.update()
            event.accept()
            return

        super().mousePressEvent(event)

    @override
    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        """Handle panning or dispatch mouse move to active panes."""
        if self._is_panning:
            delta = event.position() - self._last_pan_pos
            self._last_pan_pos = event.position()
            self._pan_offset += delta
            self.update()
            event.accept()
            return

        scene_pos = self._viewport_to_scene(pt=event.position())
        self._emit_cursor_coords(scene_pos=scene_pos)
        canvas_event = CanvasMouseEvent(
            scene_pos=scene_pos,
            button=event.button(),
            modifiers=event.modifiers(),
        )
        if self._pane_manager.dispatch_mouse_move(event=canvas_event):
            self.update()
            event.accept()
            return

        super().mouseMoveEvent(event)

    def _emit_cursor_coords(self, *, scene_pos: Point) -> None:
        """Emit bottom-left world coordinates when cursor is within world_bounds/GamePane."""
        target_w, target_h = self._context.target_dimensions
        bounds = self._context.scene.scenery.world_bounds
        world_w = bounds.width if bounds is not None else float(target_w)
        world_h = bounds.height if bounds is not None else float(target_h)
        world_x = scene_pos.x
        world_y = world_h - scene_pos.y
        if 0.0 <= world_x <= world_w and 0.0 <= world_y <= world_h:
            self.cursor_moved.emit(world_x, world_y)
        else:
            self.cursor_left.emit()

    @override
    def leaveEvent(self, event: object) -> None:
        """Clear cursor coordinates when pointer leaves the canvas widget."""
        self.cursor_left.emit()

    @override
    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        """Stop panning or dispatch mouse release to active panes."""
        if event.button() in (Qt.MouseButton.MiddleButton, Qt.MouseButton.RightButton) and self._is_panning:
            self._is_panning = False
            self.setCursor(Qt.CursorShape.ArrowCursor)
            event.accept()
            return

        scene_pos = self._viewport_to_scene(pt=event.position())
        self._emit_cursor_coords(scene_pos=scene_pos)
        canvas_event = CanvasMouseEvent(
            scene_pos=scene_pos,
            button=event.button(),
            modifiers=event.modifiers(),
        )
        if self._pane_manager.dispatch_mouse_release(event=canvas_event):
            self.update()
            event.accept()
            return

        super().mouseReleaseEvent(event)

    @override
    def keyPressEvent(self, event: QKeyEvent) -> None:
        """Handle arrow key nudging on active editor pane."""
        step = 5.0 if event.modifiers() & Qt.KeyboardModifier.ShiftModifier else 1.0
        dx = 0.0
        dy = 0.0

        key = event.key()
        if key == Qt.Key.Key_Left:
            dx = -step
        elif key == Qt.Key.Key_Right:
            dx = step
        elif key == Qt.Key.Key_Up:
            # Canvas Y is down, so Up is negative dy
            dy = -step
        elif key == Qt.Key.Key_Down:
            dy = step
        else:
            super().keyPressEvent(event)
            return

        editor_pane = self._pane_manager.get_pane(name="editor_pane")
        if isinstance(editor_pane, EditorPane) and editor_pane.nudge_selected(dx=dx, dy=dy):
            self.update()
            event.accept()
        else:
            super().keyPressEvent(event)

    def refresh_parallax_scrollbars(self) -> None:
        """Recalculates parallax scrollbar visibility and ranges for the current viewport size."""
        self._update_parallax_scrollbars()

    def _update_parallax_scrollbars(self) -> None:
        """Updates parallax scrollbar visibility and ranges from world_bounds vs viewport."""
        game_pane = self._pane_manager.get_pane(name="game_pane")
        vp_w = game_pane.viewport_width if isinstance(game_pane, GamePane) else GamePane.DEFAULT_VIEWPORT_WIDTH
        vp_h = game_pane.viewport_height if isinstance(game_pane, GamePane) else GamePane.DEFAULT_VIEWPORT_HEIGHT

        bounds = self._context.scene.scenery.world_bounds
        world_w = int(bounds.width) if bounds is not None else vp_w
        world_h = int(bounds.height) if bounds is not None else vp_h

        max_x = max(0, world_w - vp_w)
        max_y = max(0, world_h - vp_h)

        self._h_scrollbar.setVisible(max_x > 0)
        self._h_scrollbar.setRange(0, max_x)
        self._h_scrollbar.setPageStep(vp_w)

        self._v_scrollbar.setVisible(max_y > 0)
        self._v_scrollbar.setRange(0, max_y)
        self._v_scrollbar.setPageStep(vp_h)
        self._layout_parallax_scrollbars()

    def _layout_parallax_scrollbars(self) -> None:
        """Positions horizontal and vertical parallax scrollbars along widget edges."""
        sb_size = 16
        w = self.width()
        h = self.height()
        v_vis = self._v_scrollbar.isVisible()
        h_vis = self._h_scrollbar.isVisible()
        self._h_scrollbar.setGeometry(0, max(0, h - sb_size), max(0, w - (sb_size if v_vis else 0)), sb_size)
        self._v_scrollbar.setGeometry(max(0, w - sb_size), 0, sb_size, max(0, h - (sb_size if h_vis else 0)))

    def _on_parallax_scroll_changed(self) -> None:
        """Scrubs virtual camera_x/camera_y on GamePane, optionally compensating pan_offset."""
        new_x = float(self._h_scrollbar.value())
        new_y = float(self._v_scrollbar.value())
        dx = new_x - self._last_camera_offset.x
        dy = new_y - self._last_camera_offset.y
        self._last_camera_offset = Point(x=new_x, y=new_y)
        if self._pin_game_pane:
            self._pan_offset = QPointF(
                self._pan_offset.x() - dx * self._zoom,
                self._pan_offset.y() - dy * self._zoom,
            )
        self._pane_manager.set_camera_offset(offset=self._last_camera_offset)
        self.update()

    @override
    def resizeEvent(self, event: QResizeEvent) -> None:
        """Repositions parallax scrollbars when the canvas widget is resized."""
        super().resizeEvent(event)
        self._layout_parallax_scrollbars()
