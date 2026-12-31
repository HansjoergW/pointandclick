"""Unit tests for DrawingBaseModel and embedded hotspot configurations."""

import pytest

from pacframework.core.interactions.models import EmbeddedHotspotModel
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint
from pacframework.core.scene.drawings import DrawingBaseModel


def test_drawing_base_model_default_hotspot_is_none():
    """Ensure a drawing initialized without a hotspot defaults to None."""
    drawing = DrawingBaseModel(id="lantern")
    assert drawing.id == "lantern"
    assert drawing.hotspot is None
    assert drawing.blocks_movement is False


@pytest.mark.constraint("F-FW-SCENE-RENDERING-004-C-002", hash="5f099")
def test_drawing_base_model_with_embedded_hotspot():
    """Verify embedded hotspot instantiation with minimal parameters."""
    hotspot = EmbeddedHotspotModel(
        name="Old Man",
        walk_to=PixelPoint(x=300, y=80),
        actions={"talk": "dialog_old_man", "look": "look_old_man"},
    )
    drawing = DrawingBaseModel(
        id="old_man",
        drawbox=PixelBoundingBox(
            bottom_left=PixelPoint(x=280, y=80),
            top_right=PixelPoint(x=320, y=140),
        ),
        hotspot=hotspot,
    )

    assert drawing.hotspot is not None
    assert drawing.hotspot.id is None  # Defaults to None when embedded
    assert drawing.hotspot.polygon is None
    assert drawing.hotspot.name == "Old Man"
    assert drawing.hotspot.actions["talk"] == "dialog_old_man"
    assert drawing.hotspot.walk_to is not None
    assert drawing.hotspot.walk_to.x == 300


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
    assert "anchor_offset_y" not in dumped
    assert "elevation" not in dumped


@pytest.mark.constraint("F-FW-SCENE-RENDERING-005-C-006", hash="a0db0")
def test_drawing_base_model_nullable_vertical_offsets() -> None:
    """DrawingBaseModel defaults anchor_offset_y and elevation to None and preserves explicit 0."""
    inherited = DrawingBaseModel(id="prop_a")
    assert inherited.anchor_offset_y is None
    assert inherited.elevation is None

    explicit_zero = DrawingBaseModel(id="prop_b", anchor_offset_y=0, elevation=0)
    dumped = explicit_zero.model_dump(exclude_none=True)
    assert dumped["anchor_offset_y"] == 0
    assert dumped["elevation"] == 0
