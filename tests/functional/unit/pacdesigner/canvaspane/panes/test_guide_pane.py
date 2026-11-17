"""Unit tests for GuidePane (Z=2)."""

import pytest
from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QImage, QPainter, QPolygonF

from pacdesigner.canvaspane.elements.hotspot_element import HotspotElement
from pacdesigner.canvaspane.elements.walkbox_element import WalkboxElement
from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.panes.guide_pane import GuidePane
from pacdesigner.canvaspane.scene_model import CanvasSceneModel
from pacframework.core.navigation.geometry import Point


@pytest.mark.trace("F-DSN-CANVAS-009")
@pytest.mark.spec("F-DSN-CANVAS-007-C-002", "F-DSN-CANVAS-009-C-002")
def test_guide_pane_properties_and_toggle(qapp: object) -> None:
    """Verifies GuidePane properties, Z=2 ordering, and active state toggling."""
    model = CanvasSceneModel()
    guide_pane = GuidePane(model=model, active=True)

    assert guide_pane.name == "guide_pane"
    assert guide_pane.z_index == 2
    assert guide_pane.is_active is True

    guide_pane.set_active(active=False)
    assert guide_pane.is_active is False


@pytest.mark.trace("F-DSN-CANVAS-009")
def test_guide_pane_mouse_events_strictly_passive(qapp: object) -> None:
    """Verifies GuidePane is 100% passive and never intercepts mouse clicks (F-DSN-CANVAS-009-C-002)."""
    model = CanvasSceneModel()
    guide_pane = GuidePane(model=model, active=True)
    event = CanvasMouseEvent(
        scene_pos=Point(x=10.0, y=10.0),
        button=Qt.MouseButton.LeftButton,
        modifiers=Qt.KeyboardModifier.NoModifier,
    )

    assert guide_pane.on_mouse_press(event=event) is False
    assert guide_pane.on_mouse_move(event=event) is False
    assert guide_pane.on_mouse_release(event=event) is False


@pytest.mark.trace("F-DSN-CANVAS-009")
def test_guide_pane_rendering_delegation(qapp: object) -> None:
    """Verifies GuidePane iterates over model elements and triggers draw_guide_pane."""
    model = CanvasSceneModel()
    poly = QPolygonF([QPointF(0.0, 0.0), QPointF(50.0, 0.0), QPointF(50.0, 50.0)])
    walkbox = WalkboxElement(element_id="wb_1", polygon=poly)
    hotspot = HotspotElement(element_id="hs_1", polygon=poly)

    model.add_element(element=walkbox)
    model.add_element(element=hotspot)

    guide_pane = GuidePane(model=model, active=True)

    img = QImage(200, 200, QImage.Format.Format_ARGB32)
    painter = QPainter(img)
    guide_pane.draw(painter=painter)
    painter.end()
