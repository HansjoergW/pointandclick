import pytest

from pacframework.core.navigation.geometry import Drawable
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint
from pacframework.core.scene.entities import StaticSceneryEntity
from pacframework.rendering.drawables.static_image import (
    StaticImageDrawable,
    StaticImageDrawingModel,
)


@pytest.mark.feature("F-FW-SCENE-RENDERING-004", hash="20843")
@pytest.mark.constraint("F-FW-SCENE-RENDERING-004-C-001", hash="eeb74")
def test_static_image_drawable():
    model = StaticImageDrawingModel(
        type="static_img_object",
        image="assets/objects/lantern.png",
        drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=100, y=50), top_right=PixelPoint(x=120, y=90)),
        ground_offset=5,
    )
    drawable = StaticImageDrawable(model=model)
    assert isinstance(drawable, Drawable)
    assert isinstance(drawable.entity, StaticSceneryEntity)
    assert drawable.entity.x == 110.0
    assert drawable.entity.y == 50.0
    assert drawable.get_ground_pivot() == 55
