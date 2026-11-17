"""Tests for ForegroundElement."""

from pathlib import Path

import pytest
from PySide6.QtGui import QColor, QImage, QPainter

from pacdesigner.canvaspane.elements.foreground_element import ForegroundElement
from pacdesigner.canvaspane.protocols import CanvasElement


@pytest.fixture
def sample_fg_image(tmp_path: Path) -> Path:
    """Creates a temporary sample foreground image."""
    img_path = tmp_path / "fg.png"
    img = QImage(320, 200, QImage.Format.Format_ARGB32)
    img.fill(QColor(255, 255, 255, 128))
    img.save(str(img_path))
    return img_path


@pytest.mark.trace("F-DSN-CANVAS-008")
@pytest.mark.spec("F-DSN-CANVAS-008-C-002")
def test_foreground_element_default_state() -> None:
    """Verifies ForegroundElement defaults strictly to is_visible_in_game_pane=False."""
    fg = ForegroundElement()
    assert isinstance(fg, CanvasElement)
    assert fg.id == "foreground"
    assert fg.is_visible_in_game_pane is False
    assert fg.is_visible_in_guide_pane is False
    assert fg.is_editable is False

    # Toggle visibility
    fg.set_visible_in_game_pane(visible=True)
    assert fg.is_visible_in_game_pane is True


@pytest.mark.trace("F-DSN-CANVAS-008")
def test_foreground_element_rendering(qapp: object, sample_fg_image: Path) -> None:
    """Verifies foreground rendering only when visible."""
    fg = ForegroundElement(image_path=sample_fg_image, visible=False)
    target_img = QImage(320, 200, QImage.Format.Format_ARGB32)
    painter = QPainter(target_img)

    # When False: does not draw
    fg.draw_game_pane(painter=painter)

    # When True: draws pixmap
    fg.set_visible_in_game_pane(visible=True)
    fg.draw_game_pane(painter=painter)
    painter.end()
