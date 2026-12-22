"""Tests for StaticDrawing strategy."""

from pathlib import Path

import pytest
from PySide6.QtGui import QColor, QImage

from pacdesigner.canvaspane.drawing.static_drawing import StaticDrawing
from pacdesigner.canvaspane.protocols import Drawing
from pacframework.core.navigation.geometry import BoundingBox, Point


@pytest.fixture
def dummy_image_file(tmp_path: Path) -> Path:
    """Creates a temporary valid PNG image."""
    img_path = tmp_path / "test_image.png"
    img = QImage(32, 48, QImage.Format.Format_ARGB32)
    img.fill(QColor(255, 0, 0))
    img.save(str(img_path))
    return img_path


@pytest.mark.trace("F-DSN-CANVAS-008")
def test_static_drawing_implements_protocol() -> None:
    """Verifies StaticDrawing implements Drawing protocol."""
    drawing = StaticDrawing()
    assert isinstance(drawing, Drawing)


@pytest.mark.trace("F-DSN-CANVAS-008")
def test_static_drawing_framework_parity_math() -> None:
    """Verifies math parity with framework: pos.x = BL.x + width/2, pos.y = BL.y."""
    box = BoundingBox(
        bottom_left=Point(x=100.0, y=50.0),
        top_right=Point(x=140.0, y=110.0),
    )
    drawing = StaticDrawing(
        drawbox=box,
        draw_shadow=True,
        render_y_offset=12.5,
        ground_offset=5.0,
    )

    pos = drawing.compute_ground_position()
    assert pos.x == 120.0
    assert pos.y == 50.0
    assert drawing.draw_shadow is True
    assert drawing.render_y_offset == 12.5
    assert drawing.ground_offset == 5.0

    rect = drawing.get_bounding_rect()
    assert rect.x() == 100.0
    assert rect.y() == 50.0
    assert rect.width() == 40.0
    assert rect.height() == 60.0


@pytest.mark.trace("F-DSN-CANVAS-008")
def test_static_drawing_pixmap_loading(qapp: object, dummy_image_file: Path) -> None:
    """Verifies pixmap loading and caching."""
    drawing = StaticDrawing(image_path=dummy_image_file)
    pix = drawing.get_pixmap()
    assert pix is not None
    assert pix.width() == 32
    assert pix.height() == 48

    # Second call returns cached pixmap
    assert drawing.get_pixmap() is pix


@pytest.mark.trace("F-DSN-CANVAS-008")
def test_static_drawing_missing_file_returns_none(qapp: object, tmp_path: Path) -> None:
    """Verifies missing file gracefully returns None without error."""
    drawing = StaticDrawing(image_path=tmp_path / "missing.png")
    assert drawing.get_pixmap() is None
    rect = drawing.get_bounding_rect()
    assert rect.width() == 0.0


@pytest.mark.trace("F-DSN-CANVAS-008")
def test_static_drawing_drawbox_property() -> None:
    """Verifies drawbox property returns configured bounding box or None."""
    drawing_none = StaticDrawing()
    assert drawing_none.drawbox is None

    box = BoundingBox(bottom_left=Point(x=10.0, y=20.0), top_right=Point(x=30.0, y=40.0))
    drawing_box = StaticDrawing(drawbox=box)
    assert drawing_box.drawbox == box


@pytest.mark.constraint("F-DSN-CANVAS-008-C-014", hash="78394")
def test_static_drawing_crops_source_rect_and_caches(qapp: object, tmp_path: Path) -> None:
    """Verifies StaticDrawing crops backing QPixmap via source_rect and falls back cleanly if out of bounds."""
    img_path = tmp_path / "sheet.png"
    img = QImage(64, 48, QImage.Format.Format_ARGB32)
    img.fill(QColor(0, 0, 255))
    for px in range(10, 26):
        for py in range(8, 20):
            img.setPixelColor(px, py, QColor(0, 255, 0))
    img.save(str(img_path))

    drawing = StaticDrawing(image_path=img_path, source_rect=(10, 8, 16, 12))
    assert drawing.source_rect == (10, 8, 16, 12)
    pix = drawing.get_pixmap()
    assert pix is not None
    assert pix.width() == 16
    assert pix.height() == 12
    assert pix.toImage().pixelColor(0, 0) == QColor(0, 255, 0)
    assert drawing.get_pixmap() is pix

    # Out-of-bounds source_rect gracefully returns None
    oob_drawing = StaticDrawing(image_path=img_path, source_rect=(50, 40, 30, 20))
    assert oob_drawing.get_pixmap() is None
