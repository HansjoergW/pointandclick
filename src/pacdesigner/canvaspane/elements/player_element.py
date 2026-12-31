"""Player character preview canvas element."""

from typing import TYPE_CHECKING

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPen

from pacdesigner.canvaspane.elements.elevation_handle import ELEVATION_HANDLE_INDEX, ElevationHandle
from pacdesigner.canvaspane.elements.perspective_scaling import calculate_perspective_scale
from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.protocols import Drawing
from pacframework.core.scene.drawings import PerspectiveScalingModel
from pacframework.rendering.layout import calculate_entity_sprite_rect, project_bottom_left_to_top_left

if TYPE_CHECKING:
    from pacdesigner.state.document_context import DocumentContext


class PlayerCharacterElement:
    """Canvas element rendering the player character preview at the active spawn position."""

    def __init__(
        self,
        *,
        element_id: str = "player",
        drawing: Drawing,
        spawn_point: QPointF | None = None,
        base_scale: float = 1.0,
        perspective_scaling: PerspectiveScalingModel | None = None,
        scene_ground_y: float | None = None,
        visible: bool = True,
        context: "DocumentContext | None" = None,
        scene_height: float = 0.0,
    ) -> None:
        """Initialize PlayerCharacterElement.

        Args:
            element_id: Unique identifier (defaults to 'player').
            drawing: Visual Drawing strategy (Frame 0 preview).
            spawn_point: Active scene spawn position.
            base_scale: Base scaling multiplier.
            perspective_scaling: Optional perspective scaling configuration.
            scene_ground_y: Optional un-inverted game coordinate Y for perspective scaling.
            visible: Whether the preview is visible in GamePane.
            context: Optional DocumentContext for command history dispatch.
            scene_height: Scene height for inverted-Y coordinate translation.
        """
        self._id: str = element_id
        self._drawing: Drawing = drawing
        self._spawn_point: QPointF = spawn_point if spawn_point is not None else QPointF(0.0, 0.0)
        self._base_scale: float = max(0.01, float(base_scale))
        self._perspective_scaling: PerspectiveScalingModel | None = perspective_scaling
        self._scene_ground_y: float = float(scene_ground_y) if scene_ground_y is not None else self._spawn_point.y()
        self._game_visible: bool = visible
        self._guide_visible: bool = visible
        self._context: DocumentContext | None = context
        self._scene_height: float = scene_height
        self._scene_height = scene_height
        self._is_dragging: bool = False
        self._drag_start: QPointF = QPointF()
        self._initial_spawn: QPointF = QPointF()
        self._selected: bool = False
        self._zoom: float = 1.0
        self._elevation_handle: ElevationHandle = ElevationHandle(
            elevation=self._drawing.elevation,
            on_commit=lambda old_e, new_e: self._commit_elevation_change(old_elevation=old_e, new_elevation=new_e),
        )

    def _commit_elevation_change(self, *, old_elevation: int, new_elevation: int) -> None:
        """Push atomic UpdatePlayerPropertyCommand for player elevation drag/nudge."""
        if self._context is None:
            return
        from pacdesigner.commands.scene_property_commands import UpdatePlayerPropertyCommand

        cmd = UpdatePlayerPropertyCommand(
            context=self._context,
            elevation=new_elevation,
            old_elevation=old_elevation,
            text="Update Player Elevation",
        )
        self._context.push_command(command=cmd)

    @property
    def selected_vertex_indices(self) -> set[int]:
        """Return selected elevation handle sentinel index for VertexSelectableElement protocol."""
        if self._elevation_handle.is_selected:
            return {ELEVATION_HANDLE_INDEX}
        return set()

    def restore_selected_vertex_indices(self, *, indices: set[int]) -> None:
        """Restore elevation handle selection across projection rebuilds (P-CDE-QT6-016)."""
        self._elevation_handle.set_selected(selected=ELEVATION_HANDLE_INDEX in indices)

    @property
    def id(self) -> str:
        """Unique entity identifier."""
        return self._id

    @property
    def is_visible_in_game_pane(self) -> bool:
        """Whether this element is drawn on the GamePane."""
        return self._game_visible

    def set_visible_in_game_pane(self, *, visible: bool) -> None:
        """Sets visibility in GamePane."""
        self._game_visible = visible

    @property
    def is_visible_in_guide_pane(self) -> bool:
        """Whether this element contributes reference guides when GuidePane is active."""
        return self._guide_visible

    def set_visible_in_guide_pane(self, *, visible: bool) -> None:
        """Sets visibility in GuidePane."""
        self._guide_visible = visible

    @property
    def is_editable(self) -> bool:
        """Whether this element can receive interactive editing handles when selected."""
        return True

    @property
    def spawn_point(self) -> QPointF:
        """Current active spawn point."""
        return self._spawn_point

    def set_spawn_point(self, *, spawn_point: QPointF, scene_ground_y: float | None = None) -> None:
        """Sets active scene spawn position.

        Args:
            spawn_point: New spawn point in canvas coordinates.
            scene_ground_y: Optional un-inverted game coordinate Y. If None, derives from spawn_point.y().
        """
        self._spawn_point = spawn_point
        if scene_ground_y is not None:
            self._scene_ground_y = float(scene_ground_y)
        else:
            self._scene_ground_y = spawn_point.y()

    @property
    def ground_y(self) -> float:
        """Ground anchor Y coordinate for depth sorting."""
        return self._spawn_point.y()

    @property
    def z_index(self) -> int:
        """Secondary sorting tie-breaker (default player = 100)."""
        return 100

    @property
    def drawing(self) -> Drawing:
        """Attached visual Drawing strategy."""
        return self._drawing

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
        """Renders the player character preview sprite with perspective scaling (drop shadows omitted in designer)."""
        if not self._game_visible:
            return

        pix = self._drawing.get_pixmap()
        if pix is None or pix.isNull():
            return

        scale = self.effective_scale
        draw_x, draw_y, scaled_w, scaled_h = calculate_entity_sprite_rect(
            x=self._spawn_point.x(),
            y=self._scene_ground_y,
            frame_width=float(pix.width()),
            frame_height=float(pix.height()),
            scale=scale,
            anchor_offset_y=self._drawing.anchor_offset_y,
            elevation=self._drawing.elevation,
        )
        scene_height = self._spawn_point.y() + self._scene_ground_y
        tl_x, tl_y, w, h = project_bottom_left_to_top_left(
            x=draw_x,
            y=draw_y,
            width=scaled_w,
            height=scaled_h,
            scene_height=scene_height,
        )
        target_rect = QRectF(tl_x, tl_y, w, h)
        painter.drawPixmap(target_rect, pix, QRectF(pix.rect()))

    def draw_guide_pane(self, *, painter: QPainter) -> None:
        """Renders ground anchor point crosshair on GuidePane (F-DSN-CANVAS-009-C-006)."""
        if not self._guide_visible:
            return

        x = self._spawn_point.x()
        y = self._spawn_point.y()
        size = 6.0
        pen = QPen(QColor(100, 200, 255, 220), 1.5, Qt.PenStyle.SolidLine)
        pen.setCosmetic(True)
        painter.setPen(pen)
        painter.drawLine(QPointF(x - size, y), QPointF(x + size, y))
        painter.drawLine(QPointF(x, y - size), QPointF(x, y + size))
        self._elevation_handle.draw_guide(painter=painter, anchor=self._spawn_point)

    def set_zoom(self, *, zoom: float) -> None:
        """Update active viewport zoom for zoom-invariant spawn and elevation handle rendering."""
        self._zoom = max(0.01, float(zoom))
        self._elevation_handle.set_zoom(zoom=self._zoom)

    def draw_edit_pane(self, *, painter: QPainter) -> None:
        """Renders interactive spawn anchor handle and optional elevation handle on EditorPane."""
        px = self._spawn_point.x()
        py = self._spawn_point.y()
        r = 6.0 / self._zoom
        pen_color = QColor(255, 215, 0) if self._selected else QColor(0, 220, 255)
        pen = QPen(pen_color, 2.0)
        pen.setCosmetic(True)
        painter.setPen(pen)
        painter.drawLine(QPointF(px - r, py), QPointF(px + r, py))
        painter.drawLine(QPointF(px, py - r), QPointF(px, py + r))
        painter.setBrush(QBrush(QColor(pen_color.red(), pen_color.green(), pen_color.blue(), 120)))
        ellipse_r = 5.0 / self._zoom
        painter.drawEllipse(self._spawn_point, ellipse_r, ellipse_r)
        self._elevation_handle.draw_edit_handle(painter=painter, anchor=self._spawn_point)

    def on_edit_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        """Hit test elevation handle first, then spawn anchor handle."""
        if event.button != Qt.MouseButton.LeftButton:
            return False

        if self._elevation_handle.on_mouse_press(event=event, anchor=self._spawn_point):
            self._selected = False
            self._is_dragging = False
            return True

        from pacdesigner.canvaspane.manipulator import _get_coord

        sx, sy = _get_coord(pos=event.scene_pos)
        dx = sx - self._spawn_point.x()
        dy = sy - self._spawn_point.y()
        if (dx * dx + dy * dy) <= 64.0:
            self._selected = True
            self._is_dragging = True
            self._drag_start = QPointF(sx, sy)
            self._initial_spawn = QPointF(self._spawn_point)
            return True

        if self._selected:
            self._selected = False
            return True
        return False

    def on_edit_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Drags elevation handle or spawn anchor handle."""
        if self._elevation_handle.on_mouse_move(event=event):
            return True

        if not self._is_dragging:
            return False

        from pacdesigner.canvaspane.manipulator import _get_coord

        sx, sy = _get_coord(pos=event.scene_pos)
        dx = sx - self._drag_start.x()
        dy = sy - self._drag_start.y()
        self._spawn_point = QPointF(self._initial_spawn.x() + dx, self._initial_spawn.y() + dy)
        return True

    def on_edit_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Commits atomic UpdatePlayerPropertyCommand on elevation or spawn drag release."""
        if self._elevation_handle.on_mouse_release(event=event):
            return True

        if not self._is_dragging:
            return False

        self._is_dragging = False

        if self._spawn_point == self._initial_spawn:
            return True

        if self._context is not None:
            from pacdesigner.commands.scene_property_commands import UpdatePlayerPropertyCommand
            from pacframework.core.navigation.pixel_geometry import PixelPoint

            new_game_y = round(self._scene_height - self._spawn_point.y())
            new_pt = PixelPoint(x=round(self._spawn_point.x()), y=new_game_y)

            cmd = UpdatePlayerPropertyCommand(
                context=self._context,
                start_point=new_pt,
            )
            self._context.push_command(command=cmd)
        return True

    def nudge(self, *, dx: float, dy: float) -> bool:
        """Nudges player elevation handle or spawn point with UpdatePlayerPropertyCommand."""
        if self._elevation_handle.is_selected:
            return self._elevation_handle.nudge(dy=dy)

        if not self._selected:
            return False

        if self._context is not None:
            from pacdesigner.commands.scene_property_commands import UpdatePlayerPropertyCommand
            from pacframework.core.navigation.pixel_geometry import PixelPoint

            new_canvas_x = round(self._spawn_point.x() + dx)
            new_canvas_y = round(self._spawn_point.y() + dy)
            new_game_y = round(self._scene_height - new_canvas_y)
            new_pt = PixelPoint(x=new_canvas_x, y=new_game_y)

            cmd = UpdatePlayerPropertyCommand(
                context=self._context,
                start_point=new_pt,
            )
            self._context.push_command(command=cmd)
            self._spawn_point = QPointF(new_canvas_x, new_canvas_y)
            return True
        return False
