"""Unit tests for EditorPane."""

import pytest
from PySide6.QtGui import QPainter

from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.panes.editor_pane import EditorPane
from pacdesigner.canvaspane.protocols import CanvasPane
from pacdesigner.canvaspane.scene_model import CanvasSceneModel
from pacframework.core.navigation.geometry import Point


class StubEditElement:
    """Stub element recording editor pane draw and mouse events."""

    def __init__(self, *, element_id: str, editable: bool = True, consumes: bool = True) -> None:
        self._id = element_id
        self._editable = editable
        self._consumes = consumes
        self.edit_draw_count = 0
        self.press_count = 0
        self.move_count = 0
        self.release_count = 0

    @property
    def id(self) -> str:
        return self._id

    @property
    def is_visible_in_game_pane(self) -> bool:
        return False

    def set_visible_in_game_pane(self, *, visible: bool) -> None:
        pass

    @property
    def is_visible_in_guide_pane(self) -> bool:
        return False

    def set_visible_in_guide_pane(self, *, visible: bool) -> None:
        pass

    @property
    def is_editable(self) -> bool:
        return self._editable

    @property
    def ground_y(self) -> float:
        return 0.0

    @property
    def z_index(self) -> int:
        return 0

    def draw_game_pane(self, *, painter: QPainter) -> None:
        pass

    def draw_guide_pane(self, *, painter: QPainter) -> None:
        pass

    def draw_edit_pane(self, *, painter: QPainter) -> None:
        self.edit_draw_count += 1

    def on_edit_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        self.press_count += 1
        return self._consumes

    def on_edit_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        self.move_count += 1
        return self._consumes

    def on_edit_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        self.release_count += 1
        return self._consumes

    def nudge(self, *, dx: float, dy: float) -> bool:
        return self._consumes


@pytest.mark.spec("F-DSN-CANVAS-007-C-005", "F-DSN-CANVAS-009-C-014")
def test_editor_pane_selection_exclusive_lifecycle() -> None:
    """Verify EditorPane renders and dispatches events exclusively for the selected entity."""
    model = CanvasSceneModel()
    el1 = StubEditElement(element_id="walkbox_1", editable=True, consumes=True)
    el2 = StubEditElement(element_id="non_editable", editable=False, consumes=True)
    model.add_element(element=el1)
    model.add_element(element=el2)

    pane = EditorPane(model=model, active=True)
    assert isinstance(pane, CanvasPane)
    assert pane.name == "editor_pane"
    assert pane.z_index == 3
    assert pane.is_active is True

    # 1. No selection -> no rendering, no event consumption
    painter = QPainter()
    pane.draw(painter=painter)
    assert el1.edit_draw_count == 0

    event = CanvasMouseEvent(scene_pos=Point(x=10.0, y=10.0))
    assert pane.on_mouse_press(event=event) is False
    assert pane.on_mouse_move(event=event) is False
    assert pane.on_mouse_release(event=event) is False

    # 2. Select editable element -> renders and consumes events
    model.set_selection(entity_id="walkbox_1")
    pane.draw(painter=painter)
    assert el1.edit_draw_count == 1

    assert pane.on_mouse_press(event=event) is True
    assert el1.press_count == 1
    assert pane.on_mouse_move(event=event) is True
    assert el1.move_count == 1
    assert pane.on_mouse_release(event=event) is True
    assert el1.release_count == 1

    # 3. Select non-editable element -> does not render or consume
    model.set_selection(entity_id="non_editable")
    pane.draw(painter=painter)
    assert el2.edit_draw_count == 0
    assert pane.on_mouse_press(event=event) is False

    # 4. Clear selection
    model.set_selection(entity_id=None)
    assert pane.on_mouse_press(event=event) is False
