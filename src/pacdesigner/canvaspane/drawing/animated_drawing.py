"""Animated sprite drawing strategy extracting and rendering Frame 0 preview at rest."""

import logging
from pathlib import Path
from typing import Any

from PySide6.QtCore import QRect, QRectF
from PySide6.QtGui import QPixmap

from pacframework.core.json.loader import load_data_file
from pacframework.core.navigation.geometry import BoundingBox, Point
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox
from pacframework.rendering.animation.models import SpriteManifestModel

logger = logging.getLogger(__name__)


class AnimatedDrawing:
    """Strategy for animated spritesheets rendering Frame 0 idle keyframe statically."""

    def __init__(
        self,
        *,
        manifest_path: Path | str | None = None,
        drawbox: PixelBoundingBox | BoundingBox | None = None,
        draw_shadow: bool = False,
        anchor_offset_y: float = 0.0,
        elevation: float = 0.0,
        frame_index: int = 0,
    ) -> None:
        """Initialize AnimatedDrawing.

        Args:
            manifest_path: Path to the sprite manifest (.yaml, .yml, or .json).
            drawbox: Optional canonical framework PixelBoundingBox or BoundingBox.
            draw_shadow: Whether to render ground drop shadow.
            anchor_offset_y: Vertical pixels from bottom of frame to ground-contact base line.
            elevation: Hover height in unscaled virtual pixels above the ground plane.
            frame_index: Linear frame index to display at rest (defaults to 0).
        """
        self._manifest_path: Path | None = Path(manifest_path) if manifest_path is not None else None
        self._drawbox: BoundingBox | None = (
            drawbox.to_bounding_box() if isinstance(drawbox, PixelBoundingBox) else drawbox
        )
        self._draw_shadow: bool = draw_shadow
        self._anchor_offset_y: float = float(anchor_offset_y)
        self._elevation: float = float(elevation)
        self._frame_index: int = frame_index
        self._frame_cache: QPixmap | None = None
        self._resolved: bool = False

    @property
    def draw_shadow(self) -> bool:
        """Whether a ground drop shadow should be rendered below this drawing."""
        return self._draw_shadow

    @property
    def anchor_offset_y(self) -> float:
        """Vertical pixels from bottom of frame to ground-contact base line."""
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
        """Resolves manifest file, prioritizing manifest extensions over image extensions."""
        if path.suffix.lower() in (".yaml", ".yml", ".json") and path.is_file():
            return path
        for ext in (".yaml", ".yml", ".json"):
            candidate = path.with_suffix(ext)
            if candidate.is_file():
                return candidate
        if path.is_file():
            return path
        return None

    @staticmethod
    def _select_target_animation(*, animations: dict[str, Any]) -> Any | None:
        """Select best animation sequence for preview (loop -> idle_south -> first available)."""
        if "loop" in animations:
            return animations["loop"]
        if "idle_south" in animations:
            return animations["idle_south"]
        if animations:
            return next(iter(animations.values()))
        return None

    @staticmethod
    def _resolve_frame_coords(*, target_anim: Any | None, cols: int) -> tuple[int, int]:
        """Resolve (col, row) coordinates for preview frame from animation model."""
        if not target_anim or not target_anim.frames:
            return 0, 0
        first_frame = target_anim.frames[0]
        if isinstance(first_frame, list) and len(first_frame) >= 2:
            return int(first_frame[0]), int(first_frame[1])
        if isinstance(first_frame, int):
            return first_frame % cols, first_frame // cols
        return 0, 0

    def _extract_from_manifest(self, *, path: Path) -> QPixmap | None:
        """Parses sprite manifest and extracts resting preview frame (defaults to loop frame 0)."""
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

            if self._frame_index > 0:
                col = self._frame_index % cols
                row = self._frame_index // cols
            else:
                target_anim = self._select_target_animation(animations=manifest.animations)
                col, row = self._resolve_frame_coords(target_anim=target_anim, cols=cols)

            crop_rect = QRect(col * frame_w, row * frame_h, frame_w, frame_h)
            cropped = sheet_pixmap.copy(crop_rect)
            return cropped if not cropped.isNull() else None
        except Exception:
            logger.exception("AnimatedDrawing: Failed to extract frame from manifest: %s", path)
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
            logger.warning("AnimatedDrawing: Manifest not found: %s", self._manifest_path)
            return None

        self._frame_cache = self._extract_from_manifest(path=resolved_path)
        return self._frame_cache
