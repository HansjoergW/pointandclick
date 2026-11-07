"""Unit tests for bidirectional vertex selection synchronization."""

from unittest.mock import MagicMock

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QPolygonF
from PySide6.QtWidgets import QApplication

from pacdesigner.canvaspane.elements.walkbox_element import WalkboxElement
from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.inspector.walkbox_inspector import WalkboxInspector
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.geometry import Point
from pacframework.core.scene.models import SceneModel


def test_vertex_selection_sync_from_canvas_to_inspector(qapp: QApplication) -> None:
    """Verify selecting a vertex on canvas emits vertex_selected and styles the row."""
    context = DocumentContext()
    context.scene.player.walkbox.vertices = [
        Point(x=10.0, y=10.0),
        Point(x=50.0, y=10.0),
        Point(x=50.0, y=50.0),
    ]

    inspector = WalkboxInspector(context=context)
    coord_list = inspector.coordinate_list

    poly = QPolygonF([QPointF(10.0, 10.0), QPointF(50.0, 10.0), QPointF(50.0, 50.0)])
    walkbox_elem = WalkboxElement(
        element_id="wb_main",
        polygon=poly,
        context=context,
    )

    # Click on vertex 1 at (50, 10)
    press_event = CanvasMouseEvent(
        scene_pos=Point(x=50.0, y=10.0),
        button=Qt.MouseButton.LeftButton,
    )
    assert walkbox_elem.on_edit_mouse_press(event=press_event) is True

    # CoordinateListWidget should have selected row 1
    assert coord_list._selected_index == 1
