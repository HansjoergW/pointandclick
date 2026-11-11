"""Icon asset resolver and standard QStyle fallback provider for pacdesigner."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QStyle


class IconProvider:
    """Provides application QIcons from bundled SVG assets with QStyle fallbacks."""

    _ICONS_DIR: Path = Path(__file__).resolve().parent.parent / "assets" / "icons"

    @classmethod
    def get_icon(
        cls,
        *,
        name: str,
        fallback: QStyle.StandardPixmap | None = None,
    ) -> QIcon:
        """Resolve an icon by SVG asset name or standard QStyle fallback.

        Args:
            name: Base name of SVG icon file without extension (e.g. 'folder-open').
            fallback: Optional QStyle standard pixmap fallback when SVG is unavailable.

        Returns:
            Resolved QIcon instance (may be empty if neither SVG nor fallback resolves).
        """
        asset_file = cls._ICONS_DIR / f"{name}.svg"
        if asset_file.exists():
            icon = QIcon(str(asset_file))
            if not icon.isNull():
                return icon

        if fallback is not None:
            style = QApplication.style()
            if style is not None:
                return style.standardIcon(fallback)

        return QIcon()
