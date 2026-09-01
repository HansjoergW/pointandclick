from pacframework.core.navigation.geometry import Point
from pacframework.core.scene.entities import MovingEntity
from pacframework.rendering.drawables.animated_sprite import (
    AnimatedSpriteDrawingModel,
)


def test_render_y_offset_sorting_decoupling():
    # Instantiate entity with a render_y_offset
    entity = MovingEntity(position=Point(x=100.0, y=100.0), speed=10.0, ground_offset=-10.0, render_y_offset=120.0)

    assert entity.render_y_offset == 120.0
    # Sorting pivot must NOT include render_y_offset (y + ground_offset = 100 - 10 = 90)
    assert entity.get_ground_pivot() == 90


def test_parsing_render_y_offset():
    data = {
        "id": "bat",
        "type": "animated_sprite",
        "image": "assets/sprites/animals/bat.json",
        "scale": 1.0,
        "speed": 80.0,
        "ground_offset": 0,
        "render_y_offset": 120.0,
        "movement": {"type": "ellipse", "center": [260, 65], "radius_x": 35, "radius_y": 8},
    }

    model = AnimatedSpriteDrawingModel(**data)
    assert model.render_y_offset == 120.0
