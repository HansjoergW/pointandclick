"""Unit tests for ToolManager and CanvasTool lifecycle."""

import pytest
from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QKeyEvent, QMouseEvent

from pacdesigner.canvas.scene_canvas_view import SceneCanvasView
from pacdesigner.canvas.scene_graphics_scene import SceneGraphicsScene
from pacdesigner.canvas.tools.base_tool import CanvasTool
from pacdesigner.canvas.tools.tool_manager import ToolManager
from pacdesigner.state.document_context import DocumentContext


class DummyTool(CanvasTool):
    """Test stub implementing CanvasTool."""

    def __init__(self, *, tool_id: str = "dummy") -> None:
        super().__init__()
        self._id = tool_id
        self.activated = False
        self.deactivated = False
        self.press_handled = False
        self.move_handled = False
        self.release_handled = False
        self.key_handled = False

    def tool_id(self) -> str:
        return self._id

    def activate(self, *, view: SceneCanvasView, scene: SceneGraphicsScene) -> None:
        super().activate(view=view, scene=scene)
        self.activated = True

    def deactivate(self) -> None:
        super().deactivate()
        self.deactivated = True

    def mouse_press(self, *, event: QMouseEvent) -> bool:
        self.press_handled = True
        return True

    def mouse_move(self, *, event: QMouseEvent) -> bool:
        self.move_handled = True
        return True

    def mouse_release(self, *, event: QMouseEvent) -> bool:
        self.release_handled = True
        return True

    def key_press(self, *, event: QKeyEvent) -> bool:
        self.key_handled = True
        return True


def test_tool_manager_registration_and_activation(qapp: object) -> None:
    """Verify ToolManager registers tools and handles switching."""
    ctx = DocumentContext()
    scene = SceneGraphicsScene(context=ctx)
    view = SceneCanvasView(scene=scene)
    manager = ToolManager(view=view, scene=scene)

    tool1 = DummyTool(tool_id="tool_1")
    tool2 = DummyTool(tool_id="tool_2")

    manager.register_tool(tool=tool1)
    manager.register_tool(tool=tool2)

    assert manager.get_tool(tool_id="tool_1") is tool1
    assert manager.get_tool(tool_id="tool_2") is tool2
    assert manager.active_tool is None
    assert manager.active_tool_id is None

    # Track signal emission
    emitted: list[str] = []
    manager.tool_changed.connect(lambda t_id: emitted.append(t_id))

    manager.set_active_tool(tool_id="tool_1")
    assert manager.active_tool is tool1
    assert manager.active_tool_id == "tool_1"
    assert tool1.activated
    assert emitted == ["tool_1"]

    # Re-activating the same tool should be a no-op
    manager.set_active_tool(tool_id="tool_1")
    assert emitted == ["tool_1"]

    # Switch to tool 2
    manager.set_active_tool(tool_id="tool_2")
    assert manager.active_tool is tool2
    assert tool1.deactivated
    assert tool2.activated
    assert emitted == ["tool_1", "tool_2"]


def test_tool_manager_unknown_tool_raises(qapp: object) -> None:
    """Verify setting an unknown tool raises KeyError."""
    ctx = DocumentContext()
    scene = SceneGraphicsScene(context=ctx)
    view = SceneCanvasView(scene=scene)
    manager = ToolManager(view=view, scene=scene)

    with pytest.raises(KeyError, match="Tool with id 'unknown' is not registered"):
        manager.set_active_tool(tool_id="unknown")


def test_tool_manager_event_delegation(qapp: object) -> None:
    """Verify ToolManager delegates mouse and key events to active tool."""
    ctx = DocumentContext()
    scene = SceneGraphicsScene(context=ctx)
    view = SceneCanvasView(scene=scene)
    manager = ToolManager(view=view, scene=scene)

    tool = DummyTool(tool_id="tool_a")
    manager.register_tool(tool=tool)

    press_event = QMouseEvent(
        QMouseEvent.Type.MouseButtonPress,
        QPoint(10, 10),
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    move_event = QMouseEvent(
        QMouseEvent.Type.MouseMove,
        QPoint(20, 20),
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    release_event = QMouseEvent(
        QMouseEvent.Type.MouseButtonRelease,
        QPoint(20, 20),
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier,
    )
    key_event = QKeyEvent(
        QKeyEvent.Type.KeyPress,
        Qt.Key.Key_Delete,
        Qt.KeyboardModifier.NoModifier,
    )

    # When no active tool, returns False
    assert not manager.handle_mouse_press(event=press_event)
    assert not manager.handle_mouse_move(event=move_event)
    assert not manager.handle_mouse_release(event=release_event)
    assert not manager.handle_key_press(event=key_event)

    # Activate tool
    manager.set_active_tool(tool_id="tool_a")
    assert manager.handle_mouse_press(event=press_event)
    assert manager.handle_mouse_move(event=move_event)
    assert manager.handle_mouse_release(event=release_event)
    assert manager.handle_key_press(event=key_event)

    assert tool.press_handled
    assert tool.move_handled
    assert tool.release_handled
    assert tool.key_handled
