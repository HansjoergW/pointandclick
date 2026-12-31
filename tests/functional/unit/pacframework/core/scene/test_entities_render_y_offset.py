import pytest

from pacframework.core.navigation.geometry import Point
from pacframework.core.scene.entities import MovingEntity
from pacframework.rendering.drawables.animated_sprite import (
    AnimatedSpriteDrawingModel,
)


@pytest.mark.constraint("F-FW-SCENE-RENDERING-003-C-001", hash="2641b")
def test_elevation_and_anchor_offset_y_sorting_decoupling() -> None:
    """Sorting pivot uses round(entity.y) strictly, unaffected by anchor_offset_y, elevation, or dynamic drift."""
    entity = MovingEntity(
        position=Point(x=100.0, y=100.0),
        speed=10.0,
        anchor_offset_y=10.0,
        elevation=120.0,
        render_y_offset=12.0,
    )

    assert entity.anchor_offset_y == 10.0
    assert entity.elevation == 120.0
    assert entity.render_y_offset == 12.0
    assert entity.get_ground_pivot() == 100

    # Relative clickable bounding box shifts vertically by elevation + dynamic drift, NOT anchor_offset_y
    _, min_y, _, max_y = entity.get_relative_bounding_box()
    assert min_y == pytest.approx(132.0)
    assert max_y > min_y


@pytest.mark.constraint("F-FW-SCENE-RENDERING-004-C-002", hash="5f099")
def test_parsing_anchor_offset_y_and_elevation() -> None:
    data = {
        "id": "bat",
        "type": "animated_sprite",
        "image": "assets/sprites/animals/bat.json",
        "scale": 1.0,
        "speed": 80.0,
        "anchor_offset_y": 8,
        "elevation": 120,
        "movement": {"type": "ellipse", "center": [260, 65], "radius_x": 35, "radius_y": 8, "elevation_drift": 10},
    }

    model = AnimatedSpriteDrawingModel(**data)
    assert model.anchor_offset_y == 8
    assert model.elevation == 120
    assert model.movement.elevation_drift == 10
