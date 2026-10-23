"""Tests for BackgroundElement."""

from pathlib import Path

import pytest
from PySide6.QtGui import QColor, QImage, QPainter

from pacdesigner.canvaspane.elements.background_element import BackgroundElement
from pacdesigner.canvaspane.protocols import CanvasElement


@pytest.fixture
def sample_bg_image(tmp_path: Path) -> Path:
    """Creates a temporary sample background image."""
    img_path = tmp_path / "bg.png"
    img = QImage(320, 200, QImage.Format.Format_ARGB32)
    img.fill(QColor(10, 20, 30))
    img.save(str(img_path))
    return img_path


@pytest.mark.trace("F-DSN-CANVAS-008")
def test_background_element_protocol() -> None:
    """Verifies BackgroundElement satisfies CanvasElement protocol."""
    bg = BackgroundElement(element_id="bg_1")
    assert isinstance(bg, CanvasElement)
    assert bg.id == "bg_1"
    assert bg.is_visible_in_game_pane is True
    assert bg.is_visible_in_guide_pane is False
    assert bg.is_editable is False


@pytest.mark.trace("F-DSN-CANVAS-008")
def test_background_element_rendering(qapp: object, sample_bg_image: Path) -> None:
    """Verifies background image loading and rendering without crash."""
    bg = BackgroundElement(
        image_path=sample_bg_image,
        width=320.0,
        height=200.0,
    )
    pix = bg.get_pixmap()
    assert pix is not None
    assert pix.width() == 320
    assert pix.height() == 200

    target_img = QImage(320, 200, QImage.Format.Format_ARGB32)
    painter = QPainter(target_img)
    bg.draw_game_pane(painter=painter)
    painter.end()


@pytest.mark.trace("F-DSN-CANVAS-008")
def test_background_element_missing_image_placeholder(qapp: object, tmp_path: Path) -> None:
    """Verifies placeholder rendering when image is missing."""
    bg = BackgroundElement(
        image_path=tmp_path / "missing.png",
        width=400.0,
        height=300.0,
    )
    target_img = QImage(400, 300, QImage.Format.Format_ARGB32)
    painter = QPainter(target_img)
    # Renders hatched placeholder without throwing
    bg.draw_game_pane(painter=painter)
    painter.end()
