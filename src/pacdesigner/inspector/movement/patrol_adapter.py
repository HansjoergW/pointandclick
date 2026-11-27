"""Adapter for editing Patrol movement waypoints via CoordinateListAdapterProtocol."""

from collections.abc import Callable

from pacdesigner.commands.movement_commands import ModifyPatrolWaypointsCommand
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel


class PatrolWaypointsAdapter:
    """Coordinate list adapter for patrol waypoints sequence."""

    def __init__(self, *, context: DocumentContext, drawing_id: str) -> None:
        """Initialize PatrolWaypointsAdapter.

        Args:
            context: Document state manager.
            drawing_id: Target drawing identifier.
        """
        self._context: DocumentContext = context
        self._drawing_id: str = drawing_id

    def _get_movement(self) -> PatrolMovementConfig | None:
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            return None
        if not isinstance(drawing.movement, PatrolMovementConfig):
            return None
        return drawing.movement

    def get_coordinates(self) -> list[tuple[int, int]]:
        """Get list of waypoint coordinates."""
        mov = self._get_movement()
        if not mov or not mov.waypoints:
            return []
        return [(p.x, p.y) for p in mov.waypoints]

    def update_coordinate(self, *, index: int, coord: tuple[int, int]) -> None:
        """Update waypoint in-memory and emit change."""
        mov = self._get_movement()
        if not mov or not mov.waypoints:
            return
        if 0 <= index < len(mov.waypoints):
            mov.waypoints[index] = PixelPoint(x=coord[0], y=coord[1])
            self._context.drawing_changed.emit(self._drawing_id)

    def min_coordinates(self) -> int:
        """Patrol trajectory requires at least 2 waypoints."""
        return 2

    def connect_changed(self, *, slot: Callable[[], None]) -> None:
        """Connect change notification signal to slot."""

        def _on_drawing_changed(*, drawing_id: str) -> None:
            if drawing_id == self._drawing_id:
                slot()

        self._context.drawing_changed.connect(lambda d_id: _on_drawing_changed(drawing_id=d_id))  # type: ignore[arg-type]

    def create_move_command(
        self,
        *,
        index: int,
        old_coord: tuple[int, int],
        new_coord: tuple[int, int],
    ) -> None:
        """Commit an atomic command to move a waypoint."""
        mov = self._get_movement()
        if not mov:
            return
        current_wps = list(mov.waypoints)
        old_wps = [PixelPoint(x=p.x, y=p.y) for p in current_wps]
        old_wps[index] = PixelPoint(x=old_coord[0], y=old_coord[1])
        new_wps = [PixelPoint(x=p.x, y=p.y) for p in current_wps]
        new_wps[index] = PixelPoint(x=new_coord[0], y=new_coord[1])

        cmd = ModifyPatrolWaypointsCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            old_waypoints=old_wps,
            new_waypoints=new_wps,
        )
        self._context.push_command(command=cmd)

    def create_insert_command(
        self,
        *,
        index: int,
        coord: tuple[int, int],
    ) -> None:
        """Commit an atomic command to insert a waypoint."""
        mov = self._get_movement()
        if not mov:
            return
        current_wps = list(mov.waypoints)
        old_wps = [PixelPoint(x=p.x, y=p.y) for p in current_wps]
        new_wps = [PixelPoint(x=p.x, y=p.y) for p in current_wps]
        new_wps.insert(index, PixelPoint(x=coord[0], y=coord[1]))

        cmd = ModifyPatrolWaypointsCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            old_waypoints=old_wps,
            new_waypoints=new_wps,
        )
        self._context.push_command(command=cmd)

    def create_delete_command(
        self,
        *,
        index: int,
        deleted_coord: tuple[int, int],
    ) -> None:
        """Commit an atomic command to delete a waypoint."""
        mov = self._get_movement()
        if not mov:
            return
        current_wps = list(mov.waypoints)
        old_wps = [PixelPoint(x=p.x, y=p.y) for p in current_wps]
        new_wps = [PixelPoint(x=p.x, y=p.y) for i, p in enumerate(current_wps) if i != index]

        cmd = ModifyPatrolWaypointsCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            old_waypoints=old_wps,
            new_waypoints=new_wps,
        )
        self._context.push_command(command=cmd)

    def create_reorder_command(
        self,
        *,
        from_index: int,
        to_index: int,
    ) -> None:
        """Commit an atomic command to reorder a waypoint."""
        mov = self._get_movement()
        if not mov:
            return
        current_wps = list(mov.waypoints)
        old_wps = [PixelPoint(x=p.x, y=p.y) for p in current_wps]
        new_wps = [PixelPoint(x=p.x, y=p.y) for p in current_wps]
        item = new_wps.pop(from_index)
        new_wps.insert(to_index, item)

        cmd = ModifyPatrolWaypointsCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            old_waypoints=old_wps,
            new_waypoints=new_wps,
        )
        self._context.push_command(command=cmd)
