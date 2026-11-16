"""Unit tests for TreeBuilder hierarchy construction."""

import pytest

from pacdesigner.hierarchy.tree_builder import TreeBuilder
from pacdesigner.hierarchy.tree_node import TreeNode
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.scene.models import SceneryLayerModel


@pytest.mark.spec("F-DSN-HIERARCHY-006-C-001")
def test_tree_builder_layers_node_sorted_by_z_index() -> None:
    """TreeBuilder places Layers under Environment sorted ascending by z_index."""
    ctx = DocumentContext()
    scene = ctx.scene
    scene.scenery.layers = [
        SceneryLayerModel(id="fg_mist", image="mist.png", z_index=10),
        SceneryLayerModel(id="bg_sky", image="sky.png", z_index=-30),
        SceneryLayerModel(id="bg_hills", image="hills.png", z_index=-10),
    ]
    root = TreeNode(title="Root", item_id="root", category="root")
    TreeBuilder.build_scene_tree(scene=scene, root=root)

    scene_node = root.children[0]
    env_node = next(child for child in scene_node.children if child.item_id == "environment")
    layers_node = next(child for child in env_node.children if child.item_id == "layers")

    assert [child.item_id for child in layers_node.children] == [
        "layer:bg_sky",
        "layer:bg_hills",
        "layer:fg_mist",
    ]
    assert layers_node.children[0].title == "[-30] bg_sky"
