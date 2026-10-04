"""Functional unit tests for SceneTreeWidget."""

import arcade

from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.scene.models import PlayerSceneModel, SceneModel, SceneryModel
from pacframework.editor.ui.tree.scene_tree_widget import SceneTreeWidget
from pacframework.editor.ui.tree.tree_builder import build_scene_tree
from pacframework.editor.ui.tree.tree_node import TreeNode


def test_scene_tree_widget_interaction(headless_arcade_window: arcade.Window) -> None:
    """Verify SceneTreeWidget expands, collapses, and selects nodes."""
    scene = SceneModel(
        id="test_scene",
        scenery=SceneryModel(background_image="bg.png"),
        player=PlayerSceneModel(
            start_point=Point(x=50, y=50),
            walkbox=Polygon(vertices=[Point(x=0, y=0), Point(x=100, y=0), Point(x=100, y=50), Point(x=0, y=50)]),
        ),
        hotspots=[
            HotspotModel(
                id="door",
                polygon=Polygon(vertices=[Point(x=10, y=10), Point(x=30, y=10), Point(x=30, y=40), Point(x=10, y=40)]),
                actions={"look": "say:A door"},
            )
        ],
    )
    root = build_scene_tree(scene=scene)

    selected_nodes: list[TreeNode] = []

    def on_select(node: TreeNode) -> None:
        selected_nodes.append(node)

    tree_widget = SceneTreeWidget(
        root_node=root,
        on_node_selected=on_select,
        width=260,
    )

    assert tree_widget.widget is not None
    assert tree_widget.is_collapsed is False

    # Toggle panel collapse
    tree_widget.toggle_panel_collapse()
    assert tree_widget.is_collapsed is True

    tree_widget.toggle_panel_collapse()
    assert tree_widget.is_collapsed is False

    # Select node programmatically
    tree_widget.select_node_by_id(node_id="hotspot_door")
    assert tree_widget.selected_node_id == "hotspot_door"
    assert len(selected_nodes) == 1
    assert selected_nodes[0].node_id == "hotspot_door"
