"""Event filter redirecting undo/redo keyboard shortcuts to DocumentContext.undo_stack."""

from __future__ import annotations

from typing import TYPE_CHECKING, Literal, override

from PySide6.QtCore import QEvent, QObject, Qt
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import QAbstractSpinBox, QApplication, QLineEdit, QWidget

if TYPE_CHECKING:
    from pacdesigner.state.document_context import DocumentContext


class UndoRedoShortcutFilter(QObject):
    """Event filter routing Ctrl+Z and Ctrl+Y directly to UndoStack when child inputs have focus."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        window: QWidget | None = None,
        parent: QObject | None = None,
    ) -> None:
        """Initialize UndoRedoShortcutFilter.

        Args:
            context: Document state manager.
            window: Optional host window scoping application-level event interception.
            parent: Parent QObject.
        """
        super().__init__(parent)
        self._context = context
        self._window = window

    def _is_target_widget(self, *, watched: QObject) -> bool:
        """Return True if watched belongs to the scoped host window (or unscoped)."""
        if self._window is None:
            return True
        if not isinstance(watched, QWidget):
            return False
        return watched.window() is self._window

    def _classify_shortcut(self, *, event: QKeyEvent) -> Literal["undo", "redo"] | None:
        """Classify a key event as undo, redo, or None."""
        key = event.key()
        mods = event.modifiers()
        ctrl = bool(mods & Qt.KeyboardModifier.ControlModifier)
        shift = bool(mods & Qt.KeyboardModifier.ShiftModifier)

        if ctrl and not shift and key == Qt.Key.Key_Z:
            return "undo"
        if (ctrl and key == Qt.Key.Key_Y) or (ctrl and shift and key == Qt.Key.Key_Z):
            return "redo"
        return None

    def _resolve_focused_spinbox(self, *, watched: QObject) -> QAbstractSpinBox | None:
        """Resolve the active QAbstractSpinBox from the focused widget or watched target."""
        focused = QApplication.focusWidget()
        candidate: QObject = focused if focused is not None else watched
        if isinstance(candidate, QAbstractSpinBox):
            return candidate
        if isinstance(candidate, QLineEdit):
            parent = candidate.parent()
            if isinstance(parent, QAbstractSpinBox):
                return parent
        return None

    def _flush_focused_spinbox(self, *, watched: QObject) -> None:
        """Commit any pending numeric edit on a focused spinbox before undo/redo dispatch."""
        spinbox = self._resolve_focused_spinbox(watched=watched)
        if spinbox is not None:
            spinbox.interpretText()
            spinbox.editingFinished.emit()

    @override
    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        """Intercept Ctrl+Z / Ctrl+Y shortcut events and dispatch to context undo stack."""
        if not self._is_target_widget(watched=watched):
            return super().eventFilter(watched, event)

        event_type = event.type()
        if event_type not in (QEvent.Type.ShortcutOverride, QEvent.Type.KeyPress) or not isinstance(event, QKeyEvent):
            return super().eventFilter(watched, event)

        action = self._classify_shortcut(event=event)
        if action is None:
            return super().eventFilter(watched, event)

        if event_type == QEvent.Type.ShortcutOverride:
            has_spinbox = self._resolve_focused_spinbox(watched=watched) is not None
            can_exec = self._context.undo_stack.canUndo() if action == "undo" else self._context.undo_stack.canRedo()
            if can_exec or has_spinbox:
                event.accept()
                return True
            return super().eventFilter(watched, event)

        self._flush_focused_spinbox(watched=watched)
        if action == "undo" and self._context.undo_stack.canUndo():
            self._context.undo_stack.undo()
            return True
        if action == "redo" and self._context.undo_stack.canRedo():
            self._context.undo_stack.redo()
            return True

        return super().eventFilter(watched, event)
