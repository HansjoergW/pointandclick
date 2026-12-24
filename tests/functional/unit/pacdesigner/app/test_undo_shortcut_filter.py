"""Unit tests for UndoRedoShortcutFilter."""

import pytest
from PySide6.QtCore import Qt
from PySide6.QtGui import QKeyEvent, QUndoCommand
from PySide6.QtWidgets import QApplication, QDialog, QDoubleSpinBox, QSpinBox, QVBoxLayout
from pytestqt.qtbot import QtBot

from pacdesigner.app.main_window import MainWindow
from pacdesigner.app.undo_shortcut_filter import UndoRedoShortcutFilter
from pacdesigner.inspector.coordinate_list_widget import CoordinateListWidget
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon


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


def _create_walkbox_main_window(*, qtbot: QtBot) -> tuple[DocumentContext, MainWindow, QSpinBox]:
    """Create a MainWindow with a 3-vertex walkbox selected and return its first X vertex spinbox."""
    ctx = DocumentContext()
    ctx.scene.player.walkboxes[0].polygon = PixelPolygon(
        vertices=[
            PixelPoint(x=10, y=20),
            PixelPoint(x=100, y=20),
            PixelPoint(x=100, y=120),
        ]
    )
    window = MainWindow(context=ctx)
    qtbot.addWidget(window, before_close_func=lambda w: w._context._set_dirty(is_dirty=False))
    window.show()
    ctx.set_selection(item_id="walkbox:main")
    QApplication.processEvents()

    coord_widgets = window.inspector_panel.findChildren(CoordinateListWidget)
    assert coord_widgets, "Expected CoordinateListWidget in inspector for walkbox"
    x_spin, _ = coord_widgets[0]._spinners[0]
    assert isinstance(x_spin, QSpinBox)
    return ctx, window, x_spin


@pytest.mark.spec("F-DSN-COMMAND-UNDO-004-C-001", "F-DSN-COMMAND-UNDO-004-C-002")
def test_ctrl_z_undoes_spinner_edit_while_vertex_spinbox_focused(qtbot: QtBot) -> None:
    """Verify Ctrl+Z undoes and Ctrl+Y redoes a spinner edit while focus remains in the spinbox."""
    ctx, window, x_spin = _create_walkbox_main_window(qtbot=qtbot)
    try:
        x_spin.setFocus()
        QApplication.processEvents()
        target = x_spin.lineEdit()
        assert target is not None

        # Simulate spinner arrow click while focused
        x_spin.stepUp()
        QApplication.processEvents()
        assert ctx.scene.player.walkboxes[0].polygon.vertices[0].x == 11.0

        # Press Ctrl+Z directly on the focused spinbox without blurring first
        qtbot.keyClick(target, Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier)
        QApplication.processEvents()
        assert ctx.scene.player.walkboxes[0].polygon.vertices[0].x == 10.0
        assert x_spin.value() == 10.0

        # Press Ctrl+Y while still focused to redo
        qtbot.keyClick(target, Qt.Key.Key_Y, Qt.KeyboardModifier.ControlModifier)
        QApplication.processEvents()
        assert ctx.scene.player.walkboxes[0].polygon.vertices[0].x == 11.0
        assert x_spin.value() == 11.0

        # Undo again, then blur; no ghost command should be pushed
        qtbot.keyClick(target, Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier)
        QApplication.processEvents()
        assert ctx.scene.player.walkboxes[0].polygon.vertices[0].x == 10.0
        x_spin.clearFocus()
        x_spin.editingFinished.emit()
        QApplication.processEvents()
        assert ctx.undo_stack.count() == 1
        assert ctx.undo_stack.index() == 0
        assert not ctx.undo_stack.canUndo()
        assert ctx.scene.player.walkboxes[0].polygon.vertices[0].x == 10.0
    finally:
        ctx._set_dirty(is_dirty=False)
        window.close()


@pytest.mark.spec("F-DSN-COMMAND-UNDO-004-C-001")
def test_ctrl_z_undoes_typed_number_while_vertex_spinbox_focused(qtbot: QtBot) -> None:
    """Verify Ctrl+Z undoes a typed numeric edit while focus remains inside the vertex spinbox."""
    ctx, window, x_spin = _create_walkbox_main_window(qtbot=qtbot)
    try:
        x_spin.setFocus()
        x_spin.selectAll()
        QApplication.processEvents()
        target = x_spin.lineEdit()
        assert target is not None

        # Type a new coordinate and press Enter (spinbox retains focus)
        qtbot.keyClicks(target, "42")
        qtbot.keyClick(target, Qt.Key.Key_Return)
        QApplication.processEvents()
        assert ctx.scene.player.walkboxes[0].polygon.vertices[0].x == 42.0

        # Press Ctrl+Z immediately while focus still resides in the spinbox
        qtbot.keyClick(target, Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier)
        QApplication.processEvents()
        assert ctx.scene.player.walkboxes[0].polygon.vertices[0].x == 10.0
        assert x_spin.value() == 10.0
    finally:
        ctx._set_dirty(is_dirty=False)
        window.close()


def test_undo_filter_ignores_events_from_other_top_level_window(qtbot: QtBot) -> None:
    """Verify application-level filter scoped to MainWindow ignores Ctrl+Z in unrelated dialogs."""
    ctx, window, _ = _create_walkbox_main_window(qtbot=qtbot)
    log: list[str] = []

    class _DummyCmd(QUndoCommand):
        def redo(self) -> None:
            log.append("redo")

        def undo(self) -> None:
            log.append("undo")

    ctx.push_command(command=_DummyCmd("dummy"))
    dialog = QDialog()
    qtbot.addWidget(dialog)
    layout = QVBoxLayout(dialog)
    spin = QDoubleSpinBox(dialog)
    layout.addWidget(spin)
    dialog.show()
    try:
        spin.setFocus()
        QApplication.processEvents()
        target = spin.lineEdit()
        assert target is not None
        qtbot.keyClick(target, Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier)
        QApplication.processEvents()
        assert log == ["redo"]
    finally:
        dialog.close()
        ctx._set_dirty(is_dirty=False)
        window.close()
