"""Unit tests for GamePane."""

import pytest
from PySide6.QtGui import QPainter

from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.panes.game_pane import GamePane
from pacdesigner.canvaspane.protocols import CanvasPane
from pacdesigner.canvaspane.scene_model import CanvasSceneModel
from pacframework.core.navigation.geometry import Point


class StubGameElement:
    """Stub element recording game pane draw calls."""

    def __init__(self, *, element_id: str, visible: bool = True) -> None:
        self._id = element_id
        self._visible = visible
        self.game_draw_count = 0

    @property
    def id(self) -> str:
        return self._id

    @property
    def is_visible_in_game_pane(self) -> bool:
        return self._visible

    def set_visible_in_game_pane(self, *, visible: bool) -> None:
        self._visible = visible

    @property
    def is_visible_in_guide_pane(self) -> bool:
        return False

    def set_visible_in_guide_pane(self, *, visible: bool) -> None:
        pass

    @property
    def is_editable(self) -> bool:
        return False

    @property
    def ground_y(self) -> float:
        return 0.0

    @property
    def z_index(self) -> int:
        return 0

    def draw_game_pane(self, *, painter: QPainter) -> None:
        self.game_draw_count += 1

    def draw_guide_pane(self, *, painter: QPainter) -> None:
        pass

    def draw_edit_pane(self, *, painter: QPainter) -> None:
        pass

    def on_edit_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        return False

    def on_edit_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        return False

    def on_edit_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        return False

    def nudge(self, *, dx: float, dy: float) -> bool:
        return False


@pytest.mark.spec("F-DSN-CANVAS-008-C-001", "F-DSN-CANVAS-008-C-009")
def test_game_pane_lifecycle_and_rendering() -> None:
    """Verify GamePane protocol compliance, passive mouse return, and visibility filtering."""
    model = CanvasSceneModel()
    el1 = StubGameElement(element_id="bg", visible=True)
    el2 = StubGameElement(element_id="fg", visible=False)
    model.add_element(element=el1)
    model.add_element(element=el2)

    pane = GamePane(model=model, active=True)
    assert isinstance(pane, CanvasPane)
    assert pane.name == "game_pane"
    assert pane.z_index == 1
    assert pane.is_active is True

    # Draw renders only visible in game pane
    painter = QPainter()
    pane.draw(painter=painter)
    assert el1.game_draw_count == 1
    assert el2.game_draw_count == 0

    # Active toggle
    pane.set_active(active=False)
    assert pane.is_active is False

    # Passive mouse behavior
    event = CanvasMouseEvent(scene_pos=Point(x=10.0, y=10.0))
    assert pane.on_mouse_press(event=event) is False
    assert pane.on_mouse_move(event=event) is False
    assert pane.on_mouse_release(event=event) is False


class OrderTrackingElement:
    """Records the execution sequence of draw_game_pane calls."""

    def __init__(
        self,
        *,
        element_id: str,
        ground_y: float = 0.0,
        z_index: int = 0,
        log: list[str],
    ) -> None:
        self._id = element_id
        self._ground_y = ground_y
        self._z_index = z_index
        self._log = log

    @property
    def id(self) -> str:
        return self._id

    @property
    def is_visible_in_game_pane(self) -> bool:
        return True

    def set_visible_in_game_pane(self, *, visible: bool) -> None:
        pass

    @property
    def is_visible_in_guide_pane(self) -> bool:
        return False

    def set_visible_in_guide_pane(self, *, visible: bool) -> None:
        pass

    @property
    def is_editable(self) -> bool:
        return False

    @property
    def ground_y(self) -> float:
        return self._ground_y

    @property
    def z_index(self) -> int:
        return self._z_index

    def draw_game_pane(self, *, painter: QPainter) -> None:
        self._log.append(self._id)

    def draw_guide_pane(self, *, painter: QPainter) -> None:
        pass

    def draw_edit_pane(self, *, painter: QPainter) -> None:
        pass

    def on_edit_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        return False

    def on_edit_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        return False

    def on_edit_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        return False

    def nudge(self, *, dx: float, dy: float) -> bool:
        return False


def test_game_pane_sub_layer_pipeline_and_depth_sorting() -> None:
    """Verifies back-to-front rendering: Background -> Drawables (ground_y ascending) -> Foreground."""
    from pacdesigner.canvaspane.elements.background_element import BackgroundElement
    from pacdesigner.canvaspane.elements.foreground_element import ForegroundElement

    model = CanvasSceneModel()
    draw_order: list[str] = []

    class MockBg(BackgroundElement):
        def draw_game_pane(self, *, painter: QPainter) -> None:
            draw_order.append(self.id)

    class MockFg(ForegroundElement):
        def draw_game_pane(self, *, painter: QPainter) -> None:
            draw_order.append(self.id)

    bg = MockBg(element_id="bg")
    fg = MockFg(element_id="fg", visible=True)
    d1 = OrderTrackingElement(element_id="near_tree", ground_y=300.0, z_index=0, log=draw_order)
    d2 = OrderTrackingElement(element_id="far_mountain", ground_y=50.0, z_index=0, log=draw_order)
    d3 = OrderTrackingElement(element_id="mid_house", ground_y=150.0, z_index=0, log=draw_order)

    # Add in arbitrary order
    model.add_element(element=d1)
    model.add_element(element=fg)
    model.add_element(element=d2)
    model.add_element(element=bg)
    model.add_element(element=d3)

    pane = GamePane(model=model, active=True)
    painter = QPainter()
    pane.draw(painter=painter)

    # Expected: bg -> far_mountain (50) -> mid_house (150) -> near_tree (300) -> fg
    assert draw_order == ["bg", "far_mountain", "mid_house", "near_tree", "fg"]


@pytest.mark.spec("F-DSN-CANVAS-016-C-001")
def test_game_pane_clips_to_viewport_frame(qapp: object) -> None:
    """GamePane defaults to 1280x720 and clips QPainter to (camera_x, camera_y, width, height)."""
    from unittest.mock import MagicMock

    from PySide6.QtCore import QRectF
    from PySide6.QtGui import QPixmap

    from pacdesigner.canvaspane.elements.parallax_layer_element import ParallaxLayerElement
    from pacframework.core.navigation.geometry import Dimension, Point

    model = CanvasSceneModel()
    layer = ParallaxLayerElement(
        element_id="sky",
        pixmap=QPixmap(100, 100),
        z_index=-20,
        scroll_factor_x=0.5,
        offset_x=10.0,
    )
    model.add_element(element=layer)

    pane = GamePane(model=model, active=True)
    assert pane.viewport_width == 1280
    assert pane.viewport_height == 720

    pane.set_viewport_size(size=Dimension(width=800, height=600))
    pane.set_camera_offset(offset=Point(x=200.0, y=50.0))

    painter = MagicMock(spec=QPainter)
    pane.draw(painter=painter)

    painter.save.assert_called_once()
    painter.setClipRect.assert_called_once_with(QRectF(200.0, 50.0, 800.0, 600.0))
    painter.restore.assert_called_once()
    assert layer.compute_world_origin() == (110.0, 0.0)
