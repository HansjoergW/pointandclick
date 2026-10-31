"""Unit tests for SceneTreeView component and context actions."""

from unittest.mock import MagicMock, patch

from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QContextMenuEvent
from PySide6.QtWidgets import QApplication

from pacdesigner.hierarchy.add_drawing_dialog import AddDrawingDialog
from pacdesigner.hierarchy.scene_tree_model import SceneTreeModel
from pacdesigner.hierarchy.scene_tree_view import SceneTreeView
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.geometry import BoundingBox, Point
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


def test_scene_tree_view_delete_action(qapp: QApplication) -> None:
    """Verify SceneTreeView _delete_drawing helper."""
    context = DocumentContext()
    drawing = StaticImageDrawingModel(
        id="chest_box",
        image="box.png",
        drawbox=BoundingBox(bottom_left=Point(x=0.0, y=0.0), top_right=Point(x=10.0, y=10.0)),
    )
    context.scene.scenery.drawings = [drawing]
    view = SceneTreeView(context=context)
    view._delete_drawing(drawing_id="chest_box")
    assert context.get_drawing(drawing_id="chest_box") is None
    context.undo_stack.undo()
    assert context.get_drawing(drawing_id="chest_box") is not None


def test_scene_tree_view_prompt_add_drawing(qapp: QApplication) -> None:
    """Verify _prompt_add_drawing executes dialog and adds drawing."""
    context = DocumentContext()
    view = SceneTreeView(context=context)

    drawing = StaticImageDrawingModel(id="new_item", image="item.png")
    with (
        patch.object(AddDrawingDialog, "exec", return_value=AddDrawingDialog.DialogCode.Accepted),
        patch.object(AddDrawingDialog, "get_created_drawing", return_value=drawing),
    ):
        view._prompt_add_drawing()
        assert context.get_drawing(drawing_id="new_item") is not None


def test_scene_tree_view_context_menu_actions(qapp: QApplication) -> None:
    """Verify contextMenuEvent on drawings container and drawing items."""
    context = DocumentContext()
    drawing = StaticImageDrawingModel(id="barrel_x", image="barrel.png")
    context.scene.scenery.drawings = [drawing]
    view = SceneTreeView(context=context)
    model = SceneTreeModel(context=context)
    view.setModel(model)

    # 1. Invalid index
    view.indexAt = MagicMock(return_value=model.index(99, 99))
    evt = QContextMenuEvent(QContextMenuEvent.Reason.Mouse, QPoint(10, 10), QPoint(100, 100))
    view.contextMenuEvent(evt)

    # 2. Drawings container
    drawings_idx = model.index(2, 0)
    view.indexAt = MagicMock(return_value=drawings_idx)
    with patch("PySide6.QtWidgets.QMenu.exec"):
        view.contextMenuEvent(evt)

    # 3. Drawing item
    item_idx = model.index(0, 0, drawings_idx)
    view.indexAt = MagicMock(return_value=item_idx)
    with patch("PySide6.QtWidgets.QMenu.exec"):
        view.contextMenuEvent(evt)


def test_scene_tree_view_selection_and_empty_click(qapp: QApplication) -> None:
    """Verify SceneTreeView selection sync and mousePress empty clear."""
    from PySide6.QtGui import QMouseEvent

    context = DocumentContext()
    view = SceneTreeView(context=context)
    model = SceneTreeModel(context=context)
    view.setModel(model)

    # Click on background item
    bg_index = model.index(0, 0)
    view.setCurrentIndex(bg_index)
    qapp.processEvents()

    # Click on empty viewport area
    empty_event = QMouseEvent(
        QMouseEvent.Type.MouseButtonPress,
        QPoint(500, 500),
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    view.mousePressEvent(empty_event)
    assert context.selected_item_id is None
