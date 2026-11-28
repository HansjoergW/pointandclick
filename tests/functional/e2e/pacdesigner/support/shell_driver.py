"""Shell, menu bar, toolbar, undo/redo, and project I/O driver mixin."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pacdesigner.app.main_window import MainWindow
    from pacdesigner.state.document_context import DocumentContext


class ShellDriverMixin:
    """Driver actions for MainWindow shell, menus, toolbar, undo/redo, and project I/O."""

    _window: "MainWindow"
    _context: "DocumentContext"

    def _pace(self, message: str | None = None) -> None: ...

    def undo(self) -> None:
        """Trigger undo on DocumentContext undo stack."""
        self._context.undo_stack.undo()
        self._pace("Triggered Undo")

    def redo(self) -> None:
        """Trigger redo on DocumentContext undo stack."""
        self._context.undo_stack.redo()
        self._pace("Triggered Redo")

    def is_dirty(self) -> bool:
        """Return True if document currently has unsaved changes."""
        return self._context.is_dirty
