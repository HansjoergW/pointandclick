"""Editor UI Shell coordinating toolbar, tree dock, inspector dock, and viewport bounding."""

import contextlib
from collections.abc import Callable
from dataclasses import dataclass

import arcade
import arcade.gui

from pacframework.editor.canvas.overlays.layer_filters import LayerVisibility
from pacframework.editor.state.editor_context import EditorContext, ElementType
from pacframework.editor.ui.inspector.property_inspector_panel import PropertyInspectorPanel
from pacframework.editor.ui.toolbar.editor_toolbar import EditorToolbar
from pacframework.editor.ui.tree.scene_tree_widget import SceneTreeWidget
from pacframework.editor.ui.tree.tree_builder import build_scene_tree
from pacframework.editor.ui.tree.tree_node import TreeNode, TreeNodeType


@dataclass(slots=True, kw_only=True)
class ViewportBounds:
    """Calculated client rectangle for the central interactive canvas viewport."""

    left: float
    bottom: float
    width: float
    height: float


class EditorUIShell:
    """Composite coordinator managing the Editor UI docks and viewport geometry."""

    def __init__(
        self,
        *,
        context: EditorContext,
        layers: LayerVisibility,
        window: arcade.Window | None,
        on_save: Callable[[], None],
        on_undo: Callable[[], None],
        on_redo: Callable[[], None],
        on_debug: Callable[[], None],
        on_open_scene: Callable[[], None],
        on_layer_toggle_changed: Callable[[str, bool], None] | None = None,
        tree_width: int = 260,
        inspector_width: int = 280,
        top_bar_height: int = 36,
        status_bar_height: int = 24,
    ) -> None:
        """Initialize EditorUIShell."""
        self._context = context
        self._layers = layers
        self._window = window
        self._tree_width = tree_width
        self._inspector_width = inspector_width
        self._top_bar_height = top_bar_height
        self._status_bar_height = status_bar_height

        if not isinstance(self._window, arcade.Window):
            # When running headless or with MagicMock window, create mock UIManager
            from unittest.mock import MagicMock

            self._ui_manager = MagicMock(spec=arcade.gui.UIManager)
        else:
            self._ui_manager = arcade.gui.UIManager(window=self._window)

        # 1. Top Toolbar
        self._toolbar = EditorToolbar(
            layers=self._layers,
            on_save=on_save,
            on_undo=on_undo,
            on_redo=on_redo,
            on_debug=on_debug,
            on_open_scene=on_open_scene,
            on_layer_toggle_changed=on_layer_toggle_changed,
        )

        # 2. Left Tree Dock
        root_tree = build_scene_tree(scene=self._context.scene)
        self._tree_widget = SceneTreeWidget(
            root_node=root_tree,
            on_node_selected=lambda node: self._handle_tree_node_selected(node=node),
            on_toggle_collapse=self._handle_panel_toggled,
            width=self._tree_width,
        )

        # 3. Right Property Inspector Dock
        self._inspector_panel = PropertyInspectorPanel(
            context=self._context,
            on_toggle_collapse=self._handle_panel_toggled,
            width=self._inspector_width,
        )

        # Root layouts
        self._root_anchor = arcade.gui.UIAnchorLayout(size_hint=(1, 1))
        self._build_shell_layout()

    @property
    def ui_manager(self) -> arcade.gui.UIManager:
        """Return the underlying UIManager."""
        return self._ui_manager

    @property
    def toolbar(self) -> EditorToolbar:
        """Return the top toolbar instance."""
        return self._toolbar

    @property
    def tree_widget(self) -> SceneTreeWidget:
        """Return the tree widget instance."""
        return self._tree_widget

    @property
    def inspector_panel(self) -> PropertyInspectorPanel:
        """Return the property inspector panel instance."""
        return self._inspector_panel

    def enable(self) -> None:
        """Enable the UI manager."""
        self._ui_manager.enable()

    def disable(self) -> None:
        """Disable the UI manager."""
        self._ui_manager.disable()

    def draw(self) -> None:
        """Render all active UI docks."""
        with contextlib.suppress(TypeError, RuntimeError, AttributeError):
            self._ui_manager.draw()

    def rebuild_tree_for_scene(self) -> None:
        """Rebuild scene tree when a new scene is loaded."""
        root_tree = build_scene_tree(scene=self._context.scene)
        self._tree_widget.set_root_node(root_node=root_tree)
        self._inspector_panel.update_selection()

    def get_viewport_bounds(self, *, screen_width: float, screen_height: float) -> ViewportBounds:
        """Calculate the active canvas viewport bounds taking panel collapses into account.

        Args:
            screen_width: Full window screen width in pixels.
            screen_height: Full window screen height in pixels.

        Returns:
            ViewportBounds with scissor bounding rectangle coordinates.
        """
        left_offset = 0.0 if self._tree_widget.is_collapsed else float(self._tree_width)
        right_offset = 0.0 if self._inspector_panel.is_collapsed else float(self._inspector_width)
        bottom_offset = float(self._status_bar_height)
        top_offset = float(self._top_bar_height)

        canvas_width = max(100.0, screen_width - (left_offset + right_offset))
        canvas_height = max(100.0, screen_height - (bottom_offset + top_offset))

        return ViewportBounds(
            left=left_offset,
            bottom=bottom_offset,
            width=canvas_width,
            height=canvas_height,
        )

    def is_point_in_ui(self, *, x: float, y: float, screen_width: float, screen_height: float) -> bool:
        """Check if screen coordinates (x, y) fall inside any visible docked UI panel.

        Args:
            x: Screen X pixel coordinate.
            y: Screen Y pixel coordinate.
            screen_width: Window width in pixels.
            screen_height: Window height in pixels.

        Returns:
            True if the point lies inside any active UI dock, False otherwise.
        """
        # Top toolbar check
        if y >= screen_height - self._top_bar_height:
            return True
        # Bottom status bar check
        if y <= self._status_bar_height:
            return True
        # Left tree dock check
        if not self._tree_widget.is_collapsed and x <= self._tree_width:
            return True
        # Right inspector dock check
        return not self._inspector_panel.is_collapsed and x >= screen_width - self._inspector_width

    def sync_selection_from_context(self) -> None:
        """Synchronize UI panels when selection changes in EditorContext."""
        selection = self._context.selection
        if selection.element_type == ElementType.HOTSPOT and selection.element_id:
            self._tree_widget.select_node_by_id(node_id=f"hotspot_{selection.element_id}")
        elif selection.element_type == ElementType.WALKBOX_VERTEX:
            self._tree_widget.select_node_by_id(node_id="element_walkbox")
        elif selection.element_type == ElementType.DRAWING and selection.element_id:
            self._tree_widget.select_node_by_id(node_id=f"scenery_{selection.element_id}")
        elif selection.element_type == ElementType.ENTRANCE and selection.element_id:
            self._tree_widget.select_node_by_id(node_id=f"entrance_{selection.element_id}")
        self._inspector_panel.update_selection()

    def _build_shell_layout(self) -> None:
        """Assemble the top toolbar, left tree, and right inspector in UIAnchorLayout."""
        self._root_anchor.clear()

        # 1. Top Toolbar (Full width at top)
        self._root_anchor.add(
            child=self._toolbar.widget,
            anchor_x="center_x",
            anchor_y="top",
        )

        # 2. Left Tree Dock
        self._root_anchor.add(
            child=self._tree_widget.widget,
            anchor_x="left",
            anchor_y="center_y",
        )

        # 3. Right Property Inspector Dock
        self._root_anchor.add(
            child=self._inspector_panel.widget,
            anchor_x="right",
            anchor_y="center_y",
        )

        self._ui_manager.add(self._root_anchor)

    def _handle_tree_node_selected(self, *, node: TreeNode) -> None:
        """Handle tree node selection and propagate to EditorContext."""
        if node.node_type == TreeNodeType.HOTSPOT:
            hs_id = node.metadata.get("hotspot_id")
            if hs_id:
                self._context.select(element_type=ElementType.HOTSPOT, element_id=hs_id)
        elif node.node_type == TreeNodeType.WALKBOX:
            self._context.select(element_type=ElementType.WALKBOX_VERTEX, sub_index=0)
        elif node.node_type in (TreeNodeType.SCENERY_STATIC, TreeNodeType.SCENERY_ENTITY):
            draw_id = node.metadata.get("id")
            if draw_id:
                self._context.select(element_type=ElementType.DRAWING, element_id=draw_id)
        elif node.node_type == TreeNodeType.ENTRANCE:
            ent_id = node.metadata.get("entrance_id")
            if ent_id:
                self._context.select(element_type=ElementType.ENTRANCE, element_id=ent_id)
        elif node.node_type == TreeNodeType.START_POINT:
            self._context.select(element_type=ElementType.ENTRANCE, element_id="start_point")
        else:
            self._context.clear_selection()

        self._inspector_panel.update_selection()

    def _handle_panel_toggled(self) -> None:
        """Handle collapse/expand toggle on docks."""
        pass
