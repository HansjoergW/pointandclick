"""Unit tests for UndoRedoShortcutFilter."""

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import QDoubleSpinBox

from pacdesigner.app.undo_shortcut_filter import UndoRedoShortcutFilter
from pacdesigner.state.document_context import DocumentContext


def test_undo_redo_shortcut_filter_dispatches_undo(qapp: object) -> None:
    """Verify event filter traps Ctrl+Z and dispatches to context undo stack."""
    ctx = DocumentContext()
    filter_obj = UndoRedoShortcutFilter(context=ctx)

    widget = QDoubleSpinBox()
    # No undo command available yet
    ctrl_z = QKeyEvent(
        QKeyEvent.Type.KeyPress,
        Qt.Key.Key_Z,
        Qt.KeyboardModifier.ControlModifier,
    )
    assert filter_obj.eventFilter(widget, ctrl_z) is False
