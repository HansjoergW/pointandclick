"""Reversible QUndoCommands for creating, updating, and deleting scene walkboxes."""

from __future__ import annotations

from typing import TYPE_CHECKING, override

from pacdesigner.commands.base_command import BaseCommand
from pacframework.core.scene.models import WalkboxModel

if TYPE_CHECKING:
    from pacdesigner.state.document_context import DocumentContext


class AddWalkboxCommand(BaseCommand):
    """Reversible command creating a WalkboxModel in the active scene."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        walkbox: WalkboxModel,
        text: str = "Add Walkbox",
    ) -> None:
        """Initialize AddWalkboxCommand.

        Args:
            context: Active DocumentContext.
            walkbox: WalkboxModel to add.
            text: Human-readable undo description.
        """
        super().__init__(context=context, text=text)
        self._walkbox: WalkboxModel = walkbox.model_copy(deep=True)

    @override
    def redo(self) -> None:
        """Add the walkbox and select it in DocumentContext."""
        self._context.add_walkbox(walkbox=self._walkbox)
        self._context.set_selection(item_id=f"walkbox:{self._walkbox.id}")

    @override
    def undo(self) -> None:
        """Remove the previously added walkbox."""
        self._context.remove_walkbox(walkbox_id=self._walkbox.id)


class UpdateWalkboxPropertyCommand(BaseCommand):
    """Reversible command updating id and/or enabled_if of an existing WalkboxModel."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        old_walkbox: WalkboxModel,
        new_walkbox: WalkboxModel,
        text: str = "Update Walkbox",
    ) -> None:
        """Initialize UpdateWalkboxPropertyCommand.

        Args:
            context: Active DocumentContext.
            old_walkbox: Snapshot prior to mutation.
            new_walkbox: Snapshot after mutation.
            text: Human-readable undo description.
        """
        super().__init__(context=context, text=text)
        self._old_walkbox: WalkboxModel = old_walkbox.model_copy(deep=True)
        self._new_walkbox: WalkboxModel = new_walkbox.model_copy(deep=True)

    @override
    def redo(self) -> None:
        """Apply updated walkbox properties."""
        self._context.update_walkbox_properties(
            walkbox_id=self._old_walkbox.id,
            new_id=self._new_walkbox.id,
            enabled_if=self._new_walkbox.enabled_if,
        )

    @override
    def undo(self) -> None:
        """Restore previous walkbox properties."""
        self._context.update_walkbox_properties(
            walkbox_id=self._new_walkbox.id,
            new_id=self._old_walkbox.id,
            enabled_if=self._old_walkbox.enabled_if,
        )


class DeleteWalkboxCommand(BaseCommand):
    """Reversible command deleting a WalkboxModel from the active scene."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        walkbox_id: str,
        text: str = "Delete Walkbox",
    ) -> None:
        """Initialize DeleteWalkboxCommand.

        Args:
            context: Active DocumentContext.
            walkbox_id: Identifier of the walkbox to delete.
            text: Human-readable undo description.
        """
        super().__init__(context=context, text=text)
        self._walkbox_id: str = walkbox_id
        self._removed_index: int | None = None
        self._removed_walkbox: WalkboxModel | None = None

    @override
    def redo(self) -> None:
        """Remove the walkbox and capture its index for undo restoration."""
        removed = self._context.remove_walkbox(walkbox_id=self._walkbox_id)
        if removed is not None:
            self._removed_index, self._removed_walkbox = removed

    @override
    def undo(self) -> None:
        """Restore the deleted walkbox at its original list index."""
        if self._removed_walkbox is not None:
            self._context.add_walkbox(
                walkbox=self._removed_walkbox,
                index=self._removed_index,
            )


__all__ = [
    "AddWalkboxCommand",
    "DeleteWalkboxCommand",
    "UpdateWalkboxPropertyCommand",
]
