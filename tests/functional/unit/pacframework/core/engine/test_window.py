"""Unit tests for WindowConfig display properties."""

import pytest
from pydantic import ValidationError

from pacframework.core.engine.window import WindowConfig


def test_window_config_defaults() -> None:
    """Verifies default window configuration dimensions, title, and fullscreen flag."""
    cfg = WindowConfig()

    assert cfg.width == 1280
    assert cfg.height == 720
    assert cfg.title == "Point & Click Adventure"
    assert cfg.fullscreen is False


def test_window_config_custom_values() -> None:
    """Verifies custom window parameters."""
    cfg = WindowConfig(width=1920, height=1080, title="Custom Title", fullscreen=True)

    assert cfg.width == 1920
    assert cfg.height == 1080
    assert cfg.title == "Custom Title"
    assert cfg.fullscreen is True


def test_window_config_bounds() -> None:
    """Verifies non-zero positive constraints."""
    with pytest.raises(ValidationError):
        WindowConfig(width=0)

    with pytest.raises(ValidationError):
        WindowConfig(height=-50)
