"""Tree node data models representing the 3-level Scene Component Tree hierarchy."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class TreeNodeType(Enum):
    """Categorical type for tree nodes in the component tree."""

    SCENE_ROOT = "scene_root"
    SCENERY_BRANCH = "scenery_branch"
    SCENERY_STATIC = "scenery_static"
    SCENERY_ENTITY = "scenery_entity"
    NAVIGATION_BRANCH = "navigation_branch"
    START_POINT = "start_point"
    ENTRANCE = "entrance"
    WALKBOX = "walkbox"
    HOTSPOTS_BRANCH = "hotspots_branch"
    HOTSPOT = "hotspot"
    ACTION_HANDLER = "action_handler"


@dataclass
class TreeNode:
    """Represents a node in the 3-level Scene Component Tree."""

    node_id: str
    label: str
    node_type: TreeNodeType
    icon: str
    depth: int = 0
    is_expanded: bool = True
    is_selectable: bool = True
    parent: "TreeNode | None" = None
    children: list["TreeNode"] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def add_child(self, *, child: "TreeNode") -> None:
        """Add child node and set its parent reference and depth.

        Args:
            child: Child TreeNode to attach.
        """
        child.parent = self
        child.depth = self.depth + 1
        self.children.append(child)

    def toggle_expanded(self) -> None:
        """Toggle the expansion state of the node."""
        if self.children:
            self.is_expanded = not self.is_expanded

    def get_visible_descendants(self) -> list["TreeNode"]:
        """Return a flattened list of all visible descendant nodes in depth-first order.

        Returns:
            List of visible descendant TreeNodes.
        """
        result: list[TreeNode] = []
        if self.is_expanded:
            for child in self.children:
                result.append(child)
                result.extend(child.get_visible_descendants())
        return result
