"""Tests for layer visibility filters."""

from pacframework.editor.canvas.overlays.layer_filters import LayerVisibility


def test_layer_visibility_defaults_and_toggles() -> None:
    """Verify default active layers and toggle state changes."""
    layers = LayerVisibility()
    assert layers.show_background is True
    assert layers.show_foreground is True
    assert layers.show_walkbox is True
    assert layers.show_hotspots is True
    assert layers.show_grid is True

    # Test toggles
    assert layers.toggle_background() is False
    assert layers.show_background is False

    assert layers.toggle_foreground() is False
    assert layers.show_foreground is False

    assert layers.toggle_walkbox() is False
    assert layers.show_walkbox is False

    assert layers.toggle_hotspots() is False
    assert layers.show_hotspots is False

    assert layers.toggle_grid() is False
    assert layers.show_grid is False

    # Summary string formatting
    summary = layers.summary_string()
    assert "B:off" in summary
    assert "F:off" in summary
    assert "W:off" in summary
    assert "H:off" in summary
    assert "G:off" in summary

    # Toggle back
    layers.toggle_background()
    assert "B:ON" in layers.summary_string()
