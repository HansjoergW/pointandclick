"""Unit tests for GuidePane."""

from PySide6.QtGui import QPainter

from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.panes.guide_pane import GuidePane
from pacdesigner.canvaspane.protocols import CanvasPane
from pacdesigner.canvaspane.scene_model import CanvasSceneModel
from pacframework.core.navigation.geometry import Point


class StubGuideElement:
    """Stub element recording guide pane draw calls."""

    def __init__(self, *, element_id: str, visible: bool = True) -> None:
        self._id = element_id
        self._visible = visible
        self.guide_draw_count = 0

    @property
    def id(self) -> str:
        return self._id

    @property
    def is_visible_in_game_pane(self) -> bool:
        return False

    @property
    def is_visible_in_guide_pane(self) -> bool:
        return self._visible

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
        pass

    def draw_guide_pane(self, *, painter: QPainter) -> None:
        self.guide_draw_count += 1

    def draw_edit_pane(self, *, painter: QPainter) -> None:
        pass

    def on_edit_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        return False

    def on_edit_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        return False

    def on_edit_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        return False


def test_guide_pane_lifecycle_and_rendering() -> None:
    """Verify GuidePane protocol compliance, passive mouse return, and toggle behavior."""
    model = CanvasSceneModel()
    el1 = StubGuideElement(element_id="walkbox_1", visible=True)
    el2 = StubGuideElement(element_id="hidden_guide", visible=False)
    model.add_element(element=el1)
    model.add_element(element=el2)

    pane = GuidePane(model=model, active=True)
    assert isinstance(pane, CanvasPane)
    assert pane.name == "guide_pane"
    assert pane.z_index == 2
    assert pane.is_active is True

    # Draw renders only visible in guide pane
    painter = QPainter()
    pane.draw(painter=painter)
    assert el1.guide_draw_count == 1
    assert el2.guide_draw_count == 0

    # Toggle guides off
    pane.set_active(active=False)
    assert pane.is_active is False

    # Passive mouse behavior
    event = CanvasMouseEvent(scene_pos=Point(x=50.0, y=50.0))
    assert pane.on_mouse_press(event=event) is False
    assert pane.on_mouse_move(event=event) is False
    assert pane.on_mouse_release(event=event) is False
