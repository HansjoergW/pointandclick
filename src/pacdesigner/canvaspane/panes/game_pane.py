"""Passive game world canvas pane (Z=1)."""

from PySide6.QtCore import QRectF
from PySide6.QtGui import QPainter

from pacdesigner.canvaspane.elements.background_element import BackgroundElement
from pacdesigner.canvaspane.elements.foreground_element import ForegroundElement
from pacdesigner.canvaspane.elements.parallax_layer_element import ParallaxLayerElement
from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.protocols import CanvasElement
from pacdesigner.canvaspane.scene_model import CanvasSceneModel
from pacframework.core.navigation.geometry import Dimension, Point


class GamePane:
    """Renders passive visual elements of the game world (background, drawables, foreground).

    Pipeline:
      1. Background elements (base)
      2. Depth-sorted drawables & character preview (sorted by ground_y descending, secondary z_index)
      3. Foreground elements (overlay, if active)

    Stacking order: Z = 1.
    Mouse handling: 0% interactive. All mouse event handlers unconditionally return False.
    """

    DEFAULT_VIEWPORT_WIDTH = 1280
    DEFAULT_VIEWPORT_HEIGHT = 720

    def __init__(self, *, model: CanvasSceneModel, active: bool = True) -> None:
        """Initializes GamePane with a reference to the shared scene model.

        Args:
            model: The shared CanvasSceneModel instance.
            active: Initial active state (default: True).
        """
        self._model = model
        self._active = active
        self._viewport_width: int = self.DEFAULT_VIEWPORT_WIDTH
        self._viewport_height: int = self.DEFAULT_VIEWPORT_HEIGHT
        self._camera_x: float = 0.0
        self._camera_y: float = 0.0

    @property
    def name(self) -> str:
        """Returns the unique name identifier of the pane."""
        return "game_pane"

    @property
    def z_index(self) -> int:
        """Returns the stacking depth order (Z=1)."""
        return 1

    @property
    def is_active(self) -> bool:
        """Indicates whether this pane is active and rendered."""
        return self._active

    def set_active(self, *, active: bool) -> None:
        """Activates or deactivates rendering for this pane.

        Args:
            active: True to enable rendering, False to disable.
        """
        self._active = active

    @property
    def viewport_width(self) -> int:
        """Returns the active viewport width in pixels."""
        return self._viewport_width

    @property
    def viewport_height(self) -> int:
        """Returns the active viewport height in pixels."""
        return self._viewport_height

    @property
    def camera_x(self) -> float:
        """Returns the virtual camera X offset in world space."""
        return self._camera_x

    @property
    def camera_y(self) -> float:
        """Returns the virtual camera Y offset in world space."""
        return self._camera_y

    def set_viewport_size(self, *, size: Dimension) -> None:
        """Sets the active viewport dimensions for GamePane clipping.

        Args:
            size: Viewport Dimension (width, height) in pixels.
        """
        self._viewport_width = max(1, int(size.width))
        self._viewport_height = max(1, int(size.height))

    def set_camera_offset(self, *, offset: Point) -> None:
        """Sets the virtual camera offset in world space.

        Args:
            offset: Virtual camera Point (x, y) coordinate.
        """
        self._camera_x = float(offset.x)
        self._camera_y = float(offset.y)

    def _resolve_viewport_rect(self) -> QRectF:
        """Returns the world-space viewport clipping rectangle."""
        return QRectF(
            self._camera_x,
            self._camera_y,
            float(self._viewport_width),
            float(self._viewport_height),
        )

    def draw(self, *, painter: QPainter) -> None:
        """Renders passive game world visuals clipped to the active viewport frame.

        Args:
            painter: The QPainter instance to draw into.
        """
        if not self._active:
            return

        visible_elements = [el for el in self._model.elements if el.is_visible_in_game_pane]
        if not visible_elements:
            return

        painter.save()
        try:
            painter.setClipRect(self._resolve_viewport_rect())
            self._draw_elements(painter=painter, visible_elements=visible_elements)
        finally:
            painter.restore()

    def _draw_elements(self, *, painter: QPainter, visible_elements: list[CanvasElement]) -> None:
        """Draws background, depth-sorted drawables, and foreground elements."""

        backgrounds: list[CanvasElement] = []
        foregrounds: list[CanvasElement] = []
        bg_parallax: list[ParallaxLayerElement] = []
        fg_parallax: list[ParallaxLayerElement] = []
        drawables: list[CanvasElement] = []

        for element in visible_elements:
            if isinstance(element, BackgroundElement):
                backgrounds.append(element)
            elif isinstance(element, ForegroundElement):
                foregrounds.append(element)
            elif isinstance(element, ParallaxLayerElement):
                element.set_camera_offset(offset=Point(x=self._camera_x, y=self._camera_y))
                if element.z_index < 0:
                    bg_parallax.append(element)
                else:
                    fg_parallax.append(element)
            else:
                drawables.append(element)

        # 1. Render Background Sub-layer & negative z_index parallax layers
        for bg in backgrounds:
            bg.draw_game_pane(painter=painter)
        for layer in sorted(bg_parallax, key=lambda el: el.z_index):
            layer.draw_game_pane(painter=painter)

        # 2. Render Depth-Sorted Drawables Sub-layer
        sorted_drawables = sorted(drawables, key=lambda el: (float(el.ground_y), int(el.z_index)))
        for drawable in sorted_drawables:
            drawable.draw_game_pane(painter=painter)

        # 3. Render positive z_index parallax layers & Foreground Overlay Sub-layer
        for layer in sorted(fg_parallax, key=lambda el: el.z_index):
            layer.draw_game_pane(painter=painter)
        for fg in foregrounds:
            fg.draw_game_pane(painter=painter)

    def on_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        """Handles mouse press. Unconditionally returns False (passive)."""
        return False

    def on_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Handles mouse move. Unconditionally returns False (passive)."""
        return False

    def on_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Handles mouse release. Unconditionally returns False (passive)."""
        return False
