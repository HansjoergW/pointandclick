"""Static drawing strategy for scenery images with canonical framework math parity."""

from pathlib import Path

from PySide6.QtCore import QRectF
from PySide6.QtGui import QPixmap, QTransform

from pacframework.core.navigation.geometry import BoundingBox, Point
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox


class StaticDrawing:
    """Strategy for static image scenery drawings matching framework math."""

    def __init__(
        self,
        *,
        image_path: Path | str | None = None,
        source_rect: tuple[int, int, int, int] | None = None,
        drawbox: PixelBoundingBox | BoundingBox | None = None,
        draw_shadow: bool = False,
        anchor_offset_y: float = 0.0,
        elevation: float = 0.0,
        flip_x: bool = False,
        flip_y: bool = False,
    ) -> None:
        """Initialize StaticDrawing.

        Args:
            image_path: Optional path to the static image asset.
            source_rect: Optional (x, y, width, height) top-left crop region for Object Sheet sub-regions.
            drawbox: Optional canonical framework PixelBoundingBox or BoundingBox.
            draw_shadow: Whether to render ground drop shadow.
            anchor_offset_y: Vertical pixels from bottom of drawbox/image to ground-contact base line.
            elevation: Hover height in unscaled virtual pixels above the ground plane.
            flip_x: Whether to mirror the loaded pixmap horizontally at load time.
            flip_y: Whether to mirror the loaded pixmap vertically at load time.
        """
        self._image_path: Path | None = Path(image_path) if image_path is not None else None
        self._source_rect: tuple[int, int, int, int] | None = source_rect
        self._drawbox: BoundingBox | None = (
            drawbox.to_bounding_box() if isinstance(drawbox, PixelBoundingBox) else drawbox
        )
        self._draw_shadow: bool = draw_shadow
        self._anchor_offset_y: float = float(anchor_offset_y)
        self._elevation: float = float(elevation)
        self._is_flipped_x: bool = bool(flip_x)
        self._is_flipped_y: bool = bool(flip_y)
        self._pixmap_cache: QPixmap | None = None

    @property
    def is_flipped_x(self) -> bool:
        """Whether the static drawing pixmap is mirrored horizontally at load time."""
        return self._is_flipped_x

    @property
    def is_flipped_y(self) -> bool:
        """Whether the static drawing pixmap is mirrored vertically at load time."""
        return self._is_flipped_y

    @property
    def draw_shadow(self) -> bool:
        """Whether a ground drop shadow should be rendered below this drawing."""
        return self._draw_shadow

    @property
    def anchor_offset_y(self) -> float:
        """Vertical pixels from bottom of drawbox/image to ground-contact base line."""
        return self._anchor_offset_y

    @property
    def elevation(self) -> float:
        """Hover height in unscaled virtual pixels above the ground plane."""
        return self._elevation

    @property
    def drawbox(self) -> BoundingBox | None:
        """Canonical framework bounding box, if configured."""
        return self._drawbox

    @property
    def image_path(self) -> Path | None:
        """Resolved path to the image file, if configured."""
        return self._image_path

    @property
    def source_rect(self) -> tuple[int, int, int, int] | None:
        """Optional (x, y, width, height) crop rectangle within the backing Object Sheet."""
        return self._source_rect

    def compute_ground_position(self) -> Point:
        """Calculates canonical ground position with framework parity.

        Math parity with pacframework.rendering.drawables.static_image:
        width = top_right.x - bottom_left.x
        pos = Point(x = bottom_left.x + width / 2.0, y = bottom_left.y + anchor_offset_y)

        Returns:
            Computed framework Point in scene coordinates.
        """
        if self._drawbox is not None:
            width = float(self._drawbox.top_right.x - self._drawbox.bottom_left.x)
            return Point(
                x=float(self._drawbox.bottom_left.x) + width / 2.0,
                y=float(self._drawbox.bottom_left.y) + self._anchor_offset_y,
            )
        return Point(x=0.0, y=0.0)

    def get_bounding_rect(self) -> QRectF:
        """Returns visual bounding rectangle in scene coordinates.

        Returns:
            QRectF matching drawbox bounds if present, or pixmap dimension bounds.
        """
        if self._drawbox is not None:
            x = float(self._drawbox.bottom_left.x)
            y = float(self._drawbox.bottom_left.y) + self._elevation
            w = float(self._drawbox.top_right.x - self._drawbox.bottom_left.x)
            h = float(self._drawbox.top_right.y - self._drawbox.bottom_left.y)
            return QRectF(x, y, w, h)

        pix = self.get_pixmap()
        if pix is not None and not pix.isNull():
            return QRectF(0.0, 0.0, float(pix.width()), float(pix.height()))
        return QRectF(0.0, 0.0, 0.0, 0.0)

    @staticmethod
    def _apply_pixmap_flip(*, pixmap: QPixmap, flip_x: bool, flip_y: bool) -> QPixmap:
        """Mirror a QPixmap horizontally and/or vertically strictly at load time."""
        if not flip_x and not flip_y:
            return pixmap
        transform = QTransform()
        transform.scale(-1.0 if flip_x else 1.0, -1.0 if flip_y else 1.0)
        return pixmap.transformed(transform)

    def get_pixmap(self) -> QPixmap | None:
        """Returns the loaded (and optionally cropped/mirrored) QPixmap for this static drawing.

        Returns:
            Cached QPixmap or None if image path is missing, invalid, or source_rect is out of bounds.
        """
        if self._pixmap_cache is not None:
            return self._pixmap_cache

        if self._image_path is not None and self._image_path.is_file():
            pix = QPixmap(str(self._image_path))
            if not pix.isNull():
                if self._source_rect is not None:
                    rx, ry, rw, rh = self._source_rect
                    if rx < 0 or ry < 0 or rw <= 0 or rh <= 0 or rx + rw > pix.width() or ry + rh > pix.height():
                        return None
                    cropped = pix.copy(rx, ry, rw, rh)
                    if cropped.isNull():
                        return None
                    self._pixmap_cache = self._apply_pixmap_flip(
                        pixmap=cropped,
                        flip_x=self._is_flipped_x,
                        flip_y=self._is_flipped_y,
                    )
                    return self._pixmap_cache
                self._pixmap_cache = self._apply_pixmap_flip(
                    pixmap=pix,
                    flip_x=self._is_flipped_x,
                    flip_y=self._is_flipped_y,
                )
                return self._pixmap_cache

        return None
