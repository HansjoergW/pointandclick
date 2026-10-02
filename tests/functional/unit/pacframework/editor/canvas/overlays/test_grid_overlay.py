"""Unit tests for pacframework.editor.canvas.overlays.grid_overlay."""

from pacframework.editor.canvas.overlays.grid_overlay import GridOverlay
from pacframework.editor.canvas.viewport_camera import EditorCamera


def test_grid_overlay_initialization_and_toggle() -> None:
    """Verifies grid visibility toggling and properties."""
    grid = GridOverlay(grid_size=50.0)
    assert grid.visible is True

    grid.toggle()
    assert grid.visible is False

    grid.toggle()
    assert grid.visible is True


def test_grid_overlay_draw_noop_when_hidden() -> None:
    """Verifies that draw returns cleanly when not visible or zoomed far out."""
    grid = GridOverlay()
    cam = EditorCamera()
    grid.toggle()
    assert grid.visible is False
    # Drawing when hidden must be safe no-op
    grid.draw(camera=cam)


def test_grid_overlay_draw_visible() -> None:
    """Verifies that draw executes line rendering when visible."""
    from unittest.mock import patch

    grid = GridOverlay(grid_size=100.0)
    cam = EditorCamera(viewport_width=800.0, viewport_height=600.0)
    with patch("arcade.draw_line") as mock_draw_line:
        grid.draw(camera=cam)
        assert mock_draw_line.call_count > 0
