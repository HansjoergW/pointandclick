"""Static drawing strategy for scenery images with canonical framework math parity."""

from pathlib import Path

from PySide6.QtCore import QRectF
from PySide6.QtGui import QPixmap, QTransform

from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.rendering.layout import calculate_entity_sprite_rect


class StaticDrawing:
    """Strategy for static image scenery drawings matching framework math."""

    def __init__(
        self,
        *,
        image_path: Path | str | None = None,
        source_rect: tuple[int, int, int, int] | None = None,
        position: PixelPoint | Point | None = None,
        width: int | None = None,
        height: int | None = None,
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
            position: Optional bottom-center ground anchor coordinate.
            width: Optional explicit target width in integer virtual pixels (None = native).
            height: Optional explicit target height in integer virtual pixels (None = native).
            draw_shadow: Whether to render ground drop shadow.
            anchor_offset_y: Vertical pixels from bottom of image to ground-contact base line.
            elevation: Hover height in unscaled virtual pixels above the ground plane.
            flip_x: Whether to mirror the loaded pixmap horizontally at load time.
            flip_y: Whether to mirror the loaded pixmap vertically at load time.
        """
        self._image_path: Path | None = Path(image_path) if image_path is not None else None
        self._source_rect: tuple[int, int, int, int] | None = source_rect
        self._position: Point = (
            Point(x=float(position.x), y=float(position.y)) if position is not None else Point(x=0.0, y=0.0)
        )
        self._width: int | None = width
        self._height: int | None = height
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
        """Vertical pixels from bottom of image to ground-contact base line."""
        return self._anchor_offset_y

    @property
    def elevation(self) -> float:
        """Hover height in unscaled virtual pixels above the ground plane."""
        return self._elevation

    @property
    def width(self) -> int | None:
        """Optional explicit width in integer virtual pixels."""
        return self._width

    @property
    def height(self) -> int | None:
        """Optional explicit height in integer virtual pixels."""
        return self._height

    @property
    def image_path(self) -> Path | None:
        """Resolved path to the image file, if configured."""
        return self._image_path

    @property
    def source_rect(self) -> tuple[int, int, int, int] | None:
        """Optional (x, y, width, height) crop rectangle within the backing Object Sheet."""
        return self._source_rect

    def compute_ground_position(self) -> Point:
        """Return canonical bottom-center ground position with framework parity."""
        return Point(x=self._position.x, y=self._position.y)

    def get_bounding_rect(self) -> QRectF:
        """Return visual bounding rectangle in bottom-left game coordinates."""
        pix = self.get_pixmap()
        native_w = float(pix.width()) if pix is not None and not pix.isNull() else float(self._width or 0)
        native_h = float(pix.height()) if pix is not None and not pix.isNull() else float(self._height or 0)
        if native_w <= 0.0 or native_h <= 0.0:
            return QRectF(0.0, 0.0, 0.0, 0.0)

        sx = (float(self._width) / native_w) if self._width is not None else 1.0
        sy = (float(self._height) / native_h) if self._height is not None else 1.0
        draw_x, draw_y, draw_w, draw_h = calculate_entity_sprite_rect(
            x=self._position.x,
            y=self._position.y,
            frame_width=native_w,
            frame_height=native_h,
            scale_x=sx,
            scale_y=sy,
            anchor_offset_y=self._anchor_offset_y,
            elevation=self._elevation,
        )
        return QRectF(draw_x, draw_y, draw_w, draw_h)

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
