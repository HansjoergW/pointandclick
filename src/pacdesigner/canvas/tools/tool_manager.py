"""ToolManager coordinating active interaction modes for SceneCanvasView.

.. deprecated:: 0.2.0
    DEPRECATED: Legacy canvas architecture scheduled for decommissioning in favor of pacdesigner.canvaspane.
"""

from typing import TYPE_CHECKING

from PySide6.QtCore import QObject, Signal
from PySide6.QtGui import QKeyEvent, QMouseEvent

from pacdesigner.canvas.tools.base_tool import CanvasTool

if TYPE_CHECKING:
    from pacdesigner.canvas.scene_canvas_view import SceneCanvasView
    from pacdesigner.canvas.scene_graphics_scene import SceneGraphicsScene


class ToolManager(QObject):
    """Coordinates active canvas tool and delegates viewport mouse and key events."""

    tool_changed = Signal(str)  # payload: tool_id

    def __init__(self, *, view: "SceneCanvasView", scene: "SceneGraphicsScene") -> None:
        """Initialize ToolManager.

        Args:
            view: Bound SceneCanvasView.
            scene: Bound SceneGraphicsScene.
        """
        super().__init__()
        self._view: SceneCanvasView = view
        self._scene: SceneGraphicsScene = scene
        self._tools: dict[str, CanvasTool] = {}
        self._active_tool: CanvasTool | None = None

    @property
    def active_tool(self) -> CanvasTool | None:
        """Get the currently active CanvasTool."""
        return self._active_tool

    @property
    def active_tool_id(self) -> str | None:
        """Get the identifier of the active tool, or None if no tool is active."""
        return self._active_tool.tool_id() if self._active_tool else None

    def register_tool(self, *, tool: CanvasTool) -> None:
        """Register a canvas tool.

        Args:
            tool: CanvasTool instance to register.
        """
        self._tools[tool.tool_id()] = tool

    def get_tool(self, *, tool_id: str) -> CanvasTool | None:
        """Retrieve registered tool by ID.

        Args:
            tool_id: Unique tool identifier.

        Returns:
            CanvasTool instance or None.
        """
        return self._tools.get(tool_id)

    def set_active_tool(self, *, tool_id: str) -> None:
        """Activate registered tool by identifier.

        Args:
            tool_id: Identifier of the tool to activate.
        """
        if self._active_tool and self._active_tool.tool_id() == tool_id:
            return

        target = self._tools.get(tool_id)
        if not target:
            raise KeyError(f"Tool with id '{tool_id}' is not registered.")

        if self._active_tool:
            self._active_tool.deactivate()

        self._active_tool = target
        self._active_tool.activate(view=self._view, scene=self._scene)
        self.tool_changed.emit(tool_id)

    def handle_mouse_press(self, *, event: QMouseEvent) -> bool:
        """Forward mouse press to active tool.

        Args:
            event: Mouse press event.

        Returns:
            True if consumed by the tool, False otherwise.
        """
        if self._active_tool:
            return self._active_tool.mouse_press(event=event)
        return False

    def handle_mouse_move(self, *, event: QMouseEvent) -> bool:
        """Forward mouse move to active tool.

        Args:
            event: Mouse move event.

        Returns:
            True if consumed by the tool, False otherwise.
        """
        if self._active_tool:
            return self._active_tool.mouse_move(event=event)
        return False

    def handle_mouse_release(self, *, event: QMouseEvent) -> bool:
        """Forward mouse release to active tool.

        Args:
            event: Mouse release event.

        Returns:
            True if consumed by the tool, False otherwise.
        """
        if self._active_tool:
            return self._active_tool.mouse_release(event=event)
        return False

    def handle_key_press(self, *, event: QKeyEvent) -> bool:
        """Forward key press to active tool.

        Args:
            event: Key press event.

        Returns:
            True if consumed by the tool, False otherwise.
        """
        if self._active_tool:
            return self._active_tool.key_press(event=event)
        return False
