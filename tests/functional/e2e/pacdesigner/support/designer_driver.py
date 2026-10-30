"""High-level Action-State DSL driver for pacdesigner End-to-End tests."""

from typing import TYPE_CHECKING, Literal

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
        capsys: object = None,
    ) -> None:
        """Initialize DesignerAppDriver.

        Args:
            window: Running MainWindow instance.
            qtbot: Pytest-qt interaction bot.
            slowmo_ms: Optional millisecond pacing delay between user actions.
            capsys: Optional pytest capsys fixture to suspend capture and output live to terminal.
        """
        self._window: MainWindow = window
        self._qtbot: QtBot = qtbot
        self._slowmo_ms: int = slowmo_ms
        self._capsys = capsys

        self._context: DocumentContext = window._context
        self._canvas_view: SceneCanvasView | None = getattr(window, "_canvas_view", None)
        self._graphics_scene: SceneGraphicsScene | None = getattr(window, "_graphics_scene", None)

    @property
    def window(self) -> MainWindow:
        """Get the MainWindow instance."""
        return self._window

    @property
    def context(self) -> DocumentContext:
        """Get the DocumentContext instance."""
        return self._context

    @property
    def canvas_view(self) -> SceneCanvasView | None:
        """Get the SceneCanvasView instance."""
        return self._canvas_view

    @property
    def graphics_scene(self) -> SceneGraphicsScene | None:
        """Get the SceneGraphicsScene instance."""
        return self._graphics_scene

    def _pace(self, message: str | None = None) -> None:
        """Inject slow-motion pacing delay and print step if requested."""
        if self._slowmo_ms > 0:
            if message:
                if self._capsys is not None and hasattr(self._capsys, "disabled"):
                    with self._capsys.disabled():
                        print(f"[E2E SlowMo] {message}", flush=True)
                else:
                    import sys

                    sys.stderr.write(f"[E2E SlowMo] {message}\n")
                    sys.stderr.flush()
            self._qtbot.wait(self._slowmo_ms)
        QApplication.processEvents()

    def step(self, description: str) -> None:
        """Log a high-level test step if running in slow-motion mode.

        Args:
            description: Narrative step description.
        """
        self._pace(message=description)

    def select_tool(self, *, tool_id: str) -> None:
        """Switch active canvas tool (e.g. 'select', 'add_vertex', 'create_hotspot')."""
        if self._canvas_view is not None:
            self._canvas_view.tool_manager.set_active_tool(tool_id=tool_id)
        self._pace(f"Selected canvas tool: '{tool_id}'")

    def select_walkbox(self) -> None:
        """Select the walkbox item in the scene and context."""
        self._context.set_selection(item_id="walkbox")
        if self._graphics_scene is not None:
            self._graphics_scene.sync_selection(item_id="walkbox")
        self._pace("Selected Walkbox entity")

    def select_vertices(self, *, indices: list[int]) -> None:
        """Select specific vertex handles on the walkbox.

        Args:
            indices: List of vertex indices to select.
        """
        if self._graphics_scene is None or self._graphics_scene.walkbox_item is None:
            raise RuntimeError("Cannot select vertices: No WalkboxGraphicsItem in scene.")
        walkbox_item = self._graphics_scene.walkbox_item

        # Clear existing handle selection
        for handle in walkbox_item.handles:
            handle.setSelected(False)

        # Select target handles
        for idx in indices:
            if 0 <= idx < len(walkbox_item.handles):
                walkbox_item.handles[idx].setSelected(True)

        self._pace(f"Selected vertex handles: {indices}")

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
        if self._graphics_scene is None or self._graphics_scene.walkbox_item is None or self._canvas_view is None:
            raise RuntimeError("Cannot drag: No WalkboxGraphicsItem present.")
        walkbox_item = self._graphics_scene.walkbox_item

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
        self._pace(
            f"Mouse press on vertex {primary_index} at scene pos ({start_scene_pos.x():.1f}, {start_scene_pos.y():.1f})"
        )

        # 2. Mouse Move with target viewport coordinates
        # QGraphicsView handles the interactive drag displacement for ItemIsMovable handles
        QTest.mouseMove(
            viewport,
            target_viewport_pos,
        )
        self._pace(f"Mouse move drag by (dx={delta_dx:.1f}, dy={delta_dy:.1f})")

        # 3. Mouse Release (commits atomic QUndoCommand)
        QTest.mouseRelease(
            viewport,
            Qt.MouseButton.LeftButton,
            Qt.KeyboardModifier.NoModifier,
            target_viewport_pos,
        )
        self._pace("Mouse release: committed drag command")

    def undo(self) -> None:
        """Trigger undo on DocumentContext undo stack."""
        self._context.undo_stack.undo()
        self._pace("Triggered Undo")

    def redo(self) -> None:
        """Trigger redo on DocumentContext undo stack."""
        self._context.undo_stack.redo()
        self._pace("Triggered Redo")

    def get_walkbox_coordinates(self) -> list[tuple[float, float]]:
        """Get the current walkbox coordinates from DocumentContext in game coordinates."""
        scene = self._context.scene
        if scene.player is None or scene.player.walkbox is None:
            return []
        return [(float(pt.x), float(pt.y)) for pt in scene.player.walkbox.vertices]

    def is_dirty(self) -> bool:
        """Return True if document currently has unsaved changes."""
        return self._context.is_dirty

    def toggle_main_pane(self, *, pane: Literal["game", "guide", "edit"], visible: bool) -> None:
        """Toggle master pane visibility action.

        Args:
            pane: Pane identifier ('game', 'guide', or 'edit').
            visible: Desired visibility state.
        """
        if pane == "game":
            self._window._toggle_game_pane_action.setChecked(visible)
        elif pane == "guide":
            self._window._toggle_guide_pane_action.setChecked(visible)
        elif pane == "edit":
            self._window._toggle_edit_pane_action.setChecked(visible)
        self._pace(f"Toggled pane '{pane}' visibility to {visible}")

    def toggle_hierarchy_visibility(
        self,
        *,
        item_id: str,
        column: Literal["game", "guide"] | int,
        checked: bool,
    ) -> None:
        """Toggle selective visibility checkbox in SceneTreeView for an item.

        Args:
            item_id: Scene item identifier.
            column: Column ('game', 'guide', or integer column index).
            checked: Desired checked state.
        """
        from pacdesigner.hierarchy.scene_tree_model import SceneTreeModel

        col_idx = (
            SceneTreeModel.COL_GAME
            if column == "game"
            else SceneTreeModel.COL_GUIDE
            if column == "guide"
            else int(column)
        )
        model = self._window._tree_view._model
        idx = model.find_index_by_id(item_id=item_id, column=col_idx)
        assert idx.isValid(), f"Tree node with item_id='{item_id}' not found in SceneTreeModel."

        target_state = Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked
        model.setData(idx, target_state, Qt.ItemDataRole.CheckStateRole)
        self._pace(f"Toggled hierarchy item '{item_id}' column '{column}' to {checked}")
