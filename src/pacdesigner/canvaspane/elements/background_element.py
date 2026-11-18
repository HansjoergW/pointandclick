"""Background canvas element for scene presentation."""

from pathlib import Path

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen, QPixmap

from pacdesigner.canvaspane.events import CanvasMouseEvent


class BackgroundElement:
    """Canvas element presenting the scene background layer."""

    def __init__(
        self,
        *,
        element_id: str = "background",
        image_path: Path | str | None = None,
        width: float = 800.0,
        height: float = 600.0,
        visible: bool = True,
    ) -> None:
        """Initialize BackgroundElement.

        Args:
            element_id: Unique identifier (defaults to 'background').
            image_path: Optional path to the background bitmap image.
            width: Scene width dimension in pixels.
            height: Scene height dimension in pixels.
            visible: Whether the background is visible in the GamePane.
        """
        self._id: str = element_id
        self._image_path: Path | None = Path(image_path) if image_path is not None else None
        self._width: float = max(1.0, float(width))
        self._height: float = max(1.0, float(height))
        self._visible: bool = visible
        self._pixmap_cache: QPixmap | None = None

    @property
    def render_layer(self) -> str:
        """Return fixed render layer for GamePane sorting."""
        return "background"

    @property
    def id(self) -> str:
        """Unique entity identifier."""
        return self._id

    @property
    def is_visible_in_game_pane(self) -> bool:
        """Whether this element is drawn on the GamePane."""
        return self._visible

    def set_visible_in_game_pane(self, *, visible: bool) -> None:
        """Sets visibility in GamePane."""
        self._visible = visible

    def set_visible_in_guide_pane(self, *, visible: bool) -> None:
        """Sets visibility in GuidePane (no-op for background element)."""
        _ = visible

    @property
    def is_visible_in_guide_pane(self) -> bool:
        """Whether this element contributes reference guides when GuidePane is active."""
        return False

    @property
    def is_editable(self) -> bool:
        """Whether this element can receive interactive editing handles when selected."""
        return False

    @property
    def ground_y(self) -> float:
        """Ground anchor Y coordinate (default: 0.0)."""
        return 0.0

    @property
    def z_index(self) -> int:
        """Secondary sorting tie-breaker (background = -1000)."""
        return -1000

    @property
    def width(self) -> float:
        """Scene width in pixels."""
        return self._width

    @property
    def height(self) -> float:
        """Scene height in pixels."""
        return self._height

    def get_pixmap(self) -> QPixmap | None:
        """Returns loaded QPixmap or None if image path is invalid or missing."""
        if self._pixmap_cache is not None:
            return self._pixmap_cache

        if self._image_path is not None and self._image_path.is_file():
            pix = QPixmap(str(self._image_path))
            if not pix.isNull():
                self._pixmap_cache = pix
                return self._pixmap_cache

        return None

    def draw_game_pane(self, *, painter: QPainter) -> None:
        """Renders the background bitmap at (0, 0), or a hatched placeholder if missing."""
        if not self._visible:
            return

        pix = self.get_pixmap()
        target_rect = QRectF(0.0, 0.0, self._width, self._height)

        if pix is not None and not pix.isNull():
            painter.drawPixmap(target_rect, pix, QRectF(pix.rect()))
        else:
            # Draw hatched placeholder with dimension markers
            painter.save()
            painter.setPen(QPen(QColor(100, 100, 100), 1.0, Qt.PenStyle.DashLine))
            painter.setBrush(QBrush(QColor(40, 40, 40), Qt.BrushStyle.BDiagPattern))
            painter.drawRect(target_rect)

            painter.setPen(QPen(QColor(180, 180, 180)))
            font = QFont()
            font.setPointSize(12)
            painter.setFont(font)
            text = f"Background Missing ({int(self._width)}x{int(self._height)})"
            painter.drawText(target_rect, int(Qt.AlignmentFlag.AlignCenter), text)
            painter.restore()

    def draw_guide_pane(self, *, painter: QPainter) -> None:
        """Explicit no-op for GuidePane."""

    def draw_edit_pane(self, *, painter: QPainter) -> None:
        """Explicit no-op for EditorPane."""

    def on_edit_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        """Explicit no-op returning False."""
        return False

    def on_edit_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Explicit no-op returning False."""
        return False

    def on_edit_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Explicit no-op returning False."""
        return False

    def nudge(self, *, dx: float, dy: float) -> bool:
        """Explicit no-op returning False."""
        return False
