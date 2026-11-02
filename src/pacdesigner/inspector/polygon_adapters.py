"""Adapters for adapting DocumentContext scene entities to CoordinateListAdapterProtocol."""

from collections.abc import Callable

from pacdesigner.commands.vertex_commands import (
    DeleteVertexCommand,
    InsertVertexCommand,
    MoveHotspotVertexCommand,
    MoveWalkboxVertexCommand,
    ReorderVertexCommand,
)
from pacdesigner.inspector.coordinate_list_widget import CoordinateListAdapterProtocol
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.geometry import Point, Polygon

# Type alias maintaining full backwards-compatibility with existing polygon references
PolygonAdapterProtocol = CoordinateListAdapterProtocol


class WalkboxPolygonAdapter:
    """Polygon adapter for the active scene walkbox conforming to CoordinateListAdapterProtocol."""

    def __init__(self, *, context: DocumentContext) -> None:
        """Initialize WalkboxPolygonAdapter.

        Args:
            context: Document state manager.
        """
        self._context: DocumentContext = context

    def get_coordinates(self) -> list[tuple[float, float]]:
        """Get list of walkbox vertex coordinates."""
        wb = self._context.scene.player.walkbox
        if not wb or not wb.vertices:
            return []
        return [(v.x, v.y) for v in wb.vertices]

    def get_vertices(self) -> list[tuple[float, float]]:
        """Alias for get_coordinates."""
        return self.get_coordinates()

    def update_coordinate(self, *, index: int, coord: tuple[float, float]) -> None:
        """Update walkbox vertex in-memory and emit change."""
        wb = self._context.scene.player.walkbox
        if not wb or not wb.vertices:
            return
        verts = list(wb.vertices)
        if 0 <= index < len(verts):
            verts[index] = Point(x=coord[0], y=coord[1])
            self._context.scene.player.walkbox = Polygon(vertices=verts)
            self._context.walkbox_changed.emit()

    def update_vertex(self, *, index: int, coord: tuple[float, float]) -> None:
        """Alias for update_coordinate."""
        self.update_coordinate(index=index, coord=coord)

    def min_coordinates(self) -> int:
        """Closed walkbox requires at least 3 vertices."""
        return 3

    def min_vertices(self) -> int:
        """Alias for min_coordinates."""
        return self.min_coordinates()

    def connect_changed(self, *, slot: Callable[[], None]) -> None:
        """Connect change notification signal to slot."""
        self._context.walkbox_changed.connect(slot)  # type: ignore[arg-type]

    def create_move_command(
        self,
        *,
        index: int,
        old_coord: tuple[float, float],
        new_coord: tuple[float, float],
    ) -> None:
        """Create and commit a reversible command to move a walkbox vertex."""
        cmd = MoveWalkboxVertexCommand(
            context=self._context,
            index=index,
            old_coord=old_coord,
            new_coord=new_coord,
        )
        self._context.push_command(command=cmd)

    def create_insert_command(
        self,
        *,
        index: int,
        coord: tuple[float, float],
    ) -> None:
        """Create and commit a reversible command to insert a vertex into the walkbox."""
        cmd = InsertVertexCommand(
            context=self._context,
            target_type="walkbox",
            index=index,
            coord=coord,
        )
        self._context.push_command(command=cmd)

    def create_delete_command(
        self,
        *,
        index: int,
        deleted_coord: tuple[float, float],
    ) -> None:
        """Create and commit a reversible command to delete a vertex from the walkbox."""
        cmd = DeleteVertexCommand(
            context=self._context,
            target_type="walkbox",
            index=index,
            deleted_coord=deleted_coord,
        )
        self._context.push_command(command=cmd)

    def create_reorder_command(
        self,
        *,
        from_index: int,
        to_index: int,
    ) -> None:
        """Create and commit a reversible command to reorder a walkbox vertex."""
        cmd = ReorderVertexCommand(
            context=self._context,
            target_type="walkbox",
            from_index=from_index,
            to_index=to_index,
        )
        self._context.push_command(command=cmd)


class HotspotPolygonAdapter:
    """Polygon adapter for a selected scene hotspot conforming to CoordinateListAdapterProtocol."""

    def __init__(self, *, hotspot_id: str, context: DocumentContext) -> None:
        """Initialize HotspotPolygonAdapter.

        Args:
            hotspot_id: Target hotspot ID.
            context: Document state manager.
        """
        self._hotspot_id: str = hotspot_id
        self._context: DocumentContext = context

    def get_coordinates(self) -> list[tuple[float, float]]:
        """Get list of hotspot polygon coordinates."""
        hs = self._context.get_hotspot(hotspot_id=self._hotspot_id)
        if not hs or not hs.polygon or not hs.polygon.vertices:
            return []
        return [(v.x, v.y) for v in hs.polygon.vertices]

    def get_vertices(self) -> list[tuple[float, float]]:
        """Alias for get_coordinates."""
        return self.get_coordinates()

    def update_coordinate(self, *, index: int, coord: tuple[float, float]) -> None:
        """Update hotspot vertex in-memory and emit change."""
        hs = self._context.get_hotspot(hotspot_id=self._hotspot_id)
        if not hs or not hs.polygon or not hs.polygon.vertices:
            return
        verts = list(hs.polygon.vertices)
        if 0 <= index < len(verts):
            verts[index] = Point(x=coord[0], y=coord[1])
            hs.polygon = Polygon(vertices=verts)
            self._context.hotspot_changed.emit(self._hotspot_id)

    def update_vertex(self, *, index: int, coord: tuple[float, float]) -> None:
        """Alias for update_coordinate."""
        self.update_coordinate(index=index, coord=coord)

    def min_coordinates(self) -> int:
        """Closed hotspot polygon requires at least 3 vertices."""
        return 3

    def min_vertices(self) -> int:
        """Alias for min_coordinates."""
        return self.min_coordinates()

    def connect_changed(self, *, slot: Callable[[], None]) -> None:
        """Connect change notification signal to slot."""
        self._context.hotspot_changed.connect(lambda hs_id: slot() if hs_id == self._hotspot_id else None)

    def create_move_command(
        self,
        *,
        index: int,
        old_coord: tuple[float, float],
        new_coord: tuple[float, float],
    ) -> None:
        """Create and commit a reversible command to move a hotspot vertex."""
        cmd = MoveHotspotVertexCommand(
            context=self._context,
            hotspot_id=self._hotspot_id,
            index=index,
            old_coord=old_coord,
            new_coord=new_coord,
        )
        self._context.push_command(command=cmd)

    def create_insert_command(
        self,
        *,
        index: int,
        coord: tuple[float, float],
    ) -> None:
        """Create and commit a reversible command to insert a vertex into the hotspot."""
        cmd = InsertVertexCommand(
            context=self._context,
            target_type="hotspot",
            target_id=self._hotspot_id,
            index=index,
            coord=coord,
        )
        self._context.push_command(command=cmd)

    def create_delete_command(
        self,
        *,
        index: int,
        deleted_coord: tuple[float, float],
    ) -> None:
        """Create and commit a reversible command to delete a vertex from the hotspot."""
        cmd = DeleteVertexCommand(
            context=self._context,
            target_type="hotspot",
            target_id=self._hotspot_id,
            index=index,
            deleted_coord=deleted_coord,
        )
        self._context.push_command(command=cmd)

    def create_reorder_command(
        self,
        *,
        from_index: int,
        to_index: int,
    ) -> None:
        """Create and commit a reversible command to reorder a hotspot vertex."""
        cmd = ReorderVertexCommand(
            context=self._context,
            target_type="hotspot",
            target_id=self._hotspot_id,
            from_index=from_index,
            to_index=to_index,
        )
        self._context.push_command(command=cmd)
