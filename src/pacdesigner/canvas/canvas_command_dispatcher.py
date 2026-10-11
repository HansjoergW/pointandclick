"""CanvasCommandDispatcher coordinating QUndoCommand construction for vertex and polygon manipulations."""

from typing import TYPE_CHECKING, Protocol

from pacdesigner.canvas.items.walkbox_item import VertexHandleItem
from pacdesigner.commands.vertex_commands import (
    MoveHotspotVertexCommand,
    MoveMultipleVerticesCommand,
    MovePolygonCommand,
    MoveWalkboxVertexCommand,
)

if TYPE_CHECKING:
    from pacdesigner.state.document_context import DocumentContext


class CoordinateConverter(Protocol):
    """Protocol for converting between Qt scene and game coordinates."""

    def to_game_coords(self, *, x: float, y: float) -> tuple[float, float]:
        """Convert Qt scene coordinate to game coordinate."""
        ...


class CanvasCommandDispatcher:
    """Constructs and pushes reversible QUndoCommands for canvas item modifications."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        converter: CoordinateConverter,
    ) -> None:
        """Initialize CanvasCommandDispatcher.

        Args:
            context: Document context containing the QUndoStack.
            converter: Object converting Qt coordinates to game coordinates.
        """
        self._context: DocumentContext = context
        self._converter: CoordinateConverter = converter

    def commit_walkbox_vertex(
        self,
        *,
        index: int,
        old_qt: tuple[float, float],
        new_qt: tuple[float, float],
        selected_handles: list[VertexHandleItem],
    ) -> None:
        """Commit walkbox vertex displacement, automatically aggregating multi-selection if applicable.

        Args:
            index: Primary vertex index that was clicked.
            old_qt: Drag start position of the clicked vertex in Qt coordinates.
            new_qt: Final position of the clicked vertex in Qt coordinates.
            selected_handles: Currently selected vertex handles on the canvas.
        """
        moved_handles = [h for h in selected_handles if h._drag_start_pos is not None and h.pos() != h._drag_start_pos]

        if len(moved_handles) > 1:
            displacements: list[tuple[int, tuple[float, float], tuple[float, float]]] = []
            for h in moved_handles:
                start_p = h._drag_start_pos
                if start_p is not None:
                    og = self._converter.to_game_coords(x=start_p.x(), y=start_p.y())
                    ng = self._converter.to_game_coords(x=h.pos().x(), y=h.pos().y())
                    displacements.append((h.vertex_index, og, ng))
                    h._drag_start_pos = None  # Consume drag start pos
            cmd = MoveMultipleVerticesCommand(
                context=self._context,
                target_type="walkbox",
                displacements=displacements,
                text="Move Walkbox Vertices",
            )
            self._context.push_command(command=cmd)
            return

        old_game = self._converter.to_game_coords(x=old_qt[0], y=old_qt[1])
        new_game = self._converter.to_game_coords(x=new_qt[0], y=new_qt[1])
        cmd = MoveWalkboxVertexCommand(
            context=self._context,
            index=index,
            old_coord=old_game,
            new_coord=new_game,
        )
        self._context.push_command(command=cmd)

    def commit_hotspot_vertex(
        self,
        *,
        hotspot_id: str,
        index: int,
        old_qt: tuple[float, float],
        new_qt: tuple[float, float],
        selected_handles: list[VertexHandleItem],
    ) -> None:
        """Commit hotspot vertex displacement, automatically aggregating multi-selection if applicable.

        Args:
            hotspot_id: Hotspot identifier.
            index: Primary vertex index that was clicked.
            old_qt: Drag start position of the clicked vertex in Qt coordinates.
            new_qt: Final position of the clicked vertex in Qt coordinates.
            selected_handles: Currently selected vertex handles on the canvas.
        """
        moved_handles = [h for h in selected_handles if h._drag_start_pos is not None and h.pos() != h._drag_start_pos]

        if len(moved_handles) > 1:
            displacements: list[tuple[int, tuple[float, float], tuple[float, float]]] = []
            for h in moved_handles:
                start_p = h._drag_start_pos
                if start_p is not None:
                    og = self._converter.to_game_coords(x=start_p.x(), y=start_p.y())
                    ng = self._converter.to_game_coords(x=h.pos().x(), y=h.pos().y())
                    displacements.append((h.vertex_index, og, ng))
                    h._drag_start_pos = None  # Consume drag start pos
            cmd = MoveMultipleVerticesCommand(
                context=self._context,
                target_type="hotspot",
                target_id=hotspot_id,
                displacements=displacements,
                text=f"Move Hotspot {hotspot_id} Vertices",
            )
            self._context.push_command(command=cmd)
            return

        old_game = self._converter.to_game_coords(x=old_qt[0], y=old_qt[1])
        new_game = self._converter.to_game_coords(x=new_qt[0], y=new_qt[1])
        cmd = MoveHotspotVertexCommand(
            context=self._context,
            hotspot_id=hotspot_id,
            index=index,
            old_coord=old_game,
            new_coord=new_game,
        )
        self._context.push_command(command=cmd)

    def commit_hotspot_polygon(
        self,
        *,
        hotspot_id: str,
        old_qt: list[tuple[float, float]],
        new_qt: list[tuple[float, float]],
    ) -> None:
        """Commit whole-polygon displacement command for a hotspot.

        Args:
            hotspot_id: Hotspot identifier.
            old_qt: Pre-drag polygon vertices in Qt coordinates.
            new_qt: Post-drag polygon vertices in Qt coordinates.
        """
        old_game = [self._converter.to_game_coords(x=x, y=y) for x, y in old_qt]
        new_game = [self._converter.to_game_coords(x=x, y=y) for x, y in new_qt]
        cmd = MovePolygonCommand(
            context=self._context,
            target_type="hotspot",
            target_id=hotspot_id,
            old_polygon=old_game,
            new_polygon=new_game,
        )
        self._context.push_command(command=cmd)
