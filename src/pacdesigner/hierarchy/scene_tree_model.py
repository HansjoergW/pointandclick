"""SceneTreeModel representing scene structure in a hierarchical QAbstractItemModel."""

from typing import Any

from PySide6.QtCore import QAbstractItemModel, QModelIndex, QPersistentModelIndex, Qt
from PySide6.QtGui import QBrush, QColor

from pacdesigner.hierarchy.tree_builder import TreeBuilder
from pacdesigner.hierarchy.tree_node import TreeNode
from pacdesigner.state.document_context import DocumentContext


class SceneTreeModel(QAbstractItemModel):
    """Hierarchical model exposing scene components to QTreeView according to 3-pillar taxonomy."""

    COL_LABEL: int = 0
    COL_GAME: int = 1
    COL_GUIDE: int = 2
    COLUMN_COUNT: int = 3

    # Identifiers of container categories that do not display direct checkboxes
    NON_CHECKABLE_CATEGORIES: frozenset[str] = frozenset(
        {
            "scene_root",
            "environment",
            "player_navigation",
            "drawings",
            "scenery_hotspots",
            "entrances",
        }
    )

    def __init__(self, *, context: DocumentContext) -> None:
        """Initialize SceneTreeModel.

        Args:
            context: Document state manager.
        """
        super().__init__()
        self._context: DocumentContext = context
        self._root: TreeNode = TreeNode(title="Root")
        self.rebuild_model()

        # Connect context mutation signals for dynamic granular refresh
        self._context.scene_loaded.connect(self.rebuild_model)
        self._context.hotspot_changed.connect(lambda hid: self._on_hotspot_changed(hotspot_id=hid))
        self._context.drawing_changed.connect(lambda did: self._on_drawing_changed(drawing_id=did))
        self._context.layer_visibility_changed.connect(
            lambda layer, vis: self._on_layer_visibility_changed(layer=layer)
        )
        self._context.entity_visibility_changed.connect(
            lambda eid, vis: self._on_entity_visibility_changed(entity_id=eid)
        )
        self._context.item_visibility_changed.connect(
            lambda eid, pane, vis: self._on_item_visibility_changed(entity_id=eid)
        )

    def rebuild_model(self) -> None:
        """Rebuild tree structure from active scene document using TreeBuilder."""
        self.beginResetModel()
        TreeBuilder.build_scene_tree(scene=self._context.scene, root=self._root)
        self.endResetModel()

    def find_index_by_id(self, *, item_id: str, column: int = 0) -> QModelIndex:
        """Locate model index for a given scene item identifier.

        Args:
            item_id: Scene item identifier.
            column: Target column index (defaults to 0).

        Returns:
            QModelIndex corresponding to the item or invalid index if not found.
        """
        return self._search_node(node=self._root, target_id=item_id, column=column)

    def _search_node(self, *, node: TreeNode, target_id: str, column: int) -> QModelIndex:
        """Recursively traverse nodes to match target item_id."""
        for r, child in enumerate(node.children):
            if child.item_id == target_id:
                return self.createIndex(r, column, child)
            found = self._search_node(node=child, target_id=target_id, column=column)
            if found.isValid():
                return found
        return QModelIndex()

    def _on_hotspot_changed(self, *, hotspot_id: str) -> None:
        """Handle granular hotspot update by emitting dataChanged for matching node."""
        idx = self.find_index_by_id(item_id=f"hotspot:{hotspot_id}")
        if idx.isValid():
            node: TreeNode = idx.internalPointer()  # type: ignore[reportAssignmentType]
            hs = self._context.get_hotspot(hotspot_id=hotspot_id)
            if hs:
                node.title = f"{hs.id}: {hs.name or '(No Name)'}"
                right_idx = self.index(idx.row(), self.COLUMN_COUNT - 1, idx.parent())
                self.dataChanged.emit(idx, right_idx, [Qt.ItemDataRole.DisplayRole])

    def _on_drawing_changed(self, *, drawing_id: str) -> None:
        """Handle granular drawing update by emitting dataChanged for matching node."""
        idx = self.find_index_by_id(item_id=drawing_id)
        if idx.isValid():
            node: TreeNode = idx.internalPointer()  # type: ignore[reportAssignmentType]
            d = self._context.get_drawing(drawing_id=drawing_id)
            if d:
                node.title = f"Drawing: {d.id or 'Drawing'}"
                right_idx = self.index(idx.row(), self.COLUMN_COUNT - 1, idx.parent())
                self.dataChanged.emit(idx, right_idx, [Qt.ItemDataRole.DisplayRole])

    def _on_layer_visibility_changed(self, *, layer: str) -> None:
        """Update node checkbox when layer visibility changes."""
        idx = self.find_index_by_id(item_id=layer)
        if idx.isValid():
            right_idx = self.index(idx.row(), self.COLUMN_COUNT - 1, idx.parent())
            self.dataChanged.emit(
                idx,
                right_idx,
                [Qt.ItemDataRole.CheckStateRole, Qt.ItemDataRole.ForegroundRole],
            )

    def _on_entity_visibility_changed(self, *, entity_id: str) -> None:
        """Update node checkbox and text styling when entity visibility changes."""
        idx = self.find_index_by_id(item_id=entity_id)
        if not idx.isValid():
            idx = self.find_index_by_id(item_id=f"hotspot:{entity_id}")
        if idx.isValid():
            right_idx = self.index(idx.row(), self.COLUMN_COUNT - 1, idx.parent())
            self.dataChanged.emit(
                idx,
                right_idx,
                [Qt.ItemDataRole.CheckStateRole, Qt.ItemDataRole.ForegroundRole],
            )

    def _on_item_visibility_changed(self, *, entity_id: str) -> None:
        """Update node checkbox and parent drawing node when item visibility changes."""
        self._on_entity_visibility_changed(entity_id=entity_id)
        # If item is a drawing component, also refresh parent drawing node
        if ":" in entity_id and not entity_id.startswith("hotspot:"):
            parent_id = entity_id.split(":", 1)[0]
            self._on_entity_visibility_changed(entity_id=parent_id)

    def index(
        self,
        row: int,
        column: int,
        parent: QModelIndex | QPersistentModelIndex | None = None,
    ) -> QModelIndex:
        """Create a model index for a given row and column."""
        actual_parent = parent if isinstance(parent, (QModelIndex, QPersistentModelIndex)) else QModelIndex()
        if not self.hasIndex(row, column, actual_parent):
            return QModelIndex()

        parent_node: TreeNode = (
            actual_parent.internalPointer()  # type: ignore[reportAssignmentType]
            if actual_parent.isValid()
            else self._root
        )

        if row < len(parent_node.children):
            return self.createIndex(row, column, parent_node.children[row])
        return QModelIndex()

    def parent(  # type: ignore[override]
        self,
        child: QModelIndex | QPersistentModelIndex,
    ) -> QModelIndex:
        """Get parent index for a given child index."""
        if not isinstance(child, QModelIndex) or not child.isValid():
            return QModelIndex()

        child_node: TreeNode = child.internalPointer()  # type: ignore[reportAssignmentType]
        parent_node = child_node.parent

        if parent_node is None or parent_node == self._root:
            return QModelIndex()

        return self.createIndex(parent_node.row(), 0, parent_node)

    def rowCount(
        self,
        parent: QModelIndex | QPersistentModelIndex | None = None,
    ) -> int:
        """Get row count under parent."""
        actual_parent = parent if isinstance(parent, (QModelIndex, QPersistentModelIndex)) else QModelIndex()
        if actual_parent.column() > 0:
            return 0

        parent_node: TreeNode = (
            actual_parent.internalPointer()  # type: ignore[reportAssignmentType]
            if actual_parent.isValid()
            else self._root
        )
        return len(parent_node.children)

    def columnCount(
        self,
        parent: QModelIndex | QPersistentModelIndex | None = None,
    ) -> int:
        """Return 3 columns: Label, GamePane toggle, GuidePane toggle."""
        return self.COLUMN_COUNT

    def headerData(
        self,
        section: int,
        orientation: Qt.Orientation,
        role: int = Qt.ItemDataRole.DisplayRole,
    ) -> Any:
        """Provide column header titles for the tree view."""
        if orientation == Qt.Orientation.Horizontal and role == Qt.ItemDataRole.DisplayRole:
            if section == self.COL_LABEL:
                return "Scene Hierarchy"
            if section == self.COL_GAME:
                return "Game"
            if section == self.COL_GUIDE:
                return "Guide"
        return None

    def flags(self, index: QModelIndex | QPersistentModelIndex) -> Qt.ItemFlag:
        """Return item flags, adding ItemIsUserCheckable for valid toggle columns."""
        default_flags = super().flags(index)
        if not isinstance(index, QModelIndex) or not index.isValid():
            return default_flags

        node: TreeNode = index.internalPointer()  # type: ignore[reportAssignmentType]
        col = index.column()

        # Checkable logic depends on column and node type
        if self._is_column_checkable(node=node, column=col):
            return default_flags | Qt.ItemFlag.ItemIsUserCheckable
        return default_flags

    def data(
        self,
        index: QModelIndex | QPersistentModelIndex,
        role: int = Qt.ItemDataRole.DisplayRole,
    ) -> Any:
        """Get data for index and role across 3 columns."""
        if not isinstance(index, QModelIndex) or not index.isValid():
            return None

        node: TreeNode = index.internalPointer()  # type: ignore[reportAssignmentType]
        col = index.column()

        # 1. Label Column (Column 0)
        if col == self.COL_LABEL:
            if role == Qt.ItemDataRole.DisplayRole:
                return node.title
            if role == Qt.ItemDataRole.UserRole:
                return node.item_id
            if role == Qt.ItemDataRole.ForegroundRole and not self._is_node_visible(node=node):
                return QBrush(QColor(140, 140, 140))
            return None

        # 2. GamePane Visibility (Column 1)
        if col == self.COL_GAME:
            if role == Qt.ItemDataRole.CheckStateRole and self._is_column_checkable(node=node, column=col):
                return self._get_game_check_state(node=node)
            return None

        # 3. GuidePane Visibility (Column 2)
        if col == self.COL_GUIDE:
            if role == Qt.ItemDataRole.CheckStateRole and self._is_column_checkable(node=node, column=col):
                return self._get_guide_check_state(node=node)
            return None

        return None

    def setData(
        self,
        index: QModelIndex | QPersistentModelIndex,
        value: Any,
        role: int = Qt.ItemDataRole.EditRole,
    ) -> bool:
        """Update visibility state when checkbox in Game or Guide column is toggled."""
        if not isinstance(index, QModelIndex) or not index.isValid():
            return False

        node: TreeNode = index.internalPointer()  # type: ignore[reportAssignmentType]
        col = index.column()

        if role == Qt.ItemDataRole.CheckStateRole and self._is_column_checkable(node=node, column=col):
            if isinstance(value, Qt.CheckState):
                is_checked = value == Qt.CheckState.Checked
            elif isinstance(value, int):
                is_checked = value == Qt.CheckState.Checked.value
            else:
                is_checked = bool(value)

            if col == self.COL_GAME:
                self._set_game_visibility(node=node, visible=is_checked)
            elif col == self.COL_GUIDE:
                self._set_guide_visibility(node=node, visible=is_checked)

            # Emit dataChanged for all columns of this row to update label dimming and checkboxes
            left_idx = self.index(index.row(), 0, index.parent())
            right_idx = self.index(index.row(), self.COLUMN_COUNT - 1, index.parent())
            self.dataChanged.emit(
                left_idx,
                right_idx,
                [Qt.ItemDataRole.CheckStateRole, Qt.ItemDataRole.ForegroundRole],
            )
            return True

        return False

    def _is_column_checkable(self, *, node: TreeNode, column: int) -> bool:
        """Check whether a node displays a toggle in the specified column."""
        if not node.item_id or node.item_id in self.NON_CHECKABLE_CATEGORIES:
            return False

        # Environment background and foreground: only Game column
        if node.item_id in ("background", "foreground"):
            return column == self.COL_GAME

        # Scenery hotspots: only Guide column
        if node.item_id.startswith("hotspot:") and node.category == "environment":
            return column == self.COL_GUIDE

        # Navigation items (walkbox, start_point, entrance): only Guide column
        if node.category == "player_navigation":
            return column == self.COL_GUIDE

        # Drawings Pillar:
        if node.category == "drawings":
            # Parent Drawing node has toggles in both columns
            if node.component_type is None:
                return column in (self.COL_GAME, self.COL_GUIDE)
            # Component sub-nodes:
            if node.component_type == "visual":
                return column == self.COL_GAME
            # movement, hotspot, obstacle, perspective, audio -> Guide column
            return column == self.COL_GUIDE

        return False

    def _get_game_check_state(self, *, node: TreeNode) -> Qt.CheckState:
        """Retrieve check state for GamePane column."""
        if node.item_id in ("background", "foreground"):
            is_visible = self._context.get_layer_visible(layer=node.item_id)
            return Qt.CheckState.Checked if is_visible else Qt.CheckState.Unchecked

        if node.category == "drawings":
            parent_id = node.parent.item_id if node.parent else None
            raw_id = (parent_id if node.component_type else node.item_id) or ""
            is_visible = self._context.get_entity_visible(entity_id=raw_id)
            return Qt.CheckState.Checked if is_visible else Qt.CheckState.Unchecked

        return Qt.CheckState.Checked

    def _get_guide_check_state(self, *, node: TreeNode) -> Qt.CheckState:
        """Retrieve check state for GuidePane column."""
        if node.category == "player_navigation":
            is_visible = self._context.get_item_visible(entity_id=node.item_id or "", pane="guide")
            return Qt.CheckState.Checked if is_visible else Qt.CheckState.Unchecked

        if node.category == "environment" and node.item_id and node.item_id.startswith("hotspot:"):
            raw_hs_id = node.item_id.removeprefix("hotspot:")
            is_visible = self._context.get_item_visible(entity_id=raw_hs_id, pane="guide")
            return Qt.CheckState.Checked if is_visible else Qt.CheckState.Unchecked

        if node.category == "drawings":
            if node.component_type is not None:
                # Component sub-node
                item_id = node.item_id or ""
                raw_id = item_id.removeprefix("hotspot:")
                is_visible = self._context.get_item_visible(entity_id=raw_id, pane="guide")
                return Qt.CheckState.Checked if is_visible else Qt.CheckState.Unchecked

            # Parent Drawing node: compute tri-state from parent entity guide visibility and guide-checkable children
            parent_visible = self._context.get_item_visible(entity_id=node.item_id or "", pane="guide")
            guide_children = [c for c in node.children if self._is_column_checkable(node=c, column=self.COL_GUIDE)]
            if not guide_children:
                return Qt.CheckState.Checked if parent_visible else Qt.CheckState.Unchecked

            child_states = [self._get_guide_check_state(node=c) for c in guide_children]
            all_checked = parent_visible and all(s == Qt.CheckState.Checked for s in child_states)
            all_unchecked = (not parent_visible) and all(s == Qt.CheckState.Unchecked for s in child_states)

            if all_checked:
                return Qt.CheckState.Checked
            if all_unchecked:
                return Qt.CheckState.Unchecked
            return Qt.CheckState.PartiallyChecked

        return Qt.CheckState.Checked

    def _set_game_visibility(self, *, node: TreeNode, visible: bool) -> None:
        """Update GamePane visibility in DocumentContext."""
        if node.item_id in ("background", "foreground"):
            self._context.set_layer_visible(layer=node.item_id, visible=visible)
        elif node.category == "drawings":
            parent_id = node.parent.item_id if node.parent else None
            raw_id = (parent_id if node.component_type else node.item_id) or ""
            self._context.set_entity_visible(entity_id=raw_id, visible=visible)
            self._context.set_item_visibility(entity_id=raw_id, pane="game", visible=visible)

    def _set_guide_visibility(self, *, node: TreeNode, visible: bool) -> None:
        """Update GuidePane visibility in DocumentContext."""
        if node.category == "environment" and node.item_id and node.item_id.startswith("hotspot:"):
            raw_hs_id = node.item_id.removeprefix("hotspot:")
            self._context.set_item_visibility(entity_id=raw_hs_id, pane="guide", visible=visible)
        elif node.category == "player_navigation" and node.item_id:
            self._context.set_item_visibility(entity_id=node.item_id, pane="guide", visible=visible)
        elif node.category == "drawings":
            if node.component_type is not None:
                # Component sub-node
                item_id = node.item_id or ""
                raw_id = item_id.removeprefix("hotspot:")
                self._context.set_item_visibility(entity_id=raw_id, pane="guide", visible=visible)
            else:
                # Parent Drawing node: cascade to all guide-checkable children
                for child in node.children:
                    if self._is_column_checkable(node=child, column=self.COL_GUIDE):
                        c_id = child.item_id or ""
                        raw_c_id = c_id.removeprefix("hotspot:")
                        self._context.set_item_visibility(entity_id=raw_c_id, pane="guide", visible=visible)
                self._context.set_item_visibility(entity_id=node.item_id or "", pane="guide", visible=visible)

    def _is_node_visible(self, *, node: TreeNode) -> bool:
        """Check if node is considered visible for label text coloring."""
        if not node.item_id or node.item_id in self.NON_CHECKABLE_CATEGORIES:
            return True
        if node.item_id in ("background", "foreground"):
            return self._context.get_layer_visible(layer=node.item_id)
        raw_id = node.item_id.removeprefix("hotspot:")
        return self._context.get_entity_visible(entity_id=raw_id)
