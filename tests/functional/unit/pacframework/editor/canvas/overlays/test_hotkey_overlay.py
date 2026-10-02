"""Unit tests for HotkeyOverlay component."""

from pacframework.editor.canvas.overlays.hotkey_overlay import HotkeyOverlay


def test_hotkey_overlay_state_and_visibility() -> None:
    """Verify hotkey overlay initialization, toggle, and hide behavior."""
    overlay = HotkeyOverlay(visible=False)
    assert not overlay.is_visible

    # Toggle visible
    assert overlay.toggle() is True
    assert overlay.is_visible is True

    # Toggle hide
    assert overlay.toggle() is False
    assert overlay.is_visible is False

    # Explicit hide
    overlay.toggle()
    assert overlay.is_visible is True
    overlay.hide()
    assert overlay.is_visible is False


def test_hotkey_overlay_draw() -> None:
    """Verify drawing when hidden (noop) and when visible."""
    from unittest.mock import patch

    overlay = HotkeyOverlay(visible=False)
    with (
        patch("arcade.draw_rect_filled") as mock_rect,
        patch("arcade.draw_rect_outline") as mock_outline,
        patch("arcade.draw_text") as mock_text,
    ):
        # Hidden: no draws
        overlay.draw(screen_width=1280.0, screen_height=720.0)
        mock_rect.assert_not_called()
        mock_outline.assert_not_called()
        mock_text.assert_not_called()

        # Visible: renders background cards and text
        overlay.toggle()
        overlay.draw(screen_width=1280.0, screen_height=720.0)
        assert mock_rect.call_count >= 2
        mock_outline.assert_called_once()
        assert mock_text.call_count > 5
