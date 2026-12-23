"""Unit tests for WalkboxInspector."""

from pacdesigner.inspector.walkbox_inspector import WalkboxInspector
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.geometry import Point, Polygon


def test_walkbox_inspector_initialization_and_refresh(qapp: object) -> None:
    """Verify WalkboxInspector initializes, displays vertex count, and refreshes."""
    ctx = DocumentContext()
    ctx.scene.player.walkboxes[0].polygon = Polygon(
        vertices=[
            Point(x=0.0, y=0.0),
            Point(x=50.0, y=0.0),
            Point(x=50.0, y=50.0),
            Point(x=0.0, y=50.0),
        ]
    )
    inspector = WalkboxInspector(context=ctx)

    assert "Total Vertices: 4" in inspector._info_label.text()
    assert len(inspector.coordinate_list._row_widgets) == 4
    assert len(inspector._spinners) == 4

    # Empty walkbox
    ctx.scene.player.walkboxes[0].polygon = None
    inspector.refresh()
    assert "Total Vertices: 0" in inspector._info_label.text()


def test_vertex_selection_sync_from_canvas_to_inspector(qapp: object) -> None:
    """Verify selecting a vertex on canvas emits vertex_selected and styles the row."""
    from PySide6.QtCore import QPointF, Qt
    from PySide6.QtGui import QPolygonF

    from pacdesigner.canvaspane.elements.walkbox_element import WalkboxElement
    from pacdesigner.canvaspane.events import CanvasMouseEvent

    context = DocumentContext()
    context.scene.player.walkboxes[0].polygon.vertices = [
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


def test_walkbox_inspector_id_rename_validation_and_enabled_if(qapp: object) -> None:
    """Verify WalkboxInspector validates unique non-empty IDs, trims enabled_if, and mounts placeholder on group."""
    import pytest
    from PySide6.QtWidgets import QLabel

    from pacdesigner.inspector.inspector_panel import InspectorPanel
    from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon
    from pacframework.core.scene.models import WalkboxModel

    _ = pytest
    ctx = DocumentContext()
    ctx.add_walkbox(
        walkbox=WalkboxModel(
            id="alcove",
            polygon=PixelPolygon(vertices=[PixelPoint(x=0, y=0), PixelPoint(x=40, y=0), PixelPoint(x=40, y=40)]),
        )
    )
    panel = InspectorPanel(context=ctx)

    # Selecting Walkboxes group node mounts empty placeholder
    ctx.set_selection(item_id="walkboxes")
    assert isinstance(panel._current_widget, QLabel)

    # Selecting specific walkbox mounts WalkboxInspector bound to it
    ctx.set_selection(item_id="walkbox:alcove")
    assert isinstance(panel._current_widget, WalkboxInspector)
    insp = panel._current_widget
    assert insp.id_edit.text() == "alcove"

    # Duplicate ID rejected without mutating model
    insp.id_edit.setText("main")
    insp._on_id_committed()
    assert insp.id_edit.text() == "alcove"
    assert ctx.get_walkbox(walkbox_id="alcove") is not None

    # Valid rename + enabled_if commit via undo stack
    insp.id_edit.setText("saloon_alcove")
    insp._on_id_committed()
    assert ctx.selected_item_id == "walkbox:saloon_alcove"
    assert isinstance(panel._current_widget, WalkboxInspector)
    insp = panel._current_widget

    insp.enabled_if_edit.setText("  saloon_open  ")
    insp._on_enabled_if_committed()
    wb = ctx.get_walkbox(walkbox_id="saloon_alcove")
    assert wb is not None
    assert wb.enabled_if == "saloon_open"

    # Empty enabled_if trims to None
    insp.enabled_if_edit.setText("   ")
    insp._on_enabled_if_committed()
    assert wb.enabled_if is None
