from unittest.mock import MagicMock

from pacframework.core.navigation.geometry import BoundingBox, Point
from pacframework.rendering.static_image_renderer import StaticImageRenderer


def test_static_image_renderer_none_texture():
    drawbox = BoundingBox(bottom_left=Point(x=0, y=0), top_right=Point(x=100, y=100))
    # Should not raise exception
    StaticImageRenderer.draw_texture(texture=None, drawbox=drawbox)


def test_static_image_renderer_valid_texture():
    from unittest.mock import patch

    drawbox = BoundingBox(bottom_left=Point(x=10, y=20), top_right=Point(x=110, y=120))
    mock_texture = MagicMock()

    with patch("arcade.draw_texture_rect") as mock_draw:
        StaticImageRenderer.draw_texture(texture=mock_texture, drawbox=drawbox)
        mock_draw.assert_called_once()
