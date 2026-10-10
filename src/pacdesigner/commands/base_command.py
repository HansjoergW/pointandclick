"""Base command wrapper inheriting from PySide6 QUndoCommand."""

from typing import TYPE_CHECKING, override

from PySide6.QtGui import QUndoCommand

if TYPE_CHECKING:
    from pacdesigner.state.document_context import DocumentContext


class BaseCommand(QUndoCommand):
    """Base command providing typed reference to DocumentContext."""

    def __init__(self, *, context: "DocumentContext", text: str = "") -> None:
        """Initialize BaseCommand.

        Args:
            context: Reference to DocumentContext.
            text: Human-readable command description.
        """
        super().__init__(text)
        self._context: DocumentContext = context

    @property
    def context(self) -> "DocumentContext":
        """Get the DocumentContext."""
        return self._context

    @override
    def redo(self) -> None:
        """Execute or re-execute the command."""
        raise NotImplementedError

    @override
    def undo(self) -> None:
        """Revert the command effects."""
        raise NotImplementedError
