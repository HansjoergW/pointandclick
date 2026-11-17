"""Unit tests for CanvasPaneManager pipeline."""

import pytest
from PySide6.QtGui import QPainter

from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.pane_manager import CanvasPaneManager
from pacframework.core.navigation.geometry import Point


class RecorderPane:
    """Mock CanvasPane recording draw calls and event invocations."""

    def __init__(self, *, name: str, z_index: int, active: bool = True, consumes_event: bool = False) -> None:
        self._name = name
        self._z_index = z_index
        self._active = active
        self._consumes_event = consumes_event
        self.draw_count = 0
        self.press_events: list[CanvasMouseEvent] = []
        self.move_events: list[CanvasMouseEvent] = []
        self.release_events: list[CanvasMouseEvent] = []

    @property
    def name(self) -> str:
        return self._name

    @property
    def z_index(self) -> int:
        return self._z_index

    @property
    def is_active(self) -> bool:
        return self._active

    def set_active(self, *, active: bool) -> None:
        self._active = active

    def draw(self, *, painter: QPainter) -> None:
        self.draw_count += 1

    def on_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        self.press_events.append(event)
        return self._consumes_event

    def on_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        self.move_events.append(event)
        return self._consumes_event

    def on_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        self.release_events.append(event)
        return self._consumes_event


@pytest.mark.spec("F-DSN-CANVAS-001-C-002", "F-DSN-CANVAS-001-C-003")
def test_pane_manager_registration_and_sorting() -> None:
    """Verify panes are sorted in ascending Z-order upon registration."""
    p_guide = RecorderPane(name="guide", z_index=2)
    p_edit = RecorderPane(name="editor", z_index=3)
    p_game = RecorderPane(name="game", z_index=1)

    manager = CanvasPaneManager(panes=[p_guide, p_edit])
    assert manager.panes == [p_guide, p_edit]

    manager.register_pane(pane=p_game)
    assert manager.panes == [p_game, p_guide, p_edit]
    assert manager.get_pane(name="guide") is p_guide
    assert manager.get_pane(name="unknown") is None

    manager.unregister_pane(pane=p_guide)
    assert manager.panes == [p_game, p_edit]


def test_pane_manager_render_pipeline() -> None:
    """Verify render pipeline executes ascending Z-order and skips inactive panes."""
    execution_order: list[str] = []

    class OrderPane(RecorderPane):
        def draw(self, *, painter: QPainter) -> None:
            super().draw(painter=painter)
            execution_order.append(self.name)

    p1 = OrderPane(name="game", z_index=1, active=True)
    p2 = OrderPane(name="guide", z_index=2, active=False)
    p3 = OrderPane(name="editor", z_index=3, active=True)

    manager = CanvasPaneManager(panes=[p3, p1, p2])
    painter = QPainter()

    manager.render(painter=painter)
    assert execution_order == ["game", "editor"]
    assert p1.draw_count == 1
    assert p2.draw_count == 0
    assert p3.draw_count == 1


def test_pane_manager_mouse_event_short_circuit() -> None:
    """Verify event dispatch executes descending Z-order and short-circuits on consumption."""
    p_game = RecorderPane(name="game", z_index=1, consumes_event=False)
    p_guide = RecorderPane(name="guide", z_index=2, consumes_event=False)
    p_edit = RecorderPane(name="editor", z_index=3, consumes_event=True)

    manager = CanvasPaneManager(panes=[p_game, p_guide, p_edit])
    event = CanvasMouseEvent(scene_pos=Point(x=10.0, y=20.0))

    # Editor consumes event -> guide and game should not receive it
    handled = manager.dispatch_mouse_press(event=event)
    assert handled is True
    assert len(p_edit.press_events) == 1
    assert len(p_guide.press_events) == 0
    assert len(p_game.press_events) == 0

    # Inactive editor pane does not consume -> passes down
    p_edit.set_active(active=False)
    handled_inactive = manager.dispatch_mouse_press(event=event)
    assert handled_inactive is False
    assert len(p_guide.press_events) == 1
    assert len(p_game.press_events) == 1

    # Mouse move and release dispatching
    p_edit.set_active(active=True)
    assert manager.dispatch_mouse_move(event=event) is True
    assert len(p_edit.move_events) == 1
    assert len(p_guide.move_events) == 0

    assert manager.dispatch_mouse_release(event=event) is True
    assert len(p_edit.release_events) == 1
    assert len(p_guide.release_events) == 0


@pytest.mark.spec("F-DSN-CANVAS-016-C-002")
def test_pane_manager_forwards_viewport_and_camera_offset() -> None:
    """CanvasPaneManager forwards viewport size and camera offset to GamePane."""
    from pacdesigner.canvaspane.panes.game_pane import GamePane
    from pacdesigner.canvaspane.scene_model import CanvasSceneModel
    from pacframework.core.navigation.geometry import Dimension

    model = CanvasSceneModel()
    game_pane = GamePane(model=model, active=True)
    manager = CanvasPaneManager(panes=[game_pane])

    manager.set_viewport_size(size=Dimension(width=1024, height=768))
    manager.set_camera_offset(offset=Point(x=320.0, y=40.0))

    assert game_pane.viewport_width == 1024
    assert game_pane.viewport_height == 768
    assert game_pane.camera_x == 320.0
    assert game_pane.camera_y == 40.0


@pytest.mark.spec("F-DSN-CANVAS-016-C-003")
def test_guide_and_editor_panes_render_unclipped() -> None:
    """GuidePane and EditorPane render unclipped without calling QPainter.setClipRect."""
    from unittest.mock import MagicMock

    from pacdesigner.canvaspane.panes.editor_pane import EditorPane
    from pacdesigner.canvaspane.panes.guide_pane import GuidePane
    from pacdesigner.canvaspane.scene_model import CanvasSceneModel

    model = CanvasSceneModel()
    guide_pane = GuidePane(model=model, active=True)
    editor_pane = EditorPane(model=model, active=True)
    manager = CanvasPaneManager(panes=[guide_pane, editor_pane])

    painter = MagicMock(spec=QPainter)
    manager.render(painter=painter)

    painter.setClipRect.assert_not_called()
