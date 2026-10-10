"""Unit tests for Undo/Redo integration in MainWindow."""

from pacdesigner.app.main_window import MainWindow
from pacdesigner.commands.vertex_commands import MoveWalkboxVertexCommand
from pacdesigner.state.document_context import DocumentContext


def test_main_window_edit_menu_actions(qapp: object) -> None:
    """Verify MainWindow registers Undo and Redo actions in Edit menu."""
    ctx = DocumentContext()
    window = MainWindow(context=ctx)

    # Find Edit menu
    menubar = window.menuBar()
    actions = menubar.actions()
    menu_titles = [a.text() for a in actions]
    assert "&Edit" in menu_titles

    edit_action = next(a for a in actions if a.text() == "&Edit")
    edit_menu = edit_action.menu()
    assert edit_menu is not None

    edit_sub_actions = edit_menu.actions()
    action_texts = [a.text() for a in edit_sub_actions]
    assert any("Undo" in t for t in action_texts)
    assert any("Redo" in t for t in action_texts)

    undo_action = next(a for a in edit_sub_actions if "Undo" in a.text())
    redo_action = next(a for a in edit_sub_actions if "Redo" in a.text())

    # Initially disabled since undo stack is empty
    assert not undo_action.isEnabled()
    assert not redo_action.isEnabled()

    # Push command -> undo action becomes enabled
    cmd = MoveWalkboxVertexCommand(
        context=ctx,
        index=0,
        old_coord=(0.0, 0.0),
        new_coord=(10.0, 10.0),
        text="Move Point",
    )
    ctx.push_command(command=cmd)

    assert undo_action.isEnabled()
    assert not redo_action.isEnabled()

    # Trigger undo action
    undo_action.trigger()
    assert not undo_action.isEnabled()
    assert redo_action.isEnabled()

    # Trigger redo action
    redo_action.trigger()
    assert undo_action.isEnabled()
    assert not redo_action.isEnabled()
