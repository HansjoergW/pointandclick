"""Undo and Redo command pattern implementations for the Visual Scene Editor.

Enables reversible state changes across walkbox and hotspot mutations.
"""

from typing import TYPE_CHECKING, Protocol

from pacframework.core.navigation.geometry import Point

if TYPE_CHECKING:
    from pacframework.editor.state.editor_context import EditorContext


class EditorCommand(Protocol):
    """Protocol for all undoable editor commands."""

    def execute(self) -> None:
        """Apply the command modification."""
        ...

    def undo(self) -> None:
        """Revert the command modification."""
        ...


class MoveWalkboxVertexCommand:
    """Command encapsulating moving a walkbox vertex."""

    def __init__(
        self,
        *,
        context: EditorContext,
        vertex_index: int,
        old_point: Point,
        new_point: Point,
    ) -> None:
        """Initialize MoveWalkboxVertexCommand.

        Args:
            context: The target EditorContext.
            vertex_index: Index of the vertex moved.
            old_point: Coordinates before the move.
            new_point: Coordinates after the move.
        """
        self._context = context
        self._vertex_index = vertex_index
        self._old_point = old_point
        self._new_point = new_point

    def execute(self) -> None:
        """Apply the new vertex position."""
        self._context.move_walkbox_vertex(index=self._vertex_index, new_point=self._new_point, record_undo=False)

    def undo(self) -> None:
        """Revert back to the old vertex position."""
        self._context.move_walkbox_vertex(index=self._vertex_index, new_point=self._old_point, record_undo=False)


class InsertWalkboxVertexCommand:
    """Command encapsulating inserting a new walkbox vertex."""

    def __init__(
        self,
        *,
        context: EditorContext,
        inserted_index: int,
        point: Point,
    ) -> None:
        """Initialize InsertWalkboxVertexCommand.

        Args:
            context: The target EditorContext.
            inserted_index: The index where the vertex was placed.
            point: The point coordinates inserted.
        """
        self._context = context
        self._inserted_index = inserted_index
        self._point = point

    def execute(self) -> None:
        """Insert the vertex into the walkbox."""
        after_index = self._inserted_index - 1
        self._context.insert_walkbox_vertex(after_index=after_index, point=self._point, record_undo=False)

    def undo(self) -> None:
        """Remove the inserted vertex from the walkbox."""
        self._context.remove_walkbox_vertex(index=self._inserted_index, record_undo=False)


class RemoveWalkboxVertexCommand:
    """Command encapsulating removing a walkbox vertex."""

    def __init__(
        self,
        *,
        context: EditorContext,
        removed_index: int,
        removed_point: Point,
    ) -> None:
        """Initialize RemoveWalkboxVertexCommand.

        Args:
            context: The target EditorContext.
            removed_index: Index where the vertex was located.
            removed_point: Coordinates of the removed vertex.
        """
        self._context = context
        self._removed_index = removed_index
        self._removed_point = removed_point

    def execute(self) -> None:
        """Remove the vertex from the walkbox."""
        self._context.remove_walkbox_vertex(index=self._removed_index, record_undo=False)

    def undo(self) -> None:
        """Re-insert the vertex at its original position."""
        after_index = self._removed_index - 1
        self._context.insert_walkbox_vertex(after_index=after_index, point=self._removed_point, record_undo=False)


class MoveHotspotVertexCommand:
    """Command encapsulating moving a hotspot polygon vertex."""

    def __init__(
        self,
        *,
        context: EditorContext,
        hotspot_id: str,
        vertex_index: int,
        old_point: Point,
        new_point: Point,
    ) -> None:
        """Initialize MoveHotspotVertexCommand.

        Args:
            context: The target EditorContext.
            hotspot_id: ID of the modified hotspot.
            vertex_index: Index of the vertex moved.
            old_point: Coordinates before the move.
            new_point: Coordinates after the move.
        """
        self._context = context
        self._hotspot_id = hotspot_id
        self._vertex_index = vertex_index
        self._old_point = old_point
        self._new_point = new_point

    def execute(self) -> None:
        """Apply the new hotspot vertex coordinates."""
        self._context.move_hotspot_vertex(
            hotspot_id=self._hotspot_id,
            vertex_index=self._vertex_index,
            new_point=self._new_point,
            record_undo=False,
        )

    def undo(self) -> None:
        """Revert back to the old hotspot vertex coordinates."""
        self._context.move_hotspot_vertex(
            hotspot_id=self._hotspot_id,
            vertex_index=self._vertex_index,
            new_point=self._old_point,
            record_undo=False,
        )


class CommandHistory:
    """Maintains an undo and redo stack of EditorCommands."""

    def __init__(self, *, max_depth: int = 100) -> None:
        """Initialize CommandHistory.

        Args:
            max_depth: Maximum number of undoable actions kept in history.
        """
        self._max_depth = max_depth
        self._undo_stack: list[EditorCommand] = []
        self._redo_stack: list[EditorCommand] = []

    @property
    def can_undo(self) -> bool:
        """Whether there are actions to undo."""
        return len(self._undo_stack) > 0

    @property
    def can_redo(self) -> bool:
        """Whether there are actions to redo."""
        return len(self._redo_stack) > 0

    def push(self, *, command: EditorCommand) -> None:
        """Push a newly executed command onto the undo stack and clear redo.

        Args:
            command: The command that was executed.
        """
        self._undo_stack.append(command)
        if len(self._undo_stack) > self._max_depth:
            self._undo_stack.pop(0)
        self._redo_stack.clear()

    def undo(self) -> bool:
        """Revert the most recent command on the undo stack.

        Returns:
            True if an action was undone, False otherwise.
        """
        if not self._undo_stack:
            return False
        cmd = self._undo_stack.pop()
        cmd.undo()
        self._redo_stack.append(cmd)
        return True

    def redo(self) -> bool:
        """Re-apply the most recently undone command on the redo stack.

        Returns:
            True if an action was redone, False otherwise.
        """
        if not self._redo_stack:
            return False
        cmd = self._redo_stack.pop()
        cmd.execute()
        self._undo_stack.append(cmd)
        return True

    def clear(self) -> None:
        """Clear both undo and redo stacks."""
        self._undo_stack.clear()
        self._redo_stack.clear()
