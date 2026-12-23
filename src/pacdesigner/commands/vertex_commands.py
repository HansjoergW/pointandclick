"""Reversible commands for walkbox and hotspot vertex and polygon manipulations."""

from typing import TYPE_CHECKING, override

from pacdesigner.commands.base_command import BaseCommand
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon

if TYPE_CHECKING:
    from pacdesigner.state.document_context import DocumentContext


class MoveMultipleVerticesCommand(BaseCommand):
    """Reversible command translating multiple vertices simultaneously."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        target_type: str,  # 'walkbox' or 'hotspot'
        target_id: str | None = None,
        displacements: list[tuple[int, tuple[int, int], tuple[int, int]]],
        text: str = "Move Vertices",
    ) -> None:
        """Initialize MoveMultipleVerticesCommand.

        Args:
            context: Reference to DocumentContext.
            target_type: 'walkbox' or 'hotspot'.
            target_id: Hotspot id if target_type is 'hotspot'.
            displacements: List of (index, old_coord, new_coord).
            text: Command description text.
        """
        super().__init__(context=context, text=text)
        self._target_type: str = target_type
        self._target_id: str | None = target_id
        self._displacements: list[tuple[int, tuple[int, int], tuple[int, int]]] = [
            (idx, (round(old[0]), round(old[1])), (round(new[0]), round(new[1]))) for idx, old, new in displacements
        ]

    @override
    def redo(self) -> None:
        """Apply new coordinates to all displaced vertices."""
        self._apply(use_new=True)

    @override
    def undo(self) -> None:
        """Revert back to old coordinates on all displaced vertices."""
        self._apply(use_new=False)

    def _resolve_walkbox(self):
        """Resolve target WalkboxModel by target_id (falling back to first walkbox if unset)."""
        if self._target_id:
            return self._context.get_walkbox(walkbox_id=self._target_id)
        walkboxes = self._context.scene.player.walkboxes
        return walkboxes[0] if walkboxes else None

    def _apply(self, *, use_new: bool) -> None:
        """Apply target coordinates to walkbox or hotspot."""
        if self._target_type == "walkbox":
            wb = self._resolve_walkbox()
            if wb is None or not wb.polygon.vertices:
                return
            verts = list(wb.polygon.vertices)
            for idx, old_coord, new_coord in self._displacements:
                coord = new_coord if use_new else old_coord
                if 0 <= idx < len(verts):
                    verts[idx] = PixelPoint(x=coord[0], y=coord[1])
            wb.polygon = PixelPolygon(vertices=verts)
            self._context.walkbox_changed.emit()
        elif self._target_type == "hotspot" and self._target_id:
            hs = self._context.get_hotspot(hotspot_id=self._target_id)
            if not hs or not hs.polygon or not hs.polygon.vertices:
                return
            verts = list(hs.polygon.vertices)
            for idx, old_coord, new_coord in self._displacements:
                coord = new_coord if use_new else old_coord
                if 0 <= idx < len(verts):
                    verts[idx] = PixelPoint(x=coord[0], y=coord[1])
            hs.polygon = PixelPolygon(vertices=verts)
            self._context.hotspot_changed.emit(self._target_id)


class MoveWalkboxVertexCommand(MoveMultipleVerticesCommand):
    """Reversible command for modifying a single walkbox vertex coordinate."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        index: int,
        old_coord: tuple[int, int],
        new_coord: tuple[int, int],
        walkbox_id: str | None = None,
        text: str = "Move Walkbox Vertex",
    ) -> None:
        """Initialize MoveWalkboxVertexCommand."""
        super().__init__(
            context=context,
            target_type="walkbox",
            target_id=walkbox_id,
            displacements=[(index, old_coord, new_coord)],
            text=text,
        )

    @override
    def redo(self) -> None:
        """Apply new coordinate to walkbox."""
        super().redo()

    @override
    def undo(self) -> None:
        """Revert back to old coordinate on walkbox."""
        super().undo()


class MoveHotspotVertexCommand(MoveMultipleVerticesCommand):
    """Reversible command for modifying a single hotspot polygon vertex."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        hotspot_id: str,
        index: int,
        old_coord: tuple[int, int],
        new_coord: tuple[int, int],
        text: str = "Move Hotspot Vertex",
    ) -> None:
        """Initialize MoveHotspotVertexCommand."""
        super().__init__(
            context=context,
            target_type="hotspot",
            target_id=hotspot_id,
            displacements=[(index, old_coord, new_coord)],
            text=text,
        )

    @override
    def redo(self) -> None:
        """Apply new coordinate to hotspot."""
        super().redo()

    @override
    def undo(self) -> None:
        """Revert back to old coordinate on hotspot."""
        super().undo()


class InsertVertexCommand(BaseCommand):
    """Reversible command inserting a vertex into a walkbox or hotspot polygon."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        target_type: str,
        target_id: str | None = None,
        index: int,
        coord: tuple[int, int],
        text: str = "Insert Vertex",
    ) -> None:
        """Initialize InsertVertexCommand.

        Args:
            context: Reference to DocumentContext.
            target_type: 'walkbox' or 'hotspot'.
            target_id: Hotspot id if target_type is 'hotspot'.
            index: Insertion index.
            coord: (x, y) integer virtual-pixel coordinate.
            text: Command description text.
        """
        super().__init__(context=context, text=text)
        self._target_type: str = target_type
        self._target_id: str | None = target_id
        self._index: int = index
        self._coord: tuple[int, int] = (round(coord[0]), round(coord[1]))

    @override
    def redo(self) -> None:
        """Insert vertex at index."""
        self._insert()

    @override
    def undo(self) -> None:
        """Remove inserted vertex at index."""
        self._remove()

    def _insert(self) -> None:
        new_pt = PixelPoint(x=self._coord[0], y=self._coord[1])
        if self._target_type == "walkbox":
            wb = (
                self._context.get_walkbox(walkbox_id=self._target_id)
                if self._target_id
                else (self._context.scene.player.walkboxes[0] if self._context.scene.player.walkboxes else None)
            )
            if wb is None:
                return
            verts = list(wb.polygon.vertices)
            verts.insert(self._index, new_pt)
            wb.polygon = PixelPolygon(vertices=verts)
            self._context.walkbox_changed.emit()
        elif self._target_type == "hotspot" and self._target_id:
            hs = self._context.get_hotspot(hotspot_id=self._target_id)
            if hs and hs.polygon:
                verts = list(hs.polygon.vertices)
                verts.insert(self._index, new_pt)
                hs.polygon = PixelPolygon(vertices=verts)
                self._context.hotspot_changed.emit(self._target_id)

    def _remove(self) -> None:
        if self._target_type == "walkbox":
            wb = (
                self._context.get_walkbox(walkbox_id=self._target_id)
                if self._target_id
                else (self._context.scene.player.walkboxes[0] if self._context.scene.player.walkboxes else None)
            )
            if wb is not None and len(wb.polygon.vertices) > 3 and 0 <= self._index < len(wb.polygon.vertices):
                verts = list(wb.polygon.vertices)
                verts.pop(self._index)
                wb.polygon = PixelPolygon(vertices=verts)
                self._context.walkbox_changed.emit()
        elif self._target_type == "hotspot" and self._target_id:
            hs = self._context.get_hotspot(hotspot_id=self._target_id)
            if hs and hs.polygon and len(hs.polygon.vertices) > 3 and 0 <= self._index < len(hs.polygon.vertices):
                verts = list(hs.polygon.vertices)
                verts.pop(self._index)
                hs.polygon = PixelPolygon(vertices=verts)
                self._context.hotspot_changed.emit(self._target_id)


class DeleteVertexCommand(BaseCommand):
    """Reversible command deleting a vertex from a walkbox or hotspot polygon."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        target_type: str,
        target_id: str | None = None,
        index: int,
        deleted_coord: tuple[int, int],
        text: str = "Delete Vertex",
    ) -> None:
        """Initialize DeleteVertexCommand.

        Args:
            context: Reference to DocumentContext.
            target_type: 'walkbox' or 'hotspot'.
            target_id: Hotspot id if target_type is 'hotspot'.
            index: Deletion index.
            deleted_coord: Previous (x, y) integer virtual-pixel coordinate.
            text: Command description text.
        """
        super().__init__(context=context, text=text)
        self._target_type: str = target_type
        self._target_id: str | None = target_id
        self._index: int = index
        self._deleted_coord: tuple[int, int] = (round(deleted_coord[0]), round(deleted_coord[1]))

    @override
    def redo(self) -> None:
        """Delete vertex at index."""
        if self._target_type == "walkbox":
            wb = (
                self._context.get_walkbox(walkbox_id=self._target_id)
                if self._target_id
                else (self._context.scene.player.walkboxes[0] if self._context.scene.player.walkboxes else None)
            )
            if wb is not None and len(wb.polygon.vertices) > 3 and 0 <= self._index < len(wb.polygon.vertices):
                verts = list(wb.polygon.vertices)
                verts.pop(self._index)
                wb.polygon = PixelPolygon(vertices=verts)
                self._context.walkbox_changed.emit()
        elif self._target_type == "hotspot" and self._target_id:
            hs = self._context.get_hotspot(hotspot_id=self._target_id)
            if hs and hs.polygon and len(hs.polygon.vertices) > 3 and 0 <= self._index < len(hs.polygon.vertices):
                verts = list(hs.polygon.vertices)
                verts.pop(self._index)
                hs.polygon = PixelPolygon(vertices=verts)
                self._context.hotspot_changed.emit(self._target_id)

    @override
    def undo(self) -> None:
        """Restore deleted vertex at index."""
        old_pt = PixelPoint(x=self._deleted_coord[0], y=self._deleted_coord[1])
        if self._target_type == "walkbox":
            wb = (
                self._context.get_walkbox(walkbox_id=self._target_id)
                if self._target_id
                else (self._context.scene.player.walkboxes[0] if self._context.scene.player.walkboxes else None)
            )
            if wb is None:
                return
            verts = list(wb.polygon.vertices)
            verts.insert(self._index, old_pt)
            wb.polygon = PixelPolygon(vertices=verts)
            self._context.walkbox_changed.emit()
        elif self._target_type == "hotspot" and self._target_id:
            hs = self._context.get_hotspot(hotspot_id=self._target_id)
            if hs and hs.polygon:
                verts = list(hs.polygon.vertices)
                verts.insert(self._index, old_pt)
                hs.polygon = PixelPolygon(vertices=verts)
                self._context.hotspot_changed.emit(self._target_id)


class ReorderVertexCommand(BaseCommand):
    """Reversible command reordering a vertex position in sequence."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        target_type: str,
        target_id: str | None = None,
        from_index: int,
        to_index: int,
        text: str = "Reorder Vertex",
    ) -> None:
        """Initialize ReorderVertexCommand.

        Args:
            context: Reference to DocumentContext.
            target_type: 'walkbox' or 'hotspot'.
            target_id: Hotspot id if target_type is 'hotspot'.
            from_index: Origin index.
            to_index: Destination index.
            text: Command description text.
        """
        super().__init__(context=context, text=text)
        self._target_type: str = target_type
        self._target_id: str | None = target_id
        self._from_index: int = from_index
        self._to_index: int = to_index

    @override
    def redo(self) -> None:
        """Move vertex from from_index to to_index."""
        self._move(src=self._from_index, dst=self._to_index)

    @override
    def undo(self) -> None:
        """Move vertex from to_index back to from_index."""
        self._move(src=self._to_index, dst=self._from_index)

    def _move(self, *, src: int, dst: int) -> None:
        if self._target_type == "walkbox":
            wb = (
                self._context.get_walkbox(walkbox_id=self._target_id)
                if self._target_id
                else (self._context.scene.player.walkboxes[0] if self._context.scene.player.walkboxes else None)
            )
            if wb is not None and 0 <= src < len(wb.polygon.vertices) and 0 <= dst < len(wb.polygon.vertices):
                verts = list(wb.polygon.vertices)
                item = verts.pop(src)
                verts.insert(dst, item)
                wb.polygon = PixelPolygon(vertices=verts)
                self._context.walkbox_changed.emit()
        elif self._target_type == "hotspot" and self._target_id:
            hs = self._context.get_hotspot(hotspot_id=self._target_id)
            if hs and hs.polygon and 0 <= src < len(hs.polygon.vertices) and 0 <= dst < len(hs.polygon.vertices):
                verts = list(hs.polygon.vertices)
                item = verts.pop(src)
                verts.insert(dst, item)
                hs.polygon = PixelPolygon(vertices=verts)
                self._context.hotspot_changed.emit(self._target_id)
