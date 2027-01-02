"""Drawable canvas element combining visual drawing strategy and movement gizmo."""

from collections.abc import Callable
from typing import TYPE_CHECKING

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPen, QPolygonF

from pacdesigner.canvaspane.elements.drawable_resize_handles import DrawableResizeHandles
from pacdesigner.canvaspane.elements.elevation_handle import ELEVATION_HANDLE_INDEX, ElevationHandle
from pacdesigner.canvaspane.elements.perspective_scaling import calculate_perspective_scale
from pacdesigner.canvaspane.ellipse_movement_gizmo import EllipseMovementGizmo
from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.manipulator import _get_coord
from pacdesigner.canvaspane.movement_gizmos import PatrolMovementGizmo
from pacdesigner.canvaspane.protocols import Drawing, MovementGizmo
from pacframework.core.audio.models import AudioEmitterModel
from pacframework.core.scene.drawings import PerspectiveScalingModel
from pacframework.rendering.layout import calculate_entity_sprite_rect, project_bottom_left_to_top_left

if TYPE_CHECKING:
    from pacdesigner.state.document_context import DocumentContext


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
        base_width: int | None = None,
        base_height: int | None = None,
        base_scale: float = 1.0,
        perspective_scaling: PerspectiveScalingModel | None = None,
        scene_ground_y: float | None = None,
        blocks_movement: bool = False,
        obstacle_polygon: object | None = None,
        is_animated: bool = False,
        audio_emitter: AudioEmitterModel | None = None,
        audio_guide_visible: bool = True,
        visible: bool = True,
        on_selected: Callable[[str], None] | None = None,
        context: "DocumentContext | None" = None,
        scene_height: float = 0.0,
    ) -> None:
        """Initialize DrawableElement.

        Args:
            element_id: Unique entity identifier.
            drawing: Visual Drawing strategy.
            movement: Optional MovementGizmo strategy.
            ground_y: Ground level Y coordinate for depth sorting.
            z_index: Secondary sorting tie-breaker.
            pivot: Anchor point in scene coordinates.
            base_width: Optional explicit integer width in virtual pixels (None = native).
            base_height: Optional explicit integer height in virtual pixels (None = native).
            base_scale: Legacy base scale multiplier (defaults to 1.0).
            perspective_scaling: Optional perspective scaling model.
            scene_ground_y: Optional un-inverted game coordinate Y for perspective scaling.
            blocks_movement: Whether this drawing represents an obstacle blocking movement.
            obstacle_polygon: Optional pre-calculated canonical obstacle Polygon in canvas coordinates.
            is_animated: Whether this drawing is an animated sprite sequence.
            visible: Whether the element is visible.
            on_selected: Optional callback on element selection.
        """
        self._id: str = element_id
        self._drawing: Drawing = drawing
        self._movement: MovementGizmo | None = movement
        self._ground_y: float = float(ground_y)
        self._z_index: int = z_index
        self._pivot: QPointF = pivot if pivot is not None else QPointF(0.0, float(ground_y))
        self._base_width: int | None = base_width
        self._base_height: int | None = base_height
        self._base_scale: float = max(0.01, float(base_scale))
        self._perspective_scaling: PerspectiveScalingModel | None = perspective_scaling
        self._scene_ground_y: float = float(scene_ground_y) if scene_ground_y is not None else float(ground_y)
        self._blocks_movement: bool = blocks_movement
        self._obstacle_polygon: object | None = obstacle_polygon
        self._is_animated: bool = is_animated
        self._audio_emitter: AudioEmitterModel | None = audio_emitter
        self._audio_guide_visible: bool = audio_guide_visible
        self._visible: bool = visible
        self._visible_in_guide: bool = visible
        self._on_selected: Callable[[str], None] | None = on_selected
        self._context: DocumentContext | None = context
        self._scene_height: float = scene_height
        self._is_dragging_anchor: bool = False
        self._anchor_drag_start: QPointF = QPointF()
        self._anchor_selected: bool = False
        self._edit_mode: str = "anchor"
        self._zoom: float = 1.0
        self._elevation_handle: ElevationHandle = ElevationHandle(
            elevation=self._drawing.elevation,
            on_commit=self._commit_elevation_change,
        )
        self._resize_handles: DrawableResizeHandles = DrawableResizeHandles(
            on_preview=lambda new_w, new_h: self._on_resize_preview(new_w=new_w, new_h=new_h),
            on_commit=lambda old_w, old_h, new_w, new_h: self._on_resize_commit(
                old_w=old_w,
                old_h=old_h,
                new_w=new_w,
                new_h=new_h,
            ),
        )

    def _commit_elevation_change(self, *, old_elevation: int, new_elevation: int) -> None:
        """Push atomic UpdateDrawingVerticalOffsetsCommand for elevation drag/nudge."""
        if self._context is None:
            return
        from pacdesigner.commands.drawing_commands import UpdateDrawingVerticalOffsetsCommand

        cmd = UpdateDrawingVerticalOffsetsCommand(
            context=self._context,
            drawing_id=self._id,
            elevation=new_elevation,
            old_elevation=old_elevation,
            text="Update Drawing Elevation",
        )
        self._context.push_command(command=cmd)

    @property
    def edit_mode(self) -> str:
        """Active editing mode: 'anchor' (entity crosshair) or 'movement' (trajectory handles)."""
        return self._edit_mode

    def set_edit_mode(self, *, mode: str) -> None:
        """Sets the active editing mode ('anchor' or 'movement')."""
        self._edit_mode = mode

    @property
    def selected_vertex_indices(self) -> set[int]:
        """Returns currently selected vertex/handle indices for VertexSelectableElement protocol."""
        if self._edit_mode == "anchor" and self._elevation_handle.is_selected:
            return {ELEVATION_HANDLE_INDEX}
        mv = self._movement
        if mv is not None and isinstance(mv, (PatrolMovementGizmo, EllipseMovementGizmo)):
            return set(mv.selected_indices)
        return set()

    def restore_selected_vertex_indices(self, *, indices: set[int]) -> None:
        """Restores selected vertex/handle indices on elevation handle or movement gizmo."""
        if ELEVATION_HANDLE_INDEX in indices:
            self._elevation_handle.set_selected(selected=True)
            return
        mv = self._movement
        if mv is not None and isinstance(mv, (PatrolMovementGizmo, EllipseMovementGizmo)):
            mv.restore_selected_indices(indices=indices)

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
        return self._visible_in_guide

    def set_visible_in_guide_pane(self, *, visible: bool) -> None:
        """Sets visibility in GuidePane."""
        self._visible_in_guide = visible

    @property
    def blocks_movement(self) -> bool:
        """Whether this entity blocks character movement."""
        return self._blocks_movement

    @property
    def is_animated(self) -> bool:
        """Whether this entity is an animated sprite sequence."""
        return self._is_animated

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
    def base_width(self) -> int | None:
        """Optional explicit integer width in virtual pixels."""
        return self._base_width

    @property
    def base_height(self) -> int | None:
        """Optional explicit integer height in virtual pixels."""
        return self._base_height

    def set_base_size(self, *, width: int | None, height: int | None) -> None:
        """Update base pixel dimensions for live canvas preview."""
        self._base_width = width
        self._base_height = height

    @property
    def resize_handles(self) -> DrawableResizeHandles:
        """Interactive 5-handle resize controller on EditorPane."""
        return self._resize_handles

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
    def perspective_factor(self) -> float:
        """Multiplicative perspective scale factor at the current ground Y coordinate."""
        if self._perspective_scaling is None:
            return 1.0
        return calculate_perspective_scale(
            ground_y=self._scene_ground_y,
            base_scale=1.0,
            perspective=self._perspective_scaling,
        )

    @property
    def effective_scale(self) -> float:
        """Effective uniform scale multiplier combining base scale and perspective scaling."""
        return calculate_perspective_scale(
            ground_y=self._scene_ground_y,
            base_scale=self._base_scale,
            perspective=self._perspective_scaling,
        )

    def _resolve_native_size(self) -> tuple[float, float]:
        """Return native (width, height) from pixmap or explicit base size fallback."""
        pix = self._drawing.get_pixmap()
        if pix is not None and not pix.isNull():
            return (float(pix.width()), float(pix.height()))
        if self._base_width is not None or self._base_height is not None:
            return (float(self._base_width or 64), float(self._base_height or 64))
        return (0.0, 0.0)

    def _resolve_effective_scales(self, *, native_w: float, native_h: float) -> tuple[float, float]:
        """Compute independent (scale_x, scale_y) applying perspective scaling uniformly."""
        p = self.perspective_factor
        default_base = 1.0 if self._perspective_scaling is not None else self._base_scale
        base_sx = (
            (float(self._base_width) / native_w) if (self._base_width is not None and native_w > 0) else default_base
        )
        base_sy = (
            (float(self._base_height) / native_h) if (self._base_height is not None and native_h > 0) else default_base
        )
        return (base_sx * p, base_sy * p)

    def _on_resize_preview(self, *, new_w: int, new_h: int) -> None:
        """Update base dimensions live during an interactive canvas resize drag."""
        self._base_width = new_w
        self._base_height = new_h

    def _on_resize_commit(self, *, old_w: int | None, old_h: int | None, new_w: int, new_h: int) -> None:
        """Commit an interactive canvas resize drag as a single atomic Undo command."""
        if self._context is None:
            return
        from pacdesigner.commands.drawing_visual_commands import UpdateDrawingSizeCommand

        cmd = UpdateDrawingSizeCommand(
            context=self._context,
            drawing_id=self._id,
            new_width=new_w,
            new_height=new_h,
            old_width=old_w,
            old_height=old_h,
            use_explicit_old=True,
        )
        self._context.push_command(command=cmd)

    def draw_game_pane(self, *, painter: QPainter) -> None:
        """Renders the entity sprite with bottom-center anchor and non-uniform scaling."""
        if not self._visible:
            return

        pix = self._drawing.get_pixmap()
        if pix is None or pix.isNull():
            return

        target_rect = self.get_bounding_rect()
        if target_rect is not None and not target_rect.isEmpty():
            painter.drawPixmap(target_rect, pix, QRectF(pix.rect()))

    def draw_guide_pane(self, *, painter: QPainter) -> None:
        """Renders passive guide visuals: anchor, obstacle footprint, animated frame, and trajectory.

        Complies with:
            - F-DSN-CANVAS-009-C-006: Ground anchor crosshair for stationary drawings.
            - F-DSN-CANVAS-009-C-007: Neutral bounding frame matching idle frame for animated drawings.
            - F-DSN-CANVAS-009-C-008, C-009: Trajectory / orbit guides via movement gizmo.
            - F-DSN-CANVAS-009-C-010: Hatched obstacle footprint when blocks_movement is True.
        """
        if not self._visible_in_guide:
            return

        if self._elevation_handle.is_active and not isinstance(self._movement, EllipseMovementGizmo):
            self._elevation_handle.draw_guide(painter=painter, anchor=self._pivot)

        if self._blocks_movement:
            pen = QPen(QColor(220, 50, 50, 200), 1.0, Qt.PenStyle.SolidLine)
            pen.setCosmetic(True)
            painter.setPen(pen)
            painter.setBrush(QBrush(QColor(220, 50, 50, 80), Qt.BrushStyle.BDiagPattern))
            if isinstance(self._obstacle_polygon, QPolygonF) and not self._obstacle_polygon.isEmpty():
                painter.drawPolygon(self._obstacle_polygon)
            else:
                rect = self.get_bounding_rect()
                if rect is not None and not rect.isEmpty():
                    footprint_height = max(6.0, rect.height() * 0.1)
                    painter.drawRect(
                        QRectF(rect.left(), rect.bottom() - footprint_height, rect.width(), footprint_height)
                    )

        if self._is_animated:
            rect = self.get_bounding_rect()
            if rect is not None and not rect.isEmpty():
                pen = QPen(QColor(180, 180, 200, 180), 1.0, Qt.PenStyle.DashLine)
                pen.setCosmetic(True)
                painter.setPen(pen)
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawRect(rect)

        px, py, size = self._pivot.x(), self._pivot.y(), 6.0
        pen = QPen(QColor(100, 200, 255, 220), 1.5, Qt.PenStyle.SolidLine)
        pen.setCosmetic(True)
        painter.setPen(pen)
        painter.drawLine(QPointF(px - size, py), QPointF(px + size, py))
        painter.drawLine(QPointF(px, py - size), QPointF(px, py + size))

        if self._movement is not None:
            self._movement.draw_guide(painter=painter)

        if self._audio_emitter is not None and self._audio_guide_visible:
            self._draw_audio_emitter_guide(painter=painter)

    @property
    def audio_emitter(self) -> AudioEmitterModel | None:
        """Return the attached positional AudioEmitterModel, if configured."""
        return self._audio_emitter

    @property
    def is_audio_guide_visible(self) -> bool:
        """Return whether the positional audio attenuation guide rings are visible."""
        return self._audio_guide_visible

    def set_audio_emitter(self, *, emitter: AudioEmitterModel | None, guide_visible: bool = True) -> None:
        """Attach or update the positional audio emitter and its guide visibility state.

        Args:
            emitter: Bound AudioEmitterModel, or None if detached.
            guide_visible: Initial GuidePane visibility for attenuation rings.
        """
        self._audio_emitter = emitter
        self._audio_guide_visible = guide_visible

    def set_audio_guide_visible(self, *, visible: bool) -> None:
        """Toggle GuidePane visibility of the positional audio attenuation rings independently.

        Args:
            visible: Whether audio attenuation rings should be drawn on GuidePane.
        """
        self._audio_guide_visible = visible

    def _draw_audio_emitter_guide(self, *, painter: QPainter) -> None:
        """Render concentric min_distance (inner) and max_distance (outer dashed) attenuation circles."""
        emitter = self._audio_emitter
        if emitter is None:
            return
        painter.setBrush(Qt.BrushStyle.NoBrush)

        if emitter.min_distance > 0:
            inner_pen = QPen(QColor(80, 220, 180, 210), 1.5, Qt.PenStyle.SolidLine)
            inner_pen.setCosmetic(True)
            painter.setPen(inner_pen)
            r_min = float(emitter.min_distance)
            painter.drawEllipse(self._pivot, r_min, r_min)

        if emitter.max_distance > 0:
            outer_pen = QPen(QColor(80, 220, 180, 140), 1.0, Qt.PenStyle.DashLine)
            outer_pen.setCosmetic(True)
            painter.setPen(outer_pen)
            r_max = float(emitter.max_distance)
            painter.drawEllipse(self._pivot, r_max, r_max)

    def get_bounding_rect(self) -> QRectF | None:
        """Helper to resolve current visual bounding rect in canvas coordinates."""
        native_w, native_h = self._resolve_native_size()
        if native_w <= 0.0 or native_h <= 0.0:
            return None

        scale_x, scale_y = self._resolve_effective_scales(native_w=native_w, native_h=native_h)
        draw_x, draw_y, scaled_w, scaled_h = calculate_entity_sprite_rect(
            x=self._pivot.x(),
            y=self._scene_ground_y,
            frame_width=native_w,
            frame_height=native_h,
            scale_x=scale_x,
            scale_y=scale_y,
            anchor_offset_y=self._drawing.anchor_offset_y,
            elevation=self._drawing.elevation,
        )
        scene_height = self._pivot.y() + self._scene_ground_y
        tl_x, tl_y, w, h = project_bottom_left_to_top_left(
            x=draw_x,
            y=draw_y,
            width=scaled_w,
            height=scaled_h,
            scene_height=scene_height,
        )
        return QRectF(tl_x, tl_y, w, h)

    def draw_edit_pane(self, *, painter: QPainter) -> None:
        """Renders interactive movement gizmo handles, 5 resize handles, and ground anchor crosshair."""
        if self._movement is not None:
            self._movement.draw_edit_handles(painter=painter)

        if self._edit_mode == "movement":
            return

        self._resize_handles.draw(painter=painter, rect=self.get_bounding_rect())

        # Render high-contrast ground anchor crosshair (6px handle radius) in 'anchor' mode
        px = self._pivot.x()
        py = self._pivot.y()
        r = 6.0 / self._zoom
        pen_color = QColor(255, 215, 0) if self._anchor_selected else QColor(0, 220, 255)
        pen = QPen(pen_color, 2.0)
        pen.setCosmetic(True)
        painter.setPen(pen)
        painter.drawLine(QPointF(px - r, py), QPointF(px + r, py))
        painter.drawLine(QPointF(px, py - r), QPointF(px, py + r))
        painter.setBrush(QColor(pen_color.red(), pen_color.green(), pen_color.blue(), 100))
        ellipse_r = 4.0 / self._zoom
        painter.drawEllipse(self._pivot, ellipse_r, ellipse_r)
        if not isinstance(self._movement, EllipseMovementGizmo):
            self._elevation_handle.draw_edit_handle(painter=painter, anchor=self._pivot)

    def on_edit_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        """Delegates mouse press to movement gizmo, resize handles, elevation handle, or anchor handle."""
        if self._edit_mode == "movement":
            return bool(self._movement is not None and self._movement.on_mouse_press(event=event))

        native_w, native_h = self._resolve_native_size()
        if self._resize_handles.on_mouse_press(
            event=event,
            rect=self.get_bounding_rect(),
            model_width=self._base_width,
            model_height=self._base_height,
            native_width=native_w,
            native_height=native_h,
            perspective_factor=self.perspective_factor,
        ):
            self._anchor_selected = False
            self._is_dragging_anchor = False
            return True

        if not isinstance(self._movement, EllipseMovementGizmo) and self._elevation_handle.on_mouse_press(
            event=event, anchor=self._pivot
        ):
            self._anchor_selected = False
            self._is_dragging_anchor = False
            return True

        if event.button == Qt.MouseButton.LeftButton:
            sx, sy = _get_coord(pos=event.scene_pos)
            dx = sx - self._pivot.x()
            dy = sy - self._pivot.y()
            hit_r = 8.0 / self._zoom
            if (dx * dx + dy * dy) <= hit_r * hit_r:  # zoom-invariant 8px radius
                self._anchor_selected = True
                self._is_dragging_anchor = True
                self._anchor_drag_start = QPointF(sx, sy)
                self._anchor_drag_origin = QPointF(self._pivot)
                return True
            if self._anchor_selected:
                self._anchor_selected = False
                return True
        return False

    def on_edit_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Delegates mouse drag to movement gizmo, resize handles, elevation handle, or ground anchor."""
        if self._edit_mode == "movement":
            return bool(self._movement is not None and self._movement.on_mouse_move(event=event))

        if self._resize_handles.on_mouse_move(event=event):
            return True

        if self._elevation_handle.on_mouse_move(event=event):
            return True

        if self._is_dragging_anchor:
            sx, sy = _get_coord(pos=event.scene_pos)
            dx = sx - self._anchor_drag_start.x()
            dy = sy - self._anchor_drag_start.y()
            self._pivot = QPointF(self._pivot.x() + dx, self._pivot.y() + dy)
            if self._scene_height > 0.0:
                self._scene_ground_y = self._scene_height - self._pivot.y()
            self._anchor_drag_start = QPointF(sx, sy)
            return True
        return False

    def on_edit_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Delegates mouse release to movement gizmo, resize handles, elevation handle, or anchor move."""
        if self._edit_mode == "movement":
            return bool(self._movement is not None and self._movement.on_mouse_release(event=event))

        if self._resize_handles.on_mouse_release(event=event):
            return True

        if self._elevation_handle.on_mouse_release(event=event):
            return True

        if self._is_dragging_anchor:
            self._is_dragging_anchor = False
            dx = round(self._pivot.x() - self._anchor_drag_origin.x())
            dy = round(self._pivot.y() - self._anchor_drag_origin.y())
            if (dx != 0 or dy != 0) and self._context is not None:
                from pacdesigner.commands.drawing_commands import MoveDrawingCommand

                cmd = MoveDrawingCommand(
                    context=self._context,
                    drawing_id=self._id,
                    delta_x=dx,
                    delta_y=-dy,
                )
                self._context.push_command(command=cmd)
            return True
        return False

    def set_zoom(self, *, zoom: float) -> None:
        """Propagate active viewport zoom to anchor handle, resize handles, elevation handle, and movement gizmo."""
        self._zoom = max(0.01, float(zoom))
        self._resize_handles.set_zoom(zoom=self._zoom)
        self._elevation_handle.set_zoom(zoom=self._zoom)
        if self._movement is not None:
            self._movement.set_zoom(zoom=self._zoom)

    def nudge(self, *, dx: float, dy: float) -> bool:
        """Nudges movement gizmo, elevation handle, or anchor point with atomic undo commit."""
        if self._edit_mode == "movement":
            return bool(self._movement is not None and self._movement.nudge(dx=dx, dy=dy))

        if self._elevation_handle.is_selected:
            return self._elevation_handle.nudge(dy=dy)

        if self._anchor_selected and self._context:
            from pacdesigner.commands.drawing_commands import MoveDrawingCommand

            int_dx = round(dx)
            game_dy = round(-dy)
            cmd = MoveDrawingCommand(
                context=self._context,
                drawing_id=self._id,
                delta_x=int_dx,
                delta_y=game_dy,
            )
            self._context.push_command(command=cmd)
            self._pivot = QPointF(self._pivot.x() + int_dx, self._pivot.y() - game_dy)
            return True
        return False
