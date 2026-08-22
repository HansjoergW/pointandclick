from pacframework.core.navigation.geometry import BoundingBox, Point
from pacframework.rendering.static_image_renderer import StaticImageRenderer


def test_static_image_renderer_none_texture():
    drawbox = BoundingBox(bottom_left=Point(x=0, y=0), top_right=Point(x=100, y=100))
    # Should not raise exception
    StaticImageRenderer.draw_texture(None, drawbox)
