"""Unit tests for ResolutionConfig virtual canvas dimensions and filter."""

import pytest
from pydantic import ValidationError

from pacframework.core.engine.resolution import ResolutionConfig


def test_resolution_config_defaults() -> None:
    """Verifies default virtual resolution and pixel perfect filtering."""
    cfg = ResolutionConfig()

    assert cfg.virtual_width == 1280
    assert cfg.virtual_height == 720
    assert cfg.pixel_perfect_filter is True


def test_resolution_config_custom_values() -> None:
    """Verifies custom virtual resolution assignment."""
    cfg = ResolutionConfig(virtual_width=640, virtual_height=360, pixel_perfect_filter=False)

    assert cfg.virtual_width == 640
    assert cfg.virtual_height == 360
    assert cfg.pixel_perfect_filter is False


def test_resolution_config_bounds() -> None:
    """Verifies positive non-zero validation constraints."""
    with pytest.raises(ValidationError):
        ResolutionConfig(virtual_width=0)

    with pytest.raises(ValidationError):
        ResolutionConfig(virtual_height=-10)
