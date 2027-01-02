"""Tests for StaticDrawing strategy."""

from pathlib import Path

import pytest
from PySide6.QtGui import QColor, QImage

from pacdesigner.canvaspane.drawing.static_drawing import StaticDrawing
from pacdesigner.canvaspane.protocols import Drawing
from pacframework.core.navigation.geometry import Point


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
    """Verifies bottom-center anchor and elevation/anchor_offset_y math parity with framework."""
    drawing = StaticDrawing(
        position=Point(x=120.0, y=55.0),
        width=40,
        height=60,
        draw_shadow=True,
        elevation=12.5,
        anchor_offset_y=5.0,
    )

    pos = drawing.compute_ground_position()
    assert pos.x == 120.0
    assert pos.y == 55.0
    assert drawing.draw_shadow is True
    assert drawing.elevation == 12.5
    assert drawing.anchor_offset_y == 5.0

    rect = drawing.get_bounding_rect()
    assert rect.x() == pytest.approx(100.0)
    # draw_y = 55 + 12.5 - 5.0 = 62.5
    assert rect.y() == pytest.approx(62.5)
    assert rect.width() == pytest.approx(40.0)
    assert rect.height() == pytest.approx(60.0)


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
def test_static_drawing_size_properties() -> None:
    """Verifies width/height properties return configured integer dimensions or None."""
    drawing_none = StaticDrawing()
    assert drawing_none.width is None
    assert drawing_none.height is None

    drawing_sized = StaticDrawing(position=Point(x=20.0, y=20.0), width=20, height=20)
    assert drawing_sized.width == 20
    assert drawing_sized.height == 20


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


@pytest.mark.spec("F-DSN-CANVAS-005-C-003")
def test_static_drawing_applies_load_time_flip_for_standalone_and_cropped(qapp: object, tmp_path: Path) -> None:
    """Verify StaticDrawing mirrors QPixmap at load time for both standalone and cropped Object-Sheet regions."""
    img_path = tmp_path / "asym_qt.png"
    img = QImage(4, 4, QImage.Format.Format_ARGB32)
    img.fill(QColor(0, 0, 0))
    img.setPixelColor(0, 0, QColor(255, 0, 0))
    img.setPixelColor(3, 0, QColor(0, 255, 0))
    img.setPixelColor(0, 3, QColor(0, 0, 255))
    img.setPixelColor(3, 3, QColor(255, 255, 0))
    img.save(str(img_path))

    d_normal = StaticDrawing(image_path=img_path)
    d_fx = StaticDrawing(image_path=img_path, flip_x=True)
    d_fy = StaticDrawing(image_path=img_path, flip_y=True)
    d_fxy = StaticDrawing(image_path=img_path, flip_x=True, flip_y=True)
    d_crop_fx = StaticDrawing(image_path=img_path, source_rect=(0, 0, 4, 4), flip_x=True)

    assert d_fx.is_flipped_x is True
    assert d_fx.is_flipped_y is False
    pix_n = d_normal.get_pixmap()
    pix_fx = d_fx.get_pixmap()
    pix_fy = d_fy.get_pixmap()
    pix_fxy = d_fxy.get_pixmap()
    pix_cfx = d_crop_fx.get_pixmap()

    assert pix_n is not None
    assert pix_fx is not None
    assert pix_fy is not None
    assert pix_fxy is not None
    assert pix_cfx is not None
    assert pix_n.toImage().pixelColor(0, 0) == QColor(255, 0, 0)
    assert pix_fx.toImage().pixelColor(0, 0) == QColor(0, 255, 0)
    assert pix_fy.toImage().pixelColor(0, 0) == QColor(0, 0, 255)
    assert pix_fxy.toImage().pixelColor(0, 0) == QColor(255, 255, 0)
    assert pix_cfx.toImage().pixelColor(0, 0) == QColor(0, 255, 0)
    # Cached on subsequent calls
    assert d_fx.get_pixmap() is pix_fx


def test_static_drawing_anchor_offset_y_and_elevation_semantics() -> None:
    """Verify compute_ground_position returns anchor and get_bounding_rect applies elevation and anchor_offset_y."""
    drawing = StaticDrawing(position=Point(x=120.0, y=58.0), width=40, height=40, anchor_offset_y=8.0, elevation=25.0)

    ground_pos = drawing.compute_ground_position()
    assert ground_pos.x == pytest.approx(120.0)
    assert ground_pos.y == pytest.approx(58.0)

    rect = drawing.get_bounding_rect()
    assert rect.x() == pytest.approx(100.0)
    assert rect.y() == pytest.approx(75.0)
    assert rect.width() == pytest.approx(40.0)
    assert rect.height() == pytest.approx(40.0)
