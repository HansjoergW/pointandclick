"""3-Pane Canvas viewport, selection, and direct manipulation driver mixin."""

from typing import TYPE_CHECKING, Literal

from PySide6.QtCore import QEvent, QPoint, QPointF, Qt
from PySide6.QtGui import QImage, QKeyEvent, QMouseEvent, QPainter, QWheelEvent

from pacdesigner.canvaspane.elements.walkbox_element import WalkboxElement
from pacframework.core.navigation.geometry import Point

if TYPE_CHECKING:
    from pacdesigner.app.main_window import MainWindow
    from pacdesigner.canvaspane.scene_model import CanvasSceneModel
    from pacdesigner.state.document_context import DocumentContext


class CanvasDriverMixin:
    """Driver actions for CanvasPaneWidget viewport, panes, selection, and gizmos."""

    _window: "MainWindow"
    _context: "DocumentContext"
    _scene_model: "CanvasSceneModel | None"

    def _pace(self, message: str | None = None) -> None: ...

    def select_tool(self, *, tool_id: str) -> None:
        """Switch active canvas tool (no-op in 3-pane canvas architecture)."""
        self._pace(f"Selected canvas tool: '{tool_id}'")

    def get_drawable_ground_y(self, *, drawing_id: str) -> float:
        """Return the projected scene_ground_y of a DrawableElement in CanvasSceneModel."""
        from pacdesigner.canvaspane.elements.drawable_element import DrawableElement

        assert self._scene_model is not None, "CanvasSceneModel is not initialized."
        elem = self._scene_model.get_element(entity_id=drawing_id)
        assert isinstance(elem, DrawableElement), f"DrawableElement '{drawing_id}' not found in CanvasSceneModel."
        return float(elem.scene_ground_y)

    def select_walkbox(self) -> None:
        """Select the walkbox item in context and sync canvas pane selection."""
        self._context.set_selection(item_id="walkbox:main")
        if self._scene_model is not None:
            self._scene_model.set_selection(entity_id="walkbox:main")
        self._pace("Selected Walkbox entity")

    def select_vertices(self, *, indices: list[int]) -> None:
        """Select specific vertex handles on the walkbox via real canvas mouse clicks.

        Args:
            indices: List of vertex indices to select.
        """
        if self._scene_model is None or not indices:
            return
        walkbox_elem = self._scene_model.get_element(entity_id="walkbox:main")
        assert isinstance(walkbox_elem, WalkboxElement), "WalkboxElement not found in CanvasSceneModel."
        canvas = self._window.canvas_view
        for i, idx in enumerate(indices):
            pt = walkbox_elem.polygon.at(idx)
            vp_pos = QPointF(
                pt.x() * canvas.current_zoom + canvas.pan_offset.x(),
                pt.y() * canvas.current_zoom + canvas.pan_offset.y(),
            )
            mods = Qt.KeyboardModifier.ShiftModifier if i > 0 else Qt.KeyboardModifier.NoModifier
            press = QMouseEvent(
                QEvent.Type.MouseButtonPress,
                vp_pos,
                vp_pos,
                Qt.MouseButton.LeftButton,
                Qt.MouseButton.LeftButton,
                mods,
            )
            release = QMouseEvent(
                QEvent.Type.MouseButtonRelease,
                vp_pos,
                vp_pos,
                Qt.MouseButton.LeftButton,
                Qt.MouseButton.NoButton,
                mods,
            )
            canvas.mousePressEvent(press)
            canvas.mouseReleaseEvent(release)
        self._pace(f"Selected vertex handles via canvas clicks: {indices}")

    def drag_selection(
        self,
        *,
        primary_index: int,
        delta_dx: float,
        delta_dy: float,
    ) -> None:
        """Drag selected vertices via real canvas mouse press/move/release events.

        Args:
            primary_index: The vertex handle on which mouse press initiates.
            delta_dx: Drag delta X in scene coordinates.
            delta_dy: Drag delta Y in scene coordinates.
        """
        if self._scene_model is None:
            return
        walkbox_elem = self._scene_model.get_element(entity_id="walkbox:main")
        assert isinstance(walkbox_elem, WalkboxElement), "WalkboxElement not found in CanvasSceneModel."
        pt = walkbox_elem.polygon.at(primary_index)
        start = Point(x=float(pt.x()), y=float(pt.y()))
        end = Point(x=float(pt.x()) + delta_dx, y=float(pt.y()) + delta_dy)
        self.drag_canvas_scene(start=start, end=end)
        self._pace(f"Dragged selection from vertex {primary_index} by ({delta_dx}, {delta_dy})")

    def get_walkbox_coordinates(self) -> list[tuple[float, float]]:
        """Get the current walkbox coordinates from DocumentContext in game coordinates."""
        scene = self._context.scene
        if scene.player is None or not scene.player.walkboxes:
            return []
        return [(float(pt.x), float(pt.y)) for pt in scene.player.walkboxes[0].polygon.vertices]

    def toggle_main_pane(self, *, pane: Literal["game", "guide", "edit"], visible: bool) -> None:
        """Toggle master pane visibility action.

        Args:
            pane: Pane identifier ('game', 'guide', or 'edit').
            visible: Desired visibility state.
        """
        if pane == "game":
            self._window._toggle_game_pane_action.setChecked(visible)
        elif pane == "guide":
            self._window._toggle_guide_pane_action.setChecked(visible)
        elif pane == "edit":
            self._window._toggle_edit_pane_action.setChecked(visible)
        self._pace(f"Toggled pane '{pane}' visibility to {visible}")

    def zoom_canvas_at(self, *, pos: QPointF, delta: int) -> None:
        """Send a wheel zoom event to CanvasPaneWidget at the given viewport position."""
        canvas = self._window.canvas_view
        event = QWheelEvent(
            pos,
            pos,
            QPoint(0, 0),
            QPoint(0, delta),
            Qt.MouseButton.NoButton,
            Qt.KeyboardModifier.NoModifier,
            Qt.ScrollPhase.NoScrollPhase,
            False,
        )
        canvas.wheelEvent(event)
        self._pace(f"Zoomed canvas at ({pos.x():.1f}, {pos.y():.1f}) delta={delta}")

    def pan_canvas(self, *, start: QPointF, end: QPointF) -> None:
        """Pan CanvasPaneWidget using middle mouse button drag."""
        canvas = self._window.canvas_view
        press = QMouseEvent(
            QEvent.Type.MouseButtonPress,
            start,
            start,
            Qt.MouseButton.MiddleButton,
            Qt.MouseButton.MiddleButton,
            Qt.KeyboardModifier.NoModifier,
        )
        move = QMouseEvent(
            QEvent.Type.MouseMove,
            end,
            end,
            Qt.MouseButton.NoButton,
            Qt.MouseButton.MiddleButton,
            Qt.KeyboardModifier.NoModifier,
        )
        release = QMouseEvent(
            QEvent.Type.MouseButtonRelease,
            end,
            end,
            Qt.MouseButton.MiddleButton,
            Qt.MouseButton.NoButton,
            Qt.KeyboardModifier.NoModifier,
        )
        canvas.mousePressEvent(press)
        canvas.mouseMoveEvent(move)
        canvas.mouseReleaseEvent(release)
        self._pace(f"Panned canvas from ({start.x():.1f}, {start.y():.1f}) to ({end.x():.1f}, {end.y():.1f})")

    def click_canvas_at(self, *, scene_pos: Point, shift: bool = False) -> bool:
        """Click CanvasPaneWidget at a scene-space coordinate via viewport mapping."""
        canvas = self._window.canvas_view
        mods = Qt.KeyboardModifier.ShiftModifier if shift else Qt.KeyboardModifier.NoModifier
        vp_pt = QPointF(
            scene_pos.x * canvas.current_zoom + canvas.pan_offset.x(),
            scene_pos.y * canvas.current_zoom + canvas.pan_offset.y(),
        )
        press = QMouseEvent(
            QEvent.Type.MouseButtonPress,
            vp_pt,
            vp_pt,
            Qt.MouseButton.LeftButton,
            Qt.MouseButton.LeftButton,
            mods,
        )
        release = QMouseEvent(
            QEvent.Type.MouseButtonRelease,
            vp_pt,
            vp_pt,
            Qt.MouseButton.LeftButton,
            Qt.MouseButton.NoButton,
            mods,
        )
        canvas.mousePressEvent(press)
        canvas.mouseReleaseEvent(release)
        self._pace(f"Clicked canvas at scene ({scene_pos.x:.1f}, {scene_pos.y:.1f})")
        return press.isAccepted()

    def game_to_canvas_point(self, *, game_x: float, game_y: float) -> Point:
        """Convert bottom-left game coordinates into top-left canvas scene coordinates."""
        _, bg_h = self._context.target_dimensions
        return Point(x=float(game_x), y=float(bg_h) - float(game_y))

    def drag_canvas_scene(self, *, start: Point, end: Point, shift: bool = False) -> None:
        """Drag on CanvasPaneWidget from start to end in canvas scene coordinates."""
        canvas = self._window.canvas_view
        mods = Qt.KeyboardModifier.ShiftModifier if shift else Qt.KeyboardModifier.NoModifier
        vp_start = QPointF(
            start.x * canvas.current_zoom + canvas.pan_offset.x(),
            start.y * canvas.current_zoom + canvas.pan_offset.y(),
        )
        vp_end = QPointF(
            end.x * canvas.current_zoom + canvas.pan_offset.x(),
            end.y * canvas.current_zoom + canvas.pan_offset.y(),
        )
        press = QMouseEvent(
            QEvent.Type.MouseButtonPress,
            vp_start,
            vp_start,
            Qt.MouseButton.LeftButton,
            Qt.MouseButton.LeftButton,
            mods,
        )
        move = QMouseEvent(
            QEvent.Type.MouseMove,
            vp_end,
            vp_end,
            Qt.MouseButton.NoButton,
            Qt.MouseButton.LeftButton,
            mods,
        )
        release = QMouseEvent(
            QEvent.Type.MouseButtonRelease,
            vp_end,
            vp_end,
            Qt.MouseButton.LeftButton,
            Qt.MouseButton.NoButton,
            mods,
        )
        canvas.mousePressEvent(press)
        canvas.mouseMoveEvent(move)
        canvas.mouseReleaseEvent(release)
        self._pace(f"Dragged canvas from ({start.x:.1f}, {start.y:.1f}) to ({end.x:.1f}, {end.y:.1f})")

    def nudge_canvas(self, *, key: Qt.Key, shift: bool = False) -> None:
        """Send an arrow key nudge event to CanvasPaneWidget."""
        mods = Qt.KeyboardModifier.ShiftModifier if shift else Qt.KeyboardModifier.NoModifier
        ev = QKeyEvent(QEvent.Type.KeyPress, key, mods)
        self._window.canvas_view.keyPressEvent(ev)
        self._pace(f"Nudged canvas key={key.name} shift={shift}")

    def get_pane_states(self) -> dict[str, tuple[int, bool]]:
        """Return {pane_name: (z_index, is_active)} for all managed panes."""
        pm = self._window.canvas_view.pane_manager
        return {p.name: (p.z_index, p.is_active) for p in pm.panes}

    def set_pin_game_pane(self, *, pinned: bool) -> None:
        """Toggle the Pin GamePane action on MainWindow."""
        self._window._pin_game_pane_action.setChecked(pinned)
        self._pace(f"Set Pin GamePane to {pinned}")

    def scrub_parallax_scrollbars(self, *, x: int, y: int) -> None:
        """Set horizontal and vertical parallax scrollbar values on CanvasPaneWidget."""
        canvas = self._window.canvas_view
        canvas.refresh_parallax_scrollbars()
        canvas._h_scrollbar.setValue(x)
        canvas._v_scrollbar.setValue(y)
        self._pace(f"Scrubbed parallax scrollbars to ({x}, {y})")

    def render_pane_to_image(
        self,
        *,
        pane_name: str | None = None,
        width: int | None = None,
        height: int | None = None,
    ) -> QImage:
        """Render either a single named pane or the full CanvasPaneManager into an offscreen QImage."""
        bg_w, bg_h = self._context.target_dimensions
        img_w = width if width is not None else max(800, int(bg_w))
        img_h = height if height is not None else max(600, int(bg_h))
        img = QImage(img_w, img_h, QImage.Format.Format_ARGB32)
        img.fill(0)
        painter = QPainter(img)
        try:
            pm = self._window.canvas_view.pane_manager
            if pane_name is None:
                pm.render(painter=painter)
            else:
                pane = pm.get_pane(name=pane_name)
                assert pane is not None
                pane.draw(painter=painter)
        finally:
            painter.end()
        return img

    def world_to_viewport(self, *, world_x: float, world_y: float) -> QPointF:
        """Convert game-world (Y-up) coordinates to CanvasPaneWidget viewport coordinates."""
        canvas = self._window.canvas_view
        _, bg_h = self._context.target_dimensions
        qt_x = float(world_x)
        qt_y = float(bg_h) - float(world_y)
        return QPointF(
            qt_x * canvas.current_zoom + canvas.pan_offset.x(),
            qt_y * canvas.current_zoom + canvas.pan_offset.y(),
        )

    def click_canvas_world(
        self,
        *,
        world_x: float,
        world_y: float,
        modifiers: Qt.KeyboardModifier = Qt.KeyboardModifier.NoModifier,
    ) -> None:
        """Dispatch a real left-button mouse press and release at game-world coordinates."""
        canvas = self._window.canvas_view
        vp_pos = self.world_to_viewport(world_x=world_x, world_y=world_y)
        press = QMouseEvent(
            QEvent.Type.MouseButtonPress,
            vp_pos,
            vp_pos,
            Qt.MouseButton.LeftButton,
            Qt.MouseButton.LeftButton,
            modifiers,
        )
        release = QMouseEvent(
            QEvent.Type.MouseButtonRelease,
            vp_pos,
            vp_pos,
            Qt.MouseButton.LeftButton,
            Qt.MouseButton.NoButton,
            modifiers,
        )
        canvas.mousePressEvent(press)
        canvas.mouseReleaseEvent(release)
        self._pace(f"Clicked canvas at world ({world_x:.1f}, {world_y:.1f})")

    def drag_canvas_world(
        self,
        *,
        start_x: float,
        start_y: float,
        end_x: float,
        end_y: float,
        modifiers: Qt.KeyboardModifier = Qt.KeyboardModifier.NoModifier,
    ) -> None:
        """Dispatch a real press -> move -> release drag between two game-world coordinates."""
        canvas = self._window.canvas_view
        start_vp = self.world_to_viewport(world_x=start_x, world_y=start_y)
        end_vp = self.world_to_viewport(world_x=end_x, world_y=end_y)
        press = QMouseEvent(
            QEvent.Type.MouseButtonPress,
            start_vp,
            start_vp,
            Qt.MouseButton.LeftButton,
            Qt.MouseButton.LeftButton,
            modifiers,
        )
        move = QMouseEvent(
            QEvent.Type.MouseMove,
            end_vp,
            end_vp,
            Qt.MouseButton.LeftButton,
            Qt.MouseButton.LeftButton,
            modifiers,
        )
        release = QMouseEvent(
            QEvent.Type.MouseButtonRelease,
            end_vp,
            end_vp,
            Qt.MouseButton.LeftButton,
            Qt.MouseButton.NoButton,
            modifiers,
        )
        canvas.mousePressEvent(press)
        canvas.mouseMoveEvent(move)
        canvas.mouseReleaseEvent(release)
        self._pace(f"Dragged canvas from ({start_x:.1f}, {start_y:.1f}) to ({end_x:.1f}, {end_y:.1f})")

    def count_non_transparent_pixels(self, *, image: QImage, step: int = 4) -> int:
        """Count sampled pixels with alpha > 0 in a rendered QImage."""
        count = 0
        for y in range(0, image.height(), step):
            for x in range(0, image.width(), step):
                if image.pixelColor(x, y).alpha() > 0:
                    count += 1
        return count

    def get_static_audio_emitter_element_state(self, *, emitter_id: str) -> dict[str, float | bool] | None:
        """Query projected StaticAudioEmitterElement geometry and visibility from CanvasSceneModel."""
        from pacdesigner.canvaspane.elements.static_audio_emitter_element import StaticAudioEmitterElement

        if self._scene_model is None:
            return None
        elem = self._scene_model.get_element(entity_id=f"audio_emitter:{emitter_id}")
        if not isinstance(elem, StaticAudioEmitterElement):
            return None
        _, target_h = self._context.target_dimensions
        return {
            "x": float(elem.position.x()),
            "y": float(target_h) - float(elem.position.y()),
            "min_distance": elem.min_distance,
            "max_distance": elem.max_distance,
            "guide_visible": elem.is_visible_in_guide_pane,
            "zoom": elem.zoom,
        }
