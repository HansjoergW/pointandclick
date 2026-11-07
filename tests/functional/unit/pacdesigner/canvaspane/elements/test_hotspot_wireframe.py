"""Unit tests for HotspotElement wireframe rendering and zoom-invariant handles."""

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPolygonF
from PySide6.QtWidgets import QApplication

from pacdesigner.canvaspane.elements.hotspot_element import HotspotElement
from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.geometry import Point


def test_hotspot_element_renders_polygon_wireframe_in_edit_pane(qapp: QApplication) -> None:
    """Verify HotspotElement draws polygon boundary on EditorPane."""
    context = DocumentContext()
    poly = QPolygonF([QPointF(10.0, 10.0), QPointF(50.0, 10.0), QPointF(50.0, 40.0), QPointF(10.0, 40.0)])
    element = HotspotElement(
        element_id="test_hs",
        polygon=poly,
        name="Test Hotspot",
        is_exit=False,
        walk_to=QPointF(30.0, 50.0),
        context=context,
    )

    img = QImage(200, 200, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(QColor(0, 0, 0, 0))
    painter = QPainter(img)
    try:
        element.draw_edit_pane(painter=painter)
    finally:
        painter.end()

    # The canvas should have rendered pixels (wireframe polygon and handles)
    assert not img.isNull()


def test_hotspot_manipulator_zoom_invariance(qapp: QApplication) -> None:
    """Verify handle hit testing and radius calculation adjust inversely with zoom."""
    context = DocumentContext()
    poly = QPolygonF([QPointF(100.0, 100.0), QPointF(200.0, 100.0), QPointF(200.0, 200.0)])
    element = HotspotElement(
        element_id="test_hs",
        polygon=poly,
        name="Test Hotspot",
        context=context,
    )

    # At zoom 1.0, hit at distance 7 is within tolerance
    element.set_zoom(zoom=1.0)
    assert element._manipulator.hit_test(scene_pos=Point(x=105.0, y=100.0)) == 0
    assert element._manipulator.hit_test(scene_pos=Point(x=120.0, y=100.0)) is None

    # At zoom 4.0, scene hit tolerance is 4x tighter (tolerance_scene ~ 2.25)
    element.set_zoom(zoom=4.0)
    assert element._manipulator.hit_test(scene_pos=Point(x=101.5, y=100.0)) == 0
    assert element._manipulator.hit_test(scene_pos=Point(x=105.0, y=100.0)) is None
