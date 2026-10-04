"""Unit tests for TreeNode model."""

from pacframework.editor.ui.tree.tree_node import TreeNode, TreeNodeType


def test_tree_node_properties() -> None:
    """Verify TreeNode model attributes and initialization."""
    node = TreeNode(
        node_id="test_node",
        label="Test Node",
        node_type=TreeNodeType.HOTSPOT,
        icon="[H]",
        depth=1,
        is_expanded=False,
        is_selectable=True,
        metadata={"target_id": "chest"},
    )

    assert node.node_id == "test_node"
    assert node.label == "Test Node"
    assert node.node_type == TreeNodeType.HOTSPOT
    assert node.icon == "[H]"
    assert node.depth == 1
    assert node.is_expanded is False
    assert node.is_selectable is True
    assert node.metadata == {"target_id": "chest"}
    assert node.children == []
