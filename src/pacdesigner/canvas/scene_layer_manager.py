"""SceneLayerManager managing background and foreground pixmap items and visibility.

.. deprecated:: 0.2.0
    DEPRECATED: Legacy canvas architecture scheduled for decommissioning in favor of pacdesigner.canvaspane.
"""

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QGraphicsPixmapItem, QGraphicsScene

from pacdesigner.canvas.layer_constants import CanvasLayerZ


class SceneLayerManager:
    """Manages background and foreground graphics items, pixmap resolution, and layer visibilities."""

    def __init__(self, *, scene: QGraphicsScene) -> None:
        """Initialize SceneLayerManager.

        Args:
            scene: Target QGraphicsScene.
        """
        self._scene: QGraphicsScene = scene
        self._bg_item: QGraphicsPixmapItem = QGraphicsPixmapItem()
        self._fg_item: QGraphicsPixmapItem = QGraphicsPixmapItem()
        self._scene.addItem(self._bg_item)
        self._scene.addItem(self._fg_item)
        self._bg_item.setZValue(CanvasLayerZ.BACKGROUND)
        self._fg_item.setZValue(CanvasLayerZ.FOREGROUND)

    @property
    def bg_item(self) -> QGraphicsPixmapItem:
        """Get the background pixmap item."""
        return self._bg_item

    @property
    def fg_item(self) -> QGraphicsPixmapItem:
        """Get the foreground pixmap item."""
        return self._fg_item

    def resolve_scaled_pixmap(
        self,
        *,
        path: Path | None,
        target_w: int,
        target_h: int,
    ) -> QPixmap:
        """Resolve and scale an image asset to the target dimensions.

        Args:
            path: Absolute filesystem path to the image asset.
            target_w: Target width in pixels.
            target_h: Target height in pixels.

        Returns:
            Scaled QPixmap instance or empty QPixmap if path is invalid.
        """
        if not path or not path.exists():
            return QPixmap()
        pix = QPixmap(str(path))
        if pix.isNull():
            return pix
        return pix.scaled(
            target_w,
            target_h,
            Qt.AspectRatioMode.IgnoreAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

    def load_background(
        self,
        *,
        path: Path | None,
        target_w: int,
        target_h: int,
    ) -> None:
        """Load, scale, and assign background layer pixmap and resize scene rect.

        Args:
            path: Absolute filesystem path to background image.
            target_w: Target scene width.
            target_h: Target scene height.
        """
        pixmap = self.resolve_scaled_pixmap(path=path, target_w=target_w, target_h=target_h)
        self._bg_item.setPixmap(pixmap)
        self._scene.setSceneRect(0, 0, target_w, target_h)

    def load_foreground(
        self,
        *,
        path: Path | None,
        target_w: int,
        target_h: int,
    ) -> None:
        """Load, scale, and assign foreground layer pixmap.

        Args:
            path: Absolute filesystem path to foreground image.
            target_w: Target scene width.
            target_h: Target scene height.
        """
        pixmap = self.resolve_scaled_pixmap(path=path, target_w=target_w, target_h=target_h)
        self._fg_item.setPixmap(pixmap)

    def set_layer_visible(self, *, layer: str, visible: bool) -> bool:
        """Toggle visibility if the layer is managed by this manager.

        Args:
            layer: Name of the layer ('background', 'foreground').
            visible: Whether the layer is visible.

        Returns:
            True if layer was handled by layer manager, False otherwise.
        """
        canonical_layer = layer.lower()
        if canonical_layer == "background":
            self._bg_item.setVisible(visible)
            return True
        elif canonical_layer == "foreground":
            self._fg_item.setVisible(visible)
            return True
        return False
