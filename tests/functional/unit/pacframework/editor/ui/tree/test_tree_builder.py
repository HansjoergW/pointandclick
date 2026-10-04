"""Unit tests for Scene Tree Builder."""

from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.scene.models import PlayerSceneModel, SceneModel, SceneryModel
from pacframework.editor.ui.tree.tree_builder import build_scene_tree
from pacframework.editor.ui.tree.tree_node import TreeNodeType
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


def test_tree_builder_hierarchy() -> None:
    """Verify build_scene_tree constructs 3-level hierarchy."""
    scene = SceneModel(
        id="test_scene",
        scenery=SceneryModel(
            background_image="bg.png",
            drawings=[
                StaticImageDrawingModel(id="lamp", image="lamp.png", ground_offset=10),
                AnimatedSpriteDrawingModel(
                    id="bat",
                    image="bat.png",
                    movement={"type": "stationary", "position": [10, 20], "animation": "idle"},
                    ground_offset=20,
                ),
            ],
        ),
        player=PlayerSceneModel(
            start_point=Point(x=50, y=50),
            walkbox=Polygon(vertices=[Point(x=0, y=0), Point(x=100, y=0), Point(x=100, y=50), Point(x=0, y=50)]),
        ),
        hotspots=[
            HotspotModel(
                id="door",
                polygon=Polygon(vertices=[Point(x=10, y=10), Point(x=30, y=10), Point(x=30, y=40), Point(x=10, y=40)]),
                actions={
                    "look": "say:A door",
                    "use": "change_scene:room_other",
                },
            )
        ],
    )

    root = build_scene_tree(scene=scene)

    assert root.node_type == TreeNodeType.SCENE_ROOT
    assert root.label == "test_scene"
    assert len(root.children) == 3  # Scenery, Navigation, Hotspots

    scenery_branch = root.children[0]
    assert scenery_branch.node_type == TreeNodeType.SCENERY_BRANCH
    assert len(scenery_branch.children) == 2
    assert scenery_branch.children[0].node_type == TreeNodeType.SCENERY_STATIC
    assert scenery_branch.children[1].node_type == TreeNodeType.SCENERY_ENTITY

    nav_branch = root.children[1]
    assert nav_branch.node_type == TreeNodeType.NAVIGATION_BRANCH
    assert len(nav_branch.children) == 2
    assert nav_branch.children[0].node_type == TreeNodeType.WALKBOX
    assert nav_branch.children[1].node_type == TreeNodeType.START_POINT

    hotspots_branch = root.children[2]
    assert hotspots_branch.node_type == TreeNodeType.HOTSPOTS_BRANCH
    assert len(hotspots_branch.children) == 1

    door_node = hotspots_branch.children[0]
    assert door_node.node_type == TreeNodeType.HOTSPOT
    assert len(door_node.children) == 2
    assert door_node.children[0].node_type == TreeNodeType.ACTION_HANDLER
