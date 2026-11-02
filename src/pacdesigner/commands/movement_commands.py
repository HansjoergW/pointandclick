"""Commands for modifying drawing entity movement trajectories."""

from typing import TYPE_CHECKING, override

from pacdesigner.commands.base_command import BaseCommand
from pacframework.core.navigation.controllers.ellipse import EllipseMovementConfig
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.navigation.controllers.stationary import StationaryMovementConfig
from pacframework.core.navigation.geometry import Point
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel

if TYPE_CHECKING:
    from pacdesigner.state.document_context import DocumentContext

# Type alias for drawings supporting movement
MovingDrawingModel = MovingImageDrawingModel | AnimatedSpriteDrawingModel


class ModifyPatrolWaypointsCommand(BaseCommand):
    """Command to modify patrol waypoints with discrete undo/redo support."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        drawing_id: str,
        old_waypoints: list[Point],
        new_waypoints: list[Point],
    ) -> None:
        """Initialize ModifyPatrolWaypointsCommand.

        Args:
            context: DocumentContext reference.
            drawing_id: Identifier of the owner drawing entity.
            old_waypoints: Previous list of waypoint Point objects.
            new_waypoints: New list of waypoint Point objects.
        """
        super().__init__(context=context, text=f"Modify Patrol Waypoints for {drawing_id}")
        self._drawing_id: str = drawing_id
        self._old_waypoints: list[Point] = [Point(x=p.x, y=p.y) for p in old_waypoints]
        self._new_waypoints: list[Point] = [Point(x=p.x, y=p.y) for p in new_waypoints]

    @override
    def redo(self) -> None:
        """Apply new waypoints to document drawing config."""
        self._apply_waypoints(waypoints=self._new_waypoints)

    @override
    def undo(self) -> None:
        """Revert waypoints to original state."""
        self._apply_waypoints(waypoints=self._old_waypoints)

    def _apply_waypoints(self, *, waypoints: list[Point]) -> None:
        """Internal helper to set waypoints on the target drawing."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            return
        if not isinstance(drawing.movement, PatrolMovementConfig):
            return
        drawing.movement.waypoints = [Point(x=p.x, y=p.y) for p in waypoints]
        self._context.drawing_changed.emit(self._drawing_id)


class ModifyPatrolModeCommand(BaseCommand):
    """Command to modify patrol movement traversal mode with discrete undo/redo support."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        drawing_id: str,
        old_mode: str,
        new_mode: str,
    ) -> None:
        """Initialize ModifyPatrolModeCommand.

        Args:
            context: DocumentContext reference.
            drawing_id: Identifier of the owner drawing entity.
            old_mode: Previous patrol mode string.
            new_mode: New patrol mode string.
        """
        super().__init__(context=context, text=f"Modify Patrol Mode for {drawing_id}")
        self._drawing_id: str = drawing_id
        self._old_mode: str = old_mode
        self._new_mode: str = new_mode

    @override
    def redo(self) -> None:
        """Apply new patrol mode to document drawing config."""
        self._apply_mode(mode=self._new_mode)

    @override
    def undo(self) -> None:
        """Revert patrol mode to original state."""
        self._apply_mode(mode=self._old_mode)

    def _apply_mode(self, *, mode: str) -> None:
        """Internal helper to set mode on the target drawing."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            return
        if not isinstance(drawing.movement, PatrolMovementConfig):
            return
        drawing.movement.mode = mode  # type: ignore[assignment]
        self._context.drawing_changed.emit(self._drawing_id)


class ModifyStationaryMovementCommand(BaseCommand):
    """Command to modify stationary movement parameters with discrete undo/redo support."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        drawing_id: str,
        old_position: Point,
        new_position: Point,
        old_action: str,
        new_action: str,
        old_fps: float | None,
        new_fps: float | None,
    ) -> None:
        """Initialize ModifyStationaryMovementCommand.

        Args:
            context: DocumentContext reference.
            drawing_id: Identifier of the owner drawing entity.
            old_position: Previous spawn position.
            new_position: New spawn position.
            old_action: Previous action name.
            new_action: New action name.
            old_fps: Previous FPS value.
            new_fps: New FPS value.
        """
        super().__init__(context=context, text=f"Modify Stationary Movement for {drawing_id}")
        self._drawing_id: str = drawing_id
        self._old_position: Point = Point(x=old_position.x, y=old_position.y)
        self._new_position: Point = Point(x=new_position.x, y=new_position.y)
        self._old_action: str = old_action
        self._new_action: str = new_action
        self._old_fps: float | None = old_fps
        self._new_fps: float | None = new_fps

    @override
    def redo(self) -> None:
        """Apply new stationary attributes to document drawing config."""
        self._apply(position=self._new_position, action=self._new_action, fps=self._new_fps)

    @override
    def undo(self) -> None:
        """Revert stationary attributes to original state."""
        self._apply(position=self._old_position, action=self._old_action, fps=self._old_fps)

    def _apply(self, *, position: Point, action: str, fps: float | None) -> None:
        """Internal helper to set stationary attributes on the target drawing."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            return
        if not isinstance(drawing.movement, StationaryMovementConfig):
            return
        drawing.movement.position = Point(x=position.x, y=position.y)
        drawing.movement.action = action
        drawing.movement.fps = fps
        self._context.drawing_changed.emit(self._drawing_id)


class ModifyEllipseGeometryCommand(BaseCommand):
    """Command to modify ellipse movement parameters with discrete undo/redo support."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        drawing_id: str,
        old_center: Point,
        new_center: Point,
        old_radius_x: float,
        new_radius_x: float,
        old_radius_y: float,
        new_radius_y: float,
        old_render_y_offset: float | None = None,
        new_render_y_offset: float | None = None,
    ) -> None:
        """Initialize ModifyEllipseGeometryCommand.

        Args:
            context: DocumentContext reference.
            drawing_id: Identifier of the target drawing entity.
            old_center: Previous center Point.
            new_center: New center Point.
            old_radius_x: Previous horizontal radius.
            new_radius_x: New horizontal radius.
            old_radius_y: Previous vertical radius.
            new_radius_y: New vertical radius.
            old_render_y_offset: Optional previous vertical altitude offset.
            new_render_y_offset: Optional new vertical altitude offset.
        """
        super().__init__(context=context, text=f"Modify Ellipse Geometry for {drawing_id}")
        self._drawing_id: str = drawing_id
        self._old_center: Point = Point(x=old_center.x, y=old_center.y)
        self._new_center: Point = Point(x=new_center.x, y=new_center.y)
        self._old_radius_x: float = old_radius_x
        self._new_radius_x: float = new_radius_x
        self._old_radius_y: float = old_radius_y
        self._new_radius_y: float = new_radius_y
        self._old_render_y_offset: float | None = old_render_y_offset
        self._new_render_y_offset: float | None = new_render_y_offset

    @override
    def redo(self) -> None:
        """Apply new ellipse geometry."""
        self._apply_geometry(
            center=self._new_center,
            radius_x=self._new_radius_x,
            radius_y=self._new_radius_y,
            render_y_offset=self._new_render_y_offset,
        )

    @override
    def undo(self) -> None:
        """Revert ellipse geometry back to its previous dimensions and center coordinates."""
        self._apply_geometry(
            center=self._old_center,
            radius_x=self._old_radius_x,
            radius_y=self._old_radius_y,
            render_y_offset=self._old_render_y_offset,
        )

    def _apply_geometry(
        self,
        *,
        center: Point,
        radius_x: float,
        radius_y: float,
        render_y_offset: float | None,
    ) -> None:
        """Internal helper to set ellipse parameters on target drawing."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            return
        if not isinstance(drawing.movement, EllipseMovementConfig):
            return
        drawing.movement.center = Point(x=center.x, y=center.y)
        drawing.movement.radius_x = radius_x
        drawing.movement.radius_y = radius_y
        if render_y_offset is not None:
            drawing.movement.render_y_offset = render_y_offset
        self._context.drawing_changed.emit(self._drawing_id)


class TranslateTrajectoryCommand(BaseCommand):
    """Command to rigidly shift an entity's trajectory by delta."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        drawing_id: str,
        delta_x: float,
        delta_y: float,
    ) -> None:
        """Initialize TranslateTrajectoryCommand.

        Args:
            context: DocumentContext reference.
            drawing_id: Identifier of target drawing.
            delta_x: Delta displacement along X.
            delta_y: Delta displacement along Y.
        """
        super().__init__(context=context, text=f"Translate Trajectory for {drawing_id}")
        self._drawing_id: str = drawing_id
        self._delta_x: float = delta_x
        self._delta_y: float = delta_y

    @override
    def redo(self) -> None:
        """Translate trajectory coordinates by delta."""
        self._translate(dx=self._delta_x, dy=self._delta_y)

    @override
    def undo(self) -> None:
        """Translate trajectory coordinates in reverse."""
        self._translate(dx=-self._delta_x, dy=-self._delta_y)

    def _translate(self, *, dx: float, dy: float) -> None:
        """Internal helper to apply coordinate shift."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            return
        if drawing.movement is None:
            return
        if isinstance(drawing.movement, PatrolMovementConfig):
            drawing.movement.waypoints = [Point(x=p.x + dx, y=p.y + dy) for p in drawing.movement.waypoints]
            self._context.drawing_changed.emit(self._drawing_id)
        elif isinstance(drawing.movement, EllipseMovementConfig):
            drawing.movement.center = Point(
                x=drawing.movement.center.x + dx,
                y=drawing.movement.center.y + dy,
            )
            self._context.drawing_changed.emit(self._drawing_id)
