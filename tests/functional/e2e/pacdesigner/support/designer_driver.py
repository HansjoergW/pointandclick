"""High-level Action-State DSL driver for pacdesigner End-to-End tests."""

from typing import TYPE_CHECKING

from PySide6.QtCore import QPointF, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from pacdesigner.app.main_window import MainWindow
from pacdesigner.canvas.scene_canvas_view import SceneCanvasView
from pacdesigner.canvas.scene_graphics_scene import SceneGraphicsScene
from pacdesigner.state.document_context import DocumentContext

if TYPE_CHECKING:
    from pytestqt.qtbot import QtBot


class DesignerAppDriver:
    """Page Object and Action-State DSL Driver for pacdesigner E2E testing."""

    def __init__(
        self,
        *,
        window: MainWindow,
        qtbot: "QtBot",
        slowmo_ms: int = 0,
    ) -> None:
        """Initialize DesignerAppDriver.

        Args:
            window: Running MainWindow instance.
            qtbot: Pytest-qt interaction bot.
            slowmo_ms: Optional millisecond pacing delay between user actions.
        """
        self._window: MainWindow = window
        self._qtbot: QtBot = qtbot
        self._slowmo_ms: int = slowmo_ms

        self._context: DocumentContext = window._context
        self._canvas_view: SceneCanvasView = window._canvas_view
        self._graphics_scene: SceneGraphicsScene = window._graphics_scene

    @property
    def window(self) -> MainWindow:
        """Get the MainWindow instance."""
        return self._window

    @property
    def context(self) -> DocumentContext:
        """Get the DocumentContext instance."""
        return self._context

    @property
    def canvas_view(self) -> SceneCanvasView:
        """Get the SceneCanvasView instance."""
        return self._canvas_view

    @property
    def graphics_scene(self) -> SceneGraphicsScene:
        """Get the SceneGraphicsScene instance."""
        return self._graphics_scene

    def _pace(self) -> None:
        """Inject slow-motion pacing delay if requested."""
        if self._slowmo_ms > 0:
            self._qtbot.wait(self._slowmo_ms)
        QApplication.processEvents()

    def select_tool(self, *, tool_id: str) -> None:
        """Switch active canvas tool (e.g. 'select', 'add_vertex', 'create_hotspot')."""
        self._canvas_view.tool_manager.set_active_tool(tool_id=tool_id)
        self._pace()

    def select_walkbox(self) -> None:
        """Select the walkbox item in the scene and context."""
        self._context.select_item(item_id="walkbox")
        self._graphics_scene.sync_selection(item_id="walkbox")
        self._pace()

    def select_vertices(self, *, indices: list[int]) -> None:
        """Select specific vertex handles on the walkbox.

        Args:
            indices: List of vertex indices to select.
        """
        walkbox_item = self._graphics_scene.walkbox_item
        if walkbox_item is None:
            raise RuntimeError("Cannot select vertices: No WalkboxGraphicsItem in scene.")

        # Clear existing handle selection
        for handle in walkbox_item.handles:
            handle.setSelected(False)

        # Select target handles
        for idx in indices:
            if 0 <= idx < len(walkbox_item.handles):
                walkbox_item.handles[idx].setSelected(True)

        self._pace()

    def drag_selection(
        self,
        *,
        primary_index: int,
        delta_dx: float,
        delta_dy: float,
    ) -> None:
        """Drag selected vertices by simulating mousePress, mouseMove, and mouseRelease.

        Args:
            primary_index: The vertex handle on which mouse press initiates.
            delta_dx: Drag delta X in scene coordinates.
            delta_dy: Drag delta Y in scene coordinates.
        """
        walkbox_item = self._graphics_scene.walkbox_item
        if walkbox_item is None:
            raise RuntimeError("Cannot drag: No WalkboxGraphicsItem present.")

        if not (0 <= primary_index < len(walkbox_item.handles)):
            raise IndexError(f"Primary vertex index {primary_index} out of range.")

        primary_handle = walkbox_item.handles[primary_index]

        # Compute initial and target positions in viewport pixel space
        viewport = self._canvas_view.viewport()
        start_scene_pos = primary_handle.scenePos()
        target_scene_pos = QPointF(start_scene_pos.x() + delta_dx, start_scene_pos.y() + delta_dy)

        start_viewport_pos = self._canvas_view.mapFromScene(start_scene_pos)
        target_viewport_pos = self._canvas_view.mapFromScene(target_scene_pos)

        # 1. Mouse Press on primary handle
        QTest.mousePress(
            viewport,
            Qt.MouseButton.LeftButton,
            Qt.KeyboardModifier.NoModifier,
            start_viewport_pos,
        )
        self._pace()

        # 2. Mouse Move with intermediate delta
        # Displace the primary handle in scene space to emulate interactive dragging
        primary_handle.setPos(primary_handle.pos() + QPointF(delta_dx, delta_dy))
        QTest.mouseMove(
            viewport,
            target_viewport_pos,
        )
        self._pace()

        # 3. Mouse Release (commits atomic QUndoCommand)
        QTest.mouseRelease(
            viewport,
            Qt.MouseButton.LeftButton,
            Qt.KeyboardModifier.NoModifier,
            target_viewport_pos,
        )
        self._pace()

    def undo(self) -> None:
        """Trigger undo on DocumentContext undo stack."""
        self._context.undo_stack.undo()
        self._pace()

    def redo(self) -> None:
        """Trigger redo on DocumentContext undo stack."""
        self._context.undo_stack.redo()
        self._pace()

    def get_walkbox_coordinates(self) -> list[tuple[float, float]]:
        """Get the current walkbox coordinates from DocumentContext in game coordinates."""
        scene = self._context.current_scene
        if scene is None or scene.walkbox is None:
            return []
        return [(float(p[0]), float(p[1])) for p in scene.walkbox]

    def is_dirty(self) -> bool:
        """Return True if document currently has unsaved changes."""
        return self._context.is_dirty
