"""SceneTreeModel representing scene structure in a hierarchical QAbstractItemModel."""

from typing import Any, override

from PySide6.QtCore import QAbstractItemModel, QModelIndex, QPersistentModelIndex, Qt
from PySide6.QtGui import QBrush, QColor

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
        self._context.scene_loaded.connect(self.rebuild_model)
        self._context.hotspot_changed.connect(lambda hs_id: self._on_hotspot_changed(hotspot_id=hs_id))
        self._context.drawing_changed.connect(lambda d_id: self._on_drawing_changed(drawing_id=d_id))
        self._context.layer_visibility_changed.connect(
            lambda layer, vis: self._on_layer_visibility_changed(layer=layer)
        )
        self._context.entity_visibility_changed.connect(
            lambda eid, vis: self._on_entity_visibility_changed(entity_id=eid)
        )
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
        fg_name = scene.scenery.foreground_image or "(None)"
        scenery_node.add_child(child=TreeNode(title=f"Foreground: {fg_name}", item_id="foreground"))

        drawings_cnt = len(scene.scenery.drawings) if scene.scenery.drawings else 0
        drawings_group = TreeNode(title=f"Drawings ({drawings_cnt})", item_id="drawings")
        if scene.scenery.drawings:
            for d in scene.scenery.drawings:
                d_id = d.id or "Drawing"
                drawings_group.add_child(child=TreeNode(title=f"Drawing: {d_id}", item_id=d_id))
        scenery_node.add_child(child=drawings_group)
        scene_node.add_child(child=scenery_node)

        # Player & Navigation node
        nav_node = TreeNode(title="Player & Navigation", item_id="navigation")
        if scene.player.start_point:
            sp = scene.player.start_point
            nav_node.add_child(child=TreeNode(title=f"Start Point [{sp.x}, {sp.y}]", item_id="start_point"))

        entrances = scene.player.entrances or {}
        entrances_group = TreeNode(title=f"Entrances ({len(entrances)})", item_id="entrances")
        for ent_id, ent in entrances.items():
            ep = ent.position
            entrances_group.add_child(
                child=TreeNode(title=f"Entrance: {ent_id} [{ep.x}, {ep.y}]", item_id=f"entrance_{ent_id}")
            )
        nav_node.add_child(child=entrances_group)

        wb_vertices_cnt = len(scene.player.walkbox.vertices)
        nav_node.add_child(child=TreeNode(title=f"Walkbox ({wb_vertices_cnt} vertices)", item_id="walkbox"))
        scene_node.add_child(child=nav_node)

        # Hotspots node
        hs_group_node = TreeNode(title=f"Hotspots ({len(scene.hotspots)})", item_id="hotspots_group")
        for hs in scene.hotspots:
            title = f"{hs.id}: {hs.name or '(No Name)'}"
            hs_group_node.add_child(child=TreeNode(title=title, item_id=f"hotspot:{hs.id}"))
        scene_node.add_child(child=hs_group_node)

        self.endResetModel()

    def find_index_by_id(self, *, item_id: str | None) -> QModelIndex:
        """Find QModelIndex corresponding to an item ID."""
        if not item_id:
            return QModelIndex()
        idx = self._search_node(node=self._root, target_id=item_id)
        if not idx.isValid() and not item_id.startswith("hotspot:"):
            idx = self._search_node(node=self._root, target_id=f"hotspot:{item_id}")
        return idx

    def _search_node(self, *, node: TreeNode, target_id: str) -> QModelIndex:
        """Recursive node lookup by item_id."""
        for child in node.children:
            if child.item_id == target_id:
                return self.createIndex(child.row(), 0, child)
            found = self._search_node(node=child, target_id=target_id)
            if found.isValid():
                return found
        return QModelIndex()

    def _on_hotspot_changed(self, *, hotspot_id: str) -> None:
        """Handle fine-grained hotspot property updates without resetting model."""
        hs = self._context.get_hotspot(hotspot_id=hotspot_id)
        if not hs:
            return

        idx = self.find_index_by_id(item_id=f"hotspot:{hotspot_id}")
        if not idx.isValid():
            idx = self.find_index_by_id(item_id=hotspot_id)
        if idx.isValid():
            node: TreeNode = idx.internalPointer()  # type: ignore[assignment]
            node.title = f"{hs.id}: {hs.name or '(No Name)'}"
            self.dataChanged.emit(idx, idx, [Qt.ItemDataRole.DisplayRole])

    def _on_drawing_changed(self, *, drawing_id: str) -> None:
        """Handle fine-grained drawing updates without resetting model."""
        drawing = self._context.get_drawing(drawing_id=drawing_id)
        if not drawing:
            return

        idx = self.find_index_by_id(item_id=drawing_id)
        if idx.isValid():
            node: TreeNode = idx.internalPointer()  # type: ignore[assignment]
            node.title = f"Drawing: {drawing_id}"
            self.dataChanged.emit(idx, idx, [Qt.ItemDataRole.DisplayRole])

    def _on_layer_visibility_changed(self, *, layer: str) -> None:
        """Handle layer visibility changes."""
        target_id = "hotspots_group" if layer == "hotspots" else layer
        idx = self.find_index_by_id(item_id=target_id)
        if idx.isValid():
            self.dataChanged.emit(idx, idx, [Qt.ItemDataRole.CheckStateRole, Qt.ItemDataRole.ForegroundRole])

    def _on_entity_visibility_changed(self, *, entity_id: str) -> None:
        """Handle individual entity visibility changes."""
        idx = self.find_index_by_id(item_id=f"hotspot:{entity_id}")
        if not idx.isValid():
            idx = self.find_index_by_id(item_id=entity_id)
        if idx.isValid():
            self.dataChanged.emit(idx, idx, [Qt.ItemDataRole.CheckStateRole, Qt.ItemDataRole.ForegroundRole])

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

    TOGGLEABLE_LAYERS: frozenset[str] = frozenset({"background", "foreground", "walkbox"})
    NON_CHECKABLE_CATEGORIES: frozenset[str] = frozenset(
        {"scene_root", "scenery", "drawings", "navigation", "entrances", "hotspots_group"}
    )

    @override
    def flags(self, index: QModelIndex | QPersistentModelIndex) -> Qt.ItemFlag:
        """Return item flags, adding ItemIsUserCheckable strictly for concrete leaf entities."""
        default_flags = super().flags(index)
        if not isinstance(index, QModelIndex) or not index.isValid():
            return default_flags

        node: TreeNode = index.internalPointer()  # type: ignore[reportAssignmentType]
        if node.item_id and node.item_id not in self.NON_CHECKABLE_CATEGORIES:
            return default_flags | Qt.ItemFlag.ItemIsUserCheckable
        return default_flags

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
        if (
            role == Qt.ItemDataRole.CheckStateRole
            and node.item_id
            and node.item_id not in self.NON_CHECKABLE_CATEGORIES
        ):
            if node.item_id in self.TOGGLEABLE_LAYERS:
                layer_key = "hotspots" if node.item_id == "hotspots_group" else node.item_id
                is_visible = self._context.get_layer_visible(layer=layer_key)
            else:
                raw_entity_id = node.item_id.removeprefix("hotspot:")
                is_visible = self._context.get_entity_visible(entity_id=raw_entity_id)
            return Qt.CheckState.Checked if is_visible else Qt.CheckState.Unchecked
        if (
            role == Qt.ItemDataRole.ForegroundRole
            and node.item_id
            and node.item_id not in self.NON_CHECKABLE_CATEGORIES
        ):
            if node.item_id in self.TOGGLEABLE_LAYERS:
                layer_key = "hotspots" if node.item_id == "hotspots_group" else node.item_id
                is_visible = self._context.get_layer_visible(layer=layer_key)
            else:
                raw_entity_id = node.item_id.removeprefix("hotspot:")
                is_visible = self._context.get_entity_visible(entity_id=raw_entity_id)
            if not is_visible:
                return QBrush(QColor(140, 140, 140))
        return None

    @override
    def setData(
        self,
        index: QModelIndex | QPersistentModelIndex,
        value: Any,
        role: int = Qt.ItemDataRole.EditRole,
    ) -> bool:
        """Update data for index and role."""
        if not isinstance(index, QModelIndex) or not index.isValid():
            return False

        node: TreeNode = index.internalPointer()  # type: ignore[reportAssignmentType]
        if (
            role == Qt.ItemDataRole.CheckStateRole
            and node.item_id
            and node.item_id not in self.NON_CHECKABLE_CATEGORIES
        ):
            if isinstance(value, Qt.CheckState):
                is_checked = value == Qt.CheckState.Checked
            elif isinstance(value, int):
                is_checked = value == Qt.CheckState.Checked.value
            else:
                is_checked = bool(value)

            if node.item_id in self.TOGGLEABLE_LAYERS:
                layer_key = "hotspots" if node.item_id == "hotspots_group" else node.item_id
                self._context.set_layer_visible(layer=layer_key, visible=is_checked)
            else:
                raw_entity_id = node.item_id.removeprefix("hotspot:")
                self._context.set_entity_visible(entity_id=raw_entity_id, visible=is_checked)

            self.dataChanged.emit(index, index, [Qt.ItemDataRole.CheckStateRole, Qt.ItemDataRole.ForegroundRole])
            return True
        return False
