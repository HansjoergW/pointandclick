"""Thumbnail cache and asset resolution utilities for scoped asset pickers."""

from pathlib import Path

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QIcon, QImageReader, QPixmap


class ThumbnailCache:
    """In-memory cache for generating and storing scaled image thumbnails."""

    def __init__(self, *, max_size: int = 128) -> None:
        """Initialize ThumbnailCache with bounding square dimension.

        Args:
            max_size: Maximum thumbnail width and height in pixels.
        """
        self._max_size: int = max_size
        self._cache: dict[str, QPixmap] = {}

    def get_thumbnail(self, *, file_path: Path) -> QPixmap:
        """Retrieve cached thumbnail or generate and cache a scaled pixmap.

        Args:
            file_path: Absolute or resolved filesystem path to the image file.

        Returns:
            QPixmap scaled smoothly to max_size while maintaining aspect ratio,
            or an empty fallback pixmap if image loading fails.
        """
        key = str(file_path.resolve())
        if key in self._cache:
            return self._cache[key]

        pixmap = QPixmap()
        if file_path.is_file():
            reader = QImageReader(str(file_path))
            reader.setAutoTransform(True)
            image = reader.read()
            if not image.isNull():
                pixmap = QPixmap.fromImage(image)
                pixmap = pixmap.scaled(
                    QSize(self._max_size, self._max_size),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )

        self._cache[key] = pixmap
        return pixmap

    def get_icon(self, *, file_path: Path) -> QIcon:
        """Return QIcon generated from thumbnail.

        Args:
            file_path: Filesystem path to the image.

        Returns:
            QIcon wrapping thumbnail pixmap.
        """
        pix = self.get_thumbnail(file_path=file_path)
        return QIcon(pix) if not pix.isNull() else QIcon()

    def clear(self) -> None:
        """Evict all cached thumbnail and icon pixmaps from internal dictionary."""
        self._cache.clear()
