"""Animated sprite drawing strategy extracting and rendering Frame 0 preview at rest."""

import logging
from pathlib import Path

from PySide6.QtCore import QRect, QRectF
from PySide6.QtGui import QPixmap

from pacframework.core.json.loader import load_data_file
from pacframework.core.navigation.geometry import BoundingBox, Point
from pacframework.rendering.animation.models import SpriteManifestModel

logger = logging.getLogger(__name__)


class AnimatedDrawing:
    """Strategy for animated spritesheets rendering Frame 0 idle keyframe statically."""

    def __init__(
        self,
        *,
        manifest_path: Path | str | None = None,
        drawbox: BoundingBox | None = None,
        draw_shadow: bool = False,
        render_y_offset: float = 0.0,
        ground_offset: float = 0.0,
        frame_index: int = 0,
    ) -> None:
        """Initialize AnimatedDrawing.

        Args:
            manifest_path: Path to the sprite manifest (.yaml, .yml, or .json).
            drawbox: Optional canonical framework BoundingBox.
            draw_shadow: Whether to render ground drop shadow.
            render_y_offset: Visual vertical elevation offset.
            ground_offset: Ground offset for anchor positioning.
            frame_index: Linear frame index to display at rest (defaults to 0).
        """
        self._manifest_path: Path | None = Path(manifest_path) if manifest_path is not None else None
        self._drawbox: BoundingBox | None = drawbox
        self._draw_shadow: bool = draw_shadow
        self._render_y_offset: float = float(render_y_offset)
        self._ground_offset: float = float(ground_offset)
        self._frame_index: int = frame_index
        self._frame_cache: QPixmap | None = None
        self._resolved: bool = False

    @property
    def draw_shadow(self) -> bool:
        """Whether a ground drop shadow should be rendered below this drawing."""
        return self._draw_shadow

    @property
    def render_y_offset(self) -> float:
        """Vertical visual elevation offset applied to sprite rendering without altering ground Y."""
        return self._render_y_offset

    @property
    def ground_offset(self) -> float:
        """Ground offset for anchor calculations."""
        return self._ground_offset

    @property
    def drawbox(self) -> BoundingBox | None:
        """Canonical framework bounding box, if configured."""
        return self._drawbox

    @property
    def manifest_path(self) -> Path | None:
        """Path to the sprite manifest, if configured."""
        return self._manifest_path

    @property
    def frame_index(self) -> int:
        """Current frame index displayed for preview."""
        return self._frame_index

    def compute_ground_position(self) -> Point:
        """Calculates canonical ground position with framework parity.

        Returns:
            Computed framework Point in scene coordinates.
        """
        if self._drawbox is not None:
            width = float(self._drawbox.top_right.x - self._drawbox.bottom_left.x)
            return Point(
                x=float(self._drawbox.bottom_left.x) + width / 2.0,
                y=float(self._drawbox.bottom_left.y),
            )
        return Point(x=0.0, y=0.0)

    def get_bounding_rect(self) -> QRectF:
        """Returns visual bounding rectangle in scene coordinates.

        Returns:
            QRectF matching drawbox bounds if present, or frame dimension bounds.
        """
        if self._drawbox is not None:
            x = float(self._drawbox.bottom_left.x)
            y = float(self._drawbox.bottom_left.y)
            w = float(self._drawbox.top_right.x - self._drawbox.bottom_left.x)
            h = float(self._drawbox.top_right.y - self._drawbox.bottom_left.y)
            return QRectF(x, y, w, h)

        pix = self.get_pixmap()
        if pix is not None and not pix.isNull():
            return QRectF(0.0, 0.0, float(pix.width()), float(pix.height()))
        return QRectF(0.0, 0.0, 0.0, 0.0)

    def _resolve_candidate_path(self, *, path: Path) -> Path | None:
        """Resolves manifest or direct file, checking alternate extensions if necessary."""
        if path.is_file():
            return path
        for ext in (".yaml", ".yml", ".json"):
            candidate = path.with_suffix(ext)
            if candidate.is_file():
                return candidate
        return None

    def _extract_from_png(self, *, path: Path) -> QPixmap | None:
        """Extracts LPC South idle keyframe (64x64 at row 10, col 0) from direct PNG spritesheet."""
        sheet_pixmap = QPixmap(str(path))
        if sheet_pixmap.isNull():
            logger.warning("AnimatedDrawing: Failed to load spritesheet PNG: %s", path)
            return None

        frame_w = 64
        frame_h = 64
        lpc_row = 10
        lpc_col = 0
        if sheet_pixmap.width() >= (lpc_col + 1) * frame_w and sheet_pixmap.height() >= (lpc_row + 1) * frame_h:
            crop_rect = QRect(lpc_col * frame_w, lpc_row * frame_h, frame_w, frame_h)
        else:
            crop_w = min(frame_w, sheet_pixmap.width())
            crop_h = min(frame_h, sheet_pixmap.height())
            crop_rect = QRect(0, 0, crop_w, crop_h)

        cropped = sheet_pixmap.copy(crop_rect)
        return cropped if not cropped.isNull() else None

    def _extract_from_manifest(self, *, path: Path) -> QPixmap | None:
        """Parses sprite manifest and extracts requested frame."""
        try:
            raw_data = load_data_file(path=path)
            manifest = SpriteManifestModel.model_validate(raw_data)
            image_path = path.parent / manifest.image
            if not image_path.is_file():
                logger.warning("AnimatedDrawing: Sprite sheet image not found: %s", image_path)
                return None

            sheet_pixmap = QPixmap(str(image_path))
            if sheet_pixmap.isNull():
                return None

            frame_w = manifest.frame_size.width
            frame_h = manifest.frame_size.height
            sheet_w = sheet_pixmap.width()
            cols = max(1, sheet_w // frame_w)

            col = self._frame_index % cols
            row = self._frame_index // cols
            crop_rect = QRect(col * frame_w, row * frame_h, frame_w, frame_h)

            cropped = sheet_pixmap.copy(crop_rect)
            return cropped if not cropped.isNull() else None
        except Exception:
            logger.exception("AnimatedDrawing: Failed to extract frame 0 from manifest: %s", path)
            return None

    def get_pixmap(self) -> QPixmap | None:
        """Resolves manifest, extracts spritesheet, and returns cropped frame pixmap.

        Returns:
            Extracted frame QPixmap or None if manifest or image is unresolvable.
        """
        if self._resolved:
            return self._frame_cache

        self._resolved = True
        if self._manifest_path is None:
            return None

        resolved_path = self._resolve_candidate_path(path=self._manifest_path)
        if resolved_path is None:
            logger.warning("AnimatedDrawing: Manifest or sprite file not found: %s", self._manifest_path)
            return None

        if resolved_path.suffix.lower() == ".png":
            self._frame_cache = self._extract_from_png(path=resolved_path)
        else:
            self._frame_cache = self._extract_from_manifest(path=resolved_path)

        return self._frame_cache
