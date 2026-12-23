"""Adapters for adapting DocumentContext scene entities to CoordinateListAdapterProtocol."""

from collections.abc import Callable

from pacdesigner.commands.vertex_commands import (
    DeleteVertexCommand,
    InsertVertexCommand,
    MoveHotspotVertexCommand,
    MoveWalkboxVertexCommand,
    ReorderVertexCommand,
)
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon


class WalkboxPolygonAdapter:
    """Polygon adapter for a named scene walkbox conforming to CoordinateListAdapterProtocol."""

    def __init__(self, *, context: DocumentContext, walkbox_id: str | None = None) -> None:
        """Initialize WalkboxPolygonAdapter.

        Args:
            context: Document state manager.
            walkbox_id: Identifier of the target WalkboxModel (defaults to first walkbox if omitted).
        """
        self._context: DocumentContext = context
        self.walkbox_id: str = walkbox_id or (
            context.scene.player.walkboxes[0].id if context.scene.player.walkboxes else ""
        )

    def get_coordinates(self) -> list[tuple[int, int]]:
        """Get list of walkbox vertex coordinates."""
        wb = self._context.get_walkbox(walkbox_id=self.walkbox_id)
        if not wb or not wb.polygon.vertices:
            return []
        return [(v.x, v.y) for v in wb.polygon.vertices]

    def update_coordinate(self, *, index: int, coord: tuple[int, int]) -> None:
        """Update walkbox vertex in-memory and emit change."""
        wb = self._context.get_walkbox(walkbox_id=self.walkbox_id)
        if not wb or not wb.polygon.vertices:
            return
        verts = list(wb.polygon.vertices)
        if 0 <= index < len(verts):
            verts[index] = PixelPoint(x=coord[0], y=coord[1])
            wb.polygon = PixelPolygon(vertices=verts)
            self._context.walkbox_changed.emit()

    def min_coordinates(self) -> int:
        """Closed walkbox requires at least 3 vertices."""
        return 3

    def connect_changed(self, *, slot: Callable[[], None]) -> None:
        """Connect change notification signal to slot."""
        self._context.walkbox_changed.connect(slot)  # type: ignore[arg-type]

    def create_move_command(
        self,
        *,
        index: int,
        old_coord: tuple[int, int],
        new_coord: tuple[int, int],
    ) -> None:
        """Create and commit a reversible command to move a walkbox vertex."""
        cmd = MoveWalkboxVertexCommand(
            context=self._context,
            walkbox_id=self.walkbox_id,
            index=index,
            old_coord=old_coord,
            new_coord=new_coord,
        )
        self._context.push_command(command=cmd)

    def create_insert_command(
        self,
        *,
        index: int,
        coord: tuple[int, int],
    ) -> None:
        """Create and commit a reversible command to insert a vertex into the walkbox."""
        cmd = InsertVertexCommand(
            context=self._context,
            target_type="walkbox",
            target_id=self.walkbox_id,
            index=index,
            coord=coord,
        )
        self._context.push_command(command=cmd)

    def create_delete_command(
        self,
        *,
        index: int,
        deleted_coord: tuple[int, int],
    ) -> None:
        """Create and commit a reversible command to delete a vertex from the walkbox."""
        cmd = DeleteVertexCommand(
            context=self._context,
            target_type="walkbox",
            target_id=self.walkbox_id,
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
            target_id=self.walkbox_id,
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

    def get_coordinates(self) -> list[tuple[int, int]]:
        """Get list of hotspot polygon coordinates."""
        hs = self._context.get_hotspot(hotspot_id=self._hotspot_id)
        if not hs or not hs.polygon or not hs.polygon.vertices:
            return []
        return [(v.x, v.y) for v in hs.polygon.vertices]

    def update_coordinate(self, *, index: int, coord: tuple[int, int]) -> None:
        """Update hotspot vertex in-memory and emit change."""
        hs = self._context.get_hotspot(hotspot_id=self._hotspot_id)
        if not hs or not hs.polygon or not hs.polygon.vertices:
            return
        verts = list(hs.polygon.vertices)
        if 0 <= index < len(verts):
            verts[index] = PixelPoint(x=coord[0], y=coord[1])
            hs.polygon = PixelPolygon(vertices=verts)
            self._context.hotspot_changed.emit(self._hotspot_id)

    def min_coordinates(self) -> int:
        """Closed hotspot polygon requires at least 3 vertices."""
        return 3

    def connect_changed(self, *, slot: Callable[[], None]) -> None:
        """Connect change notification signal to slot."""
        self._context.hotspot_changed.connect(lambda hs_id: slot() if hs_id == self._hotspot_id else None)

    def create_move_command(
        self,
        *,
        index: int,
        old_coord: tuple[int, int],
        new_coord: tuple[int, int],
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
        coord: tuple[int, int],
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
        deleted_coord: tuple[int, int],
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
