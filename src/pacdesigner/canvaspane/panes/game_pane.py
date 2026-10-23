"""Passive game world canvas pane (Z=1)."""

from PySide6.QtGui import QPainter

from pacdesigner.canvaspane.elements.background_element import BackgroundElement
from pacdesigner.canvaspane.elements.foreground_element import ForegroundElement
from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.protocols import CanvasElement
from pacdesigner.canvaspane.scene_model import CanvasSceneModel


class GamePane:
    """Renders passive visual elements of the game world (background, drawables, foreground).

    Pipeline:
      1. Background elements (base)
      2. Depth-sorted drawables & character preview (sorted by ground_y descending, secondary z_index)
      3. Foreground elements (overlay, if active)

    Stacking order: Z = 1.
    Mouse handling: 0% interactive. All mouse event handlers unconditionally return False.
    """

    def __init__(self, *, model: CanvasSceneModel, active: bool = True) -> None:
        """Initializes GamePane with a reference to the shared scene model.

        Args:
            model: The shared CanvasSceneModel instance.
            active: Initial active state (default: True).
        """
        self._model = model
        self._active = active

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

    def draw(self, *, painter: QPainter) -> None:
        """Renders passive game world visuals with strict back-to-front sub-layer order.

        Args:
            painter: The QPainter instance to draw into.
        """
        if not self._active:
            return

        visible_elements = [el for el in self._model.elements if el.is_visible_in_game_pane]
        if not visible_elements:
            return

        backgrounds: list[CanvasElement] = []
        foregrounds: list[CanvasElement] = []
        drawables: list[CanvasElement] = []

        for element in visible_elements:
            if isinstance(element, BackgroundElement):
                backgrounds.append(element)
            elif isinstance(element, ForegroundElement):
                foregrounds.append(element)
            else:
                drawables.append(element)

        # 1. Render Background Sub-layer
        for bg in backgrounds:
            bg.draw_game_pane(painter=painter)

        # 2. Render Depth-Sorted Drawables Sub-layer
        # Depth sorting rule (SPEC-SESSION-006):
        # In inverted Qt canvas space, greater ground_y is lower on screen (closer to foreground).
        # We sort by ground_y ascending? Wait: back-to-front rendering!
        # Objects further away (smaller Y) must be drawn first.
        # Objects closer to the camera (larger Y) must be drawn later on top.
        # Stable secondary sort: z_index ascending.
        sorted_drawables = sorted(drawables, key=lambda el: (float(el.ground_y), int(el.z_index)))
        for drawable in sorted_drawables:
            drawable.draw_game_pane(painter=painter)

        # 3. Render Foreground Overlay Sub-layer (if active)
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
