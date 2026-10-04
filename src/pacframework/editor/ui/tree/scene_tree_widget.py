"""Scene Component Tree Widget built using arcade.gui."""

from collections.abc import Callable

import arcade.gui
from arcade.gui.widgets.buttons import UIFlatButtonStyle
from arcade.types.color import Color

from pacframework.editor.ui.toolbar.toolbar_styles import (
    COLOR_ACCENT_PRIMARY,
    COLOR_PANEL_BG,
    COLOR_PANEL_BORDER,
    COLOR_ROW_HOVER,
    COLOR_ROW_SELECTED,
    COLOR_TEXT_MUTED,
    COLOR_TEXT_PRIMARY,
    STYLE_TOOLBAR_BUTTON,
)
from pacframework.editor.ui.tree.tree_node import TreeNode


class SceneTreeWidget:
    """Collapsible left-docked Scene Component Tree widget."""

    def __init__(
        self,
        *,
        root_node: TreeNode,
        on_node_selected: Callable[[TreeNode], None],
        on_toggle_collapse: Callable[[], None] | None = None,
        width: int = 260,
    ) -> None:
        """Initialize SceneTreeWidget.

        Args:
            root_node: Root TreeNode representing the active scene hierarchy.
            on_node_selected: Callback when a node row is selected.
            on_toggle_collapse: Optional callback when panel collapse toggle is clicked.
            width: Fixed panel width in pixels.
        """
        self._root_node = root_node
        self._on_node_selected = on_node_selected
        self._on_toggle_collapse = on_toggle_collapse
        self._width = width
        self._is_collapsed = False
        self._selected_node_id: str | None = None

        self._container = arcade.gui.UIBoxLayout(vertical=True, space_between=2, width=self._width)
        self._rows_box = arcade.gui.UIBoxLayout(vertical=True, space_between=2, width=self._width - 16)
        self._collapse_btn: arcade.gui.UIFlatButton | None = None

        self._build_panel()

    @property
    def widget(self) -> arcade.gui.UIWidget:
        """Return the root UIWidget representing the tree panel."""
        return self._container

    @property
    def is_collapsed(self) -> bool:
        """Return whether the panel is currently collapsed."""
        return self._is_collapsed

    @property
    def selected_node_id(self) -> str | None:
        """Return currently selected node id."""
        return self._selected_node_id

    def set_root_node(self, *, root_node: TreeNode) -> None:
        """Update root node and rebuild tree rows.

        Args:
            root_node: The new root TreeNode.
        """
        self._root_node = root_node
        self._refresh_rows()

    def select_node_by_id(self, *, node_id: str) -> None:
        """Select a node by id and ensure its parents are expanded.

        Args:
            node_id: Identifier of the node to select.
        """
        target_node = self._find_node_recursive(current=self._root_node, node_id=node_id)
        if target_node is not None:
            # Expand all ancestors
            curr = target_node.parent
            while curr is not None:
                curr.is_expanded = True
                curr = curr.parent

            self._selected_node_id = node_id
            self._refresh_rows()
            self._on_node_selected(target_node)

    def _find_node_recursive(self, *, current: TreeNode, node_id: str) -> TreeNode | None:
        """Find a node by ID in the tree."""
        if current.node_id == node_id:
            return current
        for child in current.children:
            found = self._find_node_recursive(current=child, node_id=node_id)
            if found is not None:
                return found
        return None

    def toggle_panel_collapse(self) -> None:
        """Toggle panel collapse state between 0 width and full width."""
        self._is_collapsed = not self._is_collapsed
        if self._is_collapsed:
            self._container.visible = False
            if self._collapse_btn is not None:
                self._collapse_btn.text = "▶"
        else:
            self._container.visible = True
            if self._collapse_btn is not None:
                self._collapse_btn.text = "◀"
        if self._on_toggle_collapse is not None:
            self._on_toggle_collapse()

    def _build_panel(self) -> None:
        """Build initial panel chrome and header."""
        self._container.clear()
        (
            self._container.with_background(color=COLOR_PANEL_BG)
            .with_border(width=1, color=COLOR_PANEL_BORDER)
            .with_padding(left=8, right=8, top=6, bottom=6)
        )

        # Header Bar with Title and Collapse Button
        header_bar = arcade.gui.UIBoxLayout(vertical=False, space_between=6, width=self._width - 16, height=28)

        title_label = arcade.gui.UILabel(
            text="🌲 SCENE TREE",
            font_size=11,
            bold=True,
            text_color=COLOR_TEXT_PRIMARY,
            width=self._width - 56,
            height=26,
        )
        header_bar.add(title_label)

        self._collapse_btn = arcade.gui.UIFlatButton(
            text="◀",
            width=28,
            height=24,
            style=STYLE_TOOLBAR_BUTTON,
        )
        self._collapse_btn.set_handler("on_click", lambda _e: self.toggle_panel_collapse())
        header_bar.add(self._collapse_btn)

        self._container.add(header_bar)
        self._container.add(self._rows_box)

        self._refresh_rows()

    def _refresh_rows(self) -> None:
        """Reconstruct the flat list of visible rows based on expansion state."""
        self._rows_box.clear()

        # Always include root
        visible_nodes = [self._root_node]
        visible_nodes.extend(self._root_node.get_visible_descendants())

        for node in visible_nodes:
            row_widget = self._create_row_widget(node=node)
            self._rows_box.add(row_widget)

    def _create_row_widget(self, *, node: TreeNode) -> arcade.gui.UIWidget:
        """Create a single clickable row for a TreeNode."""
        is_selected = self._selected_node_id == node.node_id
        has_children = len(node.children) > 0
        expand_symbol = ("▼ " if node.is_expanded else "► ") if has_children else "  "

        row_text = f"{' ' * (node.depth * 2)}{expand_symbol}{node.icon} {node.label}"

        bg_color = COLOR_ROW_SELECTED if is_selected else Color(28, 32, 42, 255)
        border_color = COLOR_ACCENT_PRIMARY if is_selected else Color(40, 48, 64, 255)
        text_color = Color(255, 255, 255, 255) if is_selected else COLOR_TEXT_PRIMARY

        row_style: dict[str, UIFlatButtonStyle] = {
            "normal": UIFlatButtonStyle(
                font_size=10,
                font_name=("calibri", "arial"),
                font_color=text_color,
                bg=bg_color,
                border=border_color,
                border_width=1 if is_selected else 0,
            ),
            "hover": UIFlatButtonStyle(
                font_size=10,
                font_name=("calibri", "arial"),
                font_color=Color(255, 255, 255, 255),
                bg=COLOR_ROW_HOVER,
                border=COLOR_ACCENT_PRIMARY,
                border_width=1,
            ),
            "press": UIFlatButtonStyle(
                font_size=10,
                font_name=("calibri", "arial"),
                font_color=Color(255, 255, 255, 255),
                bg=COLOR_ROW_SELECTED,
                border=COLOR_ACCENT_PRIMARY,
                border_width=1,
            ),
            "disabled": UIFlatButtonStyle(
                font_size=10,
                font_name=("calibri", "arial"),
                font_color=COLOR_TEXT_MUTED,
                bg=Color(22, 26, 34, 255),
                border=None,
                border_width=0,
            ),
        }

        btn = arcade.gui.UIFlatButton(
            text=row_text,
            width=self._width - 16,
            height=22,
            style=row_style,
        )

        def on_click_row(_event: arcade.gui.UIOnClickEvent) -> None:
            if has_children and not is_selected:
                # If clicking an unselected branch node, select it and expand it
                node.is_expanded = True
            elif has_children and is_selected:
                # If clicking already selected branch, toggle expansion
                node.toggle_expanded()

            self._selected_node_id = node.node_id
            self._refresh_rows()
            self._on_node_selected(node)

        btn.set_handler("on_click", on_click_row)
        return btn
