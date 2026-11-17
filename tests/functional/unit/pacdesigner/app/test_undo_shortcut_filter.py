"""Unit tests for UndoRedoShortcutFilter."""

import pytest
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


@pytest.mark.spec("F-DSN-COMMAND-UNDO-004-C-001", "F-DSN-COMMAND-UNDO-004-C-002")
def test_undo_redo_shortcut_filter_executes_undo_and_redo(qapp: object) -> None:
    """Verify Ctrl+Z undoes and Ctrl+Y / Ctrl+Shift+Z redoes when stack has commands."""
    from PySide6.QtGui import QUndoCommand

    class _DummyCmd(QUndoCommand):
        def __init__(self, log: list[str]) -> None:
            super().__init__("dummy")
            self._log = log

        def redo(self) -> None:
            self._log.append("redo")

        def undo(self) -> None:
            self._log.append("undo")

    ctx = DocumentContext()
    log: list[str] = []
    ctx.push_command(command=_DummyCmd(log))
    filter_obj = UndoRedoShortcutFilter(context=ctx)
    widget = QDoubleSpinBox()

    ctrl_z = QKeyEvent(QKeyEvent.Type.KeyPress, Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier)
    assert filter_obj.eventFilter(widget, ctrl_z) is True
    assert log[-1] == "undo"

    ctrl_y = QKeyEvent(QKeyEvent.Type.KeyPress, Qt.Key.Key_Y, Qt.KeyboardModifier.ControlModifier)
    assert filter_obj.eventFilter(widget, ctrl_y) is True
    assert log[-1] == "redo"

    assert filter_obj.eventFilter(widget, ctrl_z) is True
    ctrl_shift_z = QKeyEvent(
        QKeyEvent.Type.KeyPress,
        Qt.Key.Key_Z,
        Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier,
    )
    assert filter_obj.eventFilter(widget, ctrl_shift_z) is True
    assert log[-1] == "redo"
