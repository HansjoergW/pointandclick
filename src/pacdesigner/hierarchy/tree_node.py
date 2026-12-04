"""Typed node data structure for SceneTreeModel hierarchy in pacdesigner."""

from typing import Literal

TreeCategory = Literal["environment", "player_navigation", "drawings", "cutscenes"]
ComponentType = Literal["visual", "movement", "hotspot", "obstacle", "perspective", "audio"]


class TreeNode:
    """Internal node for SceneTreeModel hierarchy.

    Attributes:
        title: Display text in tree view.
        item_id: Associated scene item identifier or compound key.
        parent: Parent node reference.
        children: Child nodes.
        category: Top-level pillar category if applicable.
        component_type: Component subtype for drawing or player children.
    """

    def __init__(
        self,
        *,
        title: str,
        item_id: str | None = None,
        parent: "TreeNode | None" = None,
        category: TreeCategory | None = None,
        component_type: ComponentType | None = None,
    ) -> None:
        """Initialize TreeNode with optional category and component typing.

        Args:
            title: Display title.
            item_id: Associated scene item identifier.
            parent: Parent node.
            category: Pillar category if this is a group or root item.
            component_type: Component subtype if this is a composite component node.
        """
        self.title: str = title
        self.item_id: str | None = item_id
        self.parent: TreeNode | None = parent
        self.children: list[TreeNode] = []
        self.category: TreeCategory | None = category
        self.component_type: ComponentType | None = component_type

    def add_child(self, *, child: "TreeNode") -> None:
        """Add child node and set self as parent.

        Args:
            child: Child TreeNode instance.
        """
        child.parent = self
        self.children.append(child)

    def row(self) -> int:
        """Return zero-based row index of this node in its parent's children list.

        Returns:
            Row index, or 0 if node is root or has no parent.
        """
        if self.parent:
            return self.parent.children.index(self)
        return 0
