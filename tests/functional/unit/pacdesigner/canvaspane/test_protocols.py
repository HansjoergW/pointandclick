"""Unit tests for canvaspane protocols."""

from PySide6.QtGui import QPainter

from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.protocols import CanvasElement, CanvasPane, MovementGizmo, PainterLike


class DummyPainter:
    """Dummy painter satisfying PainterLike."""

    def save(self) -> None:
        pass

    def restore(self) -> None:
        pass


class DummyMovementGizmo:
    """Dummy gizmo satisfying MovementGizmo."""

    def draw_guide(self, *, painter: QPainter) -> None:
        pass

    def draw_edit_handles(self, *, painter: QPainter) -> None:
        pass

    def on_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        return False

    def on_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        return False

    def on_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        return False

    def set_zoom(self, *, zoom: float) -> None:
        del zoom

    def nudge(self, *, dx: float, dy: float) -> bool:
        return False


class DummyElement:
    """Dummy element satisfying CanvasElement."""

    @property
    def id(self) -> str:
        return "dummy_element"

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
        return True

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
        return True

    def on_edit_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        return False

    def on_edit_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        return False

    def set_zoom(self, *, zoom: float) -> None:
        del zoom

    def nudge(self, *, dx: float, dy: float) -> bool:
        return False


class DummyPane:
    """Dummy pane satisfying CanvasPane."""

    def __init__(self) -> None:
        self._active = True

    @property
    def name(self) -> str:
        return "dummy_pane"

    @property
    def z_index(self) -> int:
        return 1

    @property
    def is_active(self) -> bool:
        return self._active

    def set_active(self, *, active: bool) -> None:
        self._active = active

    def draw(self, *, painter: QPainter) -> None:
        pass

    def on_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        return False

    def on_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        return False

    def on_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        return False

    def set_zoom(self, *, zoom: float) -> None:
        del zoom

    def nudge(self, *, dx: float, dy: float) -> bool:
        return False


def test_protocols_runtime_checkable() -> None:
    """Verify runtime_checkable behavior of all canvaspane protocols."""
    assert isinstance(DummyPainter(), PainterLike)
    assert isinstance(DummyMovementGizmo(), MovementGizmo)
    assert isinstance(DummyElement(), CanvasElement)
    assert isinstance(DummyPane(), CanvasPane)
