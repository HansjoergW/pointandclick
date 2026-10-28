"""Unit tests for DrawingBaseModel and embedded hotspot configurations."""

from pacframework.core.interactions.models import EmbeddedHotspotModel
from pacframework.core.navigation.geometry import BoundingBox, Point
from pacframework.core.scene.drawings import DrawingBaseModel


def test_drawing_base_model_default_hotspot_is_none():
    """Ensure a drawing initialized without a hotspot defaults to None."""
    drawing = DrawingBaseModel(id="lantern")
    assert drawing.id == "lantern"
    assert drawing.hotspot is None
    assert drawing.blocks_movement is False


def test_drawing_base_model_with_embedded_hotspot():
    """Verify embedded hotspot instantiation with minimal parameters."""
    hotspot = EmbeddedHotspotModel(
        name="Old Man",
        walk_to=Point(x=300.0, y=80.0),
        actions={"talk": "dialog_old_man", "look": "look_old_man"},
    )
    drawing = DrawingBaseModel(
        id="old_man",
        drawbox=BoundingBox(
            bottom_left=Point(x=280.0, y=80.0),
            top_right=Point(x=320.0, y=140.0),
        ),
        hotspot=hotspot,
    )

    assert drawing.hotspot is not None
    assert drawing.hotspot.id is None  # Defaults to None when embedded
    assert drawing.hotspot.polygon is None
    assert drawing.hotspot.name == "Old Man"
    assert drawing.hotspot.actions["talk"] == "dialog_old_man"
    assert drawing.hotspot.walk_to is not None
    assert drawing.hotspot.walk_to.x == 300.0


def test_drawing_base_model_dict_serialization():
    """Ensure drawing serializes and deserializes embedded hotspot cleanly."""
    raw_data = {
        "id": "gem_ring",
        "visible_if": "!has_gem_ring",
        "hotspot": {
            "name": "Gem Ring",
            "actions": {"use": "pickup_ring"},
        },
    }
    drawing = DrawingBaseModel.model_validate(raw_data)
    assert drawing.id == "gem_ring"
    assert drawing.visible_if == "!has_gem_ring"
    assert drawing.hotspot is not None
    assert drawing.hotspot.name == "Gem Ring"
    assert drawing.hotspot.actions == {"use": "pickup_ring"}

    # Roundtrip dump
    dumped = drawing.model_dump(exclude_none=True)
    assert dumped["hotspot"]["name"] == "Gem Ring"
    assert dumped["hotspot"]["actions"]["use"] == "pickup_ring"
