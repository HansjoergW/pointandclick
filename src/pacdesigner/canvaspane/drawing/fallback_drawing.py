"""Fallback bounding-box drawable for unregistered drawing model types (ADR-014)."""

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen


class FallbackBoundingBoxDrawable:
    """Renders a dashed bounding box and type label for unregistered drawing models."""

    def __init__(self, *, drawing_id: str, type_name: str) -> None:
        """Initialize FallbackBoundingBoxDrawable.

        Args:
            drawing_id: Identifier of the drawing.
            type_name: Unregistered drawing model type name.
        """
        self.drawing_id: str = drawing_id
        self.type_name: str = type_name

    def draw(self, *, painter: QPainter, rect: QRectF) -> None:
        """Draw a dashed orange bounding box with the unregistered type label."""
        pen = QPen(QColor("#FFA500"))
        pen.setStyle(Qt.PenStyle.DashLine)
        pen.setWidth(2)
        painter.setPen(pen)
        painter.drawRect(rect)
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, f"[{self.type_name}]")
