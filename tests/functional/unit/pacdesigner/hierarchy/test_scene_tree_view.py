"""Unit tests for SceneTreeView component and context actions."""

from unittest.mock import MagicMock, patch

import pytest
from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QContextMenuEvent
from PySide6.QtWidgets import QApplication

from pacdesigner.hierarchy.add_drawing_dialog import AddDrawingDialog
from pacdesigner.hierarchy.scene_tree_model import SceneTreeModel
from pacdesigner.hierarchy.scene_tree_view import SceneTreeView
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


@pytest.mark.spec("F-DSN-HIERARCHY-001-C-004", "F-DSN-HIERARCHY-001-C-010", "F-DSN-HIERARCHY-005-C-002")
def test_scene_tree_view_delete_action(qapp: QApplication) -> None:
    """Verify SceneTreeView _delete_drawing helper."""
    context = DocumentContext()
    drawing = StaticImageDrawingModel(
        id="chest_box",
        image="box.png",
        drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=0, y=0), top_right=PixelPoint(x=10, y=10)),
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
    view._exec_menu = MagicMock()  # type: ignore[reportAttributeAccessIssue]

    # 1. Invalid index
    view.indexAt = MagicMock(return_value=model.index(99, 99))
    evt = QContextMenuEvent(QContextMenuEvent.Reason.Mouse, QPoint(10, 10), QPoint(100, 100))
    view.contextMenuEvent(evt)
    assert not view._exec_menu.called

    # 2. Drawings container
    drawings_idx = model.find_index_by_id(item_id="drawings")
    assert drawings_idx.isValid()
    view.indexAt = MagicMock(return_value=drawings_idx)
    view.contextMenuEvent(evt)
    assert view._exec_menu.called

    # 3. Drawing item
    view._exec_menu.reset_mock()
    item_idx = model.find_index_by_id(item_id="barrel_x")
    assert item_idx.isValid()
    view.indexAt = MagicMock(return_value=item_idx)
    view.contextMenuEvent(evt)
    assert view._exec_menu.called

    # 4. Scenery Hotspots category
    view._exec_menu.reset_mock()
    hs_cat_idx = model.find_index_by_id(item_id="scenery_hotspots")
    assert hs_cat_idx.isValid()
    view.indexAt = MagicMock(return_value=hs_cat_idx)
    view.contextMenuEvent(evt)
    assert view._exec_menu.called

    # 5. Scenery Hotspot item
    view._exec_menu.reset_mock()
    hs_item_idx = model.find_index_by_id(item_id="hotspot:hs_window")
    if hs_item_idx.isValid():
        view.indexAt = MagicMock(return_value=hs_item_idx)
        view.contextMenuEvent(evt)
        assert view._exec_menu.called


@pytest.mark.feature("F-DSN-HIERARCHY-001", hash="af015")
@pytest.mark.constraint("F-DSN-HIERARCHY-001-C-010", hash="bf730")
@pytest.mark.constraint("F-DSN-HIERARCHY-001-C-011", hash="f1088")
@pytest.mark.constraint("F-DSN-HIERARCHY-001-C-012", hash="fc70f")
def test_scene_tree_view_create_hotspot_action(qapp: QApplication) -> None:
    """Verify tree context menu creation action creates centered 4-vertex hotspot and selects it."""
    context = DocumentContext()
    view = SceneTreeView(context=context)
    model = SceneTreeModel(context=context)
    view.setModel(model)

    initial_count = len(context.scene.hotspots)
    view._create_scenery_hotspot()

    assert len(context.scene.hotspots) == initial_count + 1
    new_hs = context.scene.hotspots[-1]
    assert new_hs.id.startswith("hotspot_")
    assert new_hs.polygon is not None
    assert len(new_hs.polygon.vertices) == 4
    assert new_hs.walk_to is not None
    assert context.selected_item_id == f"hotspot:{new_hs.id}"

    # Verify undo / redo
    context.undo_stack.undo()
    assert len(context.scene.hotspots) == initial_count
    assert context.selected_item_id is None

    context.undo_stack.redo()
    assert len(context.scene.hotspots) == initial_count + 1
    assert context.scene.hotspots[-1].id == new_hs.id

    # Verify delete hotspot
    view._delete_hotspot(hotspot_id=new_hs.id)
    assert len(context.scene.hotspots) == initial_count
    context.undo_stack.undo()
    assert len(context.scene.hotspots) == initial_count + 1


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


def test_scene_tree_view_static_audio_emitter_create_delete_and_key_del(qapp: QApplication) -> None:
    """Verify Add Audio Emitter context menu creation, Delete key, and atomic undo/redo."""
    from PySide6.QtGui import QKeyEvent
    from PySide6.QtWidgets import QMenu

    context = DocumentContext()
    view = SceneTreeView(context=context)
    model = SceneTreeModel(context=context)
    view.setModel(model)

    # Verify context menu on Environment -> Audio exposes Add Audio Emitter
    audio_menu = QMenu(view)
    view._populate_context_menu(menu=audio_menu, item_id="audio")
    assert [act.text() for act in audio_menu.actions()] == ["Add Audio Emitter"]

    # Create static audio emitter
    view._create_static_audio_emitter()
    emitters = context.list_static_audio_emitters()
    assert len(emitters) == 1
    created = emitters[0]
    assert created.id == "emitter_1"
    assert created.file == ""
    assert created.min_distance == 100
    assert created.max_distance == 600
    w, h = context.target_dimensions
    assert created.position is not None
    assert (created.position.x, created.position.y) == (round(w / 2.0), round(h / 2.0))
    assert context.selected_item_id == "audio_emitter:emitter_1"

    # Verify context menu on child node exposes Delete Audio Emitter
    child_menu = QMenu(view)
    view._populate_context_menu(menu=child_menu, item_id="audio_emitter:emitter_1")
    assert [act.text() for act in child_menu.actions()] == ["Delete Audio Emitter 'emitter_1'"]

    # Delete via Del key
    del_event = QKeyEvent(QKeyEvent.Type.KeyPress, Qt.Key.Key_Delete, Qt.KeyboardModifier.NoModifier)
    view.keyPressEvent(del_event)
    assert context.list_static_audio_emitters() == []
    assert context.selected_item_id is None

    # Undo restores emitter
    context.undo_stack.undo()
    assert [e.id for e in context.list_static_audio_emitters()] == ["emitter_1"]
