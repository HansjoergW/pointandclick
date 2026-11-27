"""Navigation point canvas element rendering scene entrances and player spawn pins on GuidePane."""

from collections.abc import Callable
from typing import TYPE_CHECKING

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPen

from pacdesigner.canvaspane.events import CanvasMouseEvent

if TYPE_CHECKING:
    from pacdesigner.state.document_context import DocumentContext


class NavigationPointElement:
    """Canvas element representing a player spawn point or scene entrance."""

    def __init__(
        self,
        *,
        element_id: str,
        position: QPointF,
        name: str = "",
        direction: str = "down",
        is_spawn: bool = False,
        visible: bool = True,
        on_selected: Callable[[str], None] | None = None,
        context: "DocumentContext | None" = None,
        scene_height: float = 0.0,
    ) -> None:
        """Initialize NavigationPointElement.

        Args:
            element_id: Unique identifier for the navigation point entity.
            position: Qt canvas coordinates.
            name: Human-readable display label.
            direction: Character facing direction on entrance ('up', 'down', 'left', 'right').
            is_spawn: Whether this is the default scene start spawn point.
            visible: Whether the navigation pin is visible in GuidePane.
            on_selected: Optional callback triggered on selection.
            context: Optional DocumentContext for command history dispatch.
            scene_height: Scene height for inverted-Y coordinate translation.
        """
        self._id: str = element_id
        self._position: QPointF = position
        self._name: str = name
        self._direction: str = direction
        self._is_spawn: bool = is_spawn
        self._visible: bool = visible
        self._on_selected: Callable[[str], None] | None = on_selected
        self._context: DocumentContext | None = context
        self._scene_height: float = scene_height
        self._selected: bool = False
        self._is_dragging: bool = False
        self._drag_start: QPointF = QPointF()
        self._initial_pos: QPointF = QPointF()

    @property
    def id(self) -> str:
        """Unique entity identifier."""
        return self._id

    @property
    def position(self) -> QPointF:
        """Qt canvas coordinate position."""
        return self._position

    @property
    def is_spawn(self) -> bool:
        """Whether this navigation point is the default spawn point."""
        return self._is_spawn

    @property
    def direction(self) -> str:
        """Facing direction."""
        return self._direction

    @property
    def is_visible_in_game_pane(self) -> bool:
        """Navigation markers are strictly invisible in game preview."""
        return False

    @property
    def is_visible_in_guide_pane(self) -> bool:
        """Whether this navigation pin contributes to GuidePane."""
        return self._visible

    def set_visible_in_game_pane(self, *, visible: bool) -> None:
        """Sets visibility in GamePane (no-op for navigation point element)."""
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
        return self._position.y()

    @property
    def z_index(self) -> int:
        """Z-sorting tier for elements."""
        return 30

    def draw_game_pane(self, *, painter: QPainter) -> None:
        """Navigation pins are strictly invisible on GamePane (F-DSN-CANVAS-008-C-008)."""

    def draw_guide_pane(self, *, painter: QPainter) -> None:
        """Renders entrance direction pin or spawn crosshair on GuidePane (F-DSN-CANVAS-009-C-011)."""
        if not self._visible:
            return

        x = self._position.x()
        y = self._position.y()

        if self._is_spawn:
            # Player start crosshair pin (bright cyan)
            color = QColor(0, 220, 255, 230)
            pen = QPen(color, 1.5, Qt.PenStyle.SolidLine)
            pen.setCosmetic(True)
            painter.setPen(pen)
            painter.setBrush(QBrush(color))
            painter.drawEllipse(self._position, 4.0, 4.0)
            # Subtle crosshair stems
            painter.drawLine(QPointF(x - 8.0, y), QPointF(x + 8.0, y))
            painter.drawLine(QPointF(x, y - 8.0), QPointF(x, y + 8.0))
        else:
            # Entrance marker (amber pin with directional stem)
            color = QColor(255, 210, 60, 230)
            pen = QPen(color, 1.5, Qt.PenStyle.SolidLine)
            pen.setCosmetic(True)
            painter.setPen(pen)
            painter.setBrush(QBrush(color))
            painter.drawEllipse(self._position, 3.5, 3.5)

            # Directional indicator
            dx, dy = 0.0, 0.0
            if self._direction == "up":
                dy = -10.0
            elif self._direction == "down":
                dy = 10.0
            elif self._direction == "left":
                dx = -10.0
            elif self._direction == "right":
                dx = 10.0
            if dx != 0.0 or dy != 0.0:
                dir_pen = QPen(color, 2.0, Qt.PenStyle.SolidLine)
                dir_pen.setCosmetic(True)
                painter.setPen(dir_pen)
                painter.drawLine(self._position, QPointF(x + dx, y + dy))

    def draw_edit_pane(self, *, painter: QPainter) -> None:
        """Renders interactive entrance pin handle on EditorPane."""
        px = self._position.x()
        py = self._position.y()
        r = 6.0
        pen_color = QColor(255, 215, 0) if self._selected else QColor(255, 140, 0)
        painter.setPen(QPen(pen_color, 2.0))
        painter.drawLine(QPointF(px - r, py), QPointF(px + r, py))
        painter.drawLine(QPointF(px, py - r), QPointF(px, py + r))
        painter.setBrush(QBrush(QColor(pen_color.red(), pen_color.green(), pen_color.blue(), 140)))
        painter.drawEllipse(self._position, 5.0, 5.0)

    def on_edit_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        """Hit test entrance pin handle."""
        if event.button != Qt.MouseButton.LeftButton:
            return False

        from pacdesigner.canvaspane.manipulator import _get_coord

        sx, sy = _get_coord(pos=event.scene_pos)
        dx = sx - self._position.x()
        dy = sy - self._position.y()
        if (dx * dx + dy * dy) <= 64.0:
            self._selected = True
            self._is_dragging = True
            self._drag_start = QPointF(sx, sy)
            self._initial_pos = QPointF(self._position)
            return True

        if self._selected:
            self._selected = False
            return True
        return False

    def on_edit_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Drags entrance pin handle."""
        if not self._is_dragging:
            return False

        from pacdesigner.canvaspane.manipulator import _get_coord

        sx, sy = _get_coord(pos=event.scene_pos)
        dx = sx - self._drag_start.x()
        dy = sy - self._drag_start.y()
        self._position = QPointF(self._initial_pos.x() + dx, self._initial_pos.y() + dy)
        return True

    def on_edit_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Commits atomic SetEntranceCommand on drag release."""
        if not self._is_dragging:
            return False

        self._is_dragging = False
        from pacdesigner.state.document_context import DocumentContext

        if isinstance(self._context, DocumentContext) and not self._is_spawn:
            from pacdesigner.commands.scene_property_commands import SetEntranceCommand
            from pacframework.core.interactions.models import EntranceModel
            from pacframework.core.navigation.pixel_geometry import PixelPoint

            new_game_y = round(self._scene_height - self._position.y())

            entrances = self._context.scene.player.entrances if self._context.scene.player else {}
            old_entrance = entrances.get(self._name) if entrances else None
            if old_entrance:
                new_entrance = EntranceModel(
                    position=PixelPoint(x=round(self._position.x()), y=new_game_y),
                    direction=old_entrance.direction,
                    initial_action=old_entrance.initial_action,
                )
                cmd = SetEntranceCommand(
                    context=self._context,
                    entrance_id=self._name,
                    entrance=new_entrance,
                )
                self._context.push_command(command=cmd)
        return True

    def nudge(self, *, dx: float, dy: float) -> bool:
        """Nudges entrance pin position with SetEntranceCommand."""
        if not self._selected:
            return False

        target_name = self._name or self._id
        if self._context is not None and not self._is_spawn:
            from pacdesigner.commands.scene_property_commands import SetEntranceCommand
            from pacframework.core.interactions.models import EntranceModel
            from pacframework.core.navigation.pixel_geometry import PixelPoint

            new_canvas_x = round(self._position.x() + dx)
            new_canvas_y = round(self._position.y() + dy)
            new_game_y = round(self._scene_height - new_canvas_y)

            entrances = self._context.scene.player.entrances if self._context.scene.player else {}
            old_entrance = entrances.get(target_name) if entrances else None
            if old_entrance:
                new_entrance = EntranceModel(
                    position=PixelPoint(x=new_canvas_x, y=new_game_y),
                    direction=old_entrance.direction,
                    initial_action=old_entrance.initial_action,
                )
                cmd = SetEntranceCommand(
                    context=self._context,
                    entrance_id=target_name,
                    entrance=new_entrance,
                )
                self._context.push_command(command=cmd)
                self._position = QPointF(new_canvas_x, new_canvas_y)
                return True
        return False
