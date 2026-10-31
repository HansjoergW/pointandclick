"""Unit tests for AddDrawingDialog and tree creation/deletion lifecycle."""

from pathlib import Path

from PySide6.QtWidgets import QApplication

from pacdesigner.commands.drawing_commands import AddDrawingCommand
from pacdesigner.hierarchy.add_drawing_dialog import AddDrawingDialog
from pacdesigner.hierarchy.scene_tree_view import SceneTreeView
from pacdesigner.state.document_context import DocumentContext
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


def test_add_drawing_dialog_creation(tmp_path: Path, qapp: QApplication) -> None:
    """Test AddDrawingDialog validates ID and returns model."""
    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)

    dlg = AddDrawingDialog(context=context)
    dlg._id_edit.setText("lamp_post")
    dlg._asset_edit.setText("objects/lamp.png")
    dlg._on_accepted()

    drawing = dlg.get_created_drawing()
    assert drawing is not None
    assert drawing.id == "lamp_post"
    assert isinstance(drawing, StaticImageDrawingModel)


def test_scene_tree_view_commands(tmp_path: Path, qapp: QApplication) -> None:
    """Test SceneTreeView context menu command dispatching."""
    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)

    view = SceneTreeView(context=context)
    assert view.model() is not None

    # Test adding drawing command via view helper
    d = StaticImageDrawingModel(id="barrel", image="objects/barrel.png")
    cmd = AddDrawingCommand(context=context, drawing=d)
    context.push_command(command=cmd)

    assert context.get_drawing(drawing_id="barrel") is not None

    view._delete_drawing(drawing_id="barrel")
    assert context.get_drawing(drawing_id="barrel") is None

    context.undo_stack.undo()
    assert context.get_drawing(drawing_id="barrel") is not None
