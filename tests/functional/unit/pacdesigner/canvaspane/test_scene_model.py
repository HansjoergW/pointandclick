"""Unit tests for CanvasSceneModel container."""

from PySide6.QtGui import QPainter

from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.scene_model import CanvasSceneModel


class MockElement:
    """Mock element for testing CanvasSceneModel."""

    def __init__(self, *, element_id: str, editable: bool = True) -> None:
        self._id = element_id
        self._editable = editable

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
        return True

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
        pass

    def on_edit_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        return False

    def on_edit_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        return False

    def on_edit_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        return False

    def nudge(self, *, dx: float, dy: float) -> bool:
        return False


def test_canvas_scene_model_lifecycle(qapp: object) -> None:
    """Verify element registration, retrieval, removal, and clearing."""
    model = CanvasSceneModel()
    added_ids: list[str] = []
    removed_ids: list[str] = []
    selection_events: list[object] = []
    resets: list[bool] = []

    model.element_added.connect(lambda eid: added_ids.append(eid))
    model.element_removed.connect(lambda eid: removed_ids.append(eid))
    model.selection_changed.connect(lambda sid: selection_events.append(sid))
    model.model_reset.connect(lambda: resets.append(True))

    el1 = MockElement(element_id="el_1")
    el2 = MockElement(element_id="el_2")

    model.add_element(element=el1)
    model.add_element(element=el2)

    assert len(model.elements) == 2
    assert model.get_element(entity_id="el_1") is el1
    assert model.get_element(entity_id="el_2") is el2
    assert added_ids == ["el_1", "el_2"]

    # Selection management
    model.set_selection(entity_id="el_1")
    assert model.selected_id == "el_1"
    assert model.selected_element is el1
    assert selection_events == ["el_1"]

    # Redundant selection change does not re-emit
    model.set_selection(entity_id="el_1")
    assert len(selection_events) == 1

    # Remove selected element clears selection
    model.remove_element(entity_id="el_1")
    assert model.get_element(entity_id="el_1") is None
    assert model.selected_id is None
    assert model.selected_element is None
    assert removed_ids == ["el_1"]
    assert selection_events == ["el_1", None]

    # Replacing an element with identical ID updates in-place
    el2_updated = MockElement(element_id="el_2", editable=False)
    model.add_element(element=el2_updated)
    assert model.get_element(entity_id="el_2") is el2_updated
    assert len(model.elements) == 1

    # Clear model
    model.clear()
    assert len(model.elements) == 0
    assert model.selected_id is None
    assert len(resets) == 1
