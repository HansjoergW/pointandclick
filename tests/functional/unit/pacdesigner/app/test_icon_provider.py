"""Unit tests for IconProvider asset loading and QStyle fallbacks."""

from __future__ import annotations

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QStyle

from pacdesigner.app.icon_provider import IconProvider


def test_icon_provider_resolves_existing_svg(qapp: QApplication) -> None:
    """Existing bundled SVG icons resolve to non-null QIcon."""
    icon = IconProvider.get_icon(name="folder-open")
    assert not icon.isNull()


def test_icon_provider_falls_back_to_qstyle(qapp: QApplication) -> None:
    """Missing SVG falls back to standard QStyle pixmap."""
    icon = IconProvider.get_icon(
        name="nonexistent_icon_xyz",
        fallback=QStyle.StandardPixmap.SP_DialogOpenButton,
    )
    assert not icon.isNull()


def test_icon_provider_returns_empty_icon_when_no_match(qapp: QApplication) -> None:
    """Missing SVG and no fallback returns empty QIcon."""
    icon = IconProvider.get_icon(name="nonexistent_icon_xyz")
    assert isinstance(icon, QIcon)
    assert icon.isNull()


def test_icon_provider_loads_all_bundled_assets(qapp: QApplication) -> None:
    """All bundled designer toolbar icons load cleanly."""
    expected_icons = [
        "folder-open",
        "save",
        "undo",
        "redo",
        "maximize",
        "gamepad",
        "ruler",
        "layers",
        "play",
        "square",
        "settings",
    ]
    for name in expected_icons:
        icon = IconProvider.get_icon(name=name)
        assert not icon.isNull(), f"Expected icon {name}.svg to load cleanly"
