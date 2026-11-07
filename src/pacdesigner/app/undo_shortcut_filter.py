"""Event filter redirecting undo/redo keyboard shortcuts to DocumentContext.undo_stack."""

from __future__ import annotations

from typing import TYPE_CHECKING, override

from PySide6.QtCore import QEvent, QObject, Qt
from PySide6.QtGui import QKeyEvent

if TYPE_CHECKING:
    from pacdesigner.state.document_context import DocumentContext


class UndoRedoShortcutFilter(QObject):
    """Event filter routing Ctrl+Z and Ctrl+Y directly to UndoStack when child inputs have focus."""

    def __init__(self, *, context: DocumentContext, parent: QObject | None = None) -> None:
        """Initialize UndoRedoShortcutFilter.

        Args:
            context: Document state manager.
            parent: Parent QObject.
        """
        super().__init__(parent)
        self._context = context

    @override
    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        """Intercept Ctrl+Z / Ctrl+Y key events and dispatch to context undo stack."""
        if event.type() == QEvent.Type.KeyPress and isinstance(event, QKeyEvent):
            key = event.key()
            mods = event.modifiers()
            ctrl = bool(mods & Qt.KeyboardModifier.ControlModifier)
            shift = bool(mods & Qt.KeyboardModifier.ShiftModifier)

            if ctrl and not shift and key == Qt.Key.Key_Z and self._context.undo_stack.canUndo():
                self._context.undo_stack.undo()
                return True
            if (
                (ctrl and key == Qt.Key.Key_Y) or (ctrl and shift and key == Qt.Key.Key_Z)
            ) and self._context.undo_stack.canRedo():
                self._context.undo_stack.redo()
                return True

        return super().eventFilter(watched, event)
