"""Hotspot canvas element rendering passive reference boundary polygons and walk-to target pins on GuidePane."""

from collections.abc import Callable

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPen, QPolygonF

from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.manipulator import PolygonManipulator
from pacdesigner.canvaspane.protocols import BoundedElement
from pacdesigner.commands.hotspot_commands import MoveHotspotGeometryCommand
from pacdesigner.state.document_context import DocumentContext


class HotspotElement:
    """Canvas element representing an interactable hotspot or scene transition exit."""

    def __init__(
        self,
        *,
        element_id: str,
        polygon: QPolygonF,
        name: str = "",
        is_exit: bool = False,
        walk_to: QPointF | None = None,
        visible: bool = True,
        on_selected: Callable[[str], None] | None = None,
        target_entity_id: str | None = None,
        target_drawable: BoundedElement | None = None,
        context: DocumentContext | None = None,
        scene_height: float = 0.0,
    ) -> None:
        """Initialize HotspotElement.

        Args:
            element_id: Unique identifier for the hotspot entity.
            polygon: Qt polygon in canvas scene coordinates.
            name: Human-readable display label.
            is_exit: Whether this hotspot represents a scene exit transition.
            walk_to: Optional character walk-to position in canvas coordinates.
            visible: Whether the hotspot is visible in GuidePane.
            on_selected: Optional callback triggered on selection.
            target_entity_id: Optional ID of target drawing entity.
            target_drawable: Optional reference to DrawableElement for dynamic bounds.
        """
        self._id: str = element_id
        self._polygon: QPolygonF = polygon
        self._name: str = name
        self._is_exit: bool = is_exit
        self._walk_to: QPointF | None = walk_to
        self._visible: bool = visible
        self._on_selected: Callable[[str], None] | None = on_selected
        self._target_entity_id: str | None = target_entity_id
        self._target_drawable: object | None = target_drawable
        self._context: DocumentContext | None = context
        self._scene_height: float = scene_height

        self._walk_to_selected: bool = False
        self._zoom: float = 1.0
        self._is_dragging_walk_to: bool = False
        self._walk_to_drag_origin: QPointF = QPointF()
        self._walk_to_drag_last: QPointF = QPointF()
        self._manipulator: PolygonManipulator = PolygonManipulator(
            get_vertices=self._get_manipulator_vertices,
            set_vertex=self._set_manipulator_vertex,
            commit_move=self._commit_manipulator_move,
            on_selection_changed=self._on_manipulator_vertex_selected,
        )

    def _on_manipulator_vertex_selected(self, *, index: int | None) -> None:
        """Notify DocumentContext when a hotspot vertex is selected or deselected."""
        if self._context:
            self._context.vertex_selected.emit(index)

    def _get_manipulator_vertices(self) -> list[QPointF]:
        """Return list of polygon vertices."""
        poly = self.polygon
        return [poly.at(i) for i in range(poly.count())]

    def _set_manipulator_vertex(self, *, index: int, pos: QPointF) -> None:
        """Update live vertex during dragging."""
        if 0 <= index < self._polygon.count():
            pts = [self._polygon.at(i) for i in range(self._polygon.count())]
            if self._target_drawable and isinstance(self._target_drawable, BoundedElement):
                bounds = self._target_drawable.get_bounding_rect()
                if bounds:
                    pts[index] = QPointF(pos.x() - bounds.left(), pos.y() - bounds.top())
                else:
                    pts[index] = pos
            else:
                pts[index] = pos
            self._polygon = QPolygonF(pts)

    def _commit_manipulator_move(
        self,
        *,
        displacements: list[tuple[int, tuple[float, float], tuple[float, float]]],
    ) -> None:
        """Dispatch MoveHotspotGeometryCommand on drop or nudge."""
        if not self._context:
            return
        raw_hs_id = self._id.removeprefix("hotspot:")
        game_displacements: list[tuple[int, tuple[int, int], tuple[int, int]]] = []
        for idx, old_pt, new_pt in displacements:
            old_game = (round(old_pt[0]), round(self._scene_height - old_pt[1]))
            new_game = (round(new_pt[0]), round(self._scene_height - new_pt[1]))
            game_displacements.append((idx, old_game, new_game))

        walk_to_disp: tuple[tuple[int, int], tuple[int, int]] | None = None
        if self._walk_to_selected and self._walk_to is not None and displacements:
            # Shift walk_to along with the dragged vertices
            _, old_pt0, new_pt0 = displacements[0]
            dx = round(new_pt0[0] - old_pt0[0])
            dy = round(new_pt0[1] - old_pt0[1])
            old_wt_game = (round(self._walk_to.x()), round(self._scene_height - self._walk_to.y()))
            new_wt_game = (round(self._walk_to.x() + dx), round(self._scene_height - (self._walk_to.y() + dy)))
            walk_to_disp = (old_wt_game, new_wt_game)
            self._walk_to = QPointF(self._walk_to.x() + dx, self._walk_to.y() + dy)

        cmd = MoveHotspotGeometryCommand(
            context=self._context,
            hotspot_id=raw_hs_id,
            vertex_displacements=game_displacements,
            walk_to_displacement=walk_to_disp,
            text=f"Move Hotspot '{raw_hs_id}' Geometry",
        )
        self._context.push_command(command=cmd)

    def nudge(self, *, dx: float, dy: float) -> bool:
        """Nudge selected vertices or walk-to pin by (dx, dy) in scene resolution."""
        if self._walk_to_selected and not self._manipulator.selected_indices:
            if self._walk_to is not None and self._context:
                raw_hs_id = self._id.removeprefix("hotspot:")
                int_dx = round(dx)
                int_dy = round(dy)
                old_wt_game = (round(self._walk_to.x()), round(self._scene_height - self._walk_to.y()))
                new_wt_game = (
                    round(self._walk_to.x() + int_dx),
                    round(self._scene_height - (self._walk_to.y() + int_dy)),
                )
                self._walk_to = QPointF(self._walk_to.x() + int_dx, self._walk_to.y() + int_dy)
                cmd = MoveHotspotGeometryCommand(
                    context=self._context,
                    hotspot_id=raw_hs_id,
                    vertex_displacements=[],
                    walk_to_displacement=(old_wt_game, new_wt_game),
                    text=f"Nudge Hotspot '{raw_hs_id}' Walk-To",
                )
                self._context.push_command(command=cmd)
                return True
            return False
        return self._manipulator.nudge(dx=dx, dy=dy)

    @property
    def selected_vertex_indices(self) -> set[int]:
        """Returns the set of currently selected vertex indices."""
        return set(self._manipulator.selected_indices)

    def restore_selected_vertex_indices(self, *, indices: set[int]) -> None:
        """Restores selected vertex indices on the manipulator."""
        self._manipulator.set_selected_indices(indices=indices)

    @property
    def id(self) -> str:
        """Unique entity identifier."""
        return self._id

    @property
    def is_exit(self) -> bool:
        """Whether this hotspot represents an exit."""
        return self._is_exit

    @property
    def polygon(self) -> QPolygonF:
        """Qt canvas coordinate polygon, dynamically computed from target drawable if linked."""
        if isinstance(self._target_drawable, BoundedElement):
            bound_rect = self._target_drawable.get_bounding_rect()
            if bound_rect is not None and not bound_rect.isEmpty():
                return QPolygonF(
                    [
                        bound_rect.topLeft(),
                        bound_rect.topRight(),
                        bound_rect.bottomRight(),
                        bound_rect.bottomLeft(),
                    ]
                )
        return self._polygon

    @property
    def walk_to(self) -> QPointF | None:
        """Optional character walk-to point."""
        return self._walk_to

    @property
    def is_visible_in_game_pane(self) -> bool:
        """Hotspots are strictly invisible in the game world preview (0% game visual)."""
        return False

    @property
    def is_visible_in_guide_pane(self) -> bool:
        """Whether this element contributes reference guides when GuidePane is active."""
        return self._visible

    def set_visible_in_game_pane(self, *, visible: bool) -> None:
        """Sets visibility in GamePane (no-op for hotspot element)."""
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
        return float(self._polygon.boundingRect().bottom()) if not self._polygon.isEmpty() else 0.0

    @property
    def z_index(self) -> int:
        """Z-sorting tier for elements."""
        return 20

    def draw_game_pane(self, *, painter: QPainter) -> None:
        """Hotspots are strictly invisible on GamePane (F-DSN-CANVAS-008-C-008)."""

    def draw_guide_pane(self, *, painter: QPainter) -> None:
        """Renders color-coded dashed polygon and walk-to target pin (F-DSN-CANVAS-009-C-005, C-012)."""
        if not self._visible or self._polygon.isEmpty():
            return

        # Differentiate exits (purple/magenta) from regular interactable hotspots (amber/orange)
        if self._is_exit:
            stroke_color = QColor(220, 80, 220, 230)
            fill_color = QColor(220, 80, 220, 35)
        else:
            stroke_color = QColor(255, 170, 0, 230)
            fill_color = QColor(255, 170, 0, 35)

        pen = QPen(stroke_color, 1.5, Qt.PenStyle.DashLine)
        pen.setCosmetic(True)
        painter.setPen(pen)
        painter.setBrush(QBrush(fill_color))
        painter.drawPolygon(self._polygon)

        # Draw walk-to target crosshair and connecting line if defined (F-DSN-CANVAS-009-C-012)
        if self._walk_to is not None:
            poly_center = self._polygon.boundingRect().center()
            line_pen = QPen(stroke_color, 1.0, Qt.PenStyle.DotLine)
            line_pen.setCosmetic(True)
            painter.setPen(line_pen)
            painter.drawLine(poly_center, self._walk_to)

            pin_pen = QPen(stroke_color, 1.5, Qt.PenStyle.SolidLine)
            pin_pen.setCosmetic(True)
            painter.setPen(pin_pen)
            painter.setBrush(QBrush(stroke_color))
            painter.drawEllipse(self._walk_to, 3.5, 3.5)

    def draw_edit_pane(self, *, painter: QPainter) -> None:
        """Draw high-contrast vertex handles, polygon outline wireframe, and walk-to pin on EditorPane."""
        if not self._polygon.isEmpty():
            # High-contrast contextual polygon outline on EditorPane
            stroke_color = QColor(220, 80, 220, 240) if self._is_exit else QColor(255, 170, 0, 240)
            fill_color = QColor(220, 80, 220, 45) if self._is_exit else QColor(255, 170, 0, 45)
            pen = QPen(stroke_color, 2.0, Qt.PenStyle.SolidLine)
            pen.setCosmetic(True)
            painter.setPen(pen)
            painter.setBrush(QBrush(fill_color))
            painter.drawPolygon(self._polygon)

        self._manipulator.draw_handles(painter=painter)
        if self._walk_to is not None:
            # Draw dashed line to polygon center
            poly = self.polygon
            if poly.count() > 0:
                cx = sum(poly.at(i).x() for i in range(poly.count())) / poly.count()
                cy = sum(poly.at(i).y() for i in range(poly.count())) / poly.count()
                guide_pen = QPen(QColor(255, 100, 255), 1.0, Qt.PenStyle.DashLine)
                guide_pen.setCosmetic(True)
                painter.setPen(guide_pen)
                painter.drawLine(QPointF(cx, cy), self._walk_to)

            # Draw walk-to pin
            pin_pen = QPen(QColor(255, 255, 255) if self._walk_to_selected else QColor(0, 0, 0), 2.0)
            pin_pen.setCosmetic(True)
            pin_brush = QColor(255, 100, 255)  # Magenta pin
            painter.setPen(pin_pen)
            painter.setBrush(pin_brush)
            r = (7.0 if self._walk_to_selected else 5.5) / self._zoom
            painter.drawEllipse(self._walk_to, r, r)

    def on_edit_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        """Route mouse press to vertex handle manipulator or walk-to pin."""
        if event.button != Qt.MouseButton.LeftButton:
            return False

        # Hit test walk-to pin
        is_shift = bool(event.modifiers & Qt.KeyboardModifier.ShiftModifier)
        if self._walk_to is not None:
            wx = float(self._walk_to.x()) if isinstance(self._walk_to, QPointF) else float(self._walk_to.x)
            wy = float(self._walk_to.y()) if isinstance(self._walk_to, QPointF) else float(self._walk_to.y)
            dx = wx - event.scene_pos.x
            dy = wy - event.scene_pos.y
            hit_r = 7.0 / self._zoom
            if (dx * dx + dy * dy) <= hit_r * hit_r:  # zoom-invariant 7px radius
                if is_shift:
                    self._walk_to_selected = not self._walk_to_selected
                else:
                    self._walk_to_selected = True
                    self._manipulator.clear_selection()
                if self._walk_to_selected:
                    self._is_dragging_walk_to = True
                    self._walk_to_drag_origin = QPointF(wx, wy)
                    self._walk_to_drag_last = QPointF(event.scene_pos.x, event.scene_pos.y)
                return True

        if not is_shift and not self._manipulator.hit_test(scene_pos=event.scene_pos):
            self._walk_to_selected = False

        return self._manipulator.on_mouse_press(event=event)

    def on_edit_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Route mouse move to walk-to pin drag or vertex handle manipulator."""
        if self._is_dragging_walk_to and self._walk_to is not None:
            dx = event.scene_pos.x - self._walk_to_drag_last.x()
            dy = event.scene_pos.y - self._walk_to_drag_last.y()
            self._walk_to = QPointF(self._walk_to.x() + dx, self._walk_to.y() + dy)
            self._walk_to_drag_last = QPointF(event.scene_pos.x, event.scene_pos.y)
            return True
        return self._manipulator.on_mouse_move(event=event)

    def on_edit_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Route mouse release to walk-to pin commit or vertex handle manipulator."""
        if self._is_dragging_walk_to:
            self._is_dragging_walk_to = False
            if self._walk_to is not None and self._context is not None:
                old_wt_game = (
                    round(self._walk_to_drag_origin.x()),
                    round(self._scene_height - self._walk_to_drag_origin.y()),
                )
                new_wt_game = (round(self._walk_to.x()), round(self._scene_height - self._walk_to.y()))
                if old_wt_game != new_wt_game:
                    cmd = MoveHotspotGeometryCommand(
                        context=self._context,
                        hotspot_id=self._id.removeprefix("hotspot:"),
                        vertex_displacements=[],
                        walk_to_displacement=(old_wt_game, new_wt_game),
                    )
                    self._context.push_command(command=cmd)
            return True
        return self._manipulator.on_mouse_release(event=event)

    def set_zoom(self, *, zoom: float) -> None:
        """Propagate active viewport zoom to manipulator handles and walk-to pin."""
        self._zoom = max(0.01, float(zoom))
        self._manipulator.set_zoom(zoom=self._zoom)
