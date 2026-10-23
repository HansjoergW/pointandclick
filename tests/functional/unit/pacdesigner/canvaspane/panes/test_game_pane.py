"""Unit tests for GamePane."""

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

    @property
    def is_visible_in_guide_pane(self) -> bool:
        return False

    @property
    def is_editable(self) -> bool:
        return False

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
