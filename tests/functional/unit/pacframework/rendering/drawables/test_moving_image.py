"""Functional tests for MovingImageDrawable."""

from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint
from pacframework.core.scene.entities import MovingEntity, StaticSceneryEntity
from pacframework.rendering.drawables.moving_image import (
    MovingImageDrawable,
    MovingImageDrawingModel,
)
from pacframework.rendering.drawables.static_image import (
    StaticImageDrawable,
    StaticImageDrawingModel,
)


def test_static_image_drawable_has_static_scenery_entity():
    """Verify StaticImageDrawable instantiates and holds a StaticSceneryEntity."""
    model = StaticImageDrawingModel(
        type="static_img_object",
        image="assets/objects/lantern.png",
        drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=100, y=50), top_right=PixelPoint(x=120, y=90)),
        ground_offset=5,
    )
    drawable = StaticImageDrawable(model=model)
    assert isinstance(drawable.entity, StaticSceneryEntity)
    assert drawable.entity.x == 110.0
    assert drawable.entity.y == 50.0
    assert drawable.get_ground_pivot() == 55


def test_moving_image_drawable_movement_and_rendering():
    """Verify MovingImageDrawable creates MovingEntity and updates position according to movement controller."""
    model = MovingImageDrawingModel(
        id="cloud_1",
        type="moving_image",
        image="assets/objects/lantern.png",
        width=40,
        height=30,
        speed=50.0,
        ground_offset=10,
        movement=PatrolMovementConfig(
            type="patrol",
            waypoints=[PixelPoint(x=100, y=200), PixelPoint(x=300, y=200)],
            mode="loop",
        ),
    )

    drawable = MovingImageDrawable(model=model)
    drawable._ensure_entity()

    assert drawable.entity is not None
    assert isinstance(drawable.entity, MovingEntity)
    assert drawable.entity.x == 100.0
    assert drawable.entity.y == 200.0
    assert drawable.get_ground_pivot() == 210

    # Advance movement: first tick arrives at spawn waypoint, next updates along patrol path
    drawable.update(delta_time=0.1)
    assert drawable.entity.waypoints == [Point(x=300, y=200)]
    drawable.update(delta_time=1.0)
    assert drawable.entity.x == 150.0
    assert drawable.entity.y == 200.0

    # Headless draw invocation
    drawable.draw()


def test_moving_image_drawable_draw_with_texture():
    """Verify MovingImageDrawable loads texture and delegates to StaticImageRenderer."""
    from unittest.mock import MagicMock, patch

    model = MovingImageDrawingModel(
        id="cloud_2",
        type="moving_image",
        image="test_cloud.png",
        width=50,
        height=40,
        speed=10.0,
        movement=PatrolMovementConfig(
            type="patrol",
            waypoints=[PixelPoint(x=0, y=0), PixelPoint(x=10, y=0)],
        ),
    )
    drawable = MovingImageDrawable(model=model)
    drawable._ensure_entity()

    with (
        patch("arcade.load_texture") as mock_load,
        patch("pacframework.rendering.static_image_renderer.StaticImageRenderer.draw_texture") as mock_draw,
    ):
        mock_load.return_value = MagicMock()
        drawable.draw()
        mock_load.assert_called_once_with("test_cloud.png")
        mock_draw.assert_called_once()
