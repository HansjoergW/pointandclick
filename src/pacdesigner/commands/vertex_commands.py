"""Reversible commands for walkbox and hotspot vertex and polygon manipulations."""

from typing import TYPE_CHECKING, override

from pacdesigner.commands.base_command import BaseCommand
from pacframework.core.navigation.geometry import Point, Polygon

if TYPE_CHECKING:
    from pacdesigner.state.document_context import DocumentContext


class MoveWalkboxVertexCommand(BaseCommand):
    """Reversible command for modifying a single walkbox vertex coordinate."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        index: int,
        old_coord: tuple[float, float],
        new_coord: tuple[float, float],
        text: str = "Move Walkbox Vertex",
    ) -> None:
        """Initialize MoveWalkboxVertexCommand.

        Args:
            context: Reference to DocumentContext.
            index: Index of the vertex to move.
            old_coord: Previous (x, y) coordinate in game space.
            new_coord: New (x, y) coordinate in game space.
            text: Command description text.
        """
        super().__init__(context=context, text=text)
        self._index: int = index
        self._old_coord: tuple[float, float] = old_coord
        self._new_coord: tuple[float, float] = new_coord

    @override
    def redo(self) -> None:
        """Apply new coordinate to walkbox polygon."""
        self._apply_coord(coord=self._new_coord)

    @override
    def undo(self) -> None:
        """Revert back to old coordinate on walkbox polygon."""
        self._apply_coord(coord=self._old_coord)

    def _apply_coord(self, *, coord: tuple[float, float]) -> None:
        """Update walkbox vertex at index and emit signal."""
        player = self._context.scene.player
        if not player.walkbox or not player.walkbox.vertices:
            return
        verts = list(player.walkbox.vertices)
        if 0 <= self._index < len(verts):
            verts[self._index] = Point(x=coord[0], y=coord[1])
            player.walkbox = Polygon(vertices=verts)
            self._context.walkbox_changed.emit()


class MoveHotspotVertexCommand(BaseCommand):
    """Reversible command for modifying a single hotspot polygon vertex."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        hotspot_id: str,
        index: int,
        old_coord: tuple[float, float],
        new_coord: tuple[float, float],
        text: str = "Move Hotspot Vertex",
    ) -> None:
        """Initialize MoveHotspotVertexCommand.

        Args:
            context: Reference to DocumentContext.
            hotspot_id: Target hotspot identifier.
            index: Index of vertex to move.
            old_coord: Previous (x, y) coordinate in game space.
            new_coord: New (x, y) coordinate in game space.
            text: Command description text.
        """
        super().__init__(context=context, text=text)
        self._hotspot_id: str = hotspot_id
        self._index: int = index
        self._old_coord: tuple[float, float] = old_coord
        self._new_coord: tuple[float, float] = new_coord

    @override
    def redo(self) -> None:
        """Apply new coordinate to hotspot polygon."""
        self._apply_coord(coord=self._new_coord)

    @override
    def undo(self) -> None:
        """Revert back to old coordinate on hotspot polygon."""
        self._apply_coord(coord=self._old_coord)

    def _apply_coord(self, *, coord: tuple[float, float]) -> None:
        """Update hotspot vertex at index and emit signal."""
        hs = self._context.get_hotspot(hotspot_id=self._hotspot_id)
        if not hs or not hs.polygon or not hs.polygon.vertices:
            return
        verts = list(hs.polygon.vertices)
        if 0 <= self._index < len(verts):
            verts[self._index] = Point(x=coord[0], y=coord[1])
            hs.polygon = Polygon(vertices=verts)
            self._context.hotspot_changed.emit(self._hotspot_id)


class MovePolygonCommand(BaseCommand):
    """Reversible translation of an entire walkbox or hotspot polygon."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        target_type: str,  # 'walkbox' or 'hotspot'
        target_id: str | None = None,
        old_polygon: list[tuple[float, float]],
        new_polygon: list[tuple[float, float]],
        text: str = "Move Polygon",
    ) -> None:
        """Initialize MovePolygonCommand.

        Args:
            context: Reference to DocumentContext.
            target_type: 'walkbox' or 'hotspot'.
            target_id: Hotspot id if target_type is 'hotspot'.
            old_polygon: Previous coordinates list.
            new_polygon: New coordinates list.
            text: Command description text.
        """
        super().__init__(context=context, text=text)
        self._target_type: str = target_type
        self._target_id: str | None = target_id
        self._old_polygon: list[tuple[float, float]] = list(old_polygon)
        self._new_polygon: list[tuple[float, float]] = list(new_polygon)

    @override
    def redo(self) -> None:
        """Apply translated polygon coordinates."""
        self._apply_polygon(coords=self._new_polygon)

    @override
    def undo(self) -> None:
        """Revert translated polygon coordinates."""
        self._apply_polygon(coords=self._old_polygon)

    def _apply_polygon(self, *, coords: list[tuple[float, float]]) -> None:
        """Set polygon coordinates and emit corresponding change signal."""
        points = [Point(x=x, y=y) for x, y in coords]
        if self._target_type == "walkbox":
            self._context.scene.player.walkbox = Polygon(vertices=points)
            self._context.walkbox_changed.emit()
        elif self._target_type == "hotspot" and self._target_id:
            hs = self._context.get_hotspot(hotspot_id=self._target_id)
            if hs:
                hs.polygon = Polygon(vertices=points)
                self._context.hotspot_changed.emit(self._target_id)
