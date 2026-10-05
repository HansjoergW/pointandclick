"""SceneTreeModel representing scene structure in a hierarchical QAbstractItemModel."""

from typing import Any, override

from PySide6.QtCore import QAbstractItemModel, QModelIndex, QPersistentModelIndex, Qt

from pacdesigner.state.document_context import DocumentContext


class TreeNode:
    """Internal node for SceneTreeModel hierarchy."""

    def __init__(
        self,
        *,
        title: str,
        item_id: str | None = None,
        parent: "TreeNode | None" = None,
    ) -> None:
        """Initialize TreeNode.

        Args:
            title: Display title.
            item_id: Associated scene item identifier.
            parent: Parent node.
        """
        self.title: str = title
        self.item_id: str | None = item_id
        self.parent: TreeNode | None = parent
        self.children: list[TreeNode] = []

    def add_child(self, *, child: "TreeNode") -> None:
        """Add child node."""
        child.parent = self
        self.children.append(child)

    def row(self) -> int:
        """Get row index within parent."""
        if self.parent:
            return self.parent.children.index(self)
        return 0


class SceneTreeModel(QAbstractItemModel):
    """Hierarchical model exposing scene components to QTreeView."""

    def __init__(self, *, context: DocumentContext) -> None:
        """Initialize SceneTreeModel.

        Args:
            context: Document state manager.
        """
        super().__init__()
        self._context: DocumentContext = context
        self._root: TreeNode = TreeNode(title="Root")
        self._context.subscribe_scene_changed(callback=self.rebuild_model)
        self.rebuild_model()

    def rebuild_model(self) -> None:
        """Rebuild tree structure from active scene document."""
        self.beginResetModel()
        self._root.children.clear()

        scene = self._context.scene
        scene_node = TreeNode(title=f"Scene [{scene.id}]", item_id="scene_root")
        self._root.add_child(child=scene_node)

        # Scenery node
        scenery_node = TreeNode(title="Scenery", item_id="scenery")
        bg_name = scene.scenery.background_image or "None"
        scenery_node.add_child(child=TreeNode(title=f"Background: {bg_name}", item_id="background"))
        scene_node.add_child(child=scenery_node)

        # Navigation node
        nav_node = TreeNode(title="Navigation", item_id="navigation")
        wb_vertices_cnt = len(scene.player.walkbox.vertices)
        nav_node.add_child(child=TreeNode(title=f"Walkbox ({wb_vertices_cnt} vertices)", item_id="walkbox"))
        scene_node.add_child(child=nav_node)

        # Hotspots node
        hs_group_node = TreeNode(title=f"Hotspots ({len(scene.hotspots)})", item_id="hotspots_group")
        for hs in scene.hotspots:
            title = f"{hs.id}: {hs.name or '(No Name)'}"
            hs_group_node.add_child(child=TreeNode(title=title, item_id=hs.id))
        scene_node.add_child(child=hs_group_node)

        self.endResetModel()

    def find_index_by_id(self, *, item_id: str | None) -> QModelIndex:
        """Find QModelIndex corresponding to an item ID."""
        if not item_id:
            return QModelIndex()
        return self._search_node(node=self._root, target_id=item_id)

    def _search_node(self, *, node: TreeNode, target_id: str) -> QModelIndex:
        """Recursive node lookup by item_id."""
        for child in node.children:
            if child.item_id == target_id:
                return self.createIndex(child.row(), 0, child)
            found = self._search_node(node=child, target_id=target_id)
            if found.isValid():
                return found
        return QModelIndex()

    @override
    def index(
        self,
        row: int,
        column: int,
        parent: QModelIndex | QPersistentModelIndex = ...,  # type: ignore[assignment]
    ) -> QModelIndex:
        """Create model index."""
        actual_parent = parent if isinstance(parent, QModelIndex) else QModelIndex()
        if not self.hasIndex(row, column, actual_parent):
            return QModelIndex()

        parent_node: TreeNode = actual_parent.internalPointer() if actual_parent.isValid() else self._root  # type: ignore[reportAssignmentType]
        if row < len(parent_node.children):
            return self.createIndex(row, column, parent_node.children[row])
        return QModelIndex()

    @override
    def parent(  # type: ignore[override]
        self,
        child: QModelIndex | QPersistentModelIndex,  # type: ignore[override]
    ) -> QModelIndex:
        """Get parent model index."""
        if not isinstance(child, QModelIndex) or not child.isValid():
            return QModelIndex()

        child_node: TreeNode = child.internalPointer()  # type: ignore[reportAssignmentType]
        parent_node = child_node.parent
        if parent_node is None or parent_node == self._root:
            return QModelIndex()
        return self.createIndex(parent_node.row(), 0, parent_node)

    @override
    def rowCount(
        self,
        parent: QModelIndex | QPersistentModelIndex = ...,  # type: ignore[assignment]
    ) -> int:
        """Get number of child rows."""
        actual_parent = parent if isinstance(parent, QModelIndex) else QModelIndex()
        if actual_parent.column() > 0:
            return 0
        parent_node: TreeNode = actual_parent.internalPointer() if actual_parent.isValid() else self._root  # type: ignore[reportAssignmentType]
        return len(parent_node.children)

    @override
    def columnCount(
        self,
        parent: QModelIndex | QPersistentModelIndex = ...,  # type: ignore[assignment]
    ) -> int:
        """Get column count."""
        return 1

    @override
    def data(
        self,
        index: QModelIndex | QPersistentModelIndex,
        role: int = Qt.ItemDataRole.DisplayRole,
    ) -> Any:
        """Get data for index and role."""
        if not isinstance(index, QModelIndex) or not index.isValid():
            return None
        node: TreeNode = index.internalPointer()  # type: ignore[reportAssignmentType]
        if role == Qt.ItemDataRole.DisplayRole:
            return node.title
        if role == Qt.ItemDataRole.UserRole:
            return node.item_id
        return None
