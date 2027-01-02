from unittest.mock import MagicMock, patch

import pytest

from pacframework.core.navigation.geometry import Dimension, Point
from pacframework.rendering.static_image_renderer import StaticImageRenderer


def test_static_image_renderer_none_texture() -> None:
    """Verify None texture is safely ignored."""
    StaticImageRenderer.draw_texture(
        texture=None,
        position=Point(x=50.0, y=50.0),
        size=Dimension(width=100.0, height=100.0),
    )


def test_static_image_renderer_valid_texture() -> None:
    """Verify valid texture renders centered horizontally at x and anchored at bottom y."""
    mock_texture = MagicMock()
    mock_texture.width = 100
    mock_texture.height = 100

    with patch("arcade.draw_texture_rect") as mock_draw:
        StaticImageRenderer.draw_texture(
            texture=mock_texture,
            position=Point(x=60.0, y=20.0),
            size=Dimension(width=100.0, height=100.0),
        )
        mock_draw.assert_called_once()
        _, rect = mock_draw.call_args[0]
        assert rect.left == pytest.approx(10.0)
        assert rect.bottom == pytest.approx(20.0)
        assert rect.width == pytest.approx(100.0)
        assert rect.height == pytest.approx(100.0)


def test_static_image_renderer_applies_elevation_and_scaled_anchor_offset() -> None:
    """Verify StaticImageRenderer shifts rect by +elevation and subtracts scaled anchor_offset_y."""
    mock_texture = MagicMock()
    mock_texture.width = 50
    mock_texture.height = 50

    with patch("arcade.draw_texture_rect") as mock_draw:
        StaticImageRenderer.draw_texture(
            texture=mock_texture,
            position=Point(x=60.0, y=20.0),
            size=Dimension(width=100.0, height=100.0),
            anchor_offset_y=5.0,
            elevation=35.0,
        )
        mock_draw.assert_called_once()
        _, rect = mock_draw.call_args[0]
        assert rect.left == pytest.approx(10.0)
        # draw_y = 20 + 35 - (5 * (100/50)) = 45
        assert rect.bottom == pytest.approx(45.0)
        assert rect.width == pytest.approx(100.0)
        assert rect.height == pytest.approx(100.0)
