"""Unit tests for EmbeddedHotspotSection property inspector widget."""

import pytest
from PySide6.QtWidgets import QApplication

from pacdesigner.inspector.hotspot.embedded_hotspot_section import EmbeddedHotspotSection
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.interactions.models import EmbeddedHotspotModel
from pacframework.core.navigation.geometry import BoundingBox, Point, Polygon
from pacframework.core.scene.drawings import DrawingBaseModel
from pacframework.core.scene.models import (
    PlayerSceneModel,
    SceneModel,
    SceneryModel,
)


@pytest.fixture
def app():
    """Ensure QApplication instance is initialized."""
    instance = QApplication.instance()
    if instance is None:
        instance = QApplication([])
    return instance


@pytest.fixture
def sample_context():
    """Create a DocumentContext containing a drawing with an embedded hotspot."""
    drawing = DrawingBaseModel(
        id="old_man",
        drawbox=BoundingBox(bottom_left=Point(x=100.0, y=50.0), top_right=Point(x=150.0, y=120.0)),
        hotspot=EmbeddedHotspotModel(
            name="Old Man",
            walk_to=Point(x=80.0, y=50.0),
            actions={"talk": "dialog_old_man"},
        ),
    )
    plain_drawing = DrawingBaseModel(
        id="plain_tree",
        drawbox=BoundingBox(bottom_left=Point(x=200.0, y=50.0), top_right=Point(x=250.0, y=120.0)),
        hotspot=None,
    )
    scene = SceneModel(
        id="test_room",
        player=PlayerSceneModel(
            start_point=Point(x=50.0, y=50.0),
            walkbox=Polygon(
                vertices=[
                    Point(x=0.0, y=0.0),
                    Point(x=500.0, y=0.0),
                    Point(x=500.0, y=200.0),
                    Point(x=0.0, y=200.0),
                ]
            ),
            initial_action="wait",
        ),
        scenery=SceneryModel(background_image="", drawings=[drawing, plain_drawing]),
        hotspots=[],
    )
    return DocumentContext(scene=scene)


def test_embedded_hotspot_section_visibility(app, sample_context):
    """Section should be visible when drawing has a hotspot, and hidden when hotspot is None."""
    section_with_hs = EmbeddedHotspotSection(drawing_id="old_man", context=sample_context)
    assert section_with_hs.isVisible() is True
    assert section_with_hs._name_edit.text() == "Old Man"
    assert section_with_hs._walk_x_spin.value() == 80.0
    assert section_with_hs._walk_y_spin.value() == 50.0

    section_no_hs = EmbeddedHotspotSection(drawing_id="plain_tree", context=sample_context)
    assert section_no_hs.isVisible() is False


def test_embedded_hotspot_section_commits(app, sample_context):
    """Edits to name and walk-to coordinates dispatch cleanly to DocumentContext."""
    section = EmbeddedHotspotSection(drawing_id="old_man", context=sample_context)

    # Edit name
    section._name_edit.setText("Wise Sage")
    section._on_name_committed()
    drawing = sample_context.get_drawing(drawing_id="old_man")
    assert drawing is not None
    assert drawing.hotspot is not None
    assert drawing.hotspot.name == "Wise Sage"

    # Edit walk-to coordinate
    section._walk_x_spin.setValue(95.0)
    section._walk_y_spin.setValue(60.0)
    section._on_walk_to_committed()
    drawing = sample_context.get_drawing(drawing_id="old_man")
    assert drawing is not None
    assert drawing.hotspot is not None
    assert drawing.hotspot.walk_to is not None
    assert drawing.hotspot.walk_to.x == 95.0
    assert drawing.hotspot.walk_to.y == 60.0
