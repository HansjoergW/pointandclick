"""Unit tests for FallbackBoundingBoxDrawable."""

from PySide6.QtCore import QRectF
from PySide6.QtGui import QImage, QPainter

from pacdesigner.canvaspane.drawing.fallback_drawing import FallbackBoundingBoxDrawable


def test_fallback_bounding_box_drawable_draws_without_error(qapp) -> None:
    """Verify FallbackBoundingBoxDrawable renders dashed box and label onto a QImage."""
    del qapp
    drawable = FallbackBoundingBoxDrawable(drawing_id="unknown_1", type_name="custom_type")
    assert drawable.drawing_id == "unknown_1"
    assert drawable.type_name == "custom_type"

    image = QImage(100, 100, QImage.Format.Format_ARGB32)
    painter = QPainter(image)
    try:
        drawable.draw(painter=painter, rect=QRectF(10.0, 10.0, 80.0, 80.0))
    finally:
        painter.end()
