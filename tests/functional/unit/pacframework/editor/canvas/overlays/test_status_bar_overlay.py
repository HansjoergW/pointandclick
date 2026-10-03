"""Unit tests for StatusBarOverlay."""

from unittest.mock import MagicMock, patch

from pacframework.editor.canvas.overlays.layer_filters import LayerVisibility
from pacframework.editor.canvas.overlays.status_bar_overlay import StatusBarOverlay


def test_status_bar_overlay_init() -> None:
    """Verify default and custom status bar height."""
    bar = StatusBarOverlay()
    assert bar.height == 24.0

    custom = StatusBarOverlay(height=30.0)
    assert custom.height == 30.0


def test_status_bar_overlay_draw() -> None:
    """Verify draw calls arcade drawing primitives with correct status string."""
    bar = StatusBarOverlay()

    mock_camera = MagicMock()
    mock_camera.viewport_width = 1280.0
    mock_camera.zoom = 1.25
    mock_camera.screen_to_world.return_value = (320.0, 240.0)

    mock_context = MagicMock()
    mock_context.is_dirty = True
    mock_context.scene.id = "room_street"

    layers = LayerVisibility()

    with (
        patch("arcade.draw_rect_filled") as mock_draw_rect,
        patch("arcade.draw_text") as mock_draw_text,
    ):
        bar.draw(
            camera=mock_camera,
            context=mock_context,
            layers=layers,
            mouse_x=100.0,
            mouse_y=200.0,
        )

        mock_camera.screen_to_world.assert_called_once_with(screen_x=100.0, screen_y=200.0)
        assert mock_draw_rect.called
        assert mock_draw_text.called

        args, kwargs = mock_draw_text.call_args
        text_arg = kwargs.get("text", "")
        assert "Scene: room_street*" in text_arg
        assert "Zoom: 1.25x" in text_arg
        assert "World: (320, 240)" in text_arg
        assert "[Ctrl+O] Open" in text_arg
